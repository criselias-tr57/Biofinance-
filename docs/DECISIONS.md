# Decisiones de BioFinance

## Alcance de BioFinance V1

- Los dos casos epidemiológicos son diabetes y obesidad. Sus series, poblaciones y unidades conservan metodologías propias. Para diabetes se conserva la serie IDF y se deja pendiente el ajuste. La proyección externa de 2050 queda reservada para contraste. [Fuentes de diabetes](sources/diabetes_sources.md)
- Eli Lilly (LLY) y Novo Nordisk ADR (NVO) son las empresas definitivas para V1. Sanofi se retiró del alcance tras la etapa de candidaturas.
- V1 usa cifras financieras de 2021–2025 y cinco intervalos bursátiles entre 2020 y 2025. Yahoo Finance es el proveedor bursátil principal de ambos instrumentos. Stock Analysis / S&P Global es el contraste y Marilux queda como antecedente preliminar. Se conservan las series por proveedor sin empalmes.
- Los CAGR bursátiles históricos aprobados para presentación son **46,32 % para LLY** y **9,67 % para NVO**. Los cálculos futuros deberán usar la precisión completa del CSV aprobado. La diferencia de NVO frente al CAGR S&P Global es de **0,54 puntos porcentuales**. [Decisión financiera V1](../company_audit/DECISION_V1.md) · [Tasas aprobadas](../company_audit/company_simulation_inputs.csv)
- La función prevista se denomina «simulación basada en repetición hipotética de rentabilidad histórica». Presenta un escenario educativo con capital hipotético, a 5 o 10 años, con la tasa fijada para cada instrumento. Se prohíbe presentarla como predicción, rentabilidad esperada o recomendación de inversión.
- El respaldo maestro es el corte previo al simulador. El Prompt 2 queda pendiente hasta que el estudiante confirme la recuperación del archivo.

## Obesidad

- El equipo aprobó el 8 de diciembre de 2026 la revisión OMS de 2026 como fuente principal. La respuesta original queda archivada y los archivos de 2024 se conservan como respaldo separado. [Fuentes](sources/obesity_sources.md)
- El intervalo de ajuste autorizado es 1990–2022. Los años 2023 y 2024 se reservan completos hasta haber ajustado los parámetros. La serie ampliada de 1980 a 2024 se conserva como archivo de referencia.
- El ajuste de los tres modelos minimiza la suma de cuadrados en la escala porcentual original. El criterio de selección exploratoria, fijado antes de calcular resultados, es el menor RMSE de 2023–2024. En caso de empate se usa el MAE de 2023–2024 y luego el RMSE de ajuste.
- La información del World Obesity Atlas 2025 se conserva en un [CSV independiente](../data/epidemiology/obesity_wof.csv). El registro de 2030 se clasifica como proyección externa.
- El equipo aprobó el exponencial como referencia educativa. Las tres ecuaciones conservan sus parámetros de precisión completa. La exponencial, la logarítmica y sus derivadas quedan disponibles para cumplir los requisitos académicos. El lineal mantiene su rol complementario. [Evaluación y limitaciones](METHODOLOGY.md)
- **Horizontes de consulta.** El año actual se determina en la zona `America/Santiago`. Se evalúa cada ecuación en el año base más 5 y más 10. Se mantienen 2027 y 2032 como respaldo de los horizontes calculados desde 2022. [Proyecciones de consulta](../reports/obesity/obesity_projection_horizons.csv)
- **Retrospectivas.** Se aprobaron cuatro cortes temporales. Sus parámetros son de uso evaluativo y quedan en un archivo distinto de los parámetros definitivos. Los tres cortes de cinco años y el de dos años se interpretan por separado. [Informe retrospectivo](../reports/obesity/obesity_backtesting_report.md)
