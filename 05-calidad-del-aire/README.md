# México en datos 2026 | 05 Calidad del aire en la Ciudad de México

**Contaminación atmosférica, evolución, cumplimiento normativo y desafíos de política ambiental.**
Fecha de consulta: 22 de diciembre de 2026.

## Preguntas de investigación

- ¿Cómo cambiaron las concentraciones de los seis contaminantes criterio frente a 2025?
- ¿Cuántos días cumplieron los límites normativos en CDMX y en la ZMVM?
- ¿Cómo ha cambiado ese indicador desde 2020? ¿Cuál es la brecha geográfica?
- ¿Qué infraestructura de monitoreo existe y qué evidencia muestran casos recientes?

## Reproducción

Python 3.12; desde la raíz del proyecto:

```bash
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.main
```

No necesita internet para ejecutar el análisis de esta instantánea. Las ocho
gráficas en PNG y SVG ya están en **outputs/figures/**. Las tablas calculadas
están en data/processed/. El notebook es una alternativa de exploración.

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m black --check .
python -m pytest -q
```

## Fuentes oficiales

1. [SEDEMA. Segundo Informe de Gobierno 2025-2026](https://www.proyectos.sedema.cdmx.gob.mx/datos/storage/app/media/docpub/sedema/SegundoInformedeGobierno_SEDEMA2026.pdf).
   P. 84-85 (sitios por red, tabla 18 y contingencias atendidas);
   86-87 (cambios en concentraciones al 15 de julio); 88
   (días de cumplimiento 2020-2026, mismo periodo y normas 2026;
   reducciones históricas de concentración). PDF completo descargado,
   cotejado con texto y registrado por SHA-256; no se redistribuye entero.
2. [SEDEMA, RAMA](https://www.aire.cdmx.gob.mx/rama.php) y
   [especificaciones de los archivos RAMA](https://aire.cdmx.gob.mx/descargas/datos/excel/RAMAxls.pdf):
   horas, unidades, estaciones y valores nulos.
3. [Portal de Datos Abiertos CDMX](https://www.datos.cdmx.gob.mx/dataset/red-automatica-de-monitoreo-atmosferico).
   Se obtuvo metadato CKAN oficial (data/raw/catalogo_ckan.json), que
   registra actualización del 28 de agosto de 2026 en el recurso diario.
   La descarga del CSV y la consulta del datastore respondieron HTTP 403;
   los ZIP horarios y página RAMA respondieron HTTP 503. No se dispone
   de las observaciones horarias o diarias de 2026 en este paquete.
4. [CAMe. Comunicado de activación, 2 de diciembre de 2026](https://www.gob.mx/cms/uploads/attachment/file/1119194/261202-Se_activa_F1_de_Contingencia_por_Ozono__en_la_ZMVM-2Dic2026-v4Final.pdf).
5. [CAMe. Comunicado 57/2026, 7 de diciembre de 2026](https://www.aire.cdmx.gob.mx/contingencias/notas/comunicado57_12072026.pdf).
   Los casos son selectivos, no un conteo exhaustivo de contingencias.

## Estructura

- data/raw/: transcripciones verificadas, metadato y manifiesto de origen.
- data/processed/: tablas enriquecidas, brechas e indicadores.
- src/: validación, cálculos y visualización.
- tests/: pruebas de datos y de integridad.
- outputs/figures/: ocho gráficas en PNG y SVG.
- notebooks/: notebook opcional.
- METODOLOGIA.md, DICCIONARIO.md, RESULTADOS.md, VALIDACION.md.
- ../.github/workflows/validar.yml: revisión automática en GitHub.

La actualización anual deberá esperar datos oficiales de cierre. Una ampliación
a zonas/alcaldías o meses requiere el archivo horario oficial y el catálogo de
estaciones. No se estiman concentraciones faltantes ni se simulan registros.
El código original se distribuye bajo MIT.

## Integración al portafolio

Esta copia forma parte de [México en datos 2026](../README.md). La CI está en la raíz del repositorio y las dependencias se homologaron para Python 3.12. El código usa [MIT](../LICENSE); los datos y materiales de terceros conservan sus [condiciones y atribución](../DATOS_Y_ATRIBUCION.md). Consulta [la auditoría integrada](../docs/AUDITORIA.md) para las verificaciones más recientes; las notas de la versión individual se conservan como registro histórico.
