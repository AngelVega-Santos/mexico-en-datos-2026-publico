"""Punto de entrada reproducible: python -m src.main."""

from src.analysis import ROOT, load_data, save_tables
from src.figures import create_figures


def main() -> None:
    """Valida instantáneas, calcula indicadores y exporta figuras."""
    oct_data, func = load_data()
    save_tables(oct_data, func, ROOT / "data" / "processed")
    create_figures(oct_data, func, ROOT / "outputs" / "figures")
    print("Validación completada. Tablas y 8 figuras (PNG y SVG) generadas.")


if __name__ == "__main__":
    main()
