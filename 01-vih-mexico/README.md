# México en datos 2026 | 01 — VIH en México

**Radiografía estadística de los diagnósticos notificados de VIH.**  
Versión 1.0 · Consulta documental: 17 de diciembre de 2026 · **Corte principal: junio de 2026**.

Análisis cuantitativo, descriptivo, observacional y retrospectivo, con agregados nacionales y estatales. El objetivo es describir tendencias y diferencias territoriales y demográficas y aportar evidencia para discutir políticas públicas de prevención, diagnóstico y atención. No es un estudio causal.

![Evolución de los diagnósticos](figures/01_evolucion_diagnosticos.png)

## Preguntas

1. ¿Cómo han evolucionado los diagnósticos notificados desde 2015?
2. ¿Qué diferencias se observan entre las ediciones del segundo trimestre de 2025 y 2026, tomando en cuenta que sus cortes no son idénticos?
3. ¿Qué entidades tienen mayor número y mayor tasa de diagnósticos notificados?
4. ¿Cómo se distribuyen los registros por sexo?
5. ¿Qué participación tienen los jóvenes de 15 a 24 años?
6. ¿Cuál es la distribución por estadio clínico?
7. ¿Cómo ha evolucionado la mortalidad por VIH?

## Resultados descriptivos

- **9,539** diagnósticos notificados de 2026 al corte de junio, de los cuales **8,123 (85.16%)** corresponden a hombres y **1,416 (14.84%)** a mujeres según el registro.
- **1,936 (20.30%)** diagnósticos en jóvenes de 15–24 años. El indicador se calcula sobre los diagnósticos totales, no sobre la población juvenil.
- **3,429 (35.95%)** registros clasificados en estadios 3 y 4 en conjunto. El porcentaje describe la clasificación clínica reportada y no determina el tiempo de infección ni prueba por sí solo diagnóstico tardío individual.
- Estado de México: **1,199** registros; Veracruz: **785**; Ciudad de México: **691**. Los números absolutos reflejan, entre otros factores, el tamaño de la población.
- Quintana Roo presenta la mayor tasa publicada en la tabla 5 (**28.4** por 100 mil habitantes; **28.41** en la tabla 13). No se trata de una tasa anualizada ni de una estimación de infecciones adquiridas en 2026.
- Las ediciones del segundo trimestre de 2025 y 2026 registraron **9,046** y **9,539**, una diferencia de **493 (+5.45%)**. El informe de 2025 señala corte al **14 de julio de 2025**, el de 2026 indica **junio de 2026**. Esta comparación no mide variación anual ni una variación semestral estrictamente homogénea.
- El informe de 2026 reproduce **4,066 defunciones de 2025** y una tasa de **3.05** por 100 mil, cifras preliminares de INEGI. No se dispone de defunciones de 2026 en esa edición.

Los resultados se generan en `results/indicadores.json`; las tablas desagregadas están en `data/processed/`.

![Distribución territorial](figures/03_distribucion_territorial.png)

## Cómo reproducir el proyecto

Requiere Python 3.12 (versión probada: 3.12.16). Descomprimir el ZIP y abrir una terminal dentro de esta carpeta. No se requiere API, contraseña ni una cuenta de GitHub para ejecutar el análisis.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analisis.py --validate-only
python analisis.py
python -m unittest discover -s tests -v
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analisis.py --validate-only
.\.venv\Scripts\python.exe analisis.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La instalación de dependencias requiere Internet si no están instaladas. Una vez instaladas, el análisis funciona sin Internet. Las gráficas se guardan en PNG (200 dpi) y SVG. Los archivos procesados se regeneran al ejecutar el script. Las entradas originales en CSV no se modifican.

### Jupyter Notebook (opcional)

```bash
python -m pip install jupyter
jupyter notebook notebooks/01_analisis_vih.ipynb
```

El notebook usa las mismas funciones que el script, evitando implementar dos metodologías distintas.

## Organización del repositorio

```text
mexico-en-datos-2026-vih/
├── README.md                    # alcance, instrucciones y resultados
├── fuentes.md                   # trazabilidad, diccionario y limitaciones
├── analisis.py                   # ingesta, validación, análisis, gráficas y exportación
├── requirements.txt             # dependencias directas (versiones probadas)
├── .gitignore
├── data/
│   ├── raw/                      # transcripciones tabulares congeladas
│   └── processed/                # tablas derivadas
├── notebooks/
│   └── 01_analisis_vih.ipynb
├── figures/                      # siete figuras, en dos formatos
├── results/
│   └── indicadores.json
└── tests/
    └── test_analisis.py
```

## Gráficas disponibles

| Archivo base (PNG y SVG) | Contenido |
|---|---|
| 01_evolucion_diagnosticos | Evolución 2015–2026, último año parcial |
| 02_comparacion_cortes | Ediciones del 2.º trimestre de 2025 y 2026 |
| 03_distribucion_territorial | Top 10 por número de diagnósticos y por tasa |
| 04_tasas_32_entidades | Tasas estatales, referencia nacional publicada |
| 05_sexo_y_juventud | Sexo registrado y proporción de jóvenes |
| 06_estadios_clinicos | Clasificación clínica a junio de 2026 |
| 07_mortalidad | Defunciones y tasas 2015–2025, 2025 preliminar |

![Estadios clínicos](figures/06_estadios_clinicos.png)

## Datos y metodología

Las tablas de entrada son **transcripciones de agregados publicados** en los informes oficiales enlazados en [fuentes.md](fuentes.md), no microdatos ni una descarga original en CSV. Las cifras se verificaron contra el texto tabular indexado del PDF oficial y se cotejaron mediante sumas entre tablas independientes. No se descargó ni archivó una copia binaria del informe dentro del repositorio. El análisis desde esos CSV es plenamente reproducible; no se afirma que la extracción del PDF sea automática.

- Unidad de análisis: entidad federativa y año de diagnóstico, o agregado nacional. No son registros de personas individuales.
- Frecuencias absolutas y tasas tal como fueron publicadas; proporciones, diferencias y participaciones calculadas con Pandas.
- Tasa de diagnóstico notificado = casos diagnosticados y notificados / población de referencia × 100,000. Se conserva el valor de la DGE, incluida su tasa nacional de 7.2, sin reconstruir el denominador a partir de tasas redondeadas.
- No se utiliza un modelo de pronóstico ni se extrapola 2026 al cierre del año.
- No se usan pruebas de significación de muestreo: las cifras son registros administrativos agregados, sujetos a captura, revisión y cobertura variable, no estimaciones de una muestra probabilística.
- Los diagnósticos notificados no equivalen a nuevas infecciones ocurridas en ese año, ni a la prevalencia total de personas que viven con VIH.
- Las diferencias territoriales pueden reflejar demanda de pruebas, detección, rezagos y organización de los servicios; no permiten establecer causalidad.
- No se dispone en esta base de tratamiento antirretroviral, orientación sexual o identidad de género; no se infieren a partir del sexo registrado.
- Se identificaron referencias de prensa a un informe de noviembre de 2026 que no pudo verificarse en su fuente primaria durante la consulta. Se excluye del conjunto de resultados. La próxima edición debe sustituir el corte con el PDF oficial verificable y revisar el esquema y los totales de validación.

## Publicación en GitHub

Consulta la [guía integrada](../docs/PUBLICAR_EN_GITHUB.md). Conserva la atribución a la DGE y los cortes originales.

## Fuentes

- Secretaría de Salud, Dirección General de Epidemiología (2026). *Informe Histórico VIH, 2.º trimestre 2026*. [PDF oficial](https://www.gob.mx/cms/uploads/attachment/file/1115010/Informe_Histo_rico_VIH_DVEET_2DO_TRIMESTRE_2026_REV.pdf).
- Secretaría de Salud, Dirección General de Epidemiología (2025). *Informe Histórico VIH, 2.º trimestre 2025*. [PDF oficial](https://www.gob.mx/cms/uploads/attachment/file/1023130/DVEET_InformeHistorico_VIH_2025_2DOTRIM.pdf).

Más detalle en [fuentes.md](fuentes.md).

## Integración al portafolio

Esta copia forma parte de [México en datos 2026](../README.md). La CI está en la raíz del repositorio y las dependencias se homologaron para Python 3.12. El código usa [MIT](../LICENSE); los datos y materiales de terceros conservan sus [condiciones y atribución](../DATOS_Y_ATRIBUCION.md). Consulta [la auditoría integrada](../docs/AUDITORIA.md) para las verificaciones más recientes; las notas de la versión individual se conservan como registro histórico.
