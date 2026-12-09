"""Punto de union entre consultas, base de datos y graficos."""

from config import RUTA_CONSULTAS
from src.consultas import leer_indicadores
from src.db import conectar, ejecutar_consulta
from src.graficos import generar_grafico


def obtener_resultados():
    """Ejecuta cada indicador y devuelve sus datos, grafico y estado.

    Si no hay conexion, la excepcion de pyodbc sale hacia quien llama.
    """
    indicadores = leer_indicadores(RUTA_CONSULTAS)
    resultados = {}

    conexion = conectar()
    try:
        for nombre, sql in indicadores.items():
            try:
                columnas, filas = ejecutar_consulta(conexion, sql)
            except Exception as error:
                resultados[nombre] = {
                    "columnas": [],
                    "filas": [],
                    "grafico": None,
                    "aviso": None,
                    "error": str(error),
                }
                continue

            grafico, aviso = generar_grafico(nombre, columnas, filas)
            resultados[nombre] = {
                "columnas": columnas,
                "filas": filas,
                "grafico": grafico,
                "aviso": aviso,
                "error": None,
            }
    finally:
        conexion.close()

    return resultados
