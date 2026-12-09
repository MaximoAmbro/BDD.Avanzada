"""Lectura del archivo de consultas separado por marcadores INDICADOR."""

import re

MARCADOR = re.compile(r"^\s*--\s*INDICADOR:\s*(\S+)", re.IGNORECASE)
LINEA_USE = re.compile(r"^\s*USE\s+\S+\s*;?\s*$", re.IGNORECASE)
LINEA_GO = re.compile(r"^\s*GO\s*$", re.IGNORECASE)


def _leer_texto(ruta):
    """Lee el archivo probando utf-8 (con o sin BOM) y luego cp1252."""
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            with open(ruta, encoding=codificacion) as archivo:
                return archivo.read()
        except UnicodeDecodeError:
            continue
    raise ValueError(
        f"No se pudo leer {ruta}. Guardar el archivo con codificacion UTF-8."
    )


def _limpiar_bloque(lineas):
    """Quita lineas USE y GO, y las lineas vacias al inicio y al final."""
    utiles = [
        linea for linea in lineas
        if not LINEA_USE.match(linea) and not LINEA_GO.match(linea)
    ]
    while utiles and not utiles[0].strip():
        utiles.pop(0)
    while utiles and not utiles[-1].strip():
        utiles.pop()
    return "\n".join(utiles)


def leer_indicadores(ruta):
    """Devuelve {nombre: sql} en el orden en que aparecen en el archivo."""
    lineas = _leer_texto(ruta).splitlines()

    bloques = []  # lista de (nombre, lineas del bloque)
    vistos = set()
    for numero, linea in enumerate(lineas, start=1):
        coincidencia = MARCADOR.match(linea)
        if coincidencia:
            nombre = coincidencia.group(1)
            if nombre in vistos:
                raise ValueError(
                    f"Indicador repetido: {nombre} (linea {numero})"
                )
            vistos.add(nombre)
            bloques.append((nombre, []))
        elif bloques:
            bloques[-1][1].append(linea)
        # Las lineas anteriores al primer marcador se ignoran.

    indicadores = {}
    for nombre, contenido in bloques:
        sql = _limpiar_bloque(contenido)
        if not sql:
            raise ValueError(f"El indicador {nombre} no tiene SQL")
        indicadores[nombre] = sql
    return indicadores
