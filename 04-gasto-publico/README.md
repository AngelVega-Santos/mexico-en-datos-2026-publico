# México en datos 2026 | 04 Gasto público

**Prioridades presupuestarias y desempeño del gasto público federal en México durante 2026.**
Instantánea al 22 de diciembre de 2026. No es el cierre definitivo del ejercicio.

## Preguntas

1. ¿Cuánto se ha gastado respecto del calendario acumulado de enero a octubre?
2. ¿Qué componentes explican la brecha nominal y cómo se distribuye el gasto?
3. ¿Qué finalidades y funciones concentran el gasto programable de enero a septiembre?
4. ¿Cómo ha cambiado en términos reales el gasto en funciones estratégicas respecto de 2025?
5. ¿Qué proporción del programa anual original se registra como gasto pagado al cierre del tercer trimestre?

## Reproducir

Python 3.12. Desde la raíz descomprimida:

```bash
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.main
```

No se necesita clave de API, conexión para los cálculos ni descargar nuevamente
las fuentes. Los CSV necesarios están incluidos. Los dos comunicados PDF
se conservan fuera de la edición pública y no son necesarios para el análisis.
Los resultados se escriben en `data/processed/`; las **ocho figuras, ya generadas**,
están en `outputs/figures/` en PNG y SVG. Para volver a extraer la tabla de
octubre (opcional), descargar el comunicado 97 desde el enlace oficial,
guardarlo localmente como `data/raw/comunicado_octubre.pdf`, instalar Poppler
y ejecutar `python -m src.extract_oct`. Antes, conservar el CSV congelado y
verificar que la huella SHA-256 del PDF corresponde a `provenance.json`.
El validador verifica todos los CSV y los PDF externos únicamente si están
presentes. No omite ninguna entrada estadística obligatoria.

### Control de calidad

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m black --check .
python -m pytest -q
```

El proyecto usa Black (79 caracteres), Ruff, anotaciones de tipos, docstrings
y pruebas de conciliación. Incluye CI de GitHub Actions; su ejecución remota
se realizará al subir el repositorio. El notebook es opcional.

## Fuentes oficiales

- **SHCP, 30 de noviembre de 2026.** [Comunicado 97, finanzas públicas y deuda pública a octubre](https://www.gob.mx/cms/uploads/attachment/file/1118702/Comunicado_No._97_Finanzas_p_blicas_y_deuda_p_blica_a_octubre_de_2026.pdf). Anexo 1: situación financiera; tabla Gasto total del sector público presupuestario.
- **SHCP, 30 de octubre de 2026.** [Informe trimestral, anexo de estadísticas, tabla I.6 (clasificación funcional)](https://www.finanzaspublicas.hacienda.gob.mx/work/models/Finanzas_Publicas/docs/congreso/infotrim/2026/iiit/02aefp/itapfpdc_202603.pdf#page=7).
- **SHCP, 30 de octubre de 2026.** [Informe trimestral, tabla I.25 (avance del gasto programable)](https://www.finanzaspublicas.hacienda.gob.mx/work/models/Finanzas_Publicas/docs/congreso/infotrim/2026/iiit/02aefp/itapfp25_202603.pdf#page=1).
- **SHCP, 30 de octubre de 2026.** [Comunicado 90, tercer trimestre](https://www.gob.mx/cms/uploads/attachment/file/1113540/Comunicado_No._90_Informes_sobre_la_Situaci_n_Econ_mica__las_Finanzas_P_blicas_y_la_Deuda_P_blica_al_tercer_trimestre_de_2026.pdf). Contexto.
- **DOF, 21 de noviembre de 2025.** [PEF 2026, artículo 2](https://dof.gob.mx/2025/SHCP/PEF_2026.html). Referencia legal del total anual aprobado.

Los dos comunicados se descargaron como PDF en la edición de trabajo. En la
edición pública se sustituyen por los enlaces oficiales anteriores, sin
redistribuir los documentos completos. Los anexos I.6 e I.25 se consultaron
en sus PDFs oficiales indexados, pero la descarga directa devolvió HTTP 503:
se conservan los datos transcritos y enlaces de verificación; no se presentan
como descargas originales. `data/raw/provenance.json` conserva la procedencia
y los hashes históricos de los PDF, así como los hashes de los CSV incluidos.

## Estructura

- `data/raw/`: instantáneas, referencias y trazabilidad.
- `data/processed/`: tablas e indicadores calculados.
- `src/`: extracción, validación, análisis y visualización.
- `tests/`: pruebas automatizadas.
- `outputs/figures/`: ocho figuras en dos formatos.
- `notebooks/`: exploración opcional.
- `METODOLOGIA.md`, `DICCIONARIO.md`, `RESULTADOS.md`, `VALIDACION.md`.

El código original se distribuye bajo MIT. Los datos gubernamentales
conservan sus propias condiciones de reutilización.

## Integración al portafolio

Esta copia forma parte de [México en datos 2026](../README.md). La CI está en la raíz del repositorio y las dependencias se homologaron para Python 3.12. El código usa [MIT](../LICENSE); los datos y materiales de terceros conservan sus [condiciones y atribución](../DATOS_Y_ATRIBUCION.md). Consulta [la auditoría integrada](../docs/AUDITORIA.md) para las verificaciones más recientes; las notas de la versión individual se conservan como registro histórico.
