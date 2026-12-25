"""Load and reconcile the fixed official data snapshots."""

import hashlib
import json
from pathlib import Path

import pandas as pd

NATIONAL_TOTAL = 6_148_247
STATE_CODES = [f"{number:02d}" for number in range(1, 33)]
SECTOR_CODES = [
    "11",
    "21",
    "22",
    "23",
    "31",
    "32",
    "33",
    "43",
    "46",
    "48",
    "49",
    "51",
    "52",
    "53",
    "54",
    "55",
    "56",
    "61",
    "62",
    "71",
    "72",
    "81",
    "93",
]
SIZE_LABELS = [
    "0 a 5",
    "6 a 10",
    "11 a 30",
    "31 a 50",
    "51 a 100",
    "101 a 250",
    "251 y más",
]
SECTOR_GROUPS = {
    "31": "31-33",
    "32": "31-33",
    "33": "31-33",
    "48": "48-49",
    "49": "48-49",
}
STATE_NAMES = [
    "Aguascalientes",
    "Baja California",
    "Baja California Sur",
    "Campeche",
    "Coahuila",
    "Colima",
    "Chiapas",
    "Chihuahua",
    "Ciudad de México",
    "Durango",
    "Guanajuato",
    "Guerrero",
    "Hidalgo",
    "Jalisco",
    "Estado de México",
    "Michoacán",
    "Morelos",
    "Nayarit",
    "Nuevo León",
    "Oaxaca",
    "Puebla",
    "Querétaro",
    "Quintana Roo",
    "San Luis Potosí",
    "Sinaloa",
    "Sonora",
    "Tabasco",
    "Tamaulipas",
    "Tlaxcala",
    "Veracruz",
    "Yucatán",
    "Zacatecas",
]
STATE_LABELS = dict(zip(STATE_CODES, STATE_NAMES, strict=True))
SECTOR_LABELS = {
    "11": "Agricultura y pesca",
    "21": "Minería",
    "22": "Electricidad, agua y gas",
    "23": "Construcción",
    "31-33": "Industrias manufactureras",
    "43": "Comercio al por mayor",
    "46": "Comercio al por menor",
    "48-49": "Transportes, correos y almacenamiento",
    "51": "Información en medios masivos",
    "52": "Servicios financieros y seguros",
    "53": "Servicios inmobiliarios y alquiler",
    "54": "Servicios profesionales y técnicos",
    "55": "Corporativos",
    "56": "Apoyo a negocios y manejo de residuos",
    "61": "Servicios educativos",
    "62": "Salud y asistencia social",
    "71": "Esparcimiento, cultura y deporte",
    "72": "Alojamiento y alimentos",
    "81": "Otros servicios no gubernamentales",
    "93": "Gobierno y organismos internacionales",
}


def sha256(path: Path) -> str:
    """Compute a file digest without loading the entire file into memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_manifest(raw: Path) -> None:
    """Reject any changed or missing file in the frozen data snapshot."""
    manifest = json.loads((raw / "manifest.json").read_text(encoding="utf-8"))
    for item in manifest["files"]:
        path = raw / item["file"]
        if sha256(path) != item["sha256"]:
            raise ValueError(f"Integridad no verificada: {path}")


def read_matrix(path: Path) -> pd.DataFrame:
    """Validate the actual row and column margins before dropping totals."""
    table = pd.read_csv(path, sep="|", index_col=0)
    if not all(pd.api.types.is_integer_dtype(t) for t in table.dtypes):
        raise ValueError("Todos los conteos deben ser enteros")
    if table.index.has_duplicates or table.columns.has_duplicates:
        raise ValueError("Claves duplicadas")
    if table.index[-1] != "TOTAL" or table.columns[-1] != "TOTAL":
        raise ValueError("Márgenes de control ausentes")
    observed = table.iloc[:-1, :-1].copy()
    if (table < 0).any().any() or table.isna().any().any():
        raise ValueError("Conteos inválidos")
    if not observed.sum(axis=1).equals(table.iloc[:-1, -1]):
        raise ValueError("Totales por fila inconsistentes")
    if not observed.sum(axis=0).equals(table.iloc[-1, :-1]):
        raise ValueError("Totales por entidad inconsistentes")
    if observed.to_numpy().sum() != table.iloc[-1, -1]:
        raise ValueError("Total general inconsistente")
    if table.iloc[-1, -1] != NATIONAL_TOTAL:
        raise ValueError("No coincide con DENUE 11/2026")
    observed.columns = observed.columns.str.extract(
        r"^\((\d{2})\)", expand=False
    )
    if observed.columns.tolist() != STATE_CODES:
        raise ValueError("No corresponden las 32 entidades")
    return observed


def load_data(raw: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load 20 SCIAN sectors and seven personnel strata, by state."""
    verify_manifest(raw)
    sector = read_matrix(raw / "sector_entidad.psv")
    sector.index = sector.index.str.extract(r"^\((\d{2})\)", expand=False)
    if sector.index.tolist() != SECTOR_CODES:
        raise ValueError("Códigos SCIAN inesperados")
    sector = sector.rename(index=SECTOR_GROUPS).groupby(level=0).sum()
    size = read_matrix(raw / "estrato_entidad.psv")
    if size.index.tolist() != SIZE_LABELS:
        raise ValueError("Estratos inesperados")
    if not sector.sum().equals(size.sum()):
        raise ValueError("El total estatal difiere entre tablas")
    return sector, size
