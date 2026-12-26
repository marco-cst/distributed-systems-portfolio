import socket
import json
from datetime import datetime, timezone

HOST = "0.0.0.0"
PORT = 5001

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen(5)

    print("=== ALGORITMO DE CRISTIAN ===")
    print("Nodo-A | Servidor de tiempo")
    print(f"Puerto: {PORT}")
    print(f"Hora inicial: {datetime.now()}")
    print("Esperando solicitudes...\n")

    while True:
        conexion, direccion = servidor.accept()

        with conexion:
            solicitud = conexion.recv(1024)

            if not solicitud:
                continue

            t2 = datetime.now(timezone.utc)

            respuesta = {
                "nodo": "Nodo-A",
                "t2": t2.timestamp(),
                "hora_utc": t2.isoformat()
            }

            conexion.sendall(json.dumps(respuesta).encode())

            print(f"Solicitud recibida desde: {direccion[0]}")
            print(f"Hora enviada (t2): {t2.isoformat()}")
            print("-" * 45)