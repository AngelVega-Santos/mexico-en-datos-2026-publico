"""Visualizaciones de México en datos 2026."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

TEAL, NAVY, RED, GOLD = "#187C80", "#18384A", "#B34250", "#D49637"
BG = "#F8FAFB"
GRAY = "#A7B9C2"
SOURCE = "SEDEMA · Segundo Informe de Gobierno 2025–2026"
PERIOD = "Del 1 de enero al 15 de julio de cada año"
LABELS = {
    "O3": "Ozono (O₃)",
    "SO2": "Dióxido de azufre (SO₂)",
    "CO": "Monóxido de carbono (CO)",
    "NO2": "Dióxido de nitrógeno (NO₂)",
    "PM10": "Partículas PM₁₀",
    "PM2.5": "Partículas PM₂.₅",
    "NOX": "Óxidos de nitrógeno (NOₓ)",
}


def _canvas(
    title: str, subtitle: str, footer: str, left: float = 0.28
) -> tuple[Figure, Axes]:
    fig, ax = plt.subplots(figsize=(12, 7.2), facecolor=BG)
    ax.set_facecolor(BG)
    fig.subplots_adjust(left=left, right=0.91, top=0.77, bottom=0.17)
    _header(fig, title, subtitle, footer)
    _style(ax)
    return fig, ax


def _header(fig: Figure, title: str, subtitle: str, footer: str) -> None:
    fig.text(
        0.055,
        0.96,
        "MÉXICO EN DATOS 2026  |  05 CALIDAD DEL AIRE",
        color=TEAL,
        fontsize=10,
        weight="bold",
    )
    fig.text(0.055, 0.9, title, color=NAVY, fontsize=23, weight="bold")
    fig.text(0.055, 0.845, subtitle, color=NAVY, fontsize=11)
    fig.text(0.055, 0.055, footer, color=NAVY, fontsize=9)


def _style(ax: Axes) -> None:
    ax.set_facecolor(BG)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", colors=NAVY, length=0, labelsize=10)
    ax.set_axisbelow(True)


def _save(fig: Figure, output: Path, name: str) -> None:
    for ext in ("png", "svg"):
        fig.savefig(output / f"{name}.{ext}", dpi=200, facecolor=BG)
    plt.close(fig)


def _barh(
    ax: Axes,
    labels: list[str],
    values: np.ndarray,
    color: str,
    suffix: str = "",
) -> None:
    ax.barh(labels, values, height=0.62, color=color)
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.26)
    ax.grid(axis="x", color="#DDE5EA")
    for i, value in enumerate(values):
        ax.text(
            value + max(values) * 0.022,
            i,
            f"{value:g}{suffix}",
            color=NAVY,
            va="center",
            fontsize=11,
            weight="bold",
        )


def create_figures(tables: dict[str, pd.DataFrame], output: Path) -> None:
    """Genera ocho figuras con cortes y universos explícitos."""
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none"})
    c = tables["concentraciones"]
    d = tables["cumplimiento"]
    n = tables["redes"]
    e = tables["episodios_diciembre"]
    history = tables["largo_plazo"]

    fig, ax = _canvas(
        "Aumentaron los seis contaminantes criterio",
        f"Variación publicada 2026 vs. 2025 | {PERIOD}",
        SOURCE + " · p. 87 · Porcentajes redondeados.",
        0.34,
    )
    selected = c.sort_values("variacion_publicada_pct", ascending=False)
    _barh(
        ax,
        [LABELS[x] for x in selected.contaminante],
        selected.variacion_publicada_pct.to_numpy(),
        RED,
        "%",
    )
    _save(fig, output, "01_variacion_contaminantes")

    fig, axes = plt.subplots(2, 3, figsize=(12, 7.2), facecolor=BG)
    fig.subplots_adjust(
        left=0.08, right=0.95, top=0.76, bottom=0.14, wspace=0.37, hspace=0.48
    )
    _header(
        fig,
        "Concentraciones promedio: 2025 y 2026",
        f"Cinco contaminantes con unidad consistente | {PERIOD}",
        SOURCE + " · p. 87 · SO₂ omitido por discrepancia de unidad; escalas "
        "independientes.",
    )
    for ax, row in zip(
        axes.flat, c[c.unidad_consistente].itertuples(), strict=False
    ):
        _style(ax)
        vals = [row.promedio_2025, row.promedio_2026]
        bars = ax.bar(["2025", "2026"], vals, color=[GRAY, RED], width=0.53)
        ax.set_title(
            LABELS[row.contaminante], color=NAVY, fontsize=10.5, weight="bold"
        )
        ax.set_ylabel(row.unidad_rama, color=NAVY, fontsize=9)
        ax.set_ylim(0, max(vals) * 1.35)
        ax.bar_label(
            bars,
            labels=[f"{x:g}" for x in vals],
            color=NAVY,
            padding=3,
            fontsize=10,
        )
        ax.grid(axis="y", color="#DDE5EA", linewidth=0.6)
    axes.flat[-1].axis("off")
    _save(fig, output, "02_concentraciones")

    fig, ax = _canvas(
        "Menos días de cumplimiento en 2026",
        "Días en que se cumplieron los límites de todos los contaminantes | "
        f"{PERIOD}",
        SOURCE + " · p. 88 · Norma de 2026 aplicada a toda la serie.",
        0.11,
    )
    for area, color in [("CDMX", TEAL), ("ZMVM", NAVY)]:
        x = d[d.area == area].sort_values("anio")
        ax.plot(
            x.anio,
            x.dias_cumplimiento,
            marker="o",
            lw=2.5,
            color=color,
            label=area,
        )
        for row in x.itertuples():
            ax.annotate(
                str(row.dias_cumplimiento),
                (row.anio, row.dias_cumplimiento),
                xytext=(0, 8 if area == "CDMX" else -14),
                textcoords="offset points",
                color=color,
                ha="center",
                fontsize=9,
            )
    ax.set_xticks(range(2020, 2027))
    ax.set_ylim(0, 32)
    ax.grid(axis="y", color="#DDE5EA")
    ax.legend(frameon=False, loc="upper right")
    _save(fig, output, "03_dias_cumplimiento_2020_2026")

    fig, ax = _canvas(
        "Cumplimiento de los límites en 2026",
        "Días reportados: 1 de enero–15 de julio | 196 días por territorio",
        SOURCE + " · p. 88 · Incumplimiento de al menos un contaminante.",
        0.17,
    )
    current = d[d.anio == 2026].set_index("area").loc[["CDMX", "ZMVM"]]
    y = np.arange(2)
    good = current.dias_cumplimiento.to_numpy()
    bad = current.dias_no_cumplimiento.to_numpy()
    ax.barh(y, bad, color=RED, height=0.48, label="No cumplimiento")
    ax.barh(y, good, left=bad, color=TEAL, height=0.48, label="Cumplimiento")
    for i, (a, b) in enumerate(zip(good, bad, strict=True)):
        ax.text(
            b / 2,
            i,
            f"{b} días  |  {b/196:.1%}",
            ha="center",
            va="center",
            color="white",
            weight="bold",
        )
        ax.text(
            198,
            i,
            f"{a} días\n({a/196:.1%})",
            va="center",
            color=TEAL,
            weight="bold",
        )
    ax.set_yticks(y, ["CDMX", "ZMVM"])
    ax.invert_yaxis()
    ax.set_xlim(0, 225)
    ax.set_xticks([0, 50, 100, 150, 196])
    ax.legend(
        frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.10)
    )
    _save(fig, output, "04_cumplimiento_2026")

    fig, ax = _canvas(
        "Retroceso en días de cumplimiento",
        "Cambio porcentual del número de días en 2026 frente a 2025 | "
        f"{PERIOD}",
        SOURCE + " · p. 88 · Denominador: días de cumplimiento en 2025.",
        0.16,
    )
    prev = d[d.anio == 2025].set_index("area").loc[["CDMX", "ZMVM"]]
    change = (current.dias_cumplimiento / prev.dias_cumplimiento - 1) * 100
    ax.barh(["CDMX", "ZMVM"], change, color=RED, height=0.55)
    ax.invert_yaxis()
    ax.set_xlim(-105, 0)
    ax.grid(axis="x", color="#DDE5EA")
    for i, area in enumerate(change.index):
        ax.text(
            change[area] - 2,
            i,
            f"{change[area]:.1f}%",
            ha="right",
            va="center",
            color=NAVY,
            weight="bold",
        )
        ax.text(
            -3,
            i,
            f"{prev.loc[area, 'dias_cumplimiento']} → "
            f"{current.loc[area, 'dias_cumplimiento']} días",
            color="white",
            ha="right",
            va="center",
            weight="bold",
        )
    _save(fig, output, "05_retroceso_interanual")

    fig, ax = _canvas(
        "Infraestructura del monitoreo atmosférico",
        "Número de sitios por red | 2020 frente a 2026",
        SOURCE + " · p. 85, tabla 18 · Las redes pueden compartir sitios.",
        0.15,
    )
    y = np.arange(len(n))
    for offset, year, color in [(-0.18, "2020", GRAY), (0.18, "2026", TEAL)]:
        vals = n[year].to_numpy()
        ax.barh(y + offset, vals, height=0.32, label=year, color=color)
        for i, val in enumerate(vals):
            ax.text(val + 0.5, i + offset, str(val), va="center", color=NAVY)
    ax.set_yticks(y, n.red)
    ax.invert_yaxis()
    ax.set_xlim(0, 42)
    ax.grid(axis="x", color="#DDE5EA")
    ax.legend(
        loc="upper right", frameon=False, ncol=2, bbox_to_anchor=(1, 1.15)
    )
    _save(fig, output, "06_redes_monitoreo")

    fig, ax = _canvas(
        "Ozono en dos activaciones de diciembre",
        "Máximos horarios citados por CAMe a las 15:00 | ppb",
        "CAMe · Comunicados 49/2026 (2 dic.) y 57/2026 (7 dic.) · "
        "Casos seleccionados.",
        0.39,
    )
    labels = [
        f"{row.estacion} · {row.fecha[8:]} dic." for row in e.itertuples()
    ]
    _barh(ax, labels, e.concentracion_ppb.to_numpy(), RED)
    _save(fig, output, "07_episodios_ozono_diciembre")

    fig, ax = _canvas(
        "La perspectiva de largo plazo es distinta",
        "Reducciones históricas publicadas por SEDEMA | %",
        SOURCE
        + " · p. 88 · Año final no explicitado; base del ozono no explícita.",
        0.34,
    )
    history = history.sort_values("reduccion_publicada_pct", ascending=False)
    labels = [
        f"{LABELS[x]} ({year})"
        for x, year in zip(
            history.contaminante, history.anio_base, strict=True
        )
    ]
    _barh(ax, labels, history.reduccion_publicada_pct.to_numpy(), TEAL, "%")
    _save(fig, output, "08_reducciones_historicas")
