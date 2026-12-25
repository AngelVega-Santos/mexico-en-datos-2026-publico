# Diseño de investigación

## Pregunta general

¿Cómo se distribuyen los establecimientos económicos incluidos en el
DENUE en México en noviembre de 2026 por territorio, sector y personal
ocupado?

Preguntas específicas: distribución de los 32 estados, principales
sectores, siete estratos, concentración territorial y sectorial,
especialización relativa y cambios del directorio entre mayo y noviembre.

## Unidad, alcance y extracción

Observaciones agregadas de establecimientos económicos registrados en
el DENUE (incluidas actividades gubernamentales y no lucrativas).
No son empresas, ocupados, transacciones ni domicilios individuales.
Diseño transversal, descriptivo y exploratorio; se compara un segundo
corte nacional, pero no se sigue la trayectoria de cada establecimiento.

Procedimiento de obtención:

1. Visitar el sistema interactivo del INEGI.
2. Seleccionar todas las actividades, todo el país y todos los tamaños.
3. Pulsar «Cuantificar». La tabla muestra actividad económica por
   entidad y márgenes. Transcribir las 23 filas a dos dígitos y el total
   a `sector_entidad.psv`, manteniendo nombres y márgenes de control.
4. Repetir la consulta siete veces, cada vez con un solo estrato de
   personal ocupado y manteniendo todas las actividades y todo el país.
   Guardar las filas TOTAL en `estrato_entidad.psv` junto con los
   totales de la consulta nacional. El archivo tiene estratos por
   entidad, pero no desagregación simultánea por sector y estrato.
5. Verificar los totales de ambas matrices contra el comunicado
   115/26. Para mayo, verificar el comunicado 27/26. El cuadro 1 del
   comunicado de noviembre aporta cuatro entidades del sureste
   para un ejemplo complementario de alojamiento temporal.
6. Descargar el GeoJSON oficial de las 32 AGEE vía el servicio
   `https://gaia.inegi.org.mx/wscatgeo/v2/geo/mgee/`. Fecha de consulta:
   17 de diciembre de 2026. Conserva el contenido original en gzip.
   El servicio informa que las geometrías corresponden a diciembre
   de 2025. Se unen exclusivamente por clave estatal de dos dígitos.
   Simplificación cartográfica de 0.008 grados, solo para visualizar;
   sin usar áreas ni distancias ni población censal embebida.
7. Congelar las tablas y registrar procedencia y SHA-256; validando
   sumas por fila, columna y total general. La extracción de las dos
   tablas es una copia de la consulta visible, no un volcado de
   microdatos. Para replicar fechas futuras, repetir la consulta
   y no sobrescribir la edición congelada.

Los 23 códigos desplegados se consolidan en 20 sectores SCIAN:
31, 32 y 33 se agregan a 31-33; 48 y 49 se agregan a 48-49.
Los nombres cortos de gráficos están documentados en el código; los
datos de origen conservan sus rótulos visibles, incluso la marca T.

## Indicadores y denominadores

Sea n(i,s) el número de establecimientos de la entidad i y sector s.
N(i) es el total en la entidad; N(s) es el total sectorial y N el total
nacional.

- Participación territorial (%) = 100 × N(i)/N.
- Participación sectorial nacional (%) = 100 × N(s)/N.
- Participación por estrato = 100 × conteo del estrato / N.
- Participación de 0 a 5 personas por entidad = 100 × conteo estatal
  del estrato / N(i).
- IHH territorial = 10,000 × sum_i [(N(i)/N)^2].
- IHH sectorial nacional = 10,000 × sum_s [(N(s)/N)^2].
- IHH sectorial estatal = 10,000 × sum_s [(n(i,s)/N(i))^2].
- IHH territorial por sector = 10,000 × sum_i [(n(i,s)/N(s))^2].
- Cociente de localización CL(i,s) = (n(i,s)/N(i))/(N(s)/N).
  CL > 1 significa mayor representación relativa que en el país;
  CL = 1 indica proporción igual; CL < 1 menor representación.
- Variación porcentual entre ediciones = 100 × (N_nov/N_may - 1).

El IHH mide la concentración de conteos en categorías, NO la
concentración de mercado entre empresas ni el poder de mercado.
Con 32 estados idénticos el IHH territorial sería 312.5; para
20 sectores iguales el IHH sectorial sería 500. No aplicamos
umbrales de defensa de la competencia. Los CL de sectores muy
pequeños pueden ser inestables; revisar conteos antes de interpretar.

## Limitaciones

- Las localidades rurales muy pequeñas no están universalmente
  cubiertas. El documento metodológico de mayo especifica que
  el sector 11 registra un subconjunto de actividades (acuicultura,
  pesca y servicios relacionados con el agro y los bosques).
- Los cambios del directorio incluyen revisiones de registros, no
  representan por sí mismos creación, cierre ni crecimiento económico.
  La actualización de noviembre se enfocó principalmente en
  establecimientos grandes.
- Las categorías de personal ocupado no son las definiciones fiscales
  o normativas de micro, pequeña, mediana y gran empresa. No hay
  número exacto de personas empleadas en la tabla.
- No es posible inferir productividad, ventas, rentabilidad,
  formalidad laboral, competencia o acceso a servicios a partir
  de conteos. Las cifras son absolutas y no tienen denominador
  de población. No hay análisis de causalidad.
- Los dos cortes no constituyen una serie de alta frecuencia;
  evitar presentar noviembre como cierre definitivo del año.
- El mapa usa los límites geoestadísticos de diciembre de 2025,
  no límites políticos jurídicos ni un levantamiento de 2026.
