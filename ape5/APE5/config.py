"""Configuración compartida del sistema de monitoreo de flota.

Centraliza la taxonomía de tópicos MQTT, los vehículos/regiones de la flota,
los umbrales de negocio y los parámetros de conexión a Mosquitto y RabbitMQ.
Todos los valores pueden sobreescribirse con variables de entorno.
"""

import os
import re
from pathlib import Path
from urllib.parse import quote

BASE_DIR = Path(__file__).resolve().parent
DATOS_DIR = BASE_DIR / "datos"
DB_PATH = Path(os.getenv("FLOTA_DB", str(DATOS_DIR / "flota.db")))

# ---------------------------------------------------------------------------
# Flota: cada vehículo pertenece a una región y tiene coordenadas base.
# ---------------------------------------------------------------------------
VEHICULOS = {
    "VH-001": {
        "region": "guayaquil",
        "base_lat": -2.1709,
        "base_lng": -79.9224,
    },
    "VH-002": {
        "region": "quito",
        "base_lat": -0.1807,
        "base_lng": -78.4678,
    },
    "VH-003": {
        "region": "cuenca",
        "base_lat": -2.9001,
        "base_lng": -79.0059,
    },
}

SENSORES = ("gps", "temperatura", "combustible")

# ---------------------------------------------------------------------------
# Taxonomía MQTT: flota/<region>/<vehicle_id>/<sensor>
# ---------------------------------------------------------------------------
TOPICO_TELEMETRIA = "flota/{region}/{vehicle_id}/{sensor}"
TOPICO_ALERTA = "flota/{region}/{vehicle_id}/alerta"
TOPICO_TELEMETRIA_WILDCARD = "flota/+/+/+"
TOPICO_TEMPERATURA_WILDCARD = "flota/+/+/temperatura"
TOPICO_ALERTA_WILDCARD = "flota/+/+/alerta"

PATRON_TOPICO = re.compile(
    r"^flota/(?P<region>[^/]+)/(?P<vehicle_id>VH-\d{3})/"
    r"(?P<sensor>gps|temperatura|combustible|alerta)$"
)

# ---------------------------------------------------------------------------
# Reglas de negocio
# ---------------------------------------------------------------------------
UMBRAL_TEMPERATURA = float(os.getenv("UMBRAL_TEMPERATURA", "5.0"))
INTERVALO_PUBLICACION = float(os.getenv("INTERVALO_PUBLICACION", "5"))

# ---------------------------------------------------------------------------
# MQTT
# ---------------------------------------------------------------------------
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PUERTO = int(os.getenv("MQTT_PUERTO", "1883"))
MQTT_QOS = int(os.getenv("MQTT_QOS", "1"))
MQTT_KEEPALIVE = int(os.getenv("MQTT_KEEPALIVE", "60"))

# ---------------------------------------------------------------------------
# RabbitMQ / AMQP 0-9-1
# ---------------------------------------------------------------------------
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "flota")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "flota123")
RABBITMQ_VHOST = os.getenv("RABBITMQ_VHOST", "/")
RABBITMQ_URL = os.getenv(
    "RABBITMQ_URL",
    f"amqp://{RABBITMQ_USER}:{RABBITMQ_PASSWORD}@"
    f"{RABBITMQ_HOST}:{RABBITMQ_PORT}/{quote(RABBITMQ_VHOST, safe='')}",
)
RABBITMQ_MGMT_URL = os.getenv("RABBITMQ_MGMT_URL", "http://localhost:15672")

EXCHANGE_ALERTAS = os.getenv("EXCHANGE_ALERTAS", "flota.alertas")
EXCHANGE_DLX = os.getenv("EXCHANGE_DLX", "flota.alertas.dlx")
COLA_ALERTAS = os.getenv("COLA_ALERTAS", "flota.alertas.procesamiento")
COLA_FALLIDAS = os.getenv("COLA_FALLIDAS", "flota.alertas.fallidas")
ROUTING_KEY_ALERTA = "alerta.{region}.{vehicle_id}"
ROUTING_KEY_FALLIDA = "fallida"

# ---------------------------------------------------------------------------
# Contratos JSON
# ---------------------------------------------------------------------------
ESQUEMA_TELEMETRIA = BASE_DIR / "esquema_telemetria.json"
ESQUEMA_ALERTA = BASE_DIR / "esquema_alerta.json"


def topico_telemetria(region: str, vehicle_id: str, sensor: str) -> str:
    """Construye el tópico de telemetría de un sensor."""
    return TOPICO_TELEMETRIA.format(
        region=region, vehicle_id=vehicle_id, sensor=sensor
    )


def topico_alerta(region: str, vehicle_id: str) -> str:
    """Construye el tópico de alerta de un vehículo."""
    return TOPICO_ALERTA.format(region=region, vehicle_id=vehicle_id)


def routing_key_alerta(region: str, vehicle_id: str) -> str:
    """Construye la routing key usada en RabbitMQ."""
    return ROUTING_KEY_ALERTA.format(region=region, vehicle_id=vehicle_id)


def parsear_topico(topico: str):
    """Devuelve (region, vehicle_id, sensor) o None si no cumple el patrón."""
    coincidencia = PATRON_TOPICO.match(topico)
    if not coincidencia:
        return None
    return (
        coincidencia.group("region"),
        coincidencia.group("vehicle_id"),
        coincidencia.group("sensor"),
    )
