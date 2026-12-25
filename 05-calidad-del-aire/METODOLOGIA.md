# Metodología

Estudio descriptivo de fuentes oficiales secundarias. Análisis principal:
1 de enero a 15 de julio de cada año; concentraciones agregadas de 2025 y
2026, y cumplimiento en CDMX y ZMVM de 2020 a 2026. Casos de diciembre
independientes. No es un cierre anual definitivo.

## Universo

CDMX: territorio de la entidad; ZMVM: región metropolitana, incluye CDMX.
No son grupos independientes y no se suman. El cuadro de concentraciones
(p. 87) no desagrega los promedios por territorio ni explicita su método de
ponderación; se presentan como agregados del informe, no como promedios
exclusivos de las 16 alcaldías ni exposición poblacional.

Los seis contaminantes criterio del informe son O3, CO, SO2, NO2, PM10 y
PM2.5. Las concentraciones no son comparables directamente entre unidades
y se grafican por separado. Cada media corresponde a lo reportado, no a
una reconstrucción de los registros. El informe rotula SO2 en ppm, mientras
que el diccionario RAMA indica ppb; se conserva la etiqueta original
sin convertir ni afirmar una unidad correcta. Para SO2 se usa únicamente
el cambio porcentual publicado (60%), no se grafica su nivel absoluto.

## Indicadores

- Variación porcentual = (promedio 2026 / promedio 2025 - 1) × 100.
  El gráfico muestra porcentajes enteros publicados; el CSV derivado también
  presenta los calculados con cifras de concentración redondeadas.
- Cumplimiento: días en los que los seis contaminantes estuvieron dentro
  del límite de sus respectivas NOM, según el criterio oficial.
  No cumplimiento: al menos un contaminante rebasó su límite.
  SEDEMA aplicó los límites vigentes en 2026 retrospectivamente a toda la serie.
- Porcentaje de cumplimiento = días cumplidos / días reportados × 100.
- Brecha territorial (pp) = porcentaje CDMX menos porcentaje ZMVM.
- Cambio relativo en días = (días 2026 / días 2025 - 1) × 100.
- Sitios por red: una estación puede pertenecer a varias redes; no sumar
  para obtener estaciones únicas. 
- Casos: se transcriben las lecturas expresamente citadas por CAMe a las
  15:00 del 2 y 7 de diciembre. No constituyen valores medios diarios,
  máximos de todas las estaciones, ni el inventario completo de episodios.
- Perspectiva histórica: se reproducen reducciones porcentuales descritas
  por el informe (base 1990 para cinco contaminantes; 2004 para PM2.5;
  base del ozono no inequívoca); no se deduce año final o tasa anual.

## Hallazgos de calidad de datos

La fuente reporta 196 días para cada año, incluidos 2020 y 2024, aunque
esos intervalos calendario contienen 197 días. No se sabe por qué falta un
día en los años bisiestos. Se mantiene el denominador efectivamente
publicado; se exporta la diferencia calendario, no se imputa un resultado.
El corte de 2026 sí contiene los 196 días naturales y reportados.

No se obtuvieron registros diarios/horarios: la API permitió descargar el
catálogo, no el CSV (403); el ZIP RAMA devolvió 503. Por tanto no se
calculan máximos por mes, perfiles horarios, promedios por alcaldía o
cumplimiento recalculado por estación. El año completo no se extrapola.

## Interpretación de política pública

El deterioro interanual es descriptivo; no identifica causalidad.
Una evaluación de ProAire, Hoy No Circula o verificación vehicular requeriría
meteorología, actividad económica, emisiones, cambios normativos,
comparabilidad de cobertura de estaciones y un diseño causal adecuado.
Los días normativos no son un conteo de casos de enfermedad ni un
indicador directamente equivalente a exposición individual.
