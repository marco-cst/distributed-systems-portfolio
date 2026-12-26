"""Entrada compatible con el nombre anterior del nodo trabajador."""

import sys

from nodo_trabajador import iniciar_worker


if __name__ == "__main__":
    iniciar_worker(int(sys.argv[1]) if len(sys.argv) > 1 else 7001)
