"""Armado del HTML estatico del tablero."""

import html
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

SIN_DATO = "—"

# Indicadores que comparten fila en pantallas anchas.
PAR_SUPERIOR = ("ventas_por_mes", "ventas_por_destino")

ENCABEZADOS = {
    "anio": "Año",
    "mes": "Mes",
    "pasajes_vendidos": "Pasajes vendidos",
    "monto_total": "Monto total",
    "ciudad": "Ciudad",
    "pais": "País",
    "vuelos_objetivo": "Objetivo",
    "vuelos_vendidos": "Vuelos vendidos",
    "estado": "Estado",
}

COLUMNAS_MONTO = ("monto_total", "precio")

MESES = (
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
    "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
)

CSS = """
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 28px 32px;
  background: #F4F6FA;
  color: #1F2937;
  font-family: system-ui, "Segoe UI", Roboto, sans-serif;
  font-size: 14px;
}
header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 20px;
}
h1 { margin: 0; font-size: 24px; font-weight: 700; color: #1F2937; }
.generado { margin: 0; color: #6B7280; font-size: 13px; }
.grilla {
  display: grid;
  gap: 20px;
  margin-bottom: 20px;
}
.resumen { grid-template-columns: repeat(3, 1fr); }
.par { grid-template-columns: 1fr 1fr; }
@media (max-width: 900px) {
  .resumen, .par { grid-template-columns: 1fr; }
}
.tarjeta {
  background: #FFFFFF;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(16, 24, 40, 0.06), 0 4px 12px rgba(16, 24, 40, 0.05);
  padding: 20px 22px;
  min-width: 0;
  margin-bottom: 20px;
  page-break-inside: avoid;
}
.grilla .tarjeta { margin-bottom: 0; }
.tarjeta h2 { margin: 0 0 12px 0; font-size: 16px; font-weight: 700; }
.resumen-titulo { margin: 0 0 6px 0; color: #6B7280; font-size: 13px; }
.resumen-valor { margin: 0; font-size: 26px; font-weight: 700; color: #1F2937; }
img { display: block; max-width: 100%; height: auto; margin: 0 auto 16px auto; }
.tabla { overflow-x: auto; }
table {
  width: 100%;
  border-collapse: collapse;
  page-break-inside: avoid;
}
th {
  text-align: left;
  font-size: 12px;
  font-weight: 600;
  color: #6B7280;
  padding: 8px 10px;
  border-bottom: 1px solid #E5E7EB;
}
td {
  padding: 8px 10px;
  border-bottom: 1px solid #F0F2F5;
}
tr:last-child td { border-bottom: none; }
.error { color: #E5484D; margin: 0; }
.aviso, .sin-resultados { color: #6B7280; margin: 0 0 12px 0; }
.pill {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}
.pill-cumple { background: #E6F7F1; color: #1DB47E; }
.pill-no-cumple { background: #FDECEC; color: #E5484D; }
"""


def titulo_seccion(nombre):
    """ventas_por_mes -> Ventas por mes."""
    texto = nombre.replace("_", " ")
    return texto[:1].upper() + texto[1:]


def encabezado(columna):
    """Traduce el nombre de columna; si no esta en la lista, lo prolijiza."""
    return ENCABEZADOS.get(columna.lower(), titulo_seccion(columna))


def _miles(entero):
    return f"{entero:,}".replace(",", ".")


def _pesos(valor):
    """$ sin decimales, redondeando al entero: $1.250.000."""
    entero = int(Decimal(str(valor)).quantize(Decimal("1"), ROUND_HALF_UP))
    return "$" + _miles(entero)


def formatear_valor(columna, valor):
    """Convierte un valor a texto segun su columna (sin escapar)."""
    columna = columna.lower()
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return str(valor)
    es_numero = isinstance(valor, (int, float, Decimal))
    if columna == "mes" and isinstance(valor, int) and 1 <= valor <= 12:
        return MESES[valor - 1]
    if columna == "anio" and es_numero:
        return str(int(valor))
    if columna in COLUMNAS_MONTO and es_numero:
        return _pesos(valor)
    if isinstance(valor, int):
        return _miles(valor)
    if isinstance(valor, (Decimal, float)):
        texto = f"{valor:,.2f}"
        return texto.replace(",", "#").replace(".", ",").replace("#", ".")
    return str(valor)


def _celda(columna, valor):
    texto = html.escape(formatear_valor(columna, valor))
    if columna.lower() == "estado":
        if valor == "cumple":
            return f'<td><span class="pill pill-cumple">{texto}</span></td>'
        if valor == "no cumple":
            return f'<td><span class="pill pill-no-cumple">{texto}</span></td>'
    return f"<td>{texto}</td>"


def _armar_tabla(columnas, filas):
    partes = ['<div class="tabla">', "<table>", "<thead><tr>"]
    for columna in columnas:
        partes.append(f"<th>{html.escape(encabezado(str(columna)))}</th>")
    partes.append("</tr></thead>")
    partes.append("<tbody>")
    for fila in filas:
        celdas = "".join(_celda(c, v) for c, v in zip(columnas, fila))
        partes.append(f"<tr>{celdas}</tr>")
    partes.append("</tbody>")
    partes.append("</table>")
    partes.append("</div>")
    return "\n".join(partes)


def _armar_tarjeta(nombre, resultado):
    partes = ['<section class="tarjeta">',
              f"<h2>{html.escape(titulo_seccion(nombre))}</h2>"]

    if resultado.get("error"):
        partes.append(f'<p class="error">{html.escape(resultado["error"])}</p>')
        partes.append("</section>")
        return "\n".join(partes)

    grafico = resultado.get("grafico")
    aviso = resultado.get("aviso")
    if grafico:
        partes.append(
            f'<img src="data:image/png;base64,{grafico}" '
            f'alt="{html.escape(titulo_seccion(nombre))}">'
        )
    elif aviso:
        partes.append(f'<p class="aviso">{html.escape(aviso)}</p>')

    filas = resultado.get("filas") or []
    if filas:
        partes.append(_armar_tabla(resultado.get("columnas") or [], filas))
    else:
        partes.append('<p class="sin-resultados">Sin resultados</p>')

    partes.append("</section>")
    return "\n".join(partes)


def _columna(resultados, nombre, columna):
    """Valores de una columna de un indicador, o None si no se puede leer."""
    resultado = resultados.get(nombre)
    if not resultado or resultado.get("error"):
        return None
    columnas = [str(c).lower() for c in resultado.get("columnas") or []]
    if columna not in columnas:
        return None
    posicion = columnas.index(columna)
    return [fila[posicion] for fila in resultado.get("filas") or []]


def calcular_resumen(resultados):
    """Devuelve [(titulo, valor)] de las tarjetas de resumen."""
    montos = _columna(resultados, "ventas_por_mes", "monto_total")
    pasajes = _columna(resultados, "ventas_por_mes", "pasajes_vendidos")
    estados = _columna(resultados, "cumplimiento_meta", "estado")

    ventas = SIN_DATO
    if montos is not None:
        ventas = _pesos(sum(Decimal(str(m)) for m in montos if m is not None))

    total_pasajes = SIN_DATO
    if pasajes is not None:
        total_pasajes = _miles(int(sum(p for p in pasajes if p is not None)))

    meses = SIN_DATO
    if estados is not None:
        cumplen = sum(1 for e in estados if e == "cumple")
        meses = f"{cumplen} de {len(estados)}"

    return [
        ("Ventas totales", ventas),
        ("Pasajes vendidos", total_pasajes),
        ("Meses que cumplen", meses),
    ]


def _armar_resumen(resultados):
    partes = ['<div class="grilla resumen">']
    for titulo, valor in calcular_resumen(resultados):
        partes.append(
            '<div class="tarjeta">'
            f'<p class="resumen-titulo">{html.escape(titulo)}</p>'
            f'<p class="resumen-valor">{html.escape(valor)}</p>'
            "</div>"
        )
    partes.append("</div>")
    return "\n".join(partes)


def armar_html(resultados):
    """Devuelve el HTML completo del tablero."""
    generado = datetime.now().strftime("%d/%m/%Y %H:%M")

    # ventas_por_mes y ventas_por_destino van juntos; el resto, a lo ancho
    # y en el orden del archivo de consultas.
    par = [n for n in resultados if n in PAR_SUPERIOR]
    resto = [n for n in resultados if n not in PAR_SUPERIOR]

    cuerpo = [_armar_resumen(resultados)]
    if par:
        cuerpo.append('<div class="grilla par">')
        cuerpo.extend(_armar_tarjeta(n, resultados[n]) for n in par)
        cuerpo.append("</div>")
    cuerpo.extend(_armar_tarjeta(n, resultados[n]) for n in resto)

    return "\n".join([
        "<!DOCTYPE html>",
        '<html lang="es">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Tablero de vuelos</title>",
        f"<style>{CSS}</style>",
        "</head>",
        "<body>",
        "<header>",
        "<h1>Tablero de vuelos</h1>",
        f'<p class="generado">Generado el {generado}</p>',
        "</header>",
        *cuerpo,
        "</body>",
        "</html>",
        "",
    ])
