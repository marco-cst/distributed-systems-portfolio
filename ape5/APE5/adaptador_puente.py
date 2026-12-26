"""Puente de integración MQTT → AMQP.

Se suscribe a las lecturas de temperatura de Mosquitto, valida el contrato
JSON, filtra únicamente las que superan el umbral de la cadena de frío y las
publica como alertas en el exchange `flota.alertas` de RabbitMQ.
"""

import json
import sys
import time
import uuid
from datetime import datetime

import paho.mqtt.client as mqtt
import pika
from jsonschema import Draft202012Validator

from config import (
    ESQUEMA_TELEMETRIA,
    EXCHANGE_ALERTAS,
    MQTT_BROKER,
    MQTT_KEEPALIVE,
    MQTT_PUERTO,
    MQTT_QOS,
    RABBITMQ_URL,
    TOPICO_TEMPERATURA_WILDCARD,
    UMBRAL_TEMPERATURA,
    parsear_topico,
    routing_key_alerta,
)
from rabbit_topology import declarar_topologia


def ahora() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def cargar_validador() -> Draft202012Validator:
    with open(ESQUEMA_TELEMETRIA, encoding="utf-8") as archivo:
        esquema = json.load(archivo)
    return Draft202012Validator(esquema)


class PuenteMQTTAMQP:
    def __init__(self):
        self.validador = cargar_validador()
        self.rabbit = None
        self.canal = None
        self.mqtt = None

    # ------------------------------------------------------------------
    # RabbitMQ
    # ------------------------------------------------------------------
    def conectar_rabbit(self) -> None:
        parametros = pika.URLParameters(RABBITMQ_URL)
        parametros.heartbeat = 60
        parametros.blocked_connection_timeout = 30
        self.rabbit = pika.BlockingConnection(parametros)
        self.canal = self.rabbit.channel()
        declarar_topologia(self.canal)
        print(f"[{ahora()}] Conectado a RabbitMQ; topología declarada.")

    def conectar_rabbit_con_reintentos(self, intentos: int = 20) -> None:
        for intento in range(1, intentos + 1):
            try:
                self.conectar_rabbit()
                return
            except Exception as error:
                print(
                    f"[{ahora()}] RabbitMQ no disponible "
                    f"({intento}/{intentos}): {error}"
                )
                time.sleep(2)
        raise SystemExit("No fue posible conectar con RabbitMQ.")

    def cerrar_rabbit(self) -> None:
        try:
            if self.rabbit and not self.rabbit.is_closed:
                self.rabbit.close()
        except Exception:
            pass
        self.rabbit = None
        self.canal = None

    def publicar_alerta(self, alerta: dict) -> None:
        cuerpo = json.dumps(alerta, ensure_ascii=False)
        propiedades = pika.BasicProperties(
            content_type="application/json",
            content_encoding="utf-8",
            delivery_mode=2,
            message_id=alerta["alert_id"],
            type="alerta.temperatura",
            timestamp=int(time.time()),
        )
        clave = routing_key_alerta(alerta["region"], alerta["vehicle_id"])

        for intento in range(1, 3):
            try:
                if self.rabbit is None or self.rabbit.is_closed:
                    self.conectar_rabbit()
                self.canal.basic_publish(
                    exchange=EXCHANGE_ALERTAS,
                    routing_key=clave,
                    body=cuerpo.encode("utf-8"),
                    properties=propiedades,
                    mandatory=False,
                )
                print(
                    f"[{ahora()}] Alerta publicada en RabbitMQ "
                    f"({clave}): {alerta['vehicle_id']} "
                    f"{alerta['temperature']} °C"
                )
                return
            except Exception as error:
                print(
                    f"[{ahora()}] Error publicando en RabbitMQ "
                    f"(intento {intento}/2): {error}"
                )
                self.cerrar_rabbit()
                time.sleep(1)
        print(f"[{ahora()}] No se pudo publicar la alerta {alerta['alert_id']}")

    # ------------------------------------------------------------------
    # MQTT
    # ------------------------------------------------------------------
    def crear_cliente_mqtt(self) -> mqtt.Client:
        try:
            cliente = mqtt.Client(
                mqtt.CallbackAPIVersion.VERSION2,
                client_id="puente-mqtt-amqp",
            )
        except AttributeError:
            cliente = mqtt.Client(client_id="puente-mqtt-amqp")
        cliente.on_connect = self.on_connect
        cliente.on_message = self.on_message
        cliente.on_disconnect = self.on_disconnect
        return cliente

    def on_connect(self, client, userdata, flags, reason_code, properties=None):
        if int(getattr(reason_code, "value", reason_code)) == 0:
            print(
                f"[{ahora()}] Conectado a Mosquitto; "
                f"suscribiendo a {TOPICO_TEMPERATURA_WILDCARD}"
            )
            client.subscribe(TOPICO_TEMPERATURA_WILDCARD, qos=MQTT_QOS)
        else:
            print(f"[{ahora()}] Error de conexión MQTT: {reason_code}")

    def on_disconnect(self, client, userdata, flags, reason_code, properties=None):
        print(f"[{ahora()}] Desconectado de Mosquitto ({reason_code}); reintentando...")

    def on_message(self, client, userdata, msg):
        partes = parsear_topico(msg.topic)
        if not partes:
            return
        region, vehicle_id, sensor = partes
        if sensor != "temperatura":
            return

        try:
            mensaje = json.loads(msg.payload.decode("utf-8"))
            self.validador.validate(mensaje)
            temperatura = float(mensaje["data"]["temperature"])
        except Exception as error:
            detalle = getattr(error, "message", str(error))
            print(f"[{ahora()}] Mensaje inválido en {msg.topic}: {detalle}")
            return

        if mensaje["vehicle_id"] != vehicle_id or mensaje["region"] != region:
            print(f"[{ahora()}] Inconsistencia entre tópico y payload en {msg.topic}")
            return

        if temperatura <= UMBRAL_TEMPERATURA:
            return

        alerta = {
            "schema_version": "1.0",
            "alert_id": str(uuid.uuid4()),
            "vehicle_id": vehicle_id,
            "region": region,
            "sensor": "temperatura",
            "timestamp": mensaje["timestamp"],
            "temperature": temperatura,
            "threshold": UMBRAL_TEMPERATURA,
            "severity": "CRITICA" if temperatura >= UMBRAL_TEMPERATURA + 2 else "ADVERTENCIA",
            "message": (
                f"Temperatura {temperatura} °C supera el umbral de "
                f"{UMBRAL_TEMPERATURA} °C en {vehicle_id} ({region})."
            ),
            "source": "mqtt-bridge",
        }
        self.publicar_alerta(alerta)

    def conectar_mqtt_con_reintentos(self, intentos: int = 10) -> None:
        for intento in range(1, intentos + 1):
            try:
                self.mqtt.connect(
                    MQTT_BROKER,
                    MQTT_PUERTO,
                    keepalive=MQTT_KEEPALIVE,
                )
                return
            except OSError as error:
                print(
                    f"[{ahora()}] Mosquitto no disponible "
                    f"({intento}/{intentos}): {error}"
                )
                time.sleep(2)
        raise SystemExit("No fue posible conectar con Mosquitto.")

    def iniciar(self) -> None:
        self.conectar_rabbit_con_reintentos()
        self.mqtt = self.crear_cliente_mqtt()
        self.conectar_mqtt_con_reintentos()
        self.mqtt.loop_start()
        print(f"[{ahora()}] Puente MQTT-AMQP en ejecución.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nDeteniendo puente...")
        finally:
            self.mqtt.loop_stop()
            self.mqtt.disconnect()
            self.cerrar_rabbit()


def principal() -> int:
    puente = PuenteMQTTAMQP()
    puente.iniciar()
    return 0


if __name__ == "__main__":
    sys.exit(principal())
