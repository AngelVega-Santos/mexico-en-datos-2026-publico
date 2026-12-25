"""Valida y ejecuta los cinco estudios en procesos aislados."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    "01-vih-mexico": ["analisis.py"],
    "02-abasto-medicamentos": ["analisis.py"],
    "03-distribucion-negocios": ["-m", "src.main"],
    "04-gasto-publico": ["-m", "src.main"],
    "05-calidad-del-aire": ["-m", "src.main"],
}


def execute(project: Path, args: list[str]) -> None:
    """Ejecuta una tarea con el intérprete actual y backend no gráfico."""
    env = {**os.environ, "MPLBACKEND": "Agg"}
    command = [sys.executable, *args]
    print(f"[{project.name}] {' '.join(args)}", flush=True)
    subprocess.run(command, cwd=project, env=env, check=True)


def main() -> None:
    """Comprueba estilo, pruebas, pipeline y, opcionalmente, notebooks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sin-analisis", action="store_true")
    parser.add_argument("--notebooks", action="store_true")
    parser.add_argument("--proyecto", choices=PROJECTS)
    args = parser.parse_args()
    selected = [args.proyecto] if args.proyecto else list(PROJECTS)
    execute(ROOT, ["-m", "ruff", "check", "scripts"])
    execute(ROOT, ["-m", "black", "--check", "scripts"])
    for name in selected:
        project = ROOT / name
        execute(project, ["-m", "ruff", "check", "."])
        execute(project, ["-m", "black", "--check", "."])
        execute(project, ["-m", "pytest", "-q"])
        if not args.sin_analisis:
            execute(project, PROJECTS[name])
        if args.notebooks:
            execute(project, [str(ROOT / "scripts" / "notebook.py")])
    print("Validación completada.", flush=True)


if __name__ == "__main__":
    main()
