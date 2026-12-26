"""
================================================================
 CLIENTE — Arquitectura de Sistemas Distribuidos
 Comunicación cliente-servidor mediante archivos compartidos
================================================================
El cliente NO conoce el funcionamiento interno del servidor:
solo conoce el PROTOCOLO (id|mensaje) y los dos archivos:
  • entrada_servidor.txt → por donde ENVÍA
  • salida_servidor.txt  → por donde RECIBE

Patrones aplicados en este componente:
  • SINGLETON → CanalComunicacion (única instancia de E/S por proceso).
  • FACADE    → el canal oculta rutas, bloqueos y formato del medio.

Uso:
  python3 cliente.py
"""

import os
import time
import uuid
import fcntl
from contextlib import contextmanager

# CONFIGURACION
CARPETA_COMUNICACION = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comunicacion")
)
ARCHIVO_ENTRADA = os.path.join(CARPETA_COMUNICACION, "entrada_servidor.txt")
ARCHIVO_SALIDA  = os.path.join(CARPETA_COMUNICACION, "salida_servidor.txt")

LATENCIA_SIMULADA = 1.0 
TIMEOUT_RESPUESTA = 15.0
INTERVALO_INTENTO = 0.3 
SEPARADOR = "|"


class CanalComunicacion:
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia

    def __init__(self):
        if getattr(self, "_lista", False):
            return
        self._lista = True
        os.makedirs(CARPETA_COMUNICACION, exist_ok=True)
        for ruta in (ARCHIVO_ENTRADA, ARCHIVO_SALIDA):
            if not os.path.exists(ruta):
                with open(ruta, "a", encoding="utf-8"):
                    pass

    @contextmanager
    def bloqueo(self, ruta, modo):
        with open(ruta, modo, encoding="utf-8") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                yield f
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)

    def enviar(self, id_msg, mensaje):
        """Escribe la petición en el archivo de entrada (PRODUCTOR)."""
        with self.bloqueo(ARCHIVO_ENTRADA, "a") as f:
            f.write(f"{id_msg}{SEPARADOR}{mensaje}\n")
            f.flush()
            os.fsync(f.fileno())

    def buscar_respuesta(self, id_msg):
        """Busca en salida_servidor.txt la línea correspondiente a id_msg."""
        try:
            with self.bloqueo(ARCHIVO_SALIDA, "r") as f:
                for linea in f:
                    partes = linea.rstrip("\n").split(SEPARADOR, 1)
                    if partes and partes[0] == id_msg:
                        return partes[1] if len(partes) > 1 else ""
        except FileNotFoundError:
            pass
        return None


# LOGICA DEL CLIENTE
def esperar_respuesta(canal, id_msg):
    """Espera (latencia simulada) + sondeo con timeout de la respuesta."""
    time.sleep(LATENCIA_SIMULADA)
    limite = time.time() + TIMEOUT_RESPUESTA
    while time.time() < limite:
        respuesta = canal.buscar_respuesta(id_msg)
        if respuesta is not None:
            return respuesta
        time.sleep(INTERVALO_INTENTO)
    return None


def main():
    canal = CanalComunicacion()
    print("=" * 62)
    print("  CLIENTE — comunicación cliente-servidor por archivos")
    print(f"  Envía a   : {ARCHIVO_ENTRADA}")
    print(f"  Recibe de : {ARCHIVO_SALIDA}")
    print("  Escriba 'salir' para terminar.")
    print("=" * 62)

    enviados, respondidos = 0, 0

    while True:
        try:
            mensaje = input("\nCLIENTE ▶ ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[CLIENTE] Sesión finalizada.")
            break

        if mensaje.lower() == "salir":
            print("[CLIENTE] Sesión finalizada por el usuario.")
            break
        if not mensaje:
            print("[CLIENTE] No se envían mensajes vacíos.")
            continue

        id_msg = uuid.uuid4().hex[:8]
        t0 = time.time()

        canal.enviar(id_msg, mensaje)
        enviados += 1
        print(f"  [ENVÍO]     id={id_msg} → entrada_servidor.txt : '{mensaje}'")

        respuesta = esperar_respuesta(canal, id_msg)
        dt = time.time() - t0

        if respuesta is None:
            print(f"  [TIMEOUT]   id={id_msg}: el servidor no respondió en {TIMEOUT_RESPUESTA:.0f} s")
        else:
            respondidos += 1
            print(f"  [RESPUESTA] id={id_msg} ← salida_servidor.txt : '{respuesta}'  ({dt:.2f} s)")

    print(f"\nResumen: {enviados} mensaje(s) enviado(s), {respondidos} respuesta(s).")


if __name__ == "__main__":
    main()