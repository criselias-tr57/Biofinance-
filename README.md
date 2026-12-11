# BioFinance V1

BioFinance es un proyecto educativo de Ingeniería en Informática de INACAP, Chile. Ayuda a interpretar estimaciones de diabetes y obesidad, comparar farmacéuticas y estudiar el efecto de repetir hipotéticamente una rentabilidad histórica. Este respaldo conserva el corte anterior a la implementación del simulador.

## Estado de los módulos

| Módulo | Disponible en el respaldo | Pendiente |
| --- | --- | --- |
| Diabetes | Serie IDF, fuentes y metodología | Ajuste exploratorio y evaluación temporal |
| Obesidad | Capturas OMS, series aprobadas, código de los tres modelos, derivadas, gráficos, proyecciones y pruebas | Integración con la interfaz |
| Auditoría empresarial | Resultados de Eli Lilly y Novo Nordisk ADR, originales, discrepancias, pruebas y tasas aprobadas de precisión completa | Integración con la interfaz |
| Simulador educativo | Entradas y alcance aprobados | Implementación después de confirmar la recuperación de este respaldo |

[Datos de diabetes](data/epidemiology/diabetes_idf.csv) · [Análisis de obesidad](reports/obesity/obesity_validation_report.md) · [Auditoría empresarial](company_audit/informe_auditoria.md) · [Entradas del simulador](company_audit/company_simulation_inputs.csv)

## Cómo leer los resultados

- **Estimaciones epidemiológicas históricas.** IDF y OMS publican estimaciones basadas en estudios. La serie IDF mide cantidades de personas de 20 a 79 años y la serie OMS mide prevalencia estandarizada de adultos a partir de 18 años. La OMS 2026 es la fuente principal de obesidad y la revisión 2024 queda archivada como respaldo.
- **Proyecciones externas.** El dato IDF de 2050 y el dato World Obesity Federation de 2030 quedan identificados por su fuente. Los datos WOF se registran en cantidades absolutas y quedan fuera del ajuste de prevalencia.
- **Estimaciones propias.** BioFinance prolonga curvas de obesidad para estudiar su comportamiento en horizontes de 5 y 10 años. Los intervalos históricos de la OMS corresponden a su estimación epidemiológica. Las extrapolaciones de BioFinance carecen de intervalos predictivos propios.
- **Resultados financieros históricos.** Los ingresos y beneficios se expresan en las monedas originales. Las tasas aprobadas surgen de cierres ajustados en USD y la futura simulación mostrará un ejercicio con capital hipotético. Se excluyen transacciones reales, recomendaciones de inversión o médicas, y cuentas de usuario.

[Metodología del proyecto](docs/METHODOLOGY.md) · [Fuentes de diabetes](docs/sources/diabetes_sources.md) · [Fuentes de obesidad](docs/sources/obesity_sources.md) · [Fuentes empresariales](company_audit/company_sources.md)

## Preparar Python

Se verificó con **Python 3.12.14** en Linux. Las dependencias directas se fijan en `requirements.txt` y `company_audit/requirements.txt`: NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8, lxml 6.1.1 y tzdata 2026.6. La instalación descarga las dependencias. Las pruebas y los análisis de este corte usan los originales archivados.

En Windows, desde la carpeta `BioFinance`, usa la terminal de VS Code:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r company_audit/requirements.txt
.\.venv\Scripts\Activate.ps1
```

Si la terminal bloquea la activación, ejecuta los comandos siguientes usando `.\.venv\Scripts\python.exe` donde dicen `python`. En Linux o macOS:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt -r company_audit/requirements.txt
```

## Ejecutar pruebas y reproducir los análisis

Desde la raíz `BioFinance`:

```text
python -B -m unittest discover -s tests -v
python -B -m src.obesity_package --verify
python -B -m src.obesity_data --output-dir ../biofinance-reproduccion/datos
python -B -m src.obesity_report --output-dir ../biofinance-reproduccion/modelos
python -B -m src.obesity_validation --base-year 2026 --output-dir ../biofinance-reproduccion/validacion
python -B company_audit/auditar.py --check
```

Las carpetas de salida se crean junto a `BioFinance`. Conserva la opción `--output-dir` para proteger los resultados archivados. Para consultar horizontes desde el año actual de Chile, puedes omitir `--base-year 2026`. Las fechas 2027 y 2032 del análisis académico corresponden a los horizontes desde 2022.

Después, ejecuta las pruebas de auditoría con el directorio de trabajo en `company_audit` y vuelve a la raíz:

```text
cd company_audit
python -B -m unittest discover -s pruebas -v
cd ..
```

Con GNU Coreutils, `sha256sum -c SHA256SUMS.txt` desde la raíz verifica los archivos maestros. El manifiesto enumera todos los archivos entregados salvo el propio manifiesto. Desde `company_audit`, el mismo comando verifica el manifiesto específico de esa auditoría. Para comprobar el ZIP recuperado en Windows, abre una terminal en la carpeta de descarga y ejecuta `certutil -hashfile BioFinance_Master_PreSimulator.zip SHA256`. Compara los 64 caracteres con el valor entregado junto al enlace.

[Inventario](reports/master_file_inventory.csv) · [Informe de validación](reports/master_validation_report.md) · [Resultados de las pruebas](reports/master_test_results.txt)

## Continuar el proyecto

La siguiente etapa integra la interfaz y un simulador para Eli Lilly y Novo Nordisk ADR con capital hipotético y plazos de 5 y 10 años. Su nombre aprobado es **simulación basada en repetición hipotética de rentabilidad histórica** y se presenta como ejercicio retrospectivo, sin valor predictivo. El Prompt 2 se inicia después de que el estudiante confirme la recuperación de este respaldo.

[Instrucciones para agentes](AGENTS.md) · [Contexto](docs/CONTEXT.md) · [Requisitos](docs/REQUIREMENTS.md) · [Decisiones](docs/DECISIONS.md) · [Pauta académica](docs/ACADEMIC_REQUIREMENTS.md)
