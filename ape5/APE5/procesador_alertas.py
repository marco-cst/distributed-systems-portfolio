"""Procesador de alertas de la cadena de frío.

Consume la cola durable `flota.alertas.procesamiento`, valida el contrato de
alerta, vuelve a evaluar la regla de temperatura y registra el resultado en
SQLite. Los mensajes inválidos se envían a la cola de fallidas mediante el DLX.
"""

import json
import sys
import time
from datetime import datetime

import pika
from jsonschema import Draft202012Validator

from config import (
    COLA_ALERTAS,
    ESQUEMA_ALERTA,
    RABBITMQ_URL,
    UMBRAL_TEMPERATURA,
)
from db import guardar_alerta, inicializar_bd
from rabbit_topology import declarar_topologia


def ahora() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def cargar_validador() -> Draft202012Validator:
    with open(ESQUEMA_ALERTA, encoding="utf-8") as archivo:
        esquema = json.load(archivo)
    return Draft202012Validator(esquema)


class ProcesadorAlertas:
    def __init__(self):
        self.validador = cargar_validador()
        self.conexion = None
        self.canal = None

    def conectar(self) -> None:
        parametros = pika.URLParameters(RABBITMQ_URL)
        parametros.heartbeat = 60
        parametros.blocked_connection_timeout = 30
        self.conexion = pika.BlockingConnection(parametros)
        self.canal = self.conexion.channel()
        declarar_topologia(self.canal)
        self.canal.basic_qos(prefetch_count=1)
        self.canal.basic_consume(
            queue=COLA_ALERTAS,
            on_message_callback=self.procesar_mensaje,
            auto_ack=False,
        )
        print(f"[{ahora()}] Consumiendo cola {COLA_ALERTAS}")

    def cerrar(self) -> None:
        try:
            if self.conexion and not self.conexion.is_closed:
                self.conexion.close()
        except Exception:
            pass
        self.conexion = None
        self.canal = None

    def procesar_mensaje(self, canal, metodo, propiedades, cuerpo) -> None:
        try:
            alerta = json.loads(cuerpo.decode("utf-8"))
            self.validador.validate(alerta)
            temperatura = float(alerta["temperature"])

            if temperatura <= UMBRAL_TEMPERATURA:
                print(
                    f"[{ahora()}] Alerta descartada: {temperatura} °C "
                    f"no supera {UMBRAL_TEMPERATURA} °C"
                )
                canal.basic_ack(delivery_tag=metodo.delivery_tag)
                return

            severidad = (
                "CRITICA"
                if temperatura >= UMBRAL_TEMPERATURA + 2
                else "ADVERTENCIA"
            )
            alerta["severity"] = severidad
            guardar_alerta(alerta, procesada=True)
            print(
                f"[{ahora()}] ALERTA PROCESADA [{severidad}] "
                f"{alerta['vehicle_id']} ({alerta['region']}): "
                f"{temperatura} °C > {UMBRAL_TEMPERATURA} °C "
                f"[{alerta['alert_id']}]"
            )
            canal.basic_ack(delivery_tag=metodo.delivery_tag)
        except Exception as error:
            detalle = getattr(error, "message", str(error))
            print(f"[{ahora()}] Mensaje inválido; se envía a fallidas: {detalle}")
            canal.basic_nack(delivery_tag=metodo.delivery_tag, requeue=False)

    def iniciar(self) -> None:
        while True:
            try:
                self.conectar()
                self.canal.start_consuming()
            except KeyboardInterrupt:
                print("\nDeteniendo procesador...")
                break
            except Exception as error:
                print(f"[{ahora()}] Error en el consumidor: {error}")
                self.cerrar()
                print(f"[{ahora()}] Reintentando en 3 segundos...")
                time.sleep(3)
        self.cerrar()


def principal() -> int:
    inicializar_bd()
    print(f"[{ahora()}] Base de datos inicializada.")
    print(f"Regla de negocio: alertar si temperatura > {UMBRAL_TEMPERATURA} °C")
    ProcesadorAlertas().iniciar()
    return 0


if __name__ == "__main__":
    sys.exit(principal())
