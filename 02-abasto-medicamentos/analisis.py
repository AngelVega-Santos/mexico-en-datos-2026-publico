"""Analiza el surtimiento de recetas y las etapas del abasto institucional."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
MONTHS = [1, 3, 4, 5, 6, 7]
COUNT_COLUMNS = [
    "completas",
    "parciales",
    "negadas",
    "total",
]
RENAME = {
    "unidade_medica": "unidad_medica",
    "numero_recetas_surtidas": "completas",
    "numero_recetas_parciales": "parciales",
    "numero_recetas_negadas": "negadas",
    "total_recetas": "total",
    "porcentaje_recetas_surtidas": "pct_completas_fuente",
    "porcentaje_recetas_parciales": "pct_parciales_fuente",
    "porcentaje_recetas_negadas": "pct_negadas_fuente",
}
TERRITORIAL_NAMES = {
    "mexico": "Estado de México",
    "queretaro": "Querétaro",
    "san luis potosi": "San Luis Potosí",
}


def require(condition: bool, message: str) -> None:
    """Detiene el análisis si se detecta una inconsistencia no resuelta."""
    if not condition:
        raise ValueError(message)


def normalized(value: str) -> str:
    """Normaliza mayúsculas, acentos, puntuación y espacios de etiquetas."""
    value = unicodedata.normalize("NFKD", value.lower())
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def add_rates(frame: pd.DataFrame) -> pd.DataFrame:
    """Calcula tasas ponderadas a partir de conteos, no de porcentajes."""
    frame = frame.copy()
    denom = frame["total"].replace(0, float("nan"))
    for name in COUNT_COLUMNS[:3]:
        frame[f"{name}_pct"] = frame[name] / denom * 100
    frame["incompletas"] = frame["parciales"] + frame["negadas"]
    frame["incompletas_pct"] = frame["incompletas"] / denom * 100
    return frame


def read_issste(raw: Path = RAW) -> pd.DataFrame:
    """Lee seis CSV originales verificando sus hashes y su esquema."""
    manifest = pd.read_csv(raw / "manifest_issste.csv")
    require(
        manifest["mes_num"].tolist() == MONTHS,
        "El manifiesto no contiene los seis meses esperados.",
    )
    frames = []
    for row in manifest.itertuples(index=False):
        path = raw / row.archivo
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        require(digest == row.sha256, f"Hash incorrecto: {path.name}")
        df = pd.read_csv(path, encoding="utf-8-sig", dtype=str)
        df = df.rename(columns=RENAME)
        required = {
            "anio",
            "mes",
            "unidad_medica",
            "clave_presupuestal",
            "delegacion",
            *COUNT_COLUMNS,
        }
        require(required.issubset(df.columns), f"Esquema: {path.name}")
        require(
            df[list(required)].notna().all().all(),
            f"Valores ausentes: {path.name}",
        )
        require(
            df["anio"].eq("2026").all(),
            f"Archivo de otro año: {path.name}",
        )
        require(
            df["mes"].str.lower().str.strip().eq(row.mes).all(),
            f"Mes inconsistente: {path.name}",
        )
        df["mes_num"] = row.mes_num
        df["archivo"] = row.archivo
        df["clave_presupuestal"] = df["clave_presupuestal"].str.strip()
        for col in COUNT_COLUMNS:
            vals = pd.to_numeric(df[col], errors="raise")
            valid = vals.notna() & vals.ge(0) & vals.mod(1).eq(0)
            require(valid.all(), f"Conteo inválido: {path.name}: {col}")
            df[col] = vals.astype("int64")
        require(
            not df["clave_presupuestal"].duplicated().any(),
            f"Clave duplicada dentro del mes: {path.name}",
        )
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def clean_issste(
    raw: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Excluye filas incoherentes sin corregir sus conteos por conjetura."""
    data = raw.copy()
    data["suma_categorias"] = data[COUNT_COLUMNS[:3]].sum(axis=1)
    data["diferencia_total"] = data["suma_categorias"] - data["total"]
    valid = data["diferencia_total"].eq(0) & data["total"].gt(0)
    audit = data.loc[~valid].copy()
    audit["motivo"] = "Suma de categorías distinta del total o total cero"
    data = data.loc[valid].copy()
    data["grupo_id"] = data["delegacion"].map(normalized)
    labels = (
        data.drop_duplicates("grupo_id")
        .set_index("grupo_id")["delegacion"]
        .to_dict()
    )
    labels.update(TERRITORIAL_NAMES)
    data["grupo"] = data["grupo_id"].map(labels)
    hospital = data["grupo_id"].str.startswith(("h r ", "c m n ", "hae "))
    data["tipo_grupo"] = hospital.map(
        {True: "Hospital especializado", False: "Territorial"}
    )
    require(
        data.groupby("mes_num")["grupo_id"].nunique().eq(52).all(),
        "El catálogo de grupos difiere de la edición congelada.",
    )
    return add_rates(data), audit


def aggregate(data: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Agrupa por las claves indicadas y recalcula las proporciones."""
    totals = data.groupby(keys, as_index=False)[COUNT_COLUMNS].sum()
    return add_rates(totals)


def analyze_issste(
    raw: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Agrega registros válidos y estima sensibilidad a filas excluidas."""
    clean, audit = clean_issste(raw)
    monthly = aggregate(clean, ["mes_num"])
    coverage = raw.groupby("mes_num").size().rename("filas_originales")
    coverage = coverage.to_frame()
    coverage["filas_validas"] = clean.groupby("mes_num").size()
    coverage["filas_excluidas"] = (
        coverage["filas_originales"] - coverage["filas_validas"]
    )
    monthly = monthly.merge(coverage, on="mes_num")
    # Panel de claves presupuestales presentes y válidas en los seis meses.
    counts = clean.groupby("clave_presupuestal")["mes_num"].nunique()
    balanced_keys = counts[counts.eq(len(MONTHS))].index
    panel = clean[clean["clave_presupuestal"].isin(balanced_keys)]
    panel = aggregate(panel, ["mes_num"]).rename(
        columns={"completas_pct": "completas_pct_panel"}
    )
    monthly = monthly.merge(
        panel[["mes_num", "completas_pct_panel"]], on="mes_num"
    )
    # Meses sin archivo: se representan como ausentes, nunca como ceros.
    calendar = pd.DataFrame({"mes_num": list(range(1, 13))})
    monthly = calendar.merge(monthly, on="mes_num", how="left")
    monthly["archivo_disponible"] = monthly["mes_num"].isin(MONTHS)
    groups = aggregate(clean, ["grupo_id", "grupo", "tipo_grupo"])
    groups["participacion_incompletas_pct"] = (
        groups["incompletas"] / groups["incompletas"].sum() * 100
    )
    group_month = aggregate(
        clean, ["mes_num", "grupo_id", "grupo", "tipo_grupo"]
    )
    overall = aggregate(clean.assign(periodo="seis meses"), ["periodo"])

    # Sensibilidad: mantener categorías o excluir las dos filas.
    # No se afirma que el denominador reconstruido sea el verdadero.
    sensitivity_raw = raw[COUNT_COLUMNS[:3]].sum()
    sensitivity_total = sensitivity_raw.sum()
    sensitivity = pd.DataFrame(
        [
            {
                "criterio": "Excluir filas inconsistentes (principal)",
                "total": int(overall.iloc[0]["total"]),
                "completas_pct": float(overall.iloc[0]["completas_pct"]),
            },
            {
                "criterio": "Sumar categorías sin excluir filas",
                "total": int(sensitivity_total),
                "completas_pct": float(
                    sensitivity_raw["completas"] / sensitivity_total * 100
                ),
            },
        ]
    )
    return {
        "limpia": clean,
        "auditoria": audit,
        "mensual": monthly,
        "grupos": groups,
        "grupos_mensual": group_month,
        "global": overall,
        "sensibilidad": sensitivity,
        "panel": panel,
    }


def analyze_imss(raw: Path = RAW) -> dict[str, pd.DataFrame]:
    """Procesa agregados del informe IMSS, sin fusionarlos con ISSSTE."""
    source = raw / "imss"
    recipes = pd.read_csv(source / "recetas_2018_2026.csv")
    require(
        recipes["anio"].tolist() == list(range(2018, 2027)),
        "Serie IMSS incompleta.",
    )
    require(
        recipes["periodo"].iloc[-1] == "enero-junio",
        "2026 debe conservarse como periodo parcial.",
    )
    # Esta razón usa únicamente categorías visibles, no el denominador
    # institucional. Se conserva separada de la tasa oficial publicada.
    recipes["razon_entre_categorias_visibles_pct"] = (
        recipes["completas_millones"]
        / (recipes["completas_millones"] + recipes["parciales_millones"])
        * 100
    )
    recipes["diferencia_fuente_pp"] = (
        recipes["razon_entre_categorias_visibles_pct"]
        - recipes["surtimiento_publicado_pct"]
    )
    special = pd.read_csv(source / "oncologia_arv_mensual.csv")
    require(len(special) == 12, "Serie especial incompleta.")
    logistics = pd.read_csv(source / "logistica.csv")
    require(
        logistics["entregadas"].le(logistics["recibidas"]).all(),
        "Entrega mayor a recepción.",
    )
    logistics["pendientes_balance"] = (
        logistics["recibidas"] - logistics["entregadas"]
    )
    logistics["razon_entregadas_pct"] = (
        logistics["entregadas"] / logistics["recibidas"] * 100
    )
    procurement = pd.read_csv(source / "adjudicacion.csv")
    for item in ("claves", "piezas"):
        numerator = procurement[f"{item}_adjudicadas"]
        denominator = procurement[f"{item}_solicitadas"]
        require(numerator.le(denominator).all(), "Adjudicación inválida.")
        procurement[f"{item}_adjudicadas_pct"] = numerator / denominator * 100
    return {
        "imss_recetas": recipes,
        "imss_especial": special,
        "imss_logistica": logistics,
        "imss_adjudicacion": procurement,
    }


def summarize(
    data: dict[str, pd.DataFrame],
) -> dict[str, object]:
    """Genera el conjunto de indicadores que acompaña las figuras."""
    row = data["global"].iloc[0]
    monthly = data["mensual"].set_index("mes_num")
    groups = data["grupos"]
    territorial = groups[groups["tipo_grupo"].eq("Territorial")]
    lowest = territorial.nsmallest(1, "completas_pct").iloc[0]
    highest = territorial.nlargest(1, "completas_pct").iloc[0]
    recipes = data["imss_recetas"]
    imss = recipes.set_index("anio").loc[2026]
    special = data["imss_especial"]
    logistics = data["imss_logistica"].iloc[-1]
    meds = data["imss_adjudicacion"].iloc[0]
    return {
        "issste_meses_observados": MONTHS,
        "issste_filas_validas": len(data["limpia"]),
        "issste_filas_excluidas": len(data["auditoria"]),
        "issste_unidades_claves_distintas": int(
            data["limpia"]["clave_presupuestal"].nunique()
        ),
        "issste_panel_seis_meses_claves": int(
            data["limpia"]
            .groupby("clave_presupuestal")["mes_num"]
            .nunique()
            .eq(len(MONTHS))
            .sum()
        ),
        "issste_total_recetas": int(row["total"]),
        "issste_completas": int(row["completas"]),
        "issste_parciales": int(row["parciales"]),
        "issste_negadas": int(row["negadas"]),
        "issste_incompletas": int(row["incompletas"]),
        "issste_completas_pct": round(float(row["completas_pct"]), 4),
        "issste_parciales_pct": round(float(row["parciales_pct"]), 4),
        "issste_negadas_pct": round(float(row["negadas_pct"]), 4),
        "issste_enero_pct": round(float(monthly.loc[1, "completas_pct"]), 4),
        "issste_julio_pct": round(float(monthly.loc[7, "completas_pct"]), 4),
        "issste_enero_julio_pp": round(
            float(
                monthly.loc[7, "completas_pct"]
                - monthly.loc[1, "completas_pct"]
            ),
            4,
        ),
        "issste_grupos_territoriales": len(territorial),
        "issste_menor_tasa_grupo": lowest["grupo"],
        "issste_menor_tasa_pct": round(float(lowest["completas_pct"]), 4),
        "issste_mayor_tasa_grupo": highest["grupo"],
        "issste_mayor_tasa_pct": round(float(highest["completas_pct"]), 4),
        "imss_recetas_completas_millones_2026_1s": float(
            imss["completas_millones"]
        ),
        "imss_recetas_parciales_millones_2026_1s": float(
            imss["parciales_millones"]
        ),
        "imss_surtimiento_publicado_pct_2026_1s": float(
            imss["surtimiento_publicado_pct"]
        ),
        "imss_razon_categorias_visibles_pct": round(
            float(imss["razon_entre_categorias_visibles_pct"]), 4
        ),
        "imss_diferencia_fuente_pp": round(
            float(imss["diferencia_fuente_pp"]), 4
        ),
        "imss_oncologia_junio_pct": float(
            special.iloc[-1]["oncologia_claves_pct"]
        ),
        "imss_arv_junio_pct": float(special.iloc[-1]["arv_recetas_pct"]),
        "imss_logistica_2026_entregadas_pct": round(
            float(logistics["razon_entregadas_pct"]), 4
        ),
        "imss_logistica_2026_balance_piezas": int(
            logistics["pendientes_balance"]
        ),
        "imss_medicamentos_claves_adjudicadas_pct": round(
            float(meds["claves_adjudicadas_pct"]), 4
        ),
        "imss_medicamentos_piezas_adjudicadas_pct": round(
            float(meds["piezas_adjudicadas_pct"]), 4
        ),
    }


def run(make_figures: bool = True) -> dict[str, object]:
    """Ejecuta la canalización reproducible y guarda tablas e indicadores."""
    data = analyze_issste(read_issste())
    data.update(analyze_imss())
    stats = summarize(data)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    for name, frame in data.items():
        frame.to_csv(
            PROCESSED / f"{name}.csv", index=False, float_format="%.6f"
        )
    result_path = RESULTS / "indicadores.json"
    result_path.write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if make_figures:
        from graficas import make_all

        make_all(data)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sin-graficas",
        action="store_true",
        help="Genera únicamente tablas e indicadores.",
    )
    args = parser.parse_args()
    statistics = run(make_figures=not args.sin_graficas)
    print(json.dumps(statistics, ensure_ascii=False, indent=2))
