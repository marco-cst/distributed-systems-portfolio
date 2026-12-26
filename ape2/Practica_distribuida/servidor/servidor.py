"""
================================================================
 SERVIDOR — Arquitectura de Sistemas Distribuidos
================================================================
Uso:                     (opciones de procesamiento)
  python3 servidor.py -e mayusculas
                         invertir
                         vocales
"""

import os
import time
import fcntl
import argparse
from abc import ABC, abstractmethod
from contextlib import contextmanager


CARPETA_COMUNICACION = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comunicacion")
)
ARCHIVO_ENTRADA = os.path.join(CARPETA_COMUNICACION, "entrada_servidor.txt")
ARCHIVO_SALIDA  = os.path.join(CARPETA_COMUNICACION, "salida_servidor.txt")

INTERVALO_SONDEO = 0.5  
SEPARADOR = "|"         

# ================================================================
# PATRON 1: SINGLETON — CanalComunicacion
# ================================================================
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
        """Exclusion mutua: mientras dura el bloqueo, nadie más lee/escribe."""
        with open(ruta, modo, encoding="utf-8") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                yield f
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)

    def leer_desde(self, offset):
        """Devuelve (lineas_nuevas, nuevo_offset). Maneja archivos vacíos."""
        try:
            with self.bloqueo(ARCHIVO_ENTRADA, "r") as f:
                f.seek(0, os.SEEK_END)
                if f.tell() < offset:
                    offset = 0
                f.seek(offset)
                datos = f.read()
                nuevo_offset = f.tell()
            lineas = [l.strip() for l in datos.splitlines() if l.strip()]
            return lineas, nuevo_offset
        except FileNotFoundError:              # resiliencia: recrea el medio
            with open(ARCHIVO_ENTRADA, "a", encoding="utf-8"):
                pass
            return [], 0

    def escribir_respuesta(self, id_msg, resultado):
        with self.bloqueo(ARCHIVO_SALIDA, "a") as f:
            f.write(f"{id_msg}{SEPARADOR}{resultado}\n")
            f.flush()
            os.fsync(f.fileno())


# ================================================================
# PATRON 2: STRATEGY — algoritmos de procesamiento intercambiables
# ================================================================
class EstrategiaProcesamiento(ABC):
    """Interfaz común de todos los algoritmos de procesamiento."""

    @abstractmethod
    def procesar(self, mensaje: str) -> str: ...

    @abstractmethod
    def nombre(self) -> str: ...


class Mayusculas(EstrategiaProcesamiento):
    def nombre(self): return "MAYÚSCULAS"
    def procesar(self, mensaje): return mensaje.upper()


class InvertirTexto(EstrategiaProcesamiento):
    def nombre(self): return "INVERSIÓN DE TEXTO"
    def procesar(self, mensaje): return mensaje[::-1]


class ContarVocales(EstrategiaProcesamiento):
    def nombre(self): return "CONTEO DE VOCALES"
    def procesar(self, mensaje):
        n = sum(1 for c in mensaje.lower() if c in "aeiouáéíóúü")
        return f"el mensaje contiene {n} vocal(es)"


ESTRATEGIAS = {"mayusculas": Mayusculas,
               "invertir":   InvertirTexto,
               "vocales":    ContarVocales}


# ================================================================
# PATRON 3: OBSERVER — vigilancia del medio compartido
# ================================================================
class Observador(ABC):
    @abstractmethod
    def actualizar(self, linea: str) -> None: ...


class VigilanteArchivo:
    """SUJETO: sondea entrada_servidor.txt y notifica líneas nuevas.
    Guarda el offset de lectura → NUNCA reprocesa el mismo mensaje."""

    def __init__(self, canal):
        self._canal = canal
        self._observadores = []
        self._offset = 0
        self._activo = True

    def suscribir(self, observador: Observador):
        self._observadores.append(observador)

    def _notificar(self, linea):
        for obs in self._observadores:
            obs.actualizar(linea)

    def iniciar(self):
        try:
            with self._canal.bloqueo(ARCHIVO_ENTRADA, "r") as f:
                f.seek(0, os.SEEK_END)
                self._offset = f.tell()
        except FileNotFoundError:
            self._offset = 0

    def vigilar(self):
        print(f"[SERVIDOR] Vigilando medio compartido: {ARCHIVO_ENTRADA}\n")
        while self._activo:
            lineas, self._offset = self._canal.leer_desde(self._offset)
            for linea in lineas:
                self._notificar(linea)
            time.sleep(INTERVALO_SONDEO)

    def detener(self):
        self._activo = False


# ================================================================
# NUCLEO: el servidor como OBSERVADOR que procesa los mensajes
# ================================================================
class ProcesadorMensajes(Observador):
    def __init__(self, canal, estrategia: EstrategiaProcesamiento):
        self._canal = canal
        self._estrategia = estrategia

    def actualizar(self, linea):
        id_msg, mensaje = self._parsear(linea)

        if not mensaje:                       
            resultado = "ERROR: mensaje vacío"
        else:
            resultado = self._estrategia.procesar(mensaje) 

        self._canal.escribir_respuesta(id_msg, resultado)
        print(f"[SERVIDOR] id={id_msg}  entrada='{mensaje}'  →  salida='{resultado}'")

    @staticmethod
    def _parsear(linea):
        if SEPARADOR in linea:
            id_msg, mensaje = linea.split(SEPARADOR, 1)
            return id_msg.strip(), mensaje.strip()
        return "sin-id", linea.strip()


def main():
    parser = argparse.ArgumentParser(description="Servidor de archivos (sistemas distribuidos)")
    parser.add_argument("-e", "--estrategia", choices=ESTRATEGIAS, default="mayusculas",
                        help="algoritmo de procesamiento (PATRÓN STRATEGY)")
    args = parser.parse_args()

    canal = CanalComunicacion()                   
    estrategia = ESTRATEGIAS[args.estrategia]()   

    print("=" * 62)
    print("  SERVIDOR — comunicación cliente-servidor por archivos")
    print(f"  Estrategia : {estrategia.nombre()}")
    print(f"  Entrada    : {ARCHIVO_ENTRADA}")
    print(f"  Salida     : {ARCHIVO_SALIDA}")
    print("  (Ctrl+C para detener el servicio)")
    print("=" * 62)

    servidor = ProcesadorMensajes(canal, estrategia)
    vigilante = VigilanteArchivo(canal)
    vigilante.suscribir(servidor)

    try:
        vigilante.iniciar()
        vigilante.vigilar()
    except KeyboardInterrupt:
        vigilante.detener()
        print("\n[SERVIDOR] Servicio detenido por el operador.")


if __name__ == "__main__":
    main()