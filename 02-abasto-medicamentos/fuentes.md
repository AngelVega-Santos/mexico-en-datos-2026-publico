# Fuentes, diccionario de datos y decisiones de limpieza

## 1. ISSSTE: datos originales de recetas

Instituto de Seguridad y Servicios Sociales de los Trabajadores del Estado (2026). [Recetas de medicamentos efectivamente surtidas a la población derechohabiente](https://www.datos.gob.mx/es/dataset/recetas_medicamentos_efectivamente_surtidas_poblacion_derechohabiente). Licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Consulta y descarga: 17/12/2026. La ficha consultada directamente indicaba última actualización del 8/09/2026.

Los seis CSV se descargaron directamente de los enlaces oficiales de la ficha. El archivo `data/raw/manifest_issste.csv` incluye archivo local, URL original, ID de recurso, hash SHA-256 y tamaño. Los archivos locales son copias de los bytes descargados, con nombre local normalizado por mes. La ficha no ofrecía un CSV de febrero ni de agosto–diciembre. No se afirma que esos archivos no existan en otras fuentes.

### Diccionario de entradas originales

| Variable | Definición operativa |
|---|---|
| anio, mes | Periodo reportado |
| consecutivo | Consecutivo dentro del archivo |
| delegacion | Grupo administrativo de la fila |
| clave_presupuestal | Identificador administrativo, conservado como texto |
| unidad_medica, unidade_medica | Nombre de la unidad (variante tipográfica en abril y mayo) |
| numero_recetas_surtidas | Conteo de recetas completamente surtidas |
| numero_recetas_parciales | Conteo de recetas parcialmente surtidas |
| numero_recetas_negadas | Conteo de recetas negadas |
| total_recetas | Total informado |
| porcentaje_recetas_* | Porcentajes publicados; no usados para cálculos |

### Limpieza y validación

- Se comprueba la integridad de los archivos mediante SHA-256, el periodo esperado, los campos necesarios, la ausencia de duplicados por clave presupuestal en cada mes y los conteos enteros sin negativo.
- Se armonizan las variantes `unidad_medica` y `unidade_medica`. Se conserva la etiqueta original `delegacion`. Para agrupaciones se normalizan mayúsculas, acentos, puntuación y espacios. Los cambios permiten unir variantes como H,R, frente a H.r.; se preserva la etiqueta fuente y se normalizan tres nombres territoriales para lectura.
- Se recalculan los porcentajes desde los conteos válidos. Los porcentajes originales no se usan porque algunos contienen errores de formato (por ejemplo marzo: «9749» en lugar de una representación decimal como «97.49»). Al no intervenir en los indicadores, no se modifica el original.
- La fila de enero de Cosio, Aguascalientes, clave 120509, tiene categorías 608 + 20 + 100 = 728 contra total 629 (diferencia +99). La fila de junio de Cuernavaca, Morelos, clave 1720600, tiene 1 + 0 + 0 = 1 contra total 2 (diferencia −1). No es posible determinar cuál campo es correcto. Se excluyen ambas filas, total informado de 631 recetas, del análisis principal; están en `data/processed/auditoria.csv`.
- Como sensibilidad, se compara el cálculo principal con la alternativa de sumar las categorías de todas las filas, sin corregir ni asumir verdadera esa suma. El resultado principal es 94.383582% y la alternativa 94.383176%: diferencia de menos de 0.001 puntos porcentuales. Excluirlas limita la incertidumbre sin afectar materialmente el resultado global.
- Se conservan los 52 grupos normalizados por mes: 35 territoriales y 17 agrupaciones de hospitales especializados. No se mezclan como si fuesen entidades federativas.
- El panel de 792 claves incluye solo claves con filas válidas en los seis meses. La gráfica de dispersión usa unidades-mes con al menos 100 recetas como umbral descriptivo elegido para limitar denominadores demasiado pequeños; no es criterio oficial y no afecta totales. Se omiten atípicos visuales de las cajas, sin eliminar registros del cálculo agregado.
- El calendario exportado conserva todos los meses de 2026 y deja en blanco los meses sin datos.

### Indicadores derivados

| Campo | Fórmula |
|---|---|
| completas_pct | 100 × suma de completas / suma de total |
| parciales_pct | 100 × suma de parciales / suma de total |
| negadas_pct | 100 × suma de negadas / suma de total |
| incompletas | parciales + negadas |
| incompletas_pct | 100 × (parciales + negadas) / total |
| participacion_incompletas_pct | Incompletas del grupo / incompletas agregadas × 100 |
| completas_pct_panel | Tasa ponderada de las claves con cobertura válida en los seis meses |
| diferencia_total | Suma de las tres categorías − total informado |

## 2. IMSS: agregados transcritos del informe institucional

Instituto Mexicano del Seguro Social (2026). [Informe de Labores y Programa de Actividades 2025-2026](https://www.imss.gob.mx/sites/all/statics/pdf/informes/2026/ILPA-2025-2026.pdf). Consulta: 17/12/2026. Se transcribieron datos numéricos del texto y las gráficas/tablas indexadas del PDF oficial. El PDF binario no se incluye dentro del proyecto.

| Archivo en data/raw/imss | Página impresa | Fuente |
|---|---:|---|
| recetas_2018_2026.csv | 136 | V.21 y V.22; texto V.6.2 |
| oncologia_arv_mensual.csv | 140, 161 | V.26 atención oncológica; VI.10 atención de recetas ARV |
| adjudicacion.csv | 138 | Cuadro V.10, compra consolidada 2025–2026 |
| logistica.csv | 139–140 | Texto y cuadro V.11, optimización logística |

Los valores de recetas de las figuras V.21–V.22 se expresan en millones; 2026 abarca enero–junio. El texto publica 96.14% en 2025 y 97.2% en enero–junio 2026. El indicador auxiliar de razón entre las dos categorías visibles suma únicamente los volúmenes publicados de completas y parciales (2026: 109.77 / (109.77 + 2.54) = 97.7384%). No es un nuevo cálculo del indicador institucional, pues el denominador exacto y otras posibles categorías no se recuperan. De hecho difiere en 0.5384 puntos porcentuales de 97.2%; se documenta y no se impone como corrección.

Atención de claves oncológicas y atención de recetas ARV se publican por mes. Se mantienen por separado, no se ponderan entre sí ni se interpretan como proporción de enfermos con tratamiento.

El denominador de adjudicación son claves/piezas solicitadas y el numerador las adjudicadas. Se calcula cada categoría por separado (medicamentos, material de curación). La adjudicación no demuestra entrega o surtimiento. En logística, el denominador es cantidad recibida y el numerador cantidad entregada por el operador reportado. Su diferencia es un balance aritmético, no retrasos clínicos ni inventario faltante comprobado.

## 3. Fuentes oficiales de contexto, no integradas en las series

- [ISSSTE: abasto nacional de medicamentos e insumos, octubre de 2026](https://www.gob.mx/issste/prensa/mantiene-issste-abasto-nacional-de-medicamentos-e-insumos-del-97-por-ciento?idiom=es).
- [Presidencia: avances del 8/12/2026](https://www.gob.mx/presidencia/prensa/con-12-acciones-en-120-dias-habra-avances-significativos-en-el-imss-imss-bienestar-e-issste-hacia-finales-de-febrero-de-2027-presidenta?facet=app&mode=light).

No se igualan indicadores de disponibilidad de claves, surtimiento de recetas, logística y adjudicación sin denominadores y ventanas temporales compatibles.

## 4. Actualización futura

Agregar solo archivos oficiales verificados, registrar nuevo ID de recurso, URL, fecha y hash, revisar el esquema y modificar explícitamente el calendario de meses y las pruebas de totales. Guardar las versiones anteriores. Añadir IMSS-Bienestar y otras instituciones solo con información comparable y documentar sus universos y unidades de medida.
