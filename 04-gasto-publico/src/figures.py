"""Figuras de la serie México en datos 2026."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter

from src.analysis import COMPONENTS, GROUPS

TEAL, NAVY, RED, GOLD = "#187C80", "#18384A", "#B34250", "#D49637"
BG = "#F8FAFB"
OCT = "SHCP · Finanzas públicas a octubre de 2026 · Cifras preliminares"
Q3 = "SHCP · Informe trimestral julio–septiembre de 2026 · Cifras preliminares"
SHORT = {
    "Participaciones": "Participaciones federales",
    "Adefas y otros": "ADEFAS y otros",
    "Vivienda y Servicios a la Comunidad": "Vivienda y servicios comunitarios",
    "Asuntos de Orden Público y de Seguridad Interior": (
        "Orden público y " "seguridad interior"
    ),
    "Agropecuaria, Silvicultura, Pesca y Caza": (
        "Agropecuaria, silvicultura, " "pesca y caza"
    ),
    "Combustibles y Energía": "Combustibles y energía",
    "Protección Ambiental": "Protección ambiental",
    "Protección Social": "Protección social",
    "Relaciones Exteriores": "Relaciones exteriores",
    "Ciencia, Tecnología e Innovación": "Ciencia, tecnología e innovación",
    "Fondos de Estabilización": "Fondos de estabilización",
}


def _canvas(
    title: str, subtitle: str, source: str, left: float = 0.32
) -> tuple[Figure, Axes]:
    fig, ax = plt.subplots(figsize=(12, 7.2), facecolor=BG)
    ax.set_facecolor(BG)
    fig.subplots_adjust(left=left, right=0.91, top=0.77, bottom=0.17)
    fig.text(
        0.055,
        0.96,
        "MÉXICO EN DATOS 2026  |  04 GASTO PÚBLICO",
        color=TEAL,
        fontsize=10,
        weight="bold",
    )
    fig.text(0.055, 0.9, title, color=NAVY, fontsize=23, weight="bold")
    fig.text(0.055, 0.845, subtitle, color=NAVY, fontsize=11)
    fig.text(0.055, 0.055, source, color=NAVY, fontsize=9)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", colors=NAVY, length=0, labelsize=10)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DDE5EA", linewidth=0.8)
    return fig, ax


def _save(fig: Figure, output: Path, filename: str) -> None:
    for extension in ("png", "svg"):
        fig.savefig(output / f"{filename}.{extension}", dpi=200, facecolor=BG)
    plt.close(fig)


def _bars(
    ax: Axes, series: pd.Series, percent: bool = False, signed: bool = False
) -> None:
    vals = series.to_numpy(dtype=float)
    labels = [SHORT.get(str(name), str(name)) for name in series.index]
    colors = [RED if v < 0 else TEAL for v in vals]
    ax.barh(labels, vals, color=colors, height=0.63)
    ax.invert_yaxis()
    spread = max(max(abs(vals)), 1)
    ax.set_xlim(
        min(0, min(vals)) - (spread * 0.24 if min(vals) < 0 else 0),
        max(0, max(vals)) + spread * 0.24,
    )
    for i, value in enumerate(vals):
        label = f"{value:+,.1f}" if signed else f"{value:,.1f}"
        if percent:
            label += "%"
        ax.text(
            value + (spread * 0.025 if value >= 0 else -spread * 0.025),
            i,
            label,
            ha="left" if value >= 0 else "right",
            va="center",
            fontsize=10,
            color=NAVY,
            weight="bold",
        )
    if min(vals) < 0:
        ax.axvline(0, color=NAVY, linewidth=0.8)
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))


def create_figures(
    oct_data: pd.DataFrame, func: pd.DataFrame, output: Path
) -> None:
    """Genera ocho figuras en PNG y SVG, sin conexiones a internet."""
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "svg.fonttype": "none",
            "axes.labelcolor": NAVY,
        }
    )

    fig, ax = _canvas(
        "Gasto observado frente al calendario",
        "Enero–octubre de 2026 | Miles de millones de pesos",
        OCT,
        0.24,
    )
    total = oct_data.loc["Total"]
    programable = oct_data.loc["Programable"]
    calendar = (
        np.array(
            [
                total["programa_2026_mdp"],
                programable["programa_2026_mdp"],
                total["programa_2026_mdp"] - programable["programa_2026_mdp"],
            ]
        )
        / 1000
    )
    actual = (
        np.array(
            [
                total["observado_2026_mdp"],
                programable["observado_2026_mdp"],
                total["observado_2026_mdp"]
                - programable["observado_2026_mdp"],
            ]
        )
        / 1000
    )
    y = np.arange(3)
    ax.barh(
        y - 0.19, calendar, height=0.34, color="#A7B9C2", label="Programado"
    )
    ax.barh(y + 0.19, actual, height=0.34, color=TEAL, label="Observado")
    ax.set_yticks(
        y,
        [
            "Gasto total",
            "Programable",
            "No programable\n(incluye costo financiero)",
        ],
    )
    ax.invert_yaxis()
    ax.set_xlim(0, max(calendar) * 1.21)
    for i, (a, b) in enumerate(zip(calendar, actual, strict=True)):
        ax.text(a + 100, i - 0.19, f"{a:,.1f}", va="center", color=NAVY)
        ax.text(b + 100, i + 0.19, f"{b:,.1f}", va="center", color=NAVY)
    ax.legend(
        loc="upper right", bbox_to_anchor=(1, 1.15), frameon=False, ncol=2
    )
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    _save(fig, output, "01_calendario_vs_observado")

    fig, ax = _canvas(
        "¿Dónde se concentra la diferencia?",
        "Observado menos programado | Enero–octubre | Miles de "
        "millones de pesos",
        OCT,
    )
    _bars(
        ax,
        oct_data.loc[list(COMPONENTS), "brecha_mdp"].sort_values() / 1000,
        signed=True,
    )
    _save(fig, output, "02_brecha_por_componente")

    fig, ax = _canvas(
        "¿Cómo se distribuye el gasto total?",
        "Participación en el gasto observado | Enero–octubre de 2026",
        OCT,
    )
    _bars(
        ax,
        oct_data.loc[list(COMPONENTS), "participacion_pct"].sort_values(
            ascending=False
        ),
        True,
    )
    _save(fig, output, "03_composicion_gasto_total")

    fig, ax = _canvas(
        "El desarrollo social concentra el gasto",
        "Participación por finalidad | Gasto programable, "
        "enero–septiembre de 2026",
        Q3,
    )
    _bars(
        ax,
        func.loc[list(GROUPS), "participacion_pct"].sort_values(
            ascending=False
        ),
        True,
    )
    _save(fig, output, "04_gasto_por_finalidad")

    fig, ax = _canvas(
        "Las diez funciones con mayor gasto",
        "Gasto programable, enero–septiembre | Miles de millones de pesos",
        Q3,
        0.36,
    )
    top = func[func["nivel"] == "funcion"].nlargest(10, "observado_2026_mdp")
    _bars(ax, top["observado_2026_mdp"] / 1000)
    _save(fig, output, "05_top_10_funciones")

    fig, ax = _canvas(
        "Cambios reales en funciones seleccionadas",
        "Enero–septiembre de 2026 frente al mismo periodo de 2025 | %",
        Q3 + " · Variación real publicada",
        0.36,
    )
    selected = [
        "Protección Ambiental",
        "Salud",
        "Educación",
        "Protección Social",
        "Combustibles y Energía",
        "Transporte",
        "Ciencia, Tecnología e Innovación",
        "Seguridad Nacional",
    ]
    _bars(
        ax,
        func.loc[selected, "variacion_real_pct"].sort_values(ascending=False),
        True,
        True,
    )
    _save(fig, output, "06_variacion_real")

    fig, ax = _canvas(
        "Avance respecto al presupuesto anual original",
        "Gasto pagado acumulado / programa original devengado | "
        "Septiembre de 2026",
        Q3 + " · El 100% es referencia, no una meta trimestral.",
        0.36,
    )
    selected = [
        "Relaciones Exteriores",
        "Comunicaciones",
        "Protección Ambiental",
        "Protección Social",
        "Salud",
        "Educación",
        "Combustibles y Energía",
        "Transporte",
    ]
    _bars(
        ax,
        func.loc[selected, "avance_sep_pct"].sort_values(ascending=False),
        True,
    )
    ax.axvline(100, color=GOLD, linestyle="--", linewidth=1.8)
    _save(fig, output, "07_avance_anual_funciones")

    fig, ax = _canvas(
        "Avance acumulado del gasto programable",
        "Totales acumulados al cierre de cada mes | Miles de millones "
        "de pesos",
        Q3,
        0.13,
    )
    vals = (
        func.loc["Total", ["jul_mdp", "ago_mdp", "sep_mdp"]].to_numpy(
            dtype=float
        )
        / 1000
    )
    bars = ax.bar(
        ["Julio", "Agosto", "Septiembre"],
        vals,
        color=[NAVY, "#539BA0", TEAL],
        width=0.55,
    )
    ax.set_ylim(0, max(vals) * 1.19)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", color="#DDE5EA")
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.bar_label(
        bars,
        labels=[f"{v:,.1f}" for v in vals],
        padding=6,
        color=NAVY,
        weight="bold",
    )
    _save(fig, output, "08_acumulado_julio_septiembre")
