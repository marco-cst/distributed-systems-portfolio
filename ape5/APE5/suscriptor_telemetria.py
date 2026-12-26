"""Suscriptor MQTT con almacenamiento en SQLite.

Recibe toda la telemetría de `flota/+/+/+`, valida el contrato JSON, guarda
cada lectura en su tabla y registra una alerta local cuando la temperatura de
la cadena de frío supera el umbral configurado.
"""

import json
import sys
import time
import uuid
from datetime import datetime

import paho.mqtt.client as mqtt
from jsonschema import Draft202012Validator

from config import (
    ESQUEMA_TELEMETRIA,
    MQTT_BROKER,
    MQTT_KEEPALIVE,
    MQTT_PUERTO,
    MQTT_QOS,
    SENSORES,
    TOPICO_TELEMETRIA_WILDCARD,
    UMBRAL_TEMPERATURA,
    parsear_topico,
)
from db import guardar_alerta, guardar_telemetria, inicializar_bd


def ahora() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def cargar_validador() -> Draft202012Validator:
    with open(ESQUEMA_TELEMETRIA, encoding="utf-8") as archivo:
        esquema = json.load(archivo)
    return Draft202012Validator(esquema)


VALIDADOR = cargar_validador()


def crear_cliente(client_id: str = "suscriptor-telemetria") -> mqtt.Client:
    try:
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    except AttributeError:
        return mqtt.Client(client_id=client_id)


def on_connect(client, userdata, flags, reason_code, properties=None):
    if int(getattr(reason_code, "value", reason_code)) == 0:
        print(f"[{ahora()}] Conectado a Mosquitto; suscribiendo a {TOPICO_TELEMETRIA_WILDCARD}")
        client.subscribe(TOPICO_TELEMETRIA_WILDCARD, qos=MQTT_QOS)
    else:
        print(f"[{ahora()}] Error de conexión MQTT: {reason_code}")


def on_disconnect(client, userdata, flags, reason_code, properties=None):
    print(f"[{ahora()}] Desconectado de Mosquitto ({reason_code}); se reintentará...")


def on_message(client, userdata, msg):
    partes = parsear_topico(msg.topic)
    if not partes:
        print(f"[{ahora()}] Tópico ignorado: {msg.topic}")
        return

    region, vehicle_id, sensor = partes
    if sensor not in SENSORES:
        return

    try:
        mensaje = json.loads(msg.payload.decode("utf-8"))
        VALIDADOR.validate(mensaje)
    except Exception as error:
        detalle = getattr(error, "message", str(error))
        print(f"[{ahora()}] Mensaje inválido en {msg.topic}: {detalle}")
        return

    if mensaje["vehicle_id"] != vehicle_id or mensaje["region"] != region:
        print(f"[{ahora()}] Inconsistencia entre tópico y payload en {msg.topic}")
        return

    timestamp = mensaje["timestamp"]
    data = mensaje["data"]
    try:
        guardar_telemetria(region, vehicle_id, sensor, timestamp, data)
    except Exception as error:
        print(f"[{ahora()}] Error al guardar telemetría: {error}")
        return

    if sensor == "gps":
        detalle = f"lat={data['lat']} lng={data['lng']} speed={data.get('speed')}"
    elif sensor == "temperatura":
        detalle = f"temperature={data['temperature']} {data.get('unit', 'celsius')}"
    else:
        detalle = f"fuel_level={data['fuel_level']} {data.get('unit', 'percent')}"
    print(f"[{timestamp}] Guardado {sensor} de {vehicle_id} ({region}): {detalle}")

    if sensor == "temperatura" and float(data["temperature"]) > UMBRAL_TEMPERATURA:
        temperatura = float(data["temperature"])
        alerta = {
            "schema_version": "1.0",
            "alert_id": str(uuid.uuid4()),
            "vehicle_id": vehicle_id,
            "region": region,
            "sensor": "temperatura",
            "timestamp": timestamp,
            "temperature": temperatura,
            "threshold": UMBRAL_TEMPERATURA,
            "severity": "CRITICA" if temperatura >= UMBRAL_TEMPERATURA + 2 else "ADVERTENCIA",
            "message": (
                f"Temperatura {temperatura} °C supera el umbral de "
                f"{UMBRAL_TEMPERATURA} °C en {vehicle_id} ({region})."
            ),
            "source": "suscriptor-telemetria",
        }
        try:
            guardar_alerta(alerta)
            print(
                f"[ALERTA] {alerta['severity']} {vehicle_id} ({region}): "
                f"{temperatura} °C > {UMBRAL_TEMPERATURA} °C"
            )
        except Exception as error:
            print(f"[{ahora()}] Error al guardar alerta: {error}")


def conectar_con_reintentos(client, broker: str, puerto: int, intentos: int = 10) -> None:
    for intento in range(1, intentos + 1):
        try:
            client.connect(broker, puerto, keepalive=MQTT_KEEPALIVE)
            return
        except OSError as error:
            print(f"[{ahora()}] Broker no disponible ({intento}/{intentos}): {error}")
            time.sleep(2)
    raise SystemExit("No fue posible conectar con Mosquitto.")


def principal() -> int:
    inicializar_bd()
    print(f"[{ahora()}] Base de datos inicializada.")
    print(f"Umbral de temperatura: {UMBRAL_TEMPERATURA} °C")

    client = crear_cliente()
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    conectar_con_reintentos(client, MQTT_BROKER, MQTT_PUERTO)

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nDeteniendo suscriptor...")
    finally:
        client.disconnect()
    return 0


if __name__ == "__main__":
    sys.exit(principal())
