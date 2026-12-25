"""México en datos 2026 · VIH. Análisis descriptivo a junio de 2026."""

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, PercentFormatter

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
FIG = ROOT / "figures"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

NAVY = "#18384A"
TEAL = "#187C80"
RED = "#B34250"
GOLD = "#D49637"
GREY = "#7A8790"
INK = "#243746"
BG = "#F8FAFB"
GRID = "#D9E2E7"
SOURCE = (
    "Fuente: Secretaría de Salud / DGE, Informe histórico VIH, "
    "2.º trimestre 2026"
)
STAGES = [f"estadio_{i}" for i in range(1, 5)]
FILES = {
    "national": "diagnosticos_nacionales.csv",
    "sex": "entidades_sexo_2026.csv",
    "rates": "entidades_tasa_2026.csv",
    "stage": "entidades_estadio_2026.csv",
    "youth": "jovenes_15_24.csv",
    "mortality": "mortalidad.csv",
    "q2": "cortes_segundo_trimestre.csv",
    "top5": "tasas_top5_tabla13.csv",
}


def load_data(raw: Path = RAW) -> dict[str, pd.DataFrame]:
    """Lee las tablas CSV congeladas de la edición consultada."""
    return {key: pd.read_csv(Path(raw) / name) for key, name in FILES.items()}


def check(condition: bool, message: str) -> None:
    """Rechaza una conciliación que no se cumple."""
    if not condition:
        raise ValueError(message)


def validate_data(data: dict[str, pd.DataFrame]) -> None:
    """Valida la concordancia con la edición documentada."""
    n, s, r, c, y, m, q, t = (data[k] for k in FILES)
    for key, df in data.items():
        check(not df.isna().any().any(), f"Valores ausentes: {key}")
        check(not df.duplicated().any(), f"Filas duplicadas: {key}")
        number = df.select_dtypes(include="number")
        check((number >= 0).all().all(), f"Valores negativos: {key}")
    for df in (s, r, c):
        check(
            len(df) == 32 and df.entidad.is_unique,
            "Se esperaban 32 entidades únicas.",
        )
        check(
            set(df.entidad) == set(r.entidad),
            "Catálogos estatales inconsistentes.",
        )
    check(
        n.anio.is_unique and list(n.anio) == list(range(2015, 2027)),
        "Serie nacional incompleta.",
    )
    check(
        n.periodo.eq("anual").sum() == 11 and n.iloc[-1].periodo == "junio",
        "Etiquetas del corte temporal inconsistentes.",
    )
    check(
        y.anio.is_unique and set(y.anio) == set(n.anio),
        "Serie juvenil incompleta.",
    )
    check(
        m.anio.is_unique and list(m.anio) == list(range(2015, 2026)),
        "Serie de mortalidad incompleta.",
    )
    check(
        m.iloc[-1].estatus == "preliminar",
        "Falta etiqueta preliminar de 2025.",
    )
    check(
        (c[STAGES].sum(axis=1) == c.total_publicado).all(),
        "Estadios no suman el total estatal.",
    )
    check(
        (y.hombres + y.mujeres == y.total).all(),
        "Sexo no suma total de jóvenes.",
    )
    merged = r.merge(s, on="entidad", validate="one_to_one").merge(
        c, on="entidad", validate="one_to_one"
    )
    check(
        (merged.hombres + merged.mujeres == merged.diagnosticos).all(),
        "Sexo no suma total estatal.",
    )
    check(
        (merged.total_publicado == merged.diagnosticos).all(),
        "Estadios no coinciden con tabla 5.",
    )
    total = int(n.loc[n.anio == 2026, "diagnosticos"].iloc[0])
    check(
        int(merged.diagnosticos.sum()) == total == 9539,
        "Total nacional 2026 no coincide con edición de referencia.",
    )
    check(
        int(n.diagnosticos.sum()) == 188510,
        "Total histórico distinto del publicado.",
    )
    check(
        [int(merged.hombres.sum()), int(merged.mujeres.sum())] == [8123, 1416],
        "Totales por sexo no coinciden.",
    )
    check(
        merged[STAGES].sum().tolist() == [4785, 1325, 2194, 1235],
        "Totales por estadio no coinciden.",
    )
    check(
        (
            y.merge(n, on="anio").total <= y.merge(n, on="anio").diagnosticos
        ).all(),
        "Jóvenes exceden casos.",
    )
    check(
        q.anio.tolist() == [2025, 2026]
        and q.diagnosticos.tolist() == [9046, total],
        "Cortes trimestrales inconsistentes.",
    )
    check(
        set(t.entidad) == set(r.nlargest(5, "tasa_publicada_100mil").entidad),
        "Top 5 de tasas no coincide.",
    )
    # Tabla 5 (un decimal) frente a tabla 13 (dos); tolerancia de redondeo.
    compare = t.merge(r, on="entidad", suffixes=("_precisa", "_redondeada"))
    check(
        (
            abs(
                compare.tasa_publicada_100mil_precisa
                - compare.tasa_publicada_100mil_redondeada
            )
            <= 0.051
        ).all(),
        "Tasas inconsistentes entre tablas 5 y 13.",
    )


def derive(data: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Calcula indicadores sin extrapolar los datos de 2026."""
    validate_data(data)
    n = data["national"].copy()
    n["variacion_anual_pct"] = n.diagnosticos.pct_change() * 100
    n.loc[n.periodo != "anual", "variacion_anual_pct"] = float("nan")
    states = data["rates"].merge(
        data["sex"], on="entidad", validate="one_to_one"
    )
    states = states.merge(data["stage"], on="entidad", validate="one_to_one")
    states = states.rename(columns={"entidad": "entidad_fuente"})
    states["entidad"] = states.entidad_fuente.replace(
        {"México": "Estado de México"}
    )
    total = int(states.diagnosticos.sum())
    states["participacion_nacional_pct"] = states.diagnosticos / total * 100
    states["hombres_pct"] = states.hombres / states.diagnosticos * 100
    states["mujeres_pct"] = states.mujeres / states.diagnosticos * 100
    for col in STAGES:
        states[col + "_pct"] = states[col] / states.diagnosticos * 100
    states["estadios_3_4_pct"] = (
        (states.estadio_3 + states.estadio_4) / states.diagnosticos * 100
    )
    states["orden_tasa"] = states.tasa_publicada_100mil.rank(
        ascending=False, method="min"
    ).astype(int)
    states["orden_diagnosticos"] = states.diagnosticos.rank(
        ascending=False, method="min"
    ).astype(int)
    y = data["youth"].merge(
        n[["anio", "diagnosticos", "periodo"]],
        on="anio",
        validate="one_to_one",
    )
    y["participacion_pct"] = y.total / y.diagnosticos * 100
    y["hombres_pct"] = y.hombres / y.total * 100
    sex = pd.DataFrame(
        {
            "sexo_registrado": ["Hombres", "Mujeres"],
            "diagnosticos": [states.hombres.sum(), states.mujeres.sum()],
        }
    )
    sex["porcentaje"] = 100 * sex.diagnosticos / total
    stage = pd.DataFrame(
        {
            "estadio": [1, 2, 3, 4],
            "diagnosticos": [states[col].sum() for col in STAGES],
        }
    )
    stage["porcentaje"] = 100 * stage.diagnosticos / total
    q = data["q2"]
    a, b = map(int, q.diagnosticos)
    latest_y = y.loc[y.anio == 2026].iloc[0]
    m = data["mortality"]
    summary = {
        "edicion": "Segundo trimestre 2026",
        "corte_2026": "junio de 2026",
        "diagnosticos_2026_parcial": total,
        "diagnosticos_2025_anual_revision_2026": int(
            n.loc[n.anio == 2025, "diagnosticos"].iloc[0]
        ),
        "diagnosticos_corte_2t_2025": a,
        "diferencia_cortes_2t": b - a,
        "diferencia_cortes_2t_pct": round((b / a - 1) * 100, 2),
        "nota_comparacion": (
            "Cortes no idénticos: 14 julio 2025 y junio 2026. "
            "No es variación anual ni semestral estricta."
        ),
        "hombres": int(sex.iloc[0].diagnosticos),
        "mujeres": int(sex.iloc[1].diagnosticos),
        "hombres_pct": round(float(sex.iloc[0].porcentaje), 2),
        "jovenes_15_24": int(latest_y.total),
        "jovenes_15_24_pct": round(float(latest_y.participacion_pct), 2),
        "estadios_3_4": int(states.estadio_3.sum() + states.estadio_4.sum()),
        "estadios_3_4_pct": round(
            float(stage.loc[stage.estadio >= 3, "porcentaje"].sum()), 2
        ),
        "entidad_mayor_numero": states.nlargest(1, "diagnosticos")
        .iloc[0]
        .entidad,
        "entidad_mayor_tasa": states.nlargest(1, "tasa_publicada_100mil")
        .iloc[0]
        .entidad,
        "tasa_nacional_publicada_100mil": 7.2,  # Tabla 5, total DGE.
        "defunciones_2025_preliminares": int(m.iloc[-1].defunciones),
        "tasa_mortalidad_2025_preliminar": float(m.iloc[-1].tasa_100mil),
    }
    return {
        "national": n,
        "states": states,
        "youth": y,
        "sex": sex,
        "stage": stage,
        "mortality": m.copy(),
        "q2": q.copy(),
        "summary": summary,
    }


def set_style() -> None:
    """Aplica la paleta y tipografía de la serie."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "text.color": INK,
            "axes.edgecolor": GRID,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.facecolor": BG,
            "figure.facecolor": BG,
            "axes.titleweight": "bold",
            "grid.color": GRID,
            "grid.alpha": 0.7,
            "axes.axisbelow": True,
            "savefig.facecolor": BG,
            "svg.fonttype": "none",
        }
    )


def fmt_num(x: float, _: float | None = None) -> str:
    return f"{x:,.0f}"


def base_figure(
    title: str, subtitle: str, size: tuple[int, int] = (12, 7)
) -> Figure:
    fig = plt.figure(figsize=size)
    fig.text(
        0.065,
        0.955,
        "MÉXICO EN DATOS 2026   /   SALUD PÚBLICA",
        fontsize=10,
        weight="bold",
        color=TEAL,
    )
    fig.text(0.065, 0.902, title, fontsize=21, weight="bold", color=NAVY)
    fig.text(0.065, 0.855, subtitle, fontsize=11, color=GREY)
    return fig


def finish(
    fig: Figure, filename: str, note: str, source: str = SOURCE
) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    fig.text(0.065, 0.068, source, fontsize=9, color=GREY)
    fig.text(0.065, 0.036, note, fontsize=9, color=GREY)
    fig.savefig(FIG / (filename + ".png"), dpi=200)
    fig.savefig(FIG / (filename + ".svg"))
    plt.close(fig)


def chart_trend(d: dict[str, Any]) -> None:
    n = d["national"]
    fig = base_figure(
        "Diagnósticos de VIH en México",
        "2015–2025: años completos | 2026: corte a junio",
    )
    ax = fig.add_axes([0.085, 0.18, 0.85, 0.60])
    annual = n[n.periodo == "anual"]
    partial = n[n.periodo != "anual"]
    ax.bar(
        annual.anio,
        annual.diagnosticos,
        color=TEAL,
        width=0.72,
        label="Año completo",
    )
    ax.bar(
        partial.anio,
        partial.diagnosticos,
        color="none",
        edgecolor=RED,
        hatch="///",
        width=0.72,
        linewidth=1.5,
        label="2026 parcial",
    )
    for row in n.itertuples():
        ax.text(
            row.anio,
            row.diagnosticos + 330,
            fmt_num(row.diagnosticos),
            ha="center",
            fontsize=8.5,
            color=INK,
        )
    ax.set_xticks(n.anio)
    ax.set_xticklabels(n.anio, rotation=45, ha="right")
    ax.set_ylim(0, n.diagnosticos.max() * 1.18)
    ax.yaxis.set_major_formatter(FuncFormatter(fmt_num))
    ax.set_ylabel("Casos diagnosticados y notificados")
    ax.grid(axis="y")
    ax.legend(loc="upper left", frameon=False, ncol=2)
    finish(
        fig,
        "01_evolucion_diagnosticos",
        "Tabla 1 (p. 5). 2026 no es directamente comparable con los "
        "años completos; cifras sujetas a revisión.",
    )


def chart_cuts(d: dict[str, Any]) -> None:
    q = d["q2"]
    summary = d["summary"]
    fig = base_figure(
        "Registros parciales: dos ediciones del 2.º trimestre",
        "Los cortes reportados no tienen la misma fecha exacta.",
    )
    ax = fig.add_axes([0.13, 0.24, 0.70, 0.52])
    values = q.diagnosticos.tolist()
    labels = ["2025\n14 jul.", "2026\njunio"]
    bars = ax.bar(labels, values, color=[GREY, TEAL], width=0.52)
    ax.bar_label(
        bars,
        labels=[fmt_num(v) for v in values],
        padding=7,
        fontsize=14,
        weight="bold",
    )
    ax.set_ylim(0, max(values) * 1.24)
    ax.yaxis.set_major_formatter(FuncFormatter(fmt_num))
    ax.set_ylabel("Diagnósticos notificados")
    ax.grid(axis="y")
    fig.text(
        0.69,
        0.79,
        f"+{summary['diferencia_cortes_2t_pct']:.2f}% entre cortes",
        ha="right",
        fontsize=12,
        weight="bold",
        color=TEAL,
    )
    finish(
        fig,
        "02_comparacion_cortes",
        "Diferencia descriptiva; no representa crecimiento semestral "
        "exacto ni cambio anual.",
        "Fuente: DGE, informes históricos VIH 2.º trimestre 2025 y "
        "2026, tabla 1 (p. 5).",
    )


def chart_territory(d: dict[str, Any]) -> None:
    s = d["states"]
    fig = base_figure(
        "Dos perspectivas de la distribución territorial",
        "Diez entidades con más diagnósticos y diez con mayor tasa "
        "publicada | junio de 2026",
        size=(14, 8),
    )
    ax1 = fig.add_axes([0.15, 0.16, 0.31, 0.62])
    ax2 = fig.add_axes([0.65, 0.16, 0.29, 0.62])
    for ax, col, title, color, fmt in [
        (
            ax1,
            "diagnosticos",
            "Número de diagnósticos",
            TEAL,
            lambda v: f"{v:,.0f}",
        ),
        (
            ax2,
            "tasa_publicada_100mil",
            "Por cada 100 mil habitantes",
            RED,
            lambda v: f"{v:.1f}",
        ),
    ]:
        top = s.nlargest(10, col).sort_values(col)
        bars = ax.barh(top.entidad, top[col], color=color, height=0.7)
        ax.bar_label(
            bars, labels=[fmt(v) for v in top[col]], padding=4, fontsize=10
        )
        ax.set_xlim(0, top[col].max() * 1.23)
        ax.set_title(title, loc="left", fontsize=13, pad=12, color=NAVY)
        ax.grid(axis="x")
        ax.tick_params(axis="y", length=0)
        ax.xaxis.set_major_formatter(FuncFormatter(fmt_num))
    finish(
        fig,
        "03_distribucion_territorial",
        "Tabla 5 (p. 8). Tasas de diagnóstico notificadas, no "
        "incidencia real de nuevas infecciones. Tasas a un decimal.",
    )


def chart_all_states(d: dict[str, Any]) -> None:
    s = d["states"].sort_values("tasa_publicada_100mil")
    fig = base_figure(
        "Tasas de diagnóstico en las 32 entidades",
        "Casos notificados por cada 100 mil habitantes | junio de 2026",
        size=(11, 12),
    )
    ax = fig.add_axes([0.24, 0.13, 0.68, 0.67])
    bars = ax.barh(
        s.entidad,
        s.tasa_publicada_100mil,
        color=[
            RED if v > d["summary"]["tasa_nacional_publicada_100mil"] else TEAL
            for v in s.tasa_publicada_100mil
        ],
        height=0.7,
    )
    ax.bar_label(
        bars,
        labels=[f"{v:.1f}" for v in s.tasa_publicada_100mil],
        padding=3,
        fontsize=8,
    )
    ax.axvline(
        d["summary"]["tasa_nacional_publicada_100mil"],
        color=GOLD,
        lw=2,
        ls="--",
        label="Tasa nacional publicada: 7.2",
    )
    ax.set_xlim(0, s.tasa_publicada_100mil.max() * 1.2)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.grid(axis="x")
    ax.tick_params(axis="y", length=0, labelsize=9)
    finish(
        fig,
        "04_tasas_32_entidades",
        "Tabla 5 (p. 8). Rojo: por encima de la tasa nacional "
        "publicada. No se anualizan ni se recalculan las tasas.",
    )


def chart_sex_youth(d: dict[str, Any]) -> None:
    sex = d["sex"]
    y = d["youth"]
    fig = base_figure(
        "Sexo registrado y participación de jóvenes",
        "Diagnósticos notificados; corte a junio de 2026 para el año en curso",
        size=(13, 7),
    )
    ax = fig.add_axes([0.075, 0.22, 0.34, 0.56])
    bars = ax.bar(
        sex.sexo_registrado, sex.porcentaje, color=[TEAL, GREY], width=0.6
    )
    ax.bar_label(
        bars,
        labels=[
            f"{p:.1f}%\n({v:,})"
            for p, v in zip(sex.porcentaje, sex.diagnosticos)
        ],
        padding=5,
        fontsize=11,
    )
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_title(
        "Distribución por sexo · 2026 parcial", fontsize=12, pad=12, color=NAVY
    )
    ax.grid(axis="y")
    ax2 = fig.add_axes([0.51, 0.22, 0.42, 0.56])
    annual = y[y.periodo == "anual"]
    partial = y[y.periodo != "anual"]
    ax2.plot(
        annual.anio, annual.participacion_pct, marker="o", color=TEAL, lw=2
    )
    ax2.scatter(
        partial.anio,
        partial.participacion_pct,
        s=90,
        facecolor=BG,
        edgecolor=RED,
        lw=2,
        label="2026 parcial",
    )
    ax2.set_title(
        "Participación de jóvenes de 15–24 años",
        fontsize=12,
        pad=12,
        color=NAVY,
    )
    ax2.set_xticks([2015, 2017, 2019, 2021, 2023, 2025, 2026])
    ax2.tick_params(axis="x", rotation=45)
    ax2.set_ylim(0, 30)
    ax2.yaxis.set_major_formatter(PercentFormatter(100))
    ax2.grid(axis="y")
    ax2.legend(frameon=False, loc="lower left", fontsize=9)
    finish(
        fig,
        "05_sexo_y_juventud",
        "Tablas 1, 4 y 10 (pp. 5, 7 y 10). Sexo según registro "
        "oficial; no equivale a identidad de género.",
    )


def chart_stages(d: dict[str, Any]) -> None:
    x = d["stage"]
    fig = base_figure(
        "Distribución de diagnósticos por estadio clínico",
        "México | junio de 2026 | n = "
        + fmt_num(d["summary"]["diagnosticos_2026_parcial"]),
    )
    ax = fig.add_axes([0.13, 0.22, 0.72, 0.55])
    bars = ax.bar(
        [f"Estadio {i}" for i in x.estadio],
        x.porcentaje,
        color=[TEAL, "#6FA9A5", GOLD, RED],
        width=0.64,
    )
    ax.bar_label(
        bars,
        labels=[
            f"{p:.1f}%\n({v:,})" for p, v in zip(x.porcentaje, x.diagnosticos)
        ],
        padding=6,
        fontsize=12,
    )
    ax.set_ylim(0, 60)
    ax.set_ylabel("Proporción de diagnósticos")
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.grid(axis="y")
    finish(
        fig,
        "06_estadios_clinicos",
        "Tabla 11 (p. 11). Clasificación clínica del informe; no "
        "inferir momento de infección ni retraso diagnóstico individual.",
    )


def chart_mortality(d: dict[str, Any]) -> None:
    m = d["mortality"]
    fig = base_figure(
        "Mortalidad por VIH en México",
        "Defunciones y tasas de mortalidad | 2015–2025; 2025 preliminar",
        size=(13, 7),
    )
    for position, col, title, color in [
        (
            [0.09, 0.23, 0.39, 0.54],
            "defunciones",
            "Número de defunciones",
            TEAL,
        ),
        (
            [0.56, 0.23, 0.37, 0.54],
            "tasa_100mil",
            "Defunciones por cada 100 mil habitantes",
            RED,
        ),
    ]:
        ax = fig.add_axes(position)
        complete = m[m.estatus != "preliminar"]
        preliminary = m[m.estatus == "preliminar"]
        ax.plot(complete.anio, complete[col], color=color, lw=2.3, marker="o")
        ax.plot(
            m.anio.iloc[-2:], m[col].iloc[-2:], color=GREY, ls="--", lw=1.7
        )
        ax.scatter(
            preliminary.anio,
            preliminary[col],
            facecolor=BG,
            edgecolor=color,
            lw=2,
            s=80,
            zorder=5,
        )
        ax.set_title(title, loc="left", fontsize=12, color=NAVY, pad=11)
        ax.set_xticks([2015, 2017, 2019, 2021, 2023, 2025])
        ax.tick_params(axis="x", rotation=45)
        ax.set_ylim(0, m[col].max() * 1.18)
        ax.grid(axis="y")
        val = m[col].iloc[-1]
        ax.annotate(
            (f"{val:,.0f}" if col == "defunciones" else f"{val:.2f}") + "*",
            (2025, val),
            xytext=(-13, 14),
            textcoords="offset points",
            ha="right",
            color=color,
            weight="bold",
        )
    finish(
        fig,
        "07_mortalidad",
        "Tabla 12 (p. 12). *2025 preliminar. No se incluye mortalidad "
        "2026: no disponible en la fuente seleccionada.",
        "Fuente: INEGI, cifras reproducidas por la DGE, Informe "
        "histórico VIH 2.º trimestre 2026.",
    )


def export(d: dict[str, Any]) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    for key, file in [
        ("national", "serie_nacional.csv"),
        ("states", "indicadores_entidades_2026.csv"),
        ("youth", "indicadores_jovenes.csv"),
        ("sex", "distribucion_sexo_2026.csv"),
        ("stage", "distribucion_estadios_2026.csv"),
        ("mortality", "mortalidad.csv"),
    ]:
        df = d[key]
        if key == "states":
            df = df.sort_values(["orden_tasa", "entidad"])
        df.to_csv(PROCESSED / file, index=False, float_format="%.4f")
    (RESULTS / "indicadores.json").write_text(
        json.dumps(d["summary"], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def run() -> dict[str, Any]:
    """Valida, calcula y exporta los resultados de la edición."""
    data = load_data()
    derived = derive(data)
    set_style()
    for chart in (
        chart_trend,
        chart_cuts,
        chart_territory,
        chart_all_states,
        chart_sex_youth,
        chart_stages,
        chart_mortality,
    ):
        chart(derived)
    export(derived)
    return derived


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Valida la entrada sin generar resultados.",
    )
    args = parser.parse_args()
    if args.validate_only:
        validate_data(load_data())
        print("Validación satisfactoria.")
    else:
        results = run()
        print(json.dumps(results["summary"], ensure_ascii=False, indent=2))
        print(f"Gráficas: {FIG}\nTablas: {PROCESSED}\nIndicadores: {RESULTS}")
