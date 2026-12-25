# Validación local al 22 de diciembre de 2026

- PDF de SEDEMA descargado y cotejado (tablas páginas 85, 87 y 88).
- Manifiesto de 7 archivos verificado por SHA-256.
- 6 contaminantes, 14 registros área-año, 4 redes, 7 reducciones históricas,
  4 observaciones seleccionadas de diciembre.
- 5 pruebas automatizadas aprobadas: integridad, cumplimiento, denominador,
  discrepancia de unidad y detección de corrupción.
- Ruff aprobado; Black aprobado para los archivos Python, línea objetivo 88.
- Pipeline completo ejecutado con Python 3.12.16.
- 8 figuras PNG y 8 SVG generadas, inspeccionadas visualmente.
- Notebook opcional no ejecutado: entorno sin Jupyter. Su lógica de cálculo
  usa las mismas funciones verificadas por el pipeline.
- GitHub Actions configurado, no ejecutado remotamente.
- Sin datos ficticios ni imputación.
