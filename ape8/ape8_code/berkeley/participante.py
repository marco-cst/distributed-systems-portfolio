import socket
import json
import subprocess
import sys
from datetime import datetime

HOST = "0.0.0.0"
PORT = 5002

nodo = sys.argv[1] if len(sys.argv) > 1 else socket.gethostname()


def now():
    return datetime.now().timestamp()


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen(5)

    print("=== ALGORITMO DE BERKELEY ===")
    print(f"Participante: {nodo}")
    print(f"Puerto: {PORT}")
    print(f"Hora inicial (now): {datetime.now()}")
    print("Esperando solicitudes del coordinador...\n")

    while True:
        conexion, direccion = servidor.accept()

        with conexion:
            datos = conexion.recv(4096)

            if not datos:
                continue

            solicitud = json.loads(datos.decode())
            accion = solicitud["accion"]

            if accion == "CONSULTAR":

                timestamp = now()

                respuesta = {
                    "nodo": nodo,
                    "timestamp": timestamp
                }

                print("\n=== CONSULTA RECIBIDA ===")
                print(f"Coordinador: {direccion[0]}")
                print(f"Hora enviada: {datetime.fromtimestamp(timestamp)}")

            elif accion == "AJUSTAR":

                offset = solicitud["offset"]

                print("\n=== AJUSTE RECIBIDO ===")
                print(f"Hora antes del ajuste: {datetime.now()}")
                print(f"Offset: {offset:+.6f} segundos")

                nuevo_tiempo = now() + offset

                subprocess.run(
                    ["date", "-s", f"@{nuevo_tiempo:.6f}"],
                    check=True
                )

                timestamp = now()

                print(f"Hora después del ajuste (now): {datetime.now()}")
                print("Sincronización completada.")

                respuesta = {
                    "nodo": nodo,
                    "estado": "OK",
                    "timestamp": timestamp
                }

            else:
                respuesta = {"estado": "ERROR"}

            conexion.sendall(json.dumps(respuesta).encode())