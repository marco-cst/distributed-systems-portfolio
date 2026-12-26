import socket
import json
import os
import threading
import sys
from datetime import datetime

PORT = 5003

NODOS = {
    "Nodo-A": os.getenv("NODO_A_IP", "192.168.1.9"),
    "Nodo-B": os.getenv("NODO_B_IP", "192.168.1.14"),
    "Nodo-C": os.getenv("NODO_C_IP", "192.168.1.15")
}

nodo = sys.argv[1]

contador = 0
lock = threading.Lock()

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((NODOS[nodo], PORT))


def recibir():
    global contador

    while True:
        datos, direccion = sock.recvfrom(4096)
        mensaje = json.loads(datos.decode())

        with lock:
            anterior = contador
            recibido = mensaje["contador"]

            contador = max(contador, recibido) + 1

            print("\n=== MENSAJE RECIBIDO ===")
            print(f"Origen: {mensaje['origen']}")
            print(f"Mensaje: {mensaje['texto']}")
            print(f"Hora física: {datetime.now()}")
            print(f"Contador anterior: {anterior}")
            print(f"Contador recibido: {recibido}")
            print(f"Nuevo contador: max({anterior}, {recibido}) + 1 = {contador}")


def enviar(destino, texto):
    global contador

    with lock:
        anterior = contador
        contador += 1

        mensaje = {
            "origen": nodo,
            "destino": destino,
            "contador": contador,
            "texto": texto
        }

        sock.sendto(
            json.dumps(mensaje).encode(),
            (NODOS[destino], PORT)
        )

        print("\n=== MENSAJE ENVIADO ===")
        print(f"Destino: {destino}")
        print(f"Mensaje: {texto}")
        print(f"Hora física: {datetime.now()}")
        print(f"Contador anterior: {anterior}")
        print(f"Nuevo contador: {contador}")


def evento_local():
    global contador

    with lock:
        anterior = contador
        contador += 1

        print("\n=== EVENTO LOCAL ===")
        print(f"Contador anterior: {anterior}")
        print(f"Nuevo contador: {contador}")


threading.Thread(target=recibir, daemon=True).start()

print("=== ALGORITMO DE LAMPORT ===")
print(f"Nodo: {nodo}")
print(f"IP: {NODOS[nodo]}")
print(f"Puerto: {PORT}")
print(f"Contador inicial: {contador}")

while True:
    print("\n========== MENÚ ==========")
    print("1. Enviar mensaje")
    print("2. Generar evento local")
    print("3. Consultar reloj lógico")
    print("0. Salir")

    opcion = input("Seleccione una opción: ")

    if opcion == "1":
        destino = input("Destino (Nodo-A/B/C): ").strip()

        if destino not in NODOS or destino == nodo:
            print("Destino inválido.")
            continue

        texto = input("Mensaje: ")
        enviar(destino, texto)

    elif opcion == "2":
        evento_local()

    elif opcion == "3":
        with lock:
            print(f"Reloj lógico actual: {contador}")

    elif opcion == "0":
        break

    else:
        print("Opción inválida.")

sock.close()
