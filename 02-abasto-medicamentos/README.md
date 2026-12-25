# México en datos 2026 | 02 — Abasto de medicamentos

**Análisis estadístico del surtimiento de recetas, la distribución logística y la adjudicación de insumos del ISSSTE y del IMSS.**  
Consulta y descarga: 17 de diciembre de 2026. Versión 1.0.

El objetivo es describir la capacidad institucional para surtir recetas y caracterizar distintas etapas de la cadena de suministro. Es un análisis cuantitativo, descriptivo, observacional y retrospectivo, no una evaluación causal ni una estimación de todo el sistema mexicano de salud.

## Resultados principales: ISSSTE

Se descargaron seis CSV originales publicados en datos.gob.mx: enero, marzo, abril, mayo, junio y julio de 2026. Febrero y agosto–diciembre no figuraban entre los recursos de la ficha consultada; no se imputan ni se convierten en ceros.

Después de validar 4,967 filas unidad-mes y excluir dos filas incoherentes:

| Indicador (seis meses disponibles) | Resultado |
|---|---:|
| Registros válidos | 4,965 |
| Claves presupuestales distintas | 851 |
| Recetas totales válidas | 19,456,689 |
| Surtidas completamente | 18,363,920 (94.38%) |
| Surtidas parcialmente | 688,507 (3.54%) |
| Negadas | 404,262 (2.08%) |
| Parciales + negadas | 1,092,769 (5.62%) |
| Surtimiento completo en enero | 93.34% |
| Surtimiento completo en julio | 95.17% |
| Diferencia enero–julio | +1.83 puntos porcentuales |

![Surtimiento mensual del ISSSTE](figures/01_issste_surtimiento_mensual.png)

Las tasas son ponderadas por volumen de recetas: suma de numeradores dividida por suma de denominadores. No se promedian porcentajes de unidades para estimar el surtimiento agregado.

Un panel de 792 claves presupuestales presentes y válidas en los seis meses permite observar una trayectoria en un conjunto estable de claves. No garantiza que la demanda o composición de los usuarios sea constante.

![Recetas incompletas](figures/02_issste_recetas_incompletas.png)

Se identificaron 52 grupos administrativos y hospitalarios tras armonizar etiquetas. Entre los 35 grupos territoriales, Baja California tiene la menor tasa del periodo (89.76%) y Zona Oriente la mayor (96.84%). Las 17 agrupaciones hospitalarias especializadas se conservan en las tablas pero se excluyen de la gráfica de grupos territoriales. Las agrupaciones administrativas no son equivalentes a las 32 entidades federativas (Ciudad de México aparece en zonas; hospitales especiales tienen su propia agrupación).

![Grupos territoriales del ISSSTE](figures/03_issste_grupos_territoriales.png)

## Resultados complementarios: IMSS

El *Informe de Labores y Programa de Actividades 2025-2026*, pp. 136–140 y 161, reporta:

- 109.77 millones de recetas completas o atendidas y 2.54 millones de recetas parciales (enero–junio 2026, gráficas V.21–V.22).
- Surtimiento institucional publicado en el texto: **97.2%** durante enero–junio 2026. La razón calculada únicamente sobre las dos categorías de esas gráficas es **97.74%**, 0.54 puntos porcentuales por encima del porcentaje publicado. El informe no permite resolver el denominador o la discrepancia con esos agregados. Se conservan ambas cifras sin reemplazar la oficial ni afirmar que las dos categorías son exhaustivas.
- Atención de claves oncológicas: 95.22% en junio de 2026.
- Atención de recetas antirretrovirales: 99.43% en junio de 2026. No equivale a cobertura terapéutica de todas las personas con VIH.
- La operación logística documentada para enero–junio de 2026 registró 46,455,006 piezas entregadas respecto de 49,418,008 recibidas: 94.00%. El balance aritmético de 2,963,002 piezas no entregadas en esta operación/periodo no demuestra faltante de medicamentos en farmacia.
- En el cuadro de compra consolidada 2025–2026, 1,242 de 1,301 claves de medicamentos y 1,868,470,665 de 1,876,692,260 piezas solicitadas aparecen adjudicadas (95.47% y 99.56%, respectivamente). Adjudicación no demuestra recepción, entrega o surtimiento.

![Oncología y antirretrovirales](figures/06_imss_oncologia_antirretrovirales.png)

El alcance institucional, la definición y los periodos difieren de los datos del ISSSTE. **No se calcula un porcentaje IMSS+ISSSTE, no se presenta un ranking de instituciones y no se generaliza a México.** Un comunicado posterior de Presidencia del 8 de diciembre reportó 94% de surtimiento en farmacia del IMSS; se menciona como contexto, no se fusiona con el indicador semestral porque no proporciona definición y denominador comparables.

## Preguntas de investigación

1. ¿Qué proporción de las recetas registradas por el ISSSTE se surte completa, parcial o se niega?
2. ¿Cómo cambió el surtimiento entre los meses disponibles y qué diferencias aparecen entre los grupos territoriales?
3. ¿Qué unidades presentan variabilidad en el surtimiento?
4. ¿Cómo evolucionaron los volúmenes de recetas completas y parciales del IMSS desde 2018?
5. ¿Cómo han evolucionado los indicadores de atención de oncológicos y antirretrovirales?
6. ¿Qué proporción de claves y piezas solicitadas fue adjudicada y qué proporción de piezas recibidas fue entregada?

## Reproducir el análisis

Requiere Python 3.12. Probado en Python 3.12.16 con pandas 2.2.3 y matplotlib 3.10.8. Los archivos originales ISSSTE se incluyen sin modificaciones; las tablas IMSS son transcripciones numéricas de su informe. Una vez instaladas las dependencias, el análisis funciona sin conexión.

En macOS/Linux, desde la raíz descomprimida:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analisis.py
python -m unittest discover -s tests -v
```

El comando produce tablas, indicadores y siete figuras en PNG y SVG. Para generar solo tablas: `python analisis.py --sin-graficas`.

### Calidad del código y pruebas

El código tiene funciones modulares, anotaciones de tipo, docstrings, nombres en snake_case, comentarios de metodología y validaciones explícitas. Se verificaron localmente ocho pruebas con unittest (también compatibles con pytest), incluyendo sintaxis, longitud máxima de 79 caracteres, ausencia de tabuladores y espacios finales, hashes, esquema, totales, meses ausentes, catálogo, sensibilidad y discrepancia del IMSS.

En la versión integrada se verificaron Ruff, Black y pytest. La CI está en la raíz del portafolio. Antes del primer push, puedes repetir:

```bash
python -m pip install -r requirements-dev.txt
python -m black .
python -m ruff check .
python -m pytest -q
python -m black --check .
```

El workflow integrado está en la raíz. El código se distribuye bajo MIT; respeta CC BY 4.0 para la fuente del ISSSTE y la atribución al IMSS.

### Notebook opcional

```bash
python -m pip install jupyter
jupyter notebook notebooks/02_analisis_abasto.ipynb
```

El notebook reutiliza las funciones del script, incluye las tablas y muestra las figuras. No duplica los cálculos.

## Estructura

    mexico-en-datos-2026-abasto/
    ├── README.md
    ├── fuentes.md
    ├── analisis.py
    ├── graficas.py
    ├── pyproject.toml
    ├── requirements.txt
    ├── requirements-dev.txt
    ├── .github/workflows/calidad.yml
    ├── data/
    │   ├── raw/issste/       # CSV originales; sin editar
    │   ├── raw/imss/         # tablas transcritas
    │   ├── raw/manifest_issste.csv
    │   └── processed/
    ├── figures/
    ├── notebooks/
    ├── results/
    └── tests/

## Limitaciones

- No se conoce la cobertura de toda la demanda potencial; una persona puede tener múltiples recetas.
- Los meses ausentes no son ceros ni se extrapolan. La observación de enero–julio no es el acumulado completo de enero a julio.
- No se dispone en estos datos de tiempo transcurrido hasta el surtimiento, motivos de negación ni identificación de medicamentos en las recetas del ISSSTE. No se estima oportunidad temporal ni proporción de pacientes.
- Dos registros fueron excluidos por inconsistencia aritmética, no se corrigieron arbitrariamente. Los porcentajes de las fuentes se conservan solo como referencia.
- Las diferencias descriptivas no permiten atribuir cambios a una política o mecanismo de compra.
- Las cifras institucionales son registros administrativos reportados, no una evaluación independiente de su veracidad sustantiva.
- No se accede a datos de pacientes ni se realiza inferencia causal.

Ver [fuentes.md](fuentes.md) para trazabilidad y diccionario de datos.

## Integración al portafolio

Esta copia forma parte de [México en datos 2026](../README.md). La CI está en la raíz del repositorio y las dependencias se homologaron para Python 3.12. El código usa [MIT](../LICENSE); los datos y materiales de terceros conservan sus [condiciones y atribución](../DATOS_Y_ATRIBUCION.md). Consulta [la auditoría integrada](../docs/AUDITORIA.md) para las verificaciones más recientes; las notas de la versión individual se conservan como registro histórico.
