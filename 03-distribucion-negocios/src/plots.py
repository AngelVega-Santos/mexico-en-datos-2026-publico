"""Produce charts in a consistent publication style."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from src.data import STATE_LABELS
from src.geo import draw_map

TEAL = "#187C80"
NAVY = "#18384A"
RED = "#B34250"
GOLD = "#D49637"
BG = "#F8FAFB"
GRAY = "#64748B"
SOURCE = "Fuente: INEGI, DENUE 11/2026 | Elaboración propia."
THEME = LinearSegmentedColormap.from_list("mexico", ["#E4F1EF", TEAL, NAVY])


def setup() -> None:
    """Set the common series visual identity."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "text.color": NAVY,
            "axes.labelcolor": NAVY,
            "axes.edgecolor": GRAY,
            "xtick.color": NAVY,
            "ytick.color": NAVY,
            "figure.facecolor": BG,
            "axes.facecolor": BG,
            "svg.fonttype": "none",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
        }
    )


def save(
    fig: Figure,
    folder: Path,
    name: str,
    title: str,
    subtitle: str,
    source: str = SOURCE,
) -> None:
    """Export vector and high-resolution raster graphics."""
    fig.text(
        0.055,
        0.96,
        "MÉXICO EN DATOS 2026  /  NEGOCIOS",
        fontsize=10,
        color=TEAL,
        weight="bold",
        va="top",
    )
    fig.text(0.055, 0.91, title, fontsize=18, weight="bold", va="top")
    fig.text(0.055, 0.855, subtitle, fontsize=10, color=GRAY, va="top")
    fig.text(0.055, 0.035, source, fontsize=8, color=GRAY)
    for extension in ("png", "svg"):
        fig.savefig(folder / f"{name}.{extension}", dpi=220)
    plt.close(fig)


def bar_chart(
    data: pd.Series,
    folder: Path,
    filename: str,
    title: str,
    subtitle: str,
    percent: bool = False,
) -> None:
    """Draw ranked horizontal bars; preserve given data order."""
    fig, ax = plt.subplots(figsize=(11, max(5.5, 2.5 + len(data) * 0.37)))
    fig.subplots_adjust(left=0.34, right=0.86, top=0.79, bottom=0.10)
    y = np.arange(len(data))
    bars = ax.barh(y, data, color=[TEAL] + [NAVY] * (len(data) - 1))
    ax.set_yticks(y, data.index)
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.18)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0)
    ax.set_xlim(0, float(data.max()) * 1.19)
    labels = [
        f"{value:.1f}%" if percent else f"{value:,.0f}" for value in data
    ]
    ax.bar_label(bars, labels=labels, padding=4, fontsize=9)
    ax.xaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"{x:,.0f}" + ("%" if percent else ""))
    )
    save(fig, folder, filename, title, subtitle)


def make_figures(
    state: pd.DataFrame,
    sector: pd.DataFrame,
    size: pd.DataFrame,
    lq: pd.DataFrame,
    editions: pd.DataFrame,
    raw: Path,
    folder: Path,
) -> None:
    """Create eight graphics based on validated tables."""
    setup()
    folder.mkdir(parents=True, exist_ok=True)
    bar_chart(
        state.set_index("entidad")["establecimientos"].head(15),
        folder,
        "01_entidades",
        "¿Dónde están los establecimientos?",
        "15 entidades con mayor número de establecimientos | noviembre 2026",
    )
    bar_chart(
        sector.set_index("sector")["participacion_pct"].head(12),
        folder,
        "02_sectores",
        "El comercio minorista lidera",
        "Participación nacional de los 12 sectores con mayor presencia",
        percent=True,
    )
    bar_chart(
        size["participacion_pct"],
        folder,
        "03_estratos",
        "Predominan los establecimientos de menor tamaño",
        "Estratos de personal ocupado | porcentaje del directorio",
        percent=True,
    )
    fig, ax = plt.subplots(figsize=(10, 6.8))
    fig.subplots_adjust(left=0.05, right=0.86, top=0.80, bottom=0.09)
    values = state["establecimientos"].to_dict()
    norm = Normalize(vmin=0, vmax=max(values.values()))
    draw_map(ax, raw / "marco_geoestadistico.geojson.gz", values, THEME, norm)
    mappable = plt.cm.ScalarMappable(norm=norm, cmap=THEME)
    colorbar = fig.colorbar(mappable, ax=ax, shrink=0.75, pad=0.025)
    colorbar.ax.yaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"{x / 1000:,.0f} mil")
    )
    save(
        fig,
        folder,
        "04_mapa",
        "Distribución territorial de establecimientos",
        "Conteo absoluto por entidad; no ajustado por población",
        SOURCE + " Cartografía: Marco Geoestadístico, dic. 2025.",
    )
    fig, ax = plt.subplots(figsize=(13, 10.5))
    selected = ["46", "31-33", "72", "62", "54", "48-49", "81", "43"]
    heat = lq.loc[selected, state.index].T
    cmap = LinearSegmentedColormap.from_list("lq", [RED, BG, TEAL])
    im = ax.imshow(
        heat,
        aspect="auto",
        norm=TwoSlopeNorm(vmin=0, vcenter=1, vmax=max(2, heat.max().max())),
        cmap=cmap,
    )
    ax.set_yticks(range(len(heat)), heat.index.map(STATE_LABELS), fontsize=8)
    ax.set_xticks(range(len(selected)), selected)
    ax.tick_params(length=0)
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            value = heat.iloc[i, j]
            ax.text(
                j,
                i,
                f"{value:.2f}",
                ha="center",
                va="center",
                fontsize=7,
                color="white" if value < 0.25 or value > 2.0 else NAVY,
            )
    fig.subplots_adjust(left=0.19, right=0.91, top=0.79, bottom=0.09)
    fig.colorbar(im, ax=ax, shrink=0.75, pad=0.02, label="Cociente")
    save(
        fig,
        folder,
        "05_especializacion",
        "Especialización productiva relativa",
        "Cociente de localización (1 = proporción nacional) | códigos SCIAN",
        SOURCE + " 46 comercio minorista · 31-33 manufactura · 72 alojamiento "
        "· 62 salud · 54 servicios profesionales · 48-49 transporte · "
        "81 otros servicios · 43 comercio mayorista.",
    )
    bar_chart(
        state.sort_values("ihh_sectorial", ascending=False)
        .set_index("entidad")["ihh_sectorial"]
        .head(15),
        folder,
        "06_ihh",
        "Concentración de la composición sectorial",
        "15 entidades con mayor IHH por sector SCIAN (escala 0–10,000)",
    )
    bar_chart(
        state.sort_values("estrato_0_5_pct", ascending=False)
        .set_index("entidad")["estrato_0_5_pct"]
        .head(15),
        folder,
        "07_pequenos",
        "Presencia de unidades de 0 a 5 personas",
        "15 entidades con mayor proporción de establecimientos de ese estrato",
        percent=True,
    )
    fig, ax = plt.subplots(figsize=(9, 5.7))
    fig.subplots_adjust(left=0.15, right=0.94, top=0.75, bottom=0.16)
    values = editions["establecimientos"]
    delta = int(values.iloc[-1] - values.iloc[0])
    bars = ax.bar(
        ["Mayo", "Noviembre"], values, color=[NAVY, TEAL], width=0.45
    )
    ax.bar_label(bars, labels=[f"{v:,.0f}" for v in values], padding=6)
    ax.set_ylim(0, values.max() * 1.18)
    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"{x / 1_000_000:.0f} M")
    )
    ax.grid(axis="y", alpha=0.15)
    ax.set_axisbelow(True)
    save(
        fig,
        folder,
        "08_ediciones",
        "Dos ediciones del DENUE en 2026",
        f"Diferencia de registros: +{delta:,} "
        f"({delta / values.iloc[0] * 100:.2f}%) | No mide aperturas netas",
        "Fuente: INEGI, comunicados DENUE 05/2026 y 11/2026.",
    )
