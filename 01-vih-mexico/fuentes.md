# Trazabilidad y diccionario de datos

Fecha de consulta: 17 de diciembre de 2026. Datos agregados de acceso público. No contienen identificadores personales.

## Fuentes primarias

### S1: Secretaría de Salud / Dirección General de Epidemiología (2026)
*Informe Histórico VIH 2do Trimestre 2026*. Sistema de Vigilancia Epidemiológica de VIH. [PDF](https://www.gob.mx/cms/uploads/attachment/file/1115010/Informe_Histo_rico_VIH_DVEET_2DO_TRIMESTRE_2026_REV.pdf). Corte declarado: junio de 2026. Cita institucional de las tablas: SSA/SUIVE/DGE/DVEET/Sistema Especial de Vigilancia Epidemiológica de VIH.

Una segunda URL oficial identificada para la misma edición es [esta copia](https://www.gob.mx/cms/uploads/attachment/file/1115798/Informe_Histo_rico_VIH_DVEET_2DO_TRIMESTRE_2026_REV.pdf). Para evitar combinar ediciones, las cifras congeladas se extrajeron del texto indexado de la URL S1, salvo comprobaciones de coherencia con la copia identificada. La p. 3 indica autorización de reproducción con atribución.

### S2: Secretaría de Salud / Dirección General de Epidemiología (2025)
*Informe Histórico VIH 2do Trimestre 2025*. [PDF](https://www.gob.mx/cms/uploads/attachment/file/1023130/DVEET_InformeHistorico_VIH_2025_2DOTRIM.pdf). Corte expresamente señalado: 14 de julio de 2025.

### Portales oficiales para verificar actualizaciones

- [Sistema de Vigilancia Epidemiológica de VIH (Secretaría de Salud)](https://www.gob.mx/salud/acciones-y-programas/sistema-de-vigilancia-epidemiologica-de-vih).
- [Registro Nacional de Casos de VIH y sida (CENSIDA)](https://www.gob.mx/censida/es/documentos/epidemiologia-registro-nacional-de-casos-de-sida).
- [Proyecciones de población (CONAPO)](https://www.datos.gob.mx/dataset/proyecciones-de-poblacion). Fuente propuesta para futuras tasas; no se integra al cálculo de tasas en esta versión.

## Archivos de entrada: cobertura y procedencia

| Archivo (CSV codificado UTF-8) | Fuente, tabla, página | Cobertura | Campos |
|---|---|---|---|
| diagnosticos_nacionales.csv | S1, tabla 1, p. 5 | 2015–2026 parcial | anio, diagnosticos, periodo (anual/junio) |
| entidades_sexo_2026.csv | S1, tabla 4, p. 7 | 32 entidades, 2026 parcial | entidad, hombres, mujeres |
| entidades_tasa_2026.csv | S1, tabla 5, p. 8 | 32 entidades, 2026 parcial | entidad, diagnosticos, tasa_publicada_100mil (un decimal) |
| entidades_estadio_2026.csv | S1, tabla 11, p. 11 | 32 entidades, 2026 parcial | entidad, estadio_1 a estadio_4, total_publicado |
| jovenes_15_24.csv | S1, tabla 10, p. 10 | nacional, 2015–2026 parcial | anio, hombres, tasa_hombres, mujeres, tasa_mujeres, total, tasa_total |
| mortalidad.csv | S1, tabla 12, p. 12 (datos INEGI) | nacional, 2015–2025 | anio, defunciones, tasa_100mil, estatus (publicado/preliminar) |
| cortes_segundo_trimestre.csv | S1 y S2, tabla 1, p. 5 | edición 2T 2025 y 2T 2026 | anio, diagnosticos, corte_reportado |
| tasas_top5_tabla13.csv | S1, tabla 13, p. 12 | cinco entidades, 2026 parcial | entidad, tasa_publicada_100mil (dos decimales) |

Los conteos representan casos registrados y notificados al sistema con el año de diagnóstico indicado. Las tasas de jóvenes por sexo se refieren a su correspondiente población de 15 a 24 años. Las tasas de mortalidad corresponden a defunciones por 100 mil habitantes. No se sustituyen las tasas reportadas por cálculos con otra fuente poblacional.

Las etiquetas de entidades provienen del informe. En las derivaciones se normaliza exclusivamente «México» a «Estado de México» (se conserva `entidad_fuente`). Las categorías «Extranjeros» y «No especificado» de las tablas 4 y 5 registran cero casos para 2026 en esta edición; no se consideran entidades federativas. La suma de las 32 entidades coincide con el agregado nacional. Se conservan las tasas publicadas de tabla 5 para mantener la precisión homogénea de un decimal, y las tasas de tabla 13 por separado para cotejar el top cinco. Diferencias menores entre tasas obedecen al redondeo.

## Validación

- Total histórico de tabla 1: 188,510 (2015–junio 2026).
- Total 2026: 9,539 (tablas 1, 4, 5, 11 y 14).
- Sexo (tabla 4, total): 8,123 hombres y 1,416 mujeres.
- Estadios (tabla 11, total): 4,785 / 1,325 / 2,194 / 1,235.
- Jóvenes (tabla 10): en cada año el total coincide con la suma de los dos sexos y no supera el total nacional.
- Se verifica ausencia de datos faltantes, duplicados e inconsistencias entre tablas y catálogo estatal.
- Se contrasta el grupo de cinco tasas más elevadas de tabla 5 con tabla 13, con tolerancia apropiada para redondeo.
- Las tres pruebas de `unittest` incluyen rechazo de una entrada alterada.

## Derivaciones

- `variacion_anual_pct`: 100 × (casos año t / casos año t−1 − 1). No se calcula para 2026 parcial.
- `participacion_nacional_pct`: 100 × casos entidad / 9,539.
- `hombres_pct`, `mujeres_pct`: 100 × conteo por sexo / total correspondiente.
- `estadio_i_pct`: 100 × casos en estadio i / total estatal.
- `estadios_3_4_pct`: 100 × casos en estadios 3 y 4 / total estatal. Descripción clínica, no definición automática de diagnóstico tardío.
- `orden_tasa`, `orden_diagnosticos`: orden descendente; empates reciben el mismo rango mínimo.
- `participacion_pct` de jóvenes: 100 × diagnósticos de 15–24 años / total nacional del mismo año y edición.
- Diferencias entre informes 2T: 9,539 − 9,046 = 493; diferencia porcentual = 100 × (9,539 / 9,046 − 1) = 5.45%. Fechas de corte distintas; no se identifica una tasa de crecimiento durante un periodo idéntico.
- Tasa nacional publicada en S1, tabla 5: **7.2 por 100 mil** (valor de referencia en gráfica y resumen).

## Limitaciones y ampliaciones

Los datos registran diagnósticos notificados, no todas las infecciones nuevas o existentes. Los cambios observados pueden reflejar modificaciones en diagnóstico, notificación y cobertura. No se debe inferir riesgo individual a partir de tasas estatales ni atribuir causalidad a políticas específicas. Los datos de 2026 son parciales y la mortalidad de 2025 es preliminar, según S1. No se utilizaron datos de prensa como entradas ni se verificó el informe primario más reciente mencionado en medios. Para una próxima versión, localizar el informe oficial completo más reciente, fijar su versión, actualizar CSV y valores de referencia, y comparar cortes equivalentes. Para un análisis de tratamiento añadir fuentes oficiales de CENSIDA, aclarando su ámbito de cobertura y denominadores. No se hacen estimaciones de prevalencia a partir de este registro.
