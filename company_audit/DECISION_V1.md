# Decisión aprobada de BioFinance V1

El 10 de diciembre de 2026, el equipo aprobó la auditoría empresarial y financiera de Eli Lilly (LLY) y Novo Nordisk ADR (NVO) para el alcance académico de BioFinance V1.

## Fuentes y tasas

Yahoo Finance es la fuente bursátil principal aprobada para ambos instrumentos. Los cálculos usan sus cierres ajustados en USD desde 2020 hasta 2025, con cinco intervalos anuales. Stock Analysis / S&P Global queda como fuente secundaria de contraste y Marilux como antecedente preliminar. Cada serie conserva sus precios y ajustes propios. [Cierres y contraste](company_stock_prices.csv) · [Fuentes](company_sources.md)

| Instrumento | CAGR histórico 2020–2025 para presentación |
| --- | ---: |
| Eli Lilly (LLY) | 46,32 % |
| Novo Nordisk ADR (NVO) | 9,67 % |

Para NVO, el CAGR de contraste de S&P Global es 9,13 %. La diferencia de **0,54 puntos porcentuales** queda documentada y el criterio aprobado usa la serie Yahoo. La auditoría conserva las diferencias entre proveedores, sin atribuirles una causa específica. [Registro de discrepancias](company_discrepancies.csv)

## Entrada para el Prompt 2

El archivo `company_simulation_inputs.csv` contiene una fila aprobada por instrumento. `cagr_decimal` reproduce el valor de cálculo auditado y `cagr_display_pct` conserva el porcentaje redondeado a dos decimales para la interfaz. La fecha de extracción es el **10 de diciembre de 2026**. [Tasas de entrada](company_simulation_inputs.csv) · [Métricas de origen](company_metrics.csv)

Estas tasas se destinan exclusivamente a una **simulación basada en repetición hipotética de rentabilidad histórica**. La futura interfaz deberá identificarlas como resultados del período estudiado y evitar presentarlas como rentabilidad esperada, pronóstico o recomendación de inversión. La programación de la integración queda para el Prompt 2.

Las series diarias originales y las capturas de contraste se mantienen en `originales/mercado/`. El inventario conserva sus URL, fechas de extracción y huellas digitales. [Inventario](company_source_inventory.csv) · [Eventos corporativos](company_corporate_actions.csv)
