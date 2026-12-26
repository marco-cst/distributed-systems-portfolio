"""Emisor de telemetría IoT para la flota.

Simula los sensores de tres vehículos y publica mensajes JSON en los tópicos
jerárquicos `flota/<region>/<vehicle_id>/<sensor>` con QoS 1.
"""

import argparse
import json
import random
import sys
import time
from datetime import datetime

import paho.mqtt.client as mqtt

from config import (
    INTERVALO_PUBLICACION,
    MQTT_BROKER,
    MQTT_KEEPALIVE,
    MQTT_PUERTO,
    MQTT_QOS,
    VEHICULOS,
    topico_telemetria,
)


def ahora() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def crear_cliente(client_id: str = "emisor-flota") -> mqtt.Client:
    """Crea un cliente compatible con paho-mqtt 2.x (y 1.x como respaldo)."""
    try:
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    except AttributeError:
        return mqtt.Client(client_id=client_id)


def on_connect(client, userdata, flags, reason_code, properties=None):
    if int(getattr(reason_code, "value", reason_code)) == 0:
        print(f"[{ahora()}] Conectado a Mosquitto en {MQTT_BROKER}:{MQTT_PUERTO}")
    else:
        print(f"[{ahora()}] Error de conexión MQTT: {reason_code}")


def on_disconnect(client, userdata, flags, reason_code, properties=None):
    print(f"[{ahora()}] Desconectado de Mosquitto ({reason_code})")


def simular_gps(config_vehiculo: dict) -> dict:
    return {
        "lat": round(config_vehiculo["base_lat"] + random.uniform(-0.01, 0.01), 6),
        "lng": round(config_vehiculo["base_lng"] + random.uniform(-0.01, 0.01), 6),
        "speed": round(random.uniform(20, 80), 1),
    }


def simular_temperatura(forzar_alerta: bool = False) -> dict:
    temperatura = 7.5 if forzar_alerta else round(random.uniform(-5, 9), 1)
    return {"temperature": temperatura, "unit": "celsius"}


def simular_combustible() -> dict:
    return {"fuel_level": round(random.uniform(10, 100), 1), "unit": "percent"}


def generar_lecturas(config_vehiculo: dict, forzar_alerta: bool = False) -> dict:
    return {
        "gps": simular_gps(config_vehiculo),
        "temperatura": simular_temperatura(forzar_alerta),
        "combustible": simular_combustible(),
    }


def publicar_lectura(client, region: str, vehicle_id: str, sensor: str, timestamp: str, data: dict) -> None:
    mensaje = {
        "schema_version": "1.0",
        "vehicle_id": vehicle_id,
        "region": region,
        "sensor": sensor,
        "timestamp": timestamp,
        "data": data,
    }
    topico = topico_telemetria(region, vehicle_id, sensor)
    info = client.publish(
        topico,
        json.dumps(mensaje, ensure_ascii=False),
        qos=MQTT_QOS,
    )
    try:
        info.wait_for_publish(timeout=5)
    except (RuntimeError, ValueError) as error:
        print(f"[{ahora()}] No se confirmó la publicación en {topico}: {error}")
    print(f"[{timestamp}] {topico} -> {json.dumps(data, ensure_ascii=False)}")


def conectar_con_reintentos(client, broker: str, puerto: int, intentos: int = 10) -> None:
    for intento in range(1, intentos + 1):
        try:
            client.connect(broker, puerto, keepalive=MQTT_KEEPALIVE)
            return
        except OSError as error:
            print(f"[{ahora()}] Broker no disponible ({intento}/{intentos}): {error}")
            time.sleep(2)
    raise SystemExit("No fue posible conectar con Mosquitto.")


def principal(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Emisor de telemetría de la flota")
    parser.add_argument("--broker", default=MQTT_BROKER, help="Host de Mosquitto")
    parser.add_argument("--puerto", type=int, default=MQTT_PUERTO, help="Puerto MQTT")
    parser.add_argument(
        "--intervalo",
        type=float,
        default=INTERVALO_PUBLICACION,
        help="Segundos entre vehículos (por defecto 5)",
    )
    parser.add_argument(
        "--iteraciones",
        type=int,
        default=0,
        help="Número de rondas; 0 = infinito",
    )
    parser.add_argument(
        "--forzar-alerta",
        action="store_true",
        help="Fuerza una temperatura alta en VH-001 durante la primera ronda",
    )
    args = parser.parse_args(argv)

    client = crear_cliente()
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    conectar_con_reintentos(client, args.broker, args.puerto)
    client.loop_start()
    time.sleep(1)

    print("Iniciando emisor de sensores IoT...")
    print(f"Vehículos: {', '.join(VEHICULOS)} | intervalo: {args.intervalo}s")
    iteracion = 0
    try:
        while args.iteraciones <= 0 or iteracion < args.iteraciones:
            for vehicle_id, config_vehiculo in VEHICULOS.items():
                timestamp = ahora()
                forzar = args.forzar_alerta and iteracion == 0 and vehicle_id == "VH-001"
                lecturas = generar_lecturas(config_vehiculo, forzar_alerta=forzar)
                for sensor, data in lecturas.items():
                    publicar_lectura(
                        client,
                        config_vehiculo["region"],
                        vehicle_id,
                        sensor,
                        timestamp,
                        data,
                    )
                print(
                    f"[{timestamp}] 3 lecturas publicadas para {vehicle_id} "
                    f"({config_vehiculo['region']})"
                )
                time.sleep(args.intervalo)
            iteracion += 1
    except KeyboardInterrupt:
        print("\nDeteniendo emisor...")
    finally:
        client.loop_stop()
        client.disconnect()
    return 0


if __name__ == "__main__":
    sys.exit(principal())
