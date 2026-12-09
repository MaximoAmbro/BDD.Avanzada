"""Conexion a SQL Server y ejecucion de consultas."""

import pyodbc

from config import BASE, DRIVER, SERVIDOR


def conectar():
    """Abre una conexion a la base con autenticacion de Windows."""
    cadena = (
        f"DRIVER={{{DRIVER}}};SERVER={SERVIDOR};DATABASE={BASE};"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(cadena, autocommit=True)


def ejecutar_consulta(conexion, sql):
    """Ejecuta una consulta y devuelve (columnas, filas)."""
    cursor = conexion.cursor()
    try:
        cursor.execute(sql)
        if cursor.description is None:
            return [], []
        columnas = [col[0] for col in cursor.description]
        filas = [tuple(fila) for fila in cursor.fetchall()]
        return columnas, filas
    finally:
        cursor.close()
