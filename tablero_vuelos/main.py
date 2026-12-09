"""Genera el tablero HTML a partir de los indicadores."""

import sys

import pyodbc

from config import RUTA_SALIDA, SERVIDOR
from src.datos import obtener_resultados
from src.tablero import armar_html


def main():
    try:
        resultados = obtener_resultados()
    except pyodbc.Error:
        print(f"No hay conexión a VuelosBDA en {SERVIDOR}. Revisá config.py.")
        sys.exit(1)

    RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
    RUTA_SALIDA.write_text(armar_html(resultados), encoding="utf-8")
    print(f"Tablero generado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
