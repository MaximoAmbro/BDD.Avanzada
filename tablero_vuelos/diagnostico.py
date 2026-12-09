"""Muestra el estado de cada indicador del tablero."""

import sys

import pyodbc

from config import BASE, SERVIDOR
from src.datos import obtener_resultados


def estado_de(resultado):
    if resultado["error"]:
        return f"ERROR: {resultado['error']}"
    if resultado["grafico"]:
        return "OK"
    motivo = resultado["aviso"] or "sin gráfico definido"
    return f"SIN GRAFICO ({motivo})"


def main():
    try:
        resultados = obtener_resultados()
    except pyodbc.Error as error:
        print("No se pudo conectar a la base de datos.")
        print(f"Servidor: {SERVIDOR}")
        print(f"Base: {BASE}")
        print(f"Detalle: {error}")
        sys.exit(1)

    encabezado = ("Indicador", "Estado", "Filas", "Columnas")
    filas = [
        (
            nombre,
            estado_de(r),
            str(len(r["filas"])),
            str(len(r["columnas"])),
        )
        for nombre, r in resultados.items()
    ]

    anchos = [
        max(len(fila[i]) for fila in [encabezado] + filas)
        for i in range(len(encabezado))
    ]
    formato = "  ".join(f"{{:<{a}}}" for a in anchos)
    print(formato.format(*encabezado))
    print("  ".join("-" * a for a in anchos))
    for fila in filas:
        print(formato.format(*fila))

    total = len(resultados)
    ok = sum(1 for r in resultados.values() if not r["error"] and r["grafico"])
    con_error = sum(1 for r in resultados.values() if r["error"])
    print()
    print(f"Total: {total}  OK: {ok}  Con error: {con_error}")


if __name__ == "__main__":
    main()
