# Diccionario de datos

## Fuentes congeladas

| Archivo | Unidad de observación | Variables |
|---|---|---|
| sector_entidad.psv | Código SCIAN visible | ACTIVIDAD, 32 columnas con clave estatal, TOTAL |
| estrato_entidad.psv | Estrato | ESTRATO, 32 columnas estatales, TOTAL |
| ediciones.csv | Edición | edicion (AAAA-MM), fecha_publicacion (ISO), establecimientos (conteo), documento (URL) |
| alojamiento_sureste.csv | Entidad seleccionada | entidad, 2010-07 y 2026-11 (conteos de alojamiento temporal) |
| marco_geoestadistico.geojson.gz | AGEE | FeatureCollection, cve_ent y geometría; EPSG:6365 lon/lat |

Todas las celdas de los tabulados son conteos enteros no negativos.
Ceros reales se conservan; no se imputan valores.
El carácter separador de las dos tablas originales es la barra vertical.

## Tablas procesadas

- entidades.csv: cve_ent (texto de dos caracteres), entidad,
  establecimientos, participacion_pct (% nacional), estrato_0_5_pct
  (% estatal), ihh_sectorial (0–10,000).
- sectores.csv: scian (texto), sector (etiqueta abreviada),
  establecimientos, participacion_pct (del total nacional),
  ihh_territorial (0–10,000).
- estratos.csv: estrato, establecimientos, participacion_pct.
- sector_entidad.csv: scian (20 sectores), columnas 01–32, conteos.
- estrato_entidad.csv: estrato (7 filas), columnas 01–32, conteos.
- cocientes_localizacion.csv: scian, columnas 01–32, CL sin unidad.
- ediciones.csv: variables originales más diferencia (conteo)
  y variacion_pct (% respecto a edición anterior); la primera fila
  no tiene variación, por lo cual queda vacía.
- alojamiento_sureste.csv: variables originales más diferencia y
  variacion_pct entre cortes.
- outputs/indicadores.json: totales y medidas nacionales.

Mantener cve_ent y scian como texto al importar a pandas o Excel para
no perder ceros de las claves estatales.
