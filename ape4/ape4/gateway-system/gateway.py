"""Gateway TCP: recibe pedidos y los asigna a trabajadores disponibles."""

import json
import os
import socket
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from selector_nodos import decidir


def cargar_servidores():
    configuracion = os.getenv("WORKERS", "127.0.0.1:7001,127.0.0.1:7002")
    return [(host, int(puerto)) for host, puerto in
            (elemento.rsplit(":", 1) for elemento in configuracion.split(","))]


servidores = cargar_servidores()
cargas = [0] * len(servidores)
lock = threading.Lock()


def recibir_json(conexion):
    """Admite JSON delimitado por salto de línea o por cierre de conexión."""
    datos = bytearray()
    while b"\n" not in datos:
        bloque = conexion.recv(4096)
        if not bloque:
            break
        datos.extend(bloque)
        if len(datos) > 1_000_000:
            raise ValueError("Pedido demasiado grande")
    return json.loads(bytes(datos).split(b"\n", 1)[0].decode("utf-8"))


def enviar(destino, pedido):
    with socket.create_connection(destino, timeout=5) as conexion:
        conexion.sendall((json.dumps(pedido) + "\n").encode("utf-8"))
        return recibir_json(conexion)


def manejar_cliente(conexion, direccion):
    with conexion:
        conexion.settimeout(5)
        try:
            pedido = recibir_json(conexion)
            with lock:
                estado = [
                    {"worker": i, "host": host, "puerto": puerto,
                     "carga": cargas[i],
                     "distancia": pedido.get("distancias", {}).get(str(i), 0)}
                    for i, (host, puerto) in enumerate(servidores)
                ]
            indice, origen = decidir(pedido, estado)
            with lock:
                cargas[indice] += 1
            try:
                respuesta = enviar(servidores[indice], pedido)
                print(f"[GATEWAY] {direccion} → {servidores[indice]} ({origen}): {respuesta}", flush=True)
            finally:
                with lock:
                    cargas[indice] -= 1
        except (OSError, ValueError, TypeError, KeyError) as error:
            print(f"[GATEWAY] No se pudo procesar el pedido: {error}", flush=True)


def gateway():
    host = os.getenv("GATEWAY_BIND", "0.0.0.0")
    puerto = int(os.getenv("GATEWAY_PORT", "6000"))
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((host, puerto))
        servidor.listen()
        print(f"[GATEWAY] activo en {host}:{puerto}", flush=True)
        while True:
            conexion, direccion = servidor.accept()
            threading.Thread(target=manejar_cliente, args=(conexion, direccion), daemon=True).start()


if __name__ == "__main__":
    gateway()
