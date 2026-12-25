# Diccionario de datos

Todos los CSV: UTF-8, coma como delimitador, punto decimal.

| Tabla | Campos | Definición |
|---|---|---|
| concentraciones | contaminante | O3, CO, SO2, NO2, PM10, PM2.5 |
| concentraciones | unidad_informe / unidad_rama | Rotulación literal informe / documentación RAMA, respectivamente |
| concentraciones | promedio_2025 / promedio_2026 | Concentración promedio publicada, 1 ene–15 jul |
| concentraciones | variacion_publicada_pct | Cambio porcentual publicado, redondeado |
| concentraciones | variacion_calculada_pct | Cambio calculado de los valores redondeados |
| concentraciones | unidad_consistente | Coincidencia de unidades del informe y documentación |
| cumplimiento | anio, area | Año y ámbito territorial (CDMX/ZMVM) |
| cumplimiento | dias_cumplimiento / dias_no_cumplimiento | Conteos oficiales de días con/sin cumplimiento integral |
| cumplimiento | dias_reportados / dias_calendario | Suma publicada / días naturales del intervalo |
| cumplimiento | diferencia_calendario | Reportados menos calendario |
| cumplimiento | cumplimiento_pct / no_cumplimiento_pct | Porcentajes sobre días reportados |
| redes | red, 2020…2026 | Sigla de red y sitios por año |
| largo_plazo | anio_base, reduccion_publicada_pct | Referencia de comparación y reducción histórica publicada |
| episodios_diciembre | fecha, hora, estacion, alcaldia, contaminante | Observaciones citadas por la autoridad en comunicados |
| episodios_diciembre | concentracion_ppb, fuente | Lectura horaria y código del comunicado oficial |
| contexto | indicador, valor, unidad, corte, pagina | Indicador contextual y referencia al informe |
| brecha_geografica | CDMX, ZMVM, brecha_pp | % de cumplimiento territorial y diferencia en puntos porcentuales |

RAMA = Red Automática de Monitoreo Atmosférico; REDMET = Red de Meteorología
y Radiación Solar; REDMA = Red Manual de Partículas; REDDA = Red de Depósito
Atmosférico. SIMAT = Sistema de Monitoreo Atmosférico.
ppb = partes por mil millones; ppm = partes por millón;
µg/m³ = microgramos por metro cúbico; pp = puntos porcentuales.
