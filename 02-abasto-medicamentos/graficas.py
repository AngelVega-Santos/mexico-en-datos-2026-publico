"""Genera figuras editoriales en PNG y SVG con fuentes y cortes visibles."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, PercentFormatter

FIGURES = Path(__file__).resolve().parent / "figures"
TEAL = "#187C80"
NAVY = "#18384A"
RED = "#B34250"
GOLD = "#D49637"
GREY = "#7A8790"
INK = "#243746"
BG = "#F8FAFB"
GRID = "#D9E2E7"
ISSSTE = "Fuente: elaboración propia con CSV de datos.gob.mx / ISSSTE."
IMSS = "Fuente: IMSS, Informe de Labores 2025–2026."
MONTH_LABELS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul"]


def style() -> None:
    """Define la identidad visual del portafolio."""
    plt.switch_backend("Agg")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.facecolor": BG,
            "figure.facecolor": BG,
            "savefig.facecolor": BG,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": GRID,
            "axes.axisbelow": True,
            "grid.color": GRID,
            "grid.alpha": 0.8,
            "svg.fonttype": "none",
        }
    )


def base(title: str, subtitle: str, size: tuple[int, int] = (12, 7)) -> Figure:
    """Añade encabezado estandarizado."""
    fig = plt.figure(figsize=size)
    fig.text(
        0.065,
        0.955,
        "MÉXICO EN DATOS 2026  /  POLÍTICAS DE SALUD",
        color=TEAL,
        weight="bold",
        fontsize=10,
    )
    fig.text(0.065, 0.90, title, color=NAVY, fontsize=21, weight="bold")
    fig.text(0.065, 0.855, subtitle, color=GREY, fontsize=11)
    return fig


def finish(fig: Figure, filename: str, source: str, note: str) -> None:
    """Exporta en alta resolución y en formato vectorial."""
    FIGURES.mkdir(exist_ok=True)
    fig.text(0.065, 0.068, source, color=GREY, fontsize=9)
    fig.text(0.065, 0.035, note, color=GREY, fontsize=9)
    fig.savefig(FIGURES / f"{filename}.png", dpi=200)
    fig.savefig(FIGURES / f"{filename}.svg")
    plt.close(fig)


def number(value: float, _: object = None) -> str:
    """Formato de lectura de conteos."""
    return f"{value:,.0f}"


def monthly_rate(d: dict[str, pd.DataFrame]) -> None:
    """Evolución mensual sin interpolar febrero."""
    m = d["mensual"].loc[d["mensual"]["mes_num"].le(7)]
    fig = base(
        "ISSSTE | Surtimiento completo de recetas",
        "Meses publicados de 2026 · tasa ponderada por número de recetas",
    )
    ax = fig.add_axes([0.10, 0.19, 0.83, 0.58])
    ax.plot(
        m["mes_num"],
        m["completas_pct"],
        "-o",
        color=TEAL,
        lw=2.5,
        label="Todas las filas válidas",
    )
    ax.plot(
        m["mes_num"],
        m["completas_pct_panel"],
        "--s",
        color=GREY,
        lw=1.5,
        label="Panel de claves en los seis meses",
    )
    ax.axvspan(1.6, 2.4, color=GRID, alpha=0.7)
    ax.text(2, 91.5, "Sin archivo", ha="center", color=GREY, fontsize=10)
    for row in m.dropna(subset=["completas_pct"]).itertuples():
        ax.annotate(
            f"{row.completas_pct:.2f}%",
            (row.mes_num, row.completas_pct),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
            color=TEAL,
            fontsize=10,
        )
    ax.set_xticks(range(1, 8), MONTH_LABELS)
    ax.set_ylim(90, 97.3)
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_ylabel("Recetas completas / total")
    ax.grid(axis="y")
    ax.legend(loc="upper left", frameon=False)
    finish(
        fig,
        "01_issste_surtimiento_mensual",
        ISSSTE,
        "Febrero ausente; agosto–diciembre no disponibles en la ficha. "
        "Eje vertical recortado para mostrar diferencias.",
    )


def incomplete_month(d: dict[str, pd.DataFrame]) -> None:
    """Volumen de recetas parciales y negadas por mes observado."""
    m = d["mensual"].loc[d["mensual"]["mes_num"].le(7)]
    fig = base(
        "ISSSTE | Recetas no surtidas completamente",
        "Conteos mensuales de recetas parciales y negadas · 2026",
    )
    ax = fig.add_axes([0.10, 0.19, 0.83, 0.58])
    valid = m[m["archivo_disponible"]]
    ax.bar(
        valid["mes_num"],
        valid["parciales"],
        color=GOLD,
        width=0.65,
        label="Parciales",
    )
    ax.bar(
        valid["mes_num"],
        valid["negadas"],
        bottom=valid["parciales"],
        color=RED,
        width=0.65,
        label="Negadas",
    )
    for row in valid.itertuples():
        ax.text(
            row.mes_num,
            row.incompletas + 3500,
            number(row.incompletas),
            ha="center",
            fontsize=10,
        )
    ax.axvspan(1.6, 2.4, color=GRID, alpha=0.7)
    ax.text(2, 20000, "Sin archivo", ha="center", color=GREY)
    ax.set_xticks(range(1, 8), MONTH_LABELS)
    ax.set_ylim(0, valid["incompletas"].max() * 1.15)
    ax.yaxis.set_major_formatter(FuncFormatter(number))
    ax.set_ylabel("Número de recetas")
    ax.grid(axis="y")
    ax.legend(frameon=False, ncol=2, loc="upper right")
    finish(
        fig,
        "02_issste_recetas_incompletas",
        ISSSTE,
        "Se excluyeron dos registros inconsistentes. "
        "No equivale a número de pacientes distintos.",
    )


def territory(d: dict[str, pd.DataFrame]) -> None:
    """Compara tasas y carga absoluta en agrupaciones territoriales."""
    g = d["grupos"]
    territorial = g[g["tipo_grupo"].eq("Territorial")]
    fig = base(
        "ISSSTE | Diferencias entre grupos territoriales",
        "Diez menores tasas de surtimiento y diez mayores volúmenes "
        "de recetas incompletas",
        size=(14, 8),
    )
    ax = fig.add_axes([0.15, 0.17, 0.31, 0.62])
    low = territorial.nsmallest(10, "completas_pct").sort_values(
        "completas_pct", ascending=False
    )
    bars = ax.barh(low["grupo"], low["completas_pct"], color=TEAL)
    ax.bar_label(
        bars,
        labels=[f"{v:.2f}%" for v in low["completas_pct"]],
        padding=4,
        fontsize=9,
    )
    ax.set_xlim(0, 108)
    ax.xaxis.set_major_formatter(PercentFormatter(100))
    ax.set_title("Menores tasas de surtimiento", loc="left", weight="bold")
    ax.grid(axis="x")
    ax2 = fig.add_axes([0.65, 0.17, 0.27, 0.62])
    high = territorial.nlargest(10, "incompletas").sort_values("incompletas")
    bars2 = ax2.barh(high["grupo"], high["incompletas"], color=RED)
    ax2.bar_label(
        bars2,
        labels=[number(v) for v in high["incompletas"]],
        padding=4,
        fontsize=9,
    )
    ax2.set_xlim(0, high["incompletas"].max() * 1.29)
    ax2.xaxis.set_major_formatter(FuncFormatter(number))
    ax2.set_title("Mayor volumen de incompletas", loc="left", weight="bold")
    ax2.grid(axis="x")
    finish(
        fig,
        "03_issste_grupos_territoriales",
        ISSSTE,
        "35 agrupaciones territoriales; se excluyen hospitales "
        "especializados de este ranking. Seis meses disponibles.",
    )


def distribution(d: dict[str, pd.DataFrame]) -> None:
    """Muestra distribución de tasas por unidad-mes."""
    clean = d["limpia"]
    selected = clean[clean["total"].ge(100)]
    groups = [selected[selected["mes_num"].eq(i)] for i in (1, 3, 4, 5, 6, 7)]
    positions = [1, 3, 4, 5, 6, 7]
    fig = base(
        "ISSSTE | Variabilidad entre unidades médicas",
        "Tasa de surtimiento completo por unidad-mes con ≥100 recetas",
    )
    ax = fig.add_axes([0.10, 0.19, 0.83, 0.58])
    ax.boxplot(
        [g["completas_pct"] for g in groups],
        positions=positions,
        widths=0.6,
        patch_artist=True,
        showfliers=False,
        boxprops={"facecolor": "#B1D9D8", "edgecolor": TEAL},
        medianprops={"color": NAVY, "linewidth": 2},
        whiskerprops={"color": TEAL},
        capprops={"color": TEAL},
    )
    for x, group in zip(positions, groups):
        ax.text(x, 5, f"n={len(group)}", ha="center", fontsize=9)
    ax.axvspan(1.6, 2.4, color=GRID, alpha=0.7)
    ax.text(2, 50, "Sin archivo", ha="center", color=GREY)
    ax.set_xticks(range(1, 8), MONTH_LABELS)
    ax.set_ylim(0, 102)
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_ylabel("Tasa de surtimiento completo")
    ax.grid(axis="y")
    finish(
        fig,
        "04_issste_dispersion_unidades",
        ISSSTE,
        "Cada unidad-mes tiene igual peso; cajas: p25–p75, "
        "línea: mediana. Atípicos ocultos solo para visualización.",
    )


def historical(d: dict[str, pd.DataFrame]) -> None:
    """Serie histórica IMSS, con año 2026 explícitamente parcial."""
    r = d["imss_recetas"]
    fig = base(
        "IMSS | Recetas completas y parciales",
        "2018–2025: años completos · 2026: enero–junio (parcial)",
        size=(15, 8),
    )
    for position, col, title, color in [
        ([0.10, 0.20, 0.39, 0.59], "completas_millones", "Completas", TEAL),
        ([0.57, 0.20, 0.36, 0.59], "parciales_millones", "Parciales", GOLD),
    ]:
        ax = fig.add_axes(position)
        bars = ax.bar(r["anio"], r[col], color=color, width=0.65)
        bars[-1].set_facecolor(BG)
        bars[-1].set_edgecolor(RED)
        bars[-1].set_hatch("///")
        ax.bar_label(
            bars, labels=[f"{v:g}" for v in r[col]], padding=3, fontsize=8
        )
        ax.set_ylim(0, r[col].max() * 1.18)
        ax.set_title(title, loc="left", weight="bold")
        ax.set_xticks(r["anio"], r["anio"], rotation=45)
        ax.set_ylabel("Millones de recetas")
        ax.grid(axis="y")
    finish(
        fig,
        "05_imss_recetas_historicas",
        IMSS,
        "Gráficas V.21 y V.22, p. 136. El volumen parcial de 2026 "
        "no es directamente comparable con años completos.",
    )


def specialty(d: dict[str, pd.DataFrame]) -> None:
    """Presenta los indicadores de oncológicos y ARV por separado."""
    s = d["imss_especial"]
    fig = base(
        "IMSS | Atención de medicamentos prioritarios",
        "Series mensuales publicadas · julio de 2025 a junio de 2026",
        size=(14, 8),
    )
    x = list(range(12))
    labels = [
        "Jul",
        "Ago",
        "Sep",
        "Oct",
        "Nov",
        "Dic",
        "Ene",
        "Feb",
        "Mar",
        "Abr",
        "May",
        "Jun",
    ]
    for position, col, title, color, ylim in [
        (
            [0.09, 0.20, 0.39, 0.57],
            "oncologia_claves_pct",
            "Claves oncológicas atendidas",
            TEAL,
            (90, 97),
        ),
        (
            [0.57, 0.20, 0.37, 0.57],
            "arv_recetas_pct",
            "Recetas antirretrovirales atendidas",
            RED,
            (98.8, 100),
        ),
    ]:
        ax = fig.add_axes(position)
        ax.plot(x, s[col], "-o", lw=2.1, color=color)
        ax.axvspan(5.5, 11.5, alpha=0.4, color=GRID)
        ax.annotate(
            f"{s[col].iloc[-1]:.2f}%",
            (11, s[col].iloc[-1]),
            xytext=(-5, 12),
            textcoords="offset points",
            ha="right",
            weight="bold",
        )
        ax.set_title(title, loc="left", fontsize=13, weight="bold")
        ax.set_xticks(x, labels, rotation=45)
        ax.set_ylim(*ylim)
        ax.yaxis.set_major_formatter(PercentFormatter(100))
        ax.grid(axis="y")
    finish(
        fig,
        "06_imss_oncologia_antirretrovirales",
        IMSS,
        "V.26 (p. 140) y VI.10 (p. 161). Distintos denominadores y "
        "escalas; sombreado: 2026. Ejes verticales recortados.",
    )


def supply(d: dict[str, pd.DataFrame]) -> None:
    """Separa adjudicación de insumos y desempeño logístico."""
    p = d["imss_adjudicacion"]
    logistica = d["imss_logistica"]
    fig = base(
        "IMSS | Adjudicación y distribución logística",
        "Indicadores de etapas distintas de la cadena de suministro",
        size=(14, 8),
    )
    a = fig.add_axes([0.09, 0.22, 0.39, 0.54])
    idx = list(range(len(p)))
    for offset, col, color, label in [
        (-0.19, "claves_adjudicadas_pct", TEAL, "Claves"),
        (0.19, "piezas_adjudicadas_pct", GOLD, "Piezas"),
    ]:
        bars = a.bar(
            [i + offset for i in idx],
            p[col],
            width=0.36,
            color=color,
            label=label,
        )
        a.bar_label(
            bars,
            labels=[f"{v:.2f}%" for v in p[col]],
            fontsize=9,
            padding=3,
        )
    a.set_xticks(idx, ["Medicamentos", "Material de\ncuración"])
    a.set_ylim(0, 120)
    a.yaxis.set_major_formatter(PercentFormatter(100))
    a.set_title("Adjudicado / solicitado", loc="left", weight="bold")
    a.grid(axis="y")
    a.legend(frameon=False, loc="upper left", ncol=2)
    b = fig.add_axes([0.58, 0.22, 0.34, 0.54])
    bars = b.bar(
        ["Jul–dic 2025", "Ene–jun 2026"],
        logistica["razon_entregadas_pct"],
        color=[GREY, TEAL],
        width=0.52,
    )
    b.bar_label(
        bars,
        labels=[f"{v:.2f}%" for v in logistica["razon_entregadas_pct"]],
        padding=4,
        fontsize=11,
    )
    b.set_ylim(0, 115)
    b.yaxis.set_major_formatter(PercentFormatter(100))
    b.set_title("Entregado / recibido · Birmex", loc="left", weight="bold")
    b.grid(axis="y")
    finish(
        fig,
        "07_imss_adjudicacion_logistica",
        IMSS,
        "Cuadros V.10 y V.11, pp. 138 y 140. Adjudicación y entrega "
        "logística no equivalen a surtimiento de recetas.",
    )


def make_all(data: dict[str, pd.DataFrame]) -> None:
    """Genera todas las visualizaciones del proyecto."""
    style()
    for function in (
        monthly_rate,
        incomplete_month,
        territory,
        distribution,
        historical,
        specialty,
        supply,
    ):
        function(data)
