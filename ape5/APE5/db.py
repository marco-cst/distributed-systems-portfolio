"""Acceso a SQLite y creación del esquema de almacenamiento.

Se usan tablas separadas por tipo de sensor (gps, temperatura, combustible),
tal como pide la práctica, más dos tablas para las alertas: una generada por
el suscriptor local y otra con las alertas procesadas desde RabbitMQ.
"""

import sqlite3
from datetime import datetime, timezone

from config import DATOS_DIR, DB_PATH

ESQUEMA = """
CREATE TABLE IF NOT EXISTS gps (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id  TEXT NOT NULL,
    region      TEXT NOT NULL,
    timestamp   TEXT NOT NULL,
    lat         REAL NOT NULL,
    lng         REAL NOT NULL,
    speed       REAL,
    received_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS temperatura (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id  TEXT NOT NULL,
    region      TEXT NOT NULL,
    timestamp   TEXT NOT NULL,
    temperature REAL NOT NULL,
    unit        TEXT NOT NULL DEFAULT 'celsius',
    received_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS combustible (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id  TEXT NOT NULL,
    region      TEXT NOT NULL,
    timestamp   TEXT NOT NULL,
    fuel_level  REAL NOT NULL,
    unit        TEXT NOT NULL DEFAULT 'percent',
    received_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS alertas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    alert_id    TEXT NOT NULL UNIQUE,
    vehicle_id  TEXT NOT NULL,
    region      TEXT NOT NULL,
    timestamp   TEXT NOT NULL,
    temperature REAL NOT NULL,
    threshold   REAL NOT NULL,
    severity    TEXT NOT NULL,
    message     TEXT NOT NULL,
    received_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS alertas_procesadas (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    alert_id     TEXT NOT NULL UNIQUE,
    vehicle_id   TEXT NOT NULL,
    region       TEXT NOT NULL,
    timestamp    TEXT NOT NULL,
    temperature  REAL NOT NULL,
    threshold    REAL NOT NULL,
    severity     TEXT NOT NULL,
    message      TEXT NOT NULL,
    processed_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_gps_vehicle ON gps (vehicle_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_temperatura_vehicle ON temperatura (vehicle_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_combustible_vehicle ON combustible (vehicle_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_alertas_vehicle ON alertas (vehicle_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_alertas_procesadas_vehicle
    ON alertas_procesadas (vehicle_id, timestamp);
"""


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def conectar() -> sqlite3.Connection:
    """Abre una conexión configurada para acceso concurrente moderado."""
    DATOS_DIR.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(str(DB_PATH), timeout=10)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA journal_mode=WAL")
    conexion.execute("PRAGMA busy_timeout=5000")
    conexion.execute("PRAGMA foreign_keys=ON")
    return conexion


def inicializar_bd() -> None:
    """Crea las tablas e índices si todavía no existen."""
    conexion = conectar()
    try:
        conexion.executescript(ESQUEMA)
        conexion.commit()
    finally:
        conexion.close()


def _insertar(sql: str, parametros: tuple) -> None:
    conexion = conectar()
    try:
        conexion.execute(sql, parametros)
        conexion.commit()
    finally:
        conexion.close()


def guardar_telemetria(region: str, vehicle_id: str, sensor: str, timestamp: str, data: dict) -> None:
    """Inserta una lectura en la tabla correspondiente al sensor."""
    recibido = _ahora()
    if sensor == "gps":
        _insertar(
            "INSERT INTO gps (vehicle_id, region, timestamp, lat, lng, speed, received_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                vehicle_id,
                region,
                timestamp,
                float(data["lat"]),
                float(data["lng"]),
                float(data.get("speed", 0)),
                recibido,
            ),
        )
    elif sensor == "temperatura":
        _insertar(
            "INSERT INTO temperatura (vehicle_id, region, timestamp, temperature, unit, received_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                vehicle_id,
                region,
                timestamp,
                float(data["temperature"]),
                str(data.get("unit", "celsius")),
                recibido,
            ),
        )
    elif sensor == "combustible":
        _insertar(
            "INSERT INTO combustible (vehicle_id, region, timestamp, fuel_level, unit, received_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                vehicle_id,
                region,
                timestamp,
                float(data["fuel_level"]),
                str(data.get("unit", "percent")),
                recibido,
            ),
        )
    else:
        raise ValueError(f"Sensor no soportado: {sensor}")


def guardar_alerta(alerta: dict, procesada: bool = False) -> None:
    """Guarda una alerta local o una alerta ya procesada desde RabbitMQ."""
    tabla = "alertas_procesadas" if procesada else "alertas"
    columna_fecha = "processed_at" if procesada else "received_at"
    _insertar(
        f"INSERT OR IGNORE INTO {tabla} "
        "(alert_id, vehicle_id, region, timestamp, temperature, threshold, "
        f"severity, message, {columna_fecha}) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            str(alerta["alert_id"]),
            str(alerta["vehicle_id"]),
            str(alerta["region"]),
            str(alerta["timestamp"]),
            float(alerta["temperature"]),
            float(alerta["threshold"]),
            str(alerta["severity"]),
            str(alerta["message"]),
            _ahora(),
        ),
    )


def resumen_bd() -> dict:
    """Devuelve el número de filas de cada tabla (útil para verificación)."""
    tablas = ("gps", "temperatura", "combustible", "alertas", "alertas_procesadas")
    resumen = {}
    conexion = conectar()
    try:
        for tabla in tablas:
            fila = conexion.execute(f"SELECT COUNT(*) AS total FROM {tabla}").fetchone()
            resumen[tabla] = int(fila["total"])
    finally:
        conexion.close()
    return resumen
