import argparse
import socket
import json
import subprocess
from datetime import datetime

PORT = 5002

parser = argparse.ArgumentParser(description="Participante del algoritmo de Berkeley")
parser.add_argument("nodo", nargs="?", default=socket.gethostname())
parser.add_argument("--escuchar", default="0.0.0.0", help="IP local en la que escucha")
parser.add_argument("--desfase", type=float, default=0, help="desfase inicial simulado, en segundos")
parser.add_argument("--aplicar-reloj", action="store_true", help="modifica el reloj real; requiere permisos")
args = parser.parse_args()
nodo = args.nodo
offset_local = args.desfase


def now():
    return datetime.now().timestamp() + offset_local


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((args.escuchar, PORT))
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

                if args.aplicar_reloj:
                    subprocess.run(["date", "-s", f"@{nuevo_tiempo:.6f}"], check=True)
                    offset_local = 0
                else:
                    offset_local += offset

                timestamp = now()

                print(f"Hora después del ajuste: {datetime.fromtimestamp(now())}")
                if not args.aplicar_reloj:
                    print("Modo demostración: el reloj real no fue modificado.")
                print("Sincronización completada.")

                respuesta = {
                    "nodo": nodo,
                    "estado": "OK",
                    "timestamp": timestamp
                }

            else:
                respuesta = {"estado": "ERROR"}

            conexion.sendall(json.dumps(respuesta).encode())
