import socket
import json
import os
import time
from datetime import datetime

PORT = 5002

PARTICIPANTES = {
    "Nodo-B": os.getenv("NODO_B_IP", "192.168.1.14"),
    "Nodo-C": os.getenv("NODO_C_IP", "192.168.1.15")
}

# Desfase simulado del coordinador (segundos)
offset_local = 120


def now():
    return datetime.now().timestamp() + offset_local


def formato(timestamp):
    return datetime.fromtimestamp(timestamp).isoformat(sep=" ")


def solicitar(ip, mensaje):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
        cliente.settimeout(10)
        cliente.connect((ip, PORT))

        inicio = time.monotonic()

        cliente.sendall(json.dumps(mensaje).encode())

        datos = b""

        while True:
            bloque = cliente.recv(1024)
            if not bloque:
                break
            datos += bloque

        rtt = time.monotonic() - inicio

        return json.loads(datos.decode()), rtt


print("=== ALGORITMO DE BERKELEY ===")
print("Nodo-A | Coordinador")
print(f"Hora física: {datetime.now()}")
print(f"Hora simulada (now): {formato(now())}")

input("\nPresiona Enter para iniciar la sincronización...")

diferencias = {"Nodo-A": 0.0}

print("\n=== CONSULTA DE RELOJES ===")

for nodo, ip in PARTICIPANTES.items():

    respuesta, rtt = solicitar(ip, {"accion": "CONSULTAR"})

    hora_remota = respuesta["timestamp"]
    delay = rtt / 2
    hora_estimada = hora_remota + delay

    diferencia = hora_estimada - now()
    diferencias[nodo] = diferencia

    print(f"\n{nodo} ({ip})")
    print(f"Hora recibida: {formato(hora_remota)}")
    print(f"RTT: {rtt * 1000:.6f} ms")
    print(f"Delay: {delay * 1000:.6f} ms")
    print(f"Diferencia: {diferencia:+.6f} segundos")


# Calcular el promedio de las diferencias
promedio = sum(diferencias.values()) / len(diferencias)

print("\n=== CÁLCULO DEL PROMEDIO ===")
print(f"Promedio de diferencias: {promedio:+.6f} segundos")
print(f"Hora objetivo: {formato(now() + promedio)}")

ajustes = {
    nodo: promedio - diferencia
    for nodo, diferencia in diferencias.items()
}

print("\n=== AJUSTES CALCULADOS ===")

for nodo, ajuste in ajustes.items():
    print(f"{nodo}: {ajuste:+.6f} segundos")


# Enviar los ajustes a los participantes
print("\n=== DISTRIBUCIÓN DE AJUSTES ===")

for nodo, ip in PARTICIPANTES.items():

    respuesta, _ = solicitar(ip, {
        "accion": "AJUSTAR",
        "offset": ajustes[nodo]
    })

    print(f"\n{nodo}")
    print(f"Estado: {respuesta['estado']}")
    print(f"Hora corregida: {formato(respuesta['timestamp'])}")


# Ajustar el reloj simulado del coordinador
offset_local += ajustes["Nodo-A"]

print("\n=== RESULTADO DEL COORDINADOR ===")
print(f"Hora sincronizada (now): {formato(now())}")
print(f"Hora física del sistema: {datetime.now()}")
print("\nSincronización Berkeley completada.")
