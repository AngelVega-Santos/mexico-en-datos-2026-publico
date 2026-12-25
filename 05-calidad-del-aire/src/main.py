"""Regenera tablas y figuras con python -m src.main."""

from src.analysis import ROOT, load_data, save_tables
from src.figures import create_figures


def main() -> None:
    """Ejecuta validación y análisis reproducible sin internet."""
    tables = load_data()
    save_tables(tables, ROOT / "data" / "processed")
    create_figures(tables, ROOT / "outputs" / "figures")
    print("Tablas validadas y 8 figuras generadas en PNG y SVG.")


if __name__ == "__main__":
    main()
