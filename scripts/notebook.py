"""Valida el esquema de un notebook y ejecuta sus celdas en IPython."""

from pathlib import Path

import nbformat
from IPython.core.interactiveshell import InteractiveShell


def main() -> None:
    """Ejecuta un notebook desde su directorio de estudio, sin servidor."""
    path = Path.cwd()
    files = sorted((path / "notebooks").glob("*.ipynb"))
    if len(files) != 1:
        raise ValueError(f"Se esperaba un notebook en {path.name}")
    notebook = nbformat.read(files[0], as_version=4)
    nbformat.validate(notebook)
    shell = InteractiveShell.instance()
    count = 0
    for cell in notebook.cells:
        if cell.cell_type == "code":
            result = shell.run_cell(cell.source, store_history=False)
            result.raise_error()
            count += 1
    print(f"{files[0].name}: {count} celdas ejecutadas sin error.")


if __name__ == "__main__":
    main()
