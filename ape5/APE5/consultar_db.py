"""Consulta rápida de las tablas SQLite de la flota."""

import argparse
import sqlite3
import sys

from config import DB_PATH
from db import inicializar_bd

TABLAS = ("gps", "temperatura", "combustible", "alertas", "alertas_procesadas")


def mostrar_tabla(conexion: sqlite3.Connection, tabla: str, limite: int) -> None:
    columnas = [fila[1] for fila in conexion.execute(f"PRAGMA table_info({tabla})")]
    total = conexion.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    filas = conexion.execute(
        f"SELECT * FROM {tabla} ORDER BY id DESC LIMIT ?", (limite,)
    ).fetchall()
    print(f"\n== {tabla} ({total} filas) ==")
    print(" | ".join(columnas))
    print("-" * 80)
    for fila in filas:
        print(" | ".join(str(fila[columna]) for columna in columnas))


def principal(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Consulta la base SQLite de la flota")
    parser.add_argument(
        "--tabla",
        choices=TABLAS + ("todas",),
        default="todas",
        help="Tabla a mostrar",
    )
    parser.add_argument(
        "--limite",
        type=int,
        default=5,
        help="Número de filas por tabla",
    )
    args = parser.parse_args(argv)

    inicializar_bd()
    conexion = sqlite3.connect(str(DB_PATH))
    conexion.row_factory = sqlite3.Row
    try:
        tablas = TABLAS if args.tabla == "todas" else (args.tabla,)
        for tabla in tablas:
            mostrar_tabla(conexion, tabla, args.limite)
    finally:
        conexion.close()
    return 0


if __name__ == "__main__":
    sys.exit(principal())
