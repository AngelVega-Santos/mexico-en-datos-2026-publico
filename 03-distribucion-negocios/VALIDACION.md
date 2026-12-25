# Registro de validación

Fecha: 17 de diciembre de 2026.
Entorno probado: Python 3.12.16, pandas 2.2.3, numpy 2.5.5,
matplotlib 3.10.8, shapely 2.2.0.

- Black 26.12.0: 7 archivos Python; revisión de formato aprobada.
- Ruff 0.17.8: reglas E, F, I, W; todas las comprobaciones aprobadas.
- pytest 9.2.0: 13 pruebas exitosas (incluye parametrización).
- Pipeline: ejecución completa; 8 gráficos PNG + 8 SVG,
  8 tablas CSV procesadas y 1 archivo resumen JSON.
- Notebook: cada celda ejecutada secuencialmente mediante IPython;
  no se abrió un servidor Jupyter.
- Integridad: márgenes de 23 códigos originales y 32 entidades;
  márgenes de 7 estratos y 32 entidades; coincidencia de ambos
  totales estatales y del total nacional de 6,148,247.
- Geometría: 32 claves estatales coincidentes con las tablas.
- Revisión visual: ocho gráficos renderizados, verificados
  mediante una hoja de contacto.
- GitHub Actions: configuración incluida; todavía no ejecutada
  remotamente porque no se ha publicado el repositorio.
