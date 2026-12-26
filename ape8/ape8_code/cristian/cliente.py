import subprocess

import socket
import json
import time
from datetime import datetime
import sys

HOST = "192.168.1.9"
PORT = 5001

nodo = sys.argv[1] if len(sys.argv) > 1 else socket.gethostname()

print("=== ALGORITMO DE CRISTIAN ===")
print(f"Nodo: {nodo}")
print(f"Servidor: {HOST}:{PORT}")
print(f"Hora inicial (now): {datetime.now()}")

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
    cliente.settimeout(10)
    cliente.connect((HOST, PORT))

    # Instante de envío
    t1 = datetime.now()
    inicio = time.monotonic()

    cliente.sendall(b"TIME_REQUEST")

    # Recepción de la respuesta completa
    datos = b""

    while True:
        bloque = cliente.recv(1024)
        if not bloque:
            break
        datos += bloque

    fin = time.monotonic()
    t3 = datetime.now()

    respuesta = json.loads(datos.decode())
    t2 = respuesta["t2"]

# Cálculos del algoritmo de Cristian
rtt = fin - inicio
delay = rtt / 2
nuevo_tiempo = t2 + delay
offset = nuevo_tiempo - t3.timestamp()

print("\n=== RESULTADOS ===")
print(f"t1 - Envío:     {t1}")
print(f"t2 - Servidor:  {datetime.fromtimestamp(t2)}")
print(f"t3 - Recepción: {t3}")

print(f"\nRTT:    {rtt * 1000:.6f} ms")
print(f"Delay:  {delay * 1000:.6f} ms")
print(f"Offset: {offset:+.6f} segundos")

print(f"\nHora corregida: {datetime.fromtimestamp(nuevo_tiempo)}")





# Aplicar la corrección al reloj del sistema
print("\n=== SINCRONIZACIÓN DEL RELOJ ===")
print(f"Hora antes del ajuste: {datetime.now()}")

# Compensar el tiempo transcurrido desde la recepción
tiempo_ajustado = nuevo_tiempo + (time.monotonic() - fin)

subprocess.run(
    ["date", "-s", f"@{tiempo_ajustado:.6f}"],
    check=True
)

print(f"Hora después del ajuste (now): {datetime.now()}")
print("Sincronización completada correctamente.")