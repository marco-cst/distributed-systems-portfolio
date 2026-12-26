import socket
import json
import os
import threading
import sys
from datetime import datetime

PORT = 5004

NODOS = {
    "Nodo-A": os.getenv("NODO_A_IP", "192.168.1.9"),
    "Nodo-B": os.getenv("NODO_B_IP", "192.168.1.14"),
    "Nodo-C": os.getenv("NODO_C_IP", "192.168.1.15")
}

INDICES = {
    "Nodo-A": 0,
    "Nodo-B": 1,
    "Nodo-C": 2
}

nodo = sys.argv[1]
indice = INDICES[nodo]

vector = [0, 0, 0]
lock = threading.Lock()

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((NODOS[nodo], PORT))


def recibir():
    while True:
        datos, direccion = sock.recvfrom(4096)
        mensaje = json.loads(datos.decode())

        with lock:
            anterior = vector.copy()
            recibido = mensaje["vector"]

            for i in range(len(vector)):
                vector[i] = max(vector[i], recibido[i])

            combinado = vector.copy()
            vector[indice] += 1

            print("\n=== MENSAJE RECIBIDO ===")
            print(f"Origen: {mensaje['origen']}")
            print(f"Mensaje: {mensaje['texto']}")
            print(f"Hora física: {datetime.now()}")
            print(f"Vector anterior: {anterior}")
            print(f"Vector recibido: {recibido}")
            print(f"Máximo componente a componente: {combinado}")
            print(f"Vector actualizado: {vector}")


def enviar(destino, texto):
    with lock:
        anterior = vector.copy()
        vector[indice] += 1

        mensaje = {
            "origen": nodo,
            "destino": destino,
            "vector": vector.copy(),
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
        print(f"Vector anterior: {anterior}")
        print(f"Vector enviado: {vector}")


def evento_local():
    with lock:
        anterior = vector.copy()
        vector[indice] += 1

        print("\n=== EVENTO LOCAL ===")
        print(f"Vector anterior: {anterior}")
        print(f"Vector actualizado: {vector}")


threading.Thread(target=recibir, daemon=True).start()

print("=== ALGORITMO DE VECTORES DE TIEMPO ===")
print(f"Nodo: {nodo}")
print(f"IP: {NODOS[nodo]}")
print(f"Puerto: {PORT}")
print(f"Posición propia: {indice}")
print(f"Vector inicial: {vector}")

while True:
    print("\n========== MENÚ ==========")
    print("1. Enviar mensaje")
    print("2. Generar evento local")
    print("3. Consultar vector")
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
            print(f"Vector actual: {vector}")

    elif opcion == "0":
        break

    else:
        print("Opción inválida.")

sock.close()
