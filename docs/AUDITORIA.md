# Auditoría de integración | 22 de diciembre de 2026

Registro histórico de la edición privada previa a los cambios de publicación. La actualización de la edición pública figura al final.

Se integraron copias de los cinco proyectos individuales. Las versiones
originales se conservaron; no se sustituyen ni se reescriben sus fuentes.
Se unificaron dependencias, formato Black de 79 caracteres, Ruff (E, F, I, W),
notebooks, documentación y workflow en raíz. Se agregaron anotaciones de tipo
al código de VIH y se conservaron los cálculos originales.

## Entorno y resultados

Python 3.12.16, NumPy 2.5.5, pandas 2.2.3, Matplotlib 3.10.8,
Shapely 2.2.0, Black 26.12.0, Ruff 0.17.8, pytest 9.2.0,
IPython 9.19.1 y nbformat 5.11.1.

| Estudio | Pytest | PNG | SVG | Notebook: celdas de código |
|---|---:|---:|---:|---:|
| VIH | 3 | 7 | 7 | 6 |
| Abasto | 8 | 7 | 7 | 6 |
| Negocios | 13 | 8 | 8 | 8 |
| Gasto público | 4 | 8 | 8 | 4 |
| Calidad del aire | 5 | 8 | 8 | 5 |
| Total | 33 | 38 | 38 | 29 |

- Ruff y Black: aprobados en los cinco estudios y scripts raíz.
- Los cinco pipelines se ejecutaron sin error.
- Se ejecutaron secuencialmente las celdas de los cinco notebooks por IPython
  y se validó el esquema nbformat. No se abrió un servidor Jupyter ni se
  almacenaron nuevas salidas en los notebooks.
- Se comprobaron los 40 archivos de datos originales y metadatos raw por
  comparación SHA-256 con las carpetas originales: coincidencia exacta.
- Los cinco JSON de indicadores coinciden exactamente con sus originales.
- Los CSV procesados coinciden en los valores con sus originales mediante
  comparación de tablas con tolerancia numérica de 1e-10.
- Se verificó la apertura de los 38 PNG y la estructura XML de los 38 SVG;
  las cinco imágenes de portada existen.
- La revisión de archivos de texto para patrones comunes de claves privadas
  o tokens no identificó coincidencias. No es una auditoría exhaustiva
  de seguridad.
- Se conservaron los enlaces de fuentes oficiales y las limitaciones
  metodológicas ya documentadas en cada estudio. Esta auditoría comprueba
  integridad y reproducción de las instantáneas; no re-descarga o verifica
  en tiempo real el universo de datos oficiales.
- Se preparó una matriz de CI de GitHub Actions; aún no se ha ejecutado
  remotamente. La ejecución local se hizo en Linux, no en el Mac del autor.

## Limitaciones sustantivas que deben conservarse

- VIH: diagnósticos notificados, no incidencia real de infecciones. Cortes
  2025 y 2026 no estrictamente homogéneos.
- Abasto: seis meses disponibles ISSSTE, dos registros incoherentes aislados;
  cifras IMSS y ISSSTE no se agregan. Discrepancia entre razón calculada
  y porcentaje institucional IMSS documentada.
- Negocios: establecimientos, no empresas ni altas/bajas. Agregados de
  DENUE noviembre 2026, no microdatos.
- Gasto: diferencia contra calendario, no prueba de subejercicio formal.
  Clasificación funcional a septiembre y macro a octubre.
- Aire: cifras agregadas SEDEMA al 15 de julio; no se descargó la serie
  horaria/diaria. Unidad de SO2 en conflicto; diferencia calendario de años
  bisiestos documentada; casos de diciembre son selectivos.

El paquete es una versión reproducible de trabajo, no un cierre anual
definitivo, ni una evaluación causal. Las licencias de los datos no se
sustituyen por MIT.

## Actualización para la edición pública | 24 de diciembre de 2026

Se preparó una copia independiente con autoría de Angel Vega-Santos, sin
historial Git ni los dos comunicados PDF de Hacienda. Se conserva su
procedencia, URL y hash histórico en el manifiesto. Los cuatro CSV requeridos
de gasto se siguen verificando por SHA-256; los dos PDF se verifican si se
obtienen por separado. El manifiesto se actualizó para distinguirlos.

Se ejecutó el pipeline integrado `python scripts/validar.py --notebooks`
con Python 3.12.16 y las dependencias fijadas. Ruff, Black, los cinco
análisis y las 29 celdas de código de los notebooks finalizaron sin errores.

| Estudio | Pruebas aprobadas | Gráficas PNG | Gráficas SVG |
|---|---:|---:|---:|
| VIH | 3 | 7 | 7 |
| Abasto | 8 | 7 | 7 |
| Negocios | 13 | 8 | 8 |
| Gasto público | 6 | 8 | 8 |
| Calidad del aire | 5 | 8 | 8 |
| Total | 35 | 38 | 38 |

Controles comparativos contra la edición privada:

- 37 archivos raw conservados byte por byte; un manifiesto de procedencia
  modificado y dos PDF externos (total original: 40).
- Cinco JSON de indicadores idénticos en contenido y 35 tablas CSV derivadas
  coincidentes (tolerancia absoluta de 1e-10 para valores numéricos).
- Las 38 gráficas PNG regeneradas coinciden byte por byte. Los SVG
  regenerados se abrieron como XML válido; dado que difieren en bytes,
  se conservaron los SVG originales para mantener la edición congelada.
- Un aviso de deprecación de un plugin pytest preinstalado (`anyio`) no
  impidió las pruebas. Después de ejecutar los notebooks se añadieron IDs
  faltantes a tres celdas (solo metadatos) y se verificó su esquema nbformat
  y el formato con Black. No se cambió el contenido de las celdas.
- Esta comprobación no re-descarga ni revalida las cifras con las
  instituciones. Se conserva el carácter descriptivo y los cortes de 2026.

El nuevo repositorio remoto todavía no se ha creado ni validado. Se debe
comprobar su propia ejecución GitHub Actions antes de hacerlo público.
