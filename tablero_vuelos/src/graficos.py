"""Graficos de los indicadores como PNG en base64."""

import base64
import io

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

TEAL = "#17C3B2"
MORADO = "#6C63FF"
ROJO = "#E5484D"
GRIS_TEXTO = "#6B7280"
TEXTO = "#1F2937"
GRIS_LINEA = "#E5E7EB"

MESES_CORTOS = (
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
)


def _miles(valor, _posicion=None):
    """Numero sin decimales con punto como separador de miles."""
    return f"{valor:,.0f}".replace(",", ".")


def _pesos(valor, _posicion=None):
    """Monto con $ adelante y sin decimales: $1.250.000."""
    return "$" + _miles(valor)


def _numero(valor):
    return float(valor or 0)


def _indices(columnas):
    """Mapa de nombre de columna en minusculas a su posicion."""
    return {nombre.lower(): i for i, nombre in enumerate(columnas)}


def _etiqueta_mes(fila, idx):
    """'Ene 2026' si existe la columna anio, si no solo 'Ene'."""
    mes = int(fila[idx["mes"]])
    texto = MESES_CORTOS[mes - 1] if 1 <= mes <= 12 else str(mes)
    if "anio" in idx and fila[idx["anio"]] is not None:
        texto += f" {int(fila[idx['anio']])}"
    return texto


def _figura(ancho=7.0, alto=4.0):
    figura, eje = plt.subplots(figsize=(ancho, alto), facecolor="white")
    _estilo_eje(eje)
    return figura, eje


def _estilo_eje(eje):
    eje.set_facecolor("white")
    for lado in ("top", "right"):
        eje.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        eje.spines[lado].set_color(GRIS_LINEA)
    eje.tick_params(colors=GRIS_TEXTO, labelsize=9)
    eje.set_axisbelow(True)


def _a_base64(figura):
    buffer = io.BytesIO()
    figura.tight_layout()
    figura.savefig(buffer, format="png", dpi=100, facecolor="white")
    plt.close(figura)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def _ventas_por_mes(filas, idx):
    etiquetas = [_etiqueta_mes(f, idx) for f in filas]
    posiciones = list(range(len(filas)))
    montos = [_numero(f[idx["monto_total"]]) for f in filas]

    figura, eje = _figura()
    eje.grid(axis="y", color=GRIS_LINEA, linewidth=0.8)
    eje.bar(posiciones, montos, color=TEAL, width=0.6)
    eje.yaxis.set_major_formatter(FuncFormatter(_pesos))
    eje.set_xticks(posiciones)
    eje.set_xticklabels(etiquetas, rotation=45, ha="right")
    leyenda = [Patch(color=TEAL, label="Monto total")]

    # La linea de pasajes se dibuja solo si la consulta trae esa columna.
    if "pasajes_vendidos" in idx:
        pasajes = [_numero(f[idx["pasajes_vendidos"]]) for f in filas]
        eje_derecho = eje.twinx()
        _estilo_eje(eje_derecho)
        eje_derecho.spines["left"].set_visible(False)
        eje_derecho.plot(
            posiciones, pasajes, color=MORADO, marker="o",
            markersize=4, linewidth=2,
        )
        eje_derecho.set_ylim(bottom=0)
        eje_derecho.yaxis.set_major_formatter(FuncFormatter(_miles))
        leyenda.append(
            Line2D([], [], color=MORADO, marker="o", label="Pasajes vendidos")
        )

    eje.legend(
        handles=leyenda, loc="lower right", bbox_to_anchor=(1, 1),
        ncol=2, frameon=False, fontsize=9, labelcolor=TEXTO,
    )
    return figura


def _ventas_por_destino(filas, idx):
    datos = sorted(
        ((str(f[idx["ciudad"]]), _numero(f[idx["monto_total"]])) for f in filas),
        key=lambda d: d[1],
        reverse=True,
    )
    ciudades = [d[0] for d in datos]
    montos = [d[1] for d in datos]

    figura, eje = _figura()
    eje.grid(axis="x", color=GRIS_LINEA, linewidth=0.8)
    eje.barh(ciudades, montos, color=TEAL, height=0.6)
    eje.invert_yaxis()  # el mayor queda arriba
    for posicion, monto in enumerate(montos):
        eje.text(
            monto, posicion, " " + _pesos(monto),
            va="center", ha="left", fontsize=9, color=TEXTO,
        )
    maximo = max(montos) if montos else 0
    eje.set_xlim(0, maximo * 1.25 or 1)
    eje.xaxis.set_major_formatter(FuncFormatter(_pesos))
    eje.tick_params(axis="y", colors=TEXTO)
    return figura


def _cumplimiento_meta(filas, idx):
    etiquetas = [_etiqueta_mes(f, idx) for f in filas]
    posiciones = list(range(len(filas)))
    vendidos = [_numero(f[idx["vuelos_vendidos"]]) for f in filas]
    objetivos = [_numero(f[idx["vuelos_objetivo"]]) for f in filas]

    # Color por estado; si no viene la columna, se compara contra el objetivo.
    if "estado" in idx:
        cumple = [f[idx["estado"]] == "cumple" for f in filas]
    else:
        cumple = [v >= o for v, o in zip(vendidos, objetivos)]
    colores = [TEAL if c else ROJO for c in cumple]

    figura, eje = _figura(10, 3.8)
    eje.grid(axis="y", color=GRIS_LINEA, linewidth=0.8)
    eje.bar(posiciones, vendidos, color=colores, width=0.6)
    eje.hlines(
        objetivos,
        [p - 0.38 for p in posiciones],
        [p + 0.38 for p in posiciones],
        colors=MORADO, linewidth=2.5,
    )
    eje.set_xticks(posiciones)
    eje.set_xticklabels(etiquetas, rotation=45, ha="right")
    eje.yaxis.set_major_formatter(FuncFormatter(_miles))
    eje.legend(
        handles=[
            Patch(color=TEAL, label="Cumple"),
            Patch(color=ROJO, label="No cumple"),
            Line2D([], [], color=MORADO, linewidth=2.5, label="Objetivo"),
        ],
        loc="lower right", bbox_to_anchor=(1, 1), ncol=3,
        frameon=False, fontsize=9, labelcolor=TEXTO,
    )
    return figura


# Cada entrada: (columnas necesarias, funcion que arma la figura).
GRAFICOS = {
    "ventas_por_mes": (("mes", "monto_total"), _ventas_por_mes),
    "ventas_por_destino": (("ciudad", "monto_total"), _ventas_por_destino),
    "cumplimiento_meta": (
        ("mes", "vuelos_vendidos", "vuelos_objetivo"),
        _cumplimiento_meta,
    ),
}


def generar_grafico(nombre, columnas, filas):
    """Devuelve (grafico_base64 o None, aviso o None)."""
    if nombre not in GRAFICOS:
        return None, None

    necesarias, construir = GRAFICOS[nombre]
    idx = _indices(columnas)
    faltantes = [col for col in necesarias if col not in idx]
    if faltantes:
        return None, "Faltan columnas: " + ", ".join(faltantes)
    if not filas:
        return None, "Sin filas"

    return _a_base64(construir(filas, idx)), None
