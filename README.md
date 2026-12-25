# México en datos 2026

**Autor: Angel Vega-Santos**

**Cinco estudios estadísticos reproducibles con Python y fuentes oficiales de México.**

[![Python 3.12](https://img.shields.io/badge/Python-3.12-18384A)](https://www.python.org/)
[![Licencia MIT](https://img.shields.io/badge/C%C3%B3digo-MIT-187C80)](LICENSE)
[![Validación](https://github.com/AngelVega-Santos/mexico-en-datos-2026-publico/actions/workflows/validar.yml/badge.svg)](https://github.com/AngelVega-Santos/mexico-en-datos-2026-publico/actions/workflows/validar.yml)

Portafolio de investigación aplicada que vincula la salud pública, la administración
de negocios, las finanzas públicas y el medio ambiente con el análisis de datos.
La finalidad es comunicar evidencia verificable, preservar su trazabilidad y
facilitar la reproducción de cálculos, tablas y gráficas.

**Versión 1.0 · Instantáneas consultadas al 17 y 22 de diciembre de 2026.**
Los cortes varían entre las fuentes; no se presentan como balances completos del año.

## Proyectos

| Estudio | Corte o cobertura principal | Hallazgo descriptivo |
|---|---|---|
| [01 · VIH en México](01-vih-mexico/) | Junio de 2026; DGE | 9,539 diagnósticos notificados; 20.30% de los registros en jóvenes de 15–24 años. |
| [02 · Abasto de medicamentos](02-abasto-medicamentos/) | Seis meses ISSSTE ene–jul 2026; IMSS ene–jun | 94.38% de surtimiento completo en las recetas válidas del ISSSTE. |
| [03 · Distribución de negocios](03-distribucion-negocios/) | DENUE noviembre de 2026; INEGI | 6,148,247 establecimientos registrados; 87.61% en el estrato de 0–5 personas. |
| [04 · Gasto público](04-gasto-publico/) | Enero–octubre (macro); enero–septiembre (funcional) | 93.43% de ejecución sobre el calendario acumulado de octubre. |
| [05 · Calidad del aire en CDMX](05-calidad-del-aire/) | Enero–15 de julio; casos de diciembre | 11 de 196 días reportados cumplieron los límites de todos los contaminantes criterio en CDMX. |

Los resultados son descriptivos. No prueban efectos causales y no deben
interpretarse como estimaciones de prevalencia nacional, porcentajes de todo
el sistema de salud, conteo de empresas, subejercicio legal o exposición
individual a contaminantes.

## Galería

<table>
<tr>
<td width="50%"><a href="01-vih-mexico/"><img src="01-vih-mexico/figures/01_evolucion_diagnosticos.png" alt="Diagnósticos notificados de VIH"></a><br><b>01 · VIH</b></td>
<td width="50%"><a href="02-abasto-medicamentos/"><img src="02-abasto-medicamentos/figures/01_issste_surtimiento_mensual.png" alt="Surtimiento mensual de recetas"></a><br><b>02 · Abasto</b></td>
</tr>
<tr>
<td><a href="03-distribucion-negocios/"><img src="03-distribucion-negocios/outputs/figures/04_mapa.png" alt="Distribución de establecimientos en México"></a><br><b>03 · Negocios</b></td>
<td><a href="04-gasto-publico/"><img src="04-gasto-publico/outputs/figures/01_calendario_vs_observado.png" alt="Gasto programado y observado"></a><br><b>04 · Gasto público</b></td>
</tr>
<tr>
<td colspan="2"><a href="05-calidad-del-aire/"><img width="70%" src="05-calidad-del-aire/outputs/figures/03_dias_cumplimiento_2020_2026.png" alt="Días de cumplimiento de calidad del aire"></a><br><b>05 · Calidad del aire</b></td>
</tr>
</table>

Las gráficas completas están en las carpetas de cada estudio, en PNG y SVG.
Los notebooks son complementarios; el código ejecutable es la referencia de cálculo.

## Reproducir todo el portafolio

Requiere **Python 3.12**, con acceso a PyPI para la instalación inicial.

En macOS/Linux, desde esta carpeta:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/validar.py
```

En Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/validar.py
```

El script ejecuta Ruff, Black, pytest y cada análisis en procesos separados,
para evitar colisiones entre módulos de estudios diferentes. El análisis de
datos no requiere internet ni credenciales una vez instaladas las dependencias.

- Solo pruebas y estilo: `python scripts/validar.py --sin-analisis`
- Añadir ejecución de notebooks por IPython: `python scripts/validar.py --notebooks`
- Un estudio: `python scripts/validar.py --proyecto 03-distribucion-negocios`
- Para abrir notebooks interactivamente, instalar también JupyterLab
  (`python -m pip install jupyterlab`) y abrir el notebook desde su carpeta.

El pipeline conserva las entradas estadísticas originales y vuelve a generar los derivados. La edición pública de gasto omite dos PDF de Hacienda; conserva sus enlaces y hashes históricos, y los CSV necesarios para reproducir los cálculos.
El archivo [AUDITORIA.md](docs/AUDITORIA.md) describe las comprobaciones.

## Reproducibilidad y fuentes

Cada proyecto documenta preguntas, fechas de corte, metodología, fuente primaria,
unidades, limitaciones y tablas utilizadas. Distinguimos descargas originales
de transcripciones de tablas oficiales cuando las descargas no estuvieron
disponibles. No se usaron datos sintéticos para representar observaciones reales.

- Python, NumPy, pandas, Matplotlib y Shapely (cartografía).
- Black (longitud objetivo 79) y Ruff; pruebas unitarias con pytest.
- GitHub Actions: ejecución de cada estudio mediante matriz de CI.
- Resultados congelados y reproducibles; los cortes no se actualizan automáticamente.

## Estructura

```text
mexico-en-datos-2026-publico/
├── README.md
├── LICENSE
├── DATOS_Y_ATRIBUCION.md
├── CITATION.cff
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── 01-vih-mexico/
├── 02-abasto-medicamentos/
├── 03-distribucion-negocios/
├── 04-gasto-publico/
├── 05-calidad-del-aire/
├── scripts/
│   ├── validar.py
│   └── notebook.py
├── docs/
│   ├── AUDITORIA.md
│   ├── PUBLICAR_EN_GITHUB.md
│   └── LINKEDIN.md
└── .github/workflows/validar.yml
```

## Licencia y citación

Código original bajo [MIT](LICENSE). Los datos, documentos y cartografía
de terceros mantienen su atribución y condiciones respectivas; consulta
[DATOS_Y_ATRIBUCION.md](DATOS_Y_ATRIBUCION.md). Si utilizas el trabajo,
cita el portafolio y la institución de la que proceden las cifras
([CITATION.cff](CITATION.cff)). La marca México en datos 2026 identifica
un portafolio independiente, no una publicación oficial de las instituciones.

## Publicación

Consulta [la guía para GitHub](docs/PUBLICAR_EN_GITHUB.md) y el
[borrador de presentación para LinkedIn](docs/LINKEDIN.md).
