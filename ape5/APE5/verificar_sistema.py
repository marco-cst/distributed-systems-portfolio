"""Verificación de salud del sistema de monitoreo de flota.

Comprueba contenedores Docker, conectividad MQTT, API de administración de
RabbitMQ, topología de colas y el resumen de datos almacenados en SQLite.
"""

import argparse
import base64
import json
import socket
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

from config import (
    COLA_ALERTAS,
    COLA_FALLIDAS,
    MQTT_BROKER,
    MQTT_PUERTO,
    RABBITMQ_MGMT_URL,
    RABBITMQ_PASSWORD,
    RABBITMQ_USER,
)
from db import inicializar_bd, resumen_bd

CONTENEDORES_ESPERADOS = ("mosquitto_broker", "rabbitmq_broker")


def ahora() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def verificar_docker() -> dict:
    resultado = subprocess.run(
        ["docker", "ps", "--format", "{{.Names}}\t{{.Status}}\t{{.Ports}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if resultado.returncode != 0:
        return {
            "ok": False,
            "detalle": resultado.stderr.strip() or "docker ps falló",
            "contenedores": {},
        }

    contenedores = {}
    for linea in resultado.stdout.splitlines():
        partes = linea.split("\t")
        if len(partes) >= 2:
            contenedores[partes[0]] = {
                "estado": partes[1],
                "puertos": partes[2] if len(partes) > 2 else "",
            }

    faltantes = [c for c in CONTENEDORES_ESPERADOS if c not in contenedores]
    detenidos = [
        c
        for c in CONTENEDORES_ESPERADOS
        if c in contenedores and not contenedores[c]["estado"].startswith("Up")
    ]
    ok = not faltantes and not detenidos
    detalle = "contenedores activos"
    if faltantes:
        detalle = f"faltan contenedores: {', '.join(faltantes)}"
    elif detenidos:
        detalle = f"contenedores detenidos: {', '.join(detenidos)}"
    return {"ok": ok, "detalle": detalle, "contenedores": contenedores}


def verificar_tcp(host: str, puerto: int, timeout: float = 3.0) -> dict:
    try:
        with socket.create_connection((host, puerto), timeout=timeout):
            return {"ok": True, "detalle": f"{host}:{puerto} accesible"}
    except OSError as error:
        return {"ok": False, "detalle": f"{host}:{puerto} no accesible: {error}"}


def _get_json(url: str, timeout: float = 5.0) -> dict:
    credenciales = base64.b64encode(
        f"{RABBITMQ_USER}:{RABBITMQ_PASSWORD}".encode("utf-8")
    ).decode("ascii")
    solicitud = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Basic {credenciales}",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(solicitud, timeout=timeout) as respuesta:
        return json.load(respuesta)


def verificar_rabbitmq() -> dict:
    base = RABBITMQ_MGMT_URL.rstrip("/")
    try:
        overview = _get_json(f"{base}/api/overview")
        version = overview.get("rabbitmq_version", "desconocida")
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError) as error:
        return {
            "ok": False,
            "detalle": f"API de RabbitMQ no disponible: {error}",
            "version": None,
            "colas": {},
        }

    colas = {}
    ok_colas = True
    for nombre in (COLA_ALERTAS, COLA_FALLIDAS):
        ruta = urllib.parse.quote(nombre, safe="")
        try:
            datos = _get_json(f"{base}/api/queues/%2F/{ruta}")
            colas[nombre] = {
                "mensajes": datos.get("messages", 0),
                "consumidores": datos.get("consumers", 0),
                "estado": datos.get("state", "desconocido"),
            }
        except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError) as error:
            ok_colas = False
            colas[nombre] = {"error": str(error)}

    return {
        "ok": ok_colas,
        "detalle": f"RabbitMQ {version}",
        "version": version,
        "colas": colas,
    }


def recolectar() -> dict:
    docker = verificar_docker()
    mqtt = verificar_tcp(MQTT_BROKER, MQTT_PUERTO)
    rabbitmq = verificar_rabbitmq()

    try:
        inicializar_bd()
        base_datos = {"ok": True, "detalle": "SQLite accesible", "tablas": resumen_bd()}
    except Exception as error:
        base_datos = {"ok": False, "detalle": f"Error en SQLite: {error}", "tablas": {}}

    return {
        "timestamp": ahora(),
        "docker": docker,
        "mqtt": mqtt,
        "rabbitmq": rabbitmq,
        "sqlite": base_datos,
    }


def imprimir(resultado: dict) -> None:
    def estado(valor: bool) -> str:
        return "OK" if valor else "FALLO"

    print(f"Verificación del sistema - {resultado['timestamp']}")
    print("-" * 70)
    print(f"[{estado(resultado['docker']['ok'])}] Docker: {resultado['docker']['detalle']}")
    for nombre, datos in resultado["docker"]["contenedores"].items():
        print(f"       - {nombre}: {datos['estado']} | {datos['puertos']}")

    print(f"[{estado(resultado['mqtt']['ok'])}] MQTT: {resultado['mqtt']['detalle']}")

    print(
        f"[{estado(resultado['rabbitmq']['ok'])}] RabbitMQ: "
        f"{resultado['rabbitmq']['detalle']}"
    )
    for nombre, datos in resultado["rabbitmq"]["colas"].items():
        if "error" in datos:
            print(f"       - {nombre}: ERROR ({datos['error']})")
        else:
            print(
                f"       - {nombre}: {datos['estado']}, "
                f"{datos['mensajes']} mensajes, "
                f"{datos['consumidores']} consumidores"
            )

    print(
        f"[{estado(resultado['sqlite']['ok'])}] SQLite: "
        f"{resultado['sqlite']['detalle']}"
    )
    for tabla, total in resultado["sqlite"]["tablas"].items():
        print(f"       - {tabla}: {total} filas")

    print("-" * 70)
    print(
        "Estado general: "
        + (
            "SISTEMA OPERATIVO"
            if all(
                resultado[seccion]["ok"]
                for seccion in ("docker", "mqtt", "rabbitmq", "sqlite")
            )
            else "REVISAR LOS COMPONENTES EN FALLO"
        )
    )


def principal(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Verificador de salud del sistema")
    parser.add_argument("--json", action="store_true", help="Salida en formato JSON")
    args = parser.parse_args(argv)

    resultado = recolectar()
    if args.json:
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    else:
        imprimir(resultado)

    return 0 if all(
        resultado[seccion]["ok"]
        for seccion in ("docker", "mqtt", "rabbitmq", "sqlite")
    ) else 1


if __name__ == "__main__":
    sys.exit(principal())
