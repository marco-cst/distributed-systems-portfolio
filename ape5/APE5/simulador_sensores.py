"""Compatibilidad con el nombre anterior del emisor.

El emisor oficial de la práctica es `emisor_vehiculo.py`. Este archivo se
mantiene para que los comandos antiguos sigan funcionando, pero publica con la
taxonomía actual `flota/<region>/<vehicle_id>/<sensor>`.
"""

from emisor_vehiculo import principal

if __name__ == "__main__":
    principal()
