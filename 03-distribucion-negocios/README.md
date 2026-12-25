# México en datos 2026 — 03. Distribución de negocios

Análisis cuantitativo, descriptivo y reproducible sobre el Directorio
Estadístico Nacional de Unidades Económicas (DENUE), INEGI.
**Edición de noviembre de 2026; consulta del 17 de diciembre de 2026.**

![Mapa de establecimientos](outputs/figures/04_mapa.png)

## Resultados principales

| Indicador | Resultado |
|---|---:|
| Establecimientos registrados | 6,148,247 |
| Cinco entidades con más establecimientos | 39.97% |
| Comercio al por menor | 41.77% |
| Estrato de 0 a 5 personas | 87.61% |
| IHH territorial (32 entidades) | 528.06 |
| IHH de composición nacional (20 sectores) | 2,310.28 |
| Diferencia mayo–noviembre | +10,172 (+0.17%) |

El número de establecimientos no equivale al número de empresas,
empleos, ventas o unidades de producción. Un cambio de edición no es
una medición de altas y bajas.

## Reproducir desde cero

Python 3.12. Desde la raíz del proyecto:

```bash
python -m venv .venv
# macOS o Linux:
source .venv/bin/activate
# Windows PowerShell (en lugar de source):
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m black --check src tests
python -m ruff check src tests
python -m pytest -q
python -m src.main
```

El análisis no requiere red ni credenciales una vez instalado el
entorno. Conserva las fuentes agregadas congeladas. Los resultados se
generan en `data/processed/` y `outputs/`. Los gráficos se exportan
en PNG a 220 dpi y SVG. La instalación requiere acceso a PyPI.

Notebook opcional: instalar `jupyterlab` en el entorno y abrir
`notebooks/analisis.ipynb` (no requiere volver a descargar datos).

## Estructura

```text
data/raw/          # Agregados oficiales, cartografía, manifiesto SHA-256
data/processed/    # Tablas procesadas e indicadores calculados
src/data.py        # Carga, validación y agrupación SCIAN
src/indicators.py  # Participaciones, IHH, cocientes de localización
src/geo.py        # Cartografía por clave estatal
src/plots.py      # Ocho gráficos PNG y SVG
src/main.py       # Pipeline reproducible
tests/            # Pruebas unitarias y de integridad
notebooks/        # Exploración guiada
outputs/          # Indicadores JSON y gráficas
../.github/workflows/validar.yml
```

## Fuentes oficiales

- INEGI, [DENUE interactivo](https://www.inegi.org.mx/app/mapa/denue/default.aspx).
- INEGI (2026), [comunicado 115/26, DENUE 11/2026](https://inegi.org.mx/contenidos/saladeprensa/boletines/2026/denue/DENUE2026_11.pdf).
- INEGI (2026), [comunicado 27/26, DENUE 05/2026](https://inegi.org.mx/contenidos/saladeprensa/boletines/2026/denue/DENUE2026_05.pdf).
- INEGI (2026), [Documento metodológico de la edición 05/2026](https://www.inegi.org.mx/contenidos/temas/directorio/doc/metodologia.pdf).
- INEGI (2023), [SCIAN México 2023](https://inegi.org.mx/contenidos/app/scian/scian.pdf).
- INEGI, [servicio web del Catálogo Único de Claves Geoestadísticas](https://www.inegi.org.mx/servicios/catalogoUnico.html).
  Geometrías del Marco Geoestadístico de diciembre de 2025; descarga
  oficial comprimida en `data/raw/marco_geoestadistico.geojson.gz`.

Consulta [METODOLOGIA.md](METODOLOGIA.md), [DICCIONARIO.md](DICCIONARIO.md)
y [RESULTADOS.md](RESULTADOS.md).

Los datos y la cartografía conservan el crédito a INEGI. El archivo
`manifest.json` distingue las transcripciones de tablas oficiales de
la descarga directa del GeoJSON. No se descargaron microdatos
individuales del DENUE ni se incluyen nombres comerciales o contactos.
El código original se distribuye bajo MIT.

## Integración al portafolio

Esta copia forma parte de [México en datos 2026](../README.md). La CI está en la raíz del repositorio y las dependencias se homologaron para Python 3.12. El código usa [MIT](../LICENSE); los datos y materiales de terceros conservan sus [condiciones y atribución](../DATOS_Y_ATRIBUCION.md). Consulta [la auditoría integrada](../docs/AUDITORIA.md) para las verificaciones más recientes; las notas de la versión individual se conservan como registro histórico.
