"""Extrae la tabla de gasto del comunicado oficial (requiere Poppler)."""

import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
COLUMNS = [
    "concepto",
    "observado_2025_mdp",
    "programa_2026_mdp",
    "observado_2026_mdp",
    "brecha_oficial_mdp",
    "variacion_real_pct",
]


def extract(pdf: Path, output: Path) -> None:
    """Conserva las filas de la tabla y su precisión publicada."""
    document = subprocess.run(
        ["pdftotext", "-layout", str(pdf), "-"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    start = document.index("GASTO TOTAL DEL SECTOR")
    block = document[start:].split("Partidas informativas", 1)[0]
    number = r"(-?[\d,]+\.\d)"
    pattern = re.compile(r"^\s*(.+?)\s+" + r"\s+".join([number] * 5) + r"\s*$")
    rows = []
    for line in block.splitlines():
        match = pattern.match(line)
        if match:
            name, *values = match.groups()
            rows.append([name.strip(), *(v.replace(",", "") for v in values)])
    if len(rows) != 18:
        raise ValueError(f"Se esperaban 18 filas; se obtuvieron {len(rows)}.")
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        writer.writerows(rows)


if __name__ == "__main__":
    extract(RAW / "comunicado_octubre.pdf", RAW / "gasto_octubre.csv")
