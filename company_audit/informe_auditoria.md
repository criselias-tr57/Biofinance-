# Auditoría de Eli Lilly y Novo Nordisk

**Corte auditado el 10 de diciembre de 2026.** Finanzas y ventas por producto de 2021–2025. Historial bursátil de 2020–2025 para cinco rentabilidades anuales.

## Resultados de integridad

| Conjunto | Resultado |
| --- | --- |
| Finanzas | 10 registros. Los 20 importes de ingresos y beneficio coinciden con el ZIP y las fuentes oficiales. |
| Productos | 20 registros. Las 17 cifras publicadas coinciden y las tres ausencias quedan documentadas. |
| Cierres bursátiles | 12 cierres USD, todos a partir de archivos diarios Yahoo genuinos. 1.508 sesiones por ticker. Se conservaron las doce fechas preliminares. |
| Métricas | 28 registros recalculados. Las 14 métricas bursátiles cambiaron frente a los cierres redondeados de Marilux. Las 14 métricas financieras coinciden dentro del redondeo del archivo preliminar. |
| Eventos | 36 dividendos y un split. Fechas cotejadas. Diferencias de importes de dividendos del ADR registradas. |

Los ejercicios usan el año natural. La serie financiera mantiene las cifras reportadas y las monedas originales. Las referencias de Mounjaro 2021 y Zepbound 2021–2023 se precisaron para indicar las tablas oficiales correctas. Los valores ausentes siguen vacíos. [Inventario y fuentes](company_sources.md) · [Discrepancias](company_discrepancies.csv)

## Contraste de mercado y sensibilidad

| Ticker | Cierre ajustado 2020, Yahoo (USD) | Cierre ajustado 2025, Yahoo (USD) | Mayor diferencia absoluta ante S&P (USD) | CAGR Yahoo | CAGR de contraste S&P |
| --- | ---: | ---: | ---: | ---: | ---: |
| LLY | 159,261963 | 1.068,216797 | 0,000158 | 46,321946 % | 46,321939 % |
| NVO | 30,540518 | 48,460751 | 2,481901 | 9,673764 % | 9,133224 % |

La diferencia máxima de NVO ocurrió en 2023. Los doce cierres de mercado coinciden a centavos entre Yahoo y S&P. Las diferencias se observan en los ajustes. En NVO, la elección de proveedor modifica el CAGR de la muestra en aproximadamente **0,541 puntos porcentuales**. El CAGR de contraste se calculó con sus dos extremos propios y se presenta aquí para medir sensibilidad. Los CSV de cálculo usan la serie Yahoo para ambos tickers. [Cierres y referencias separadas](company_stock_prices.csv) · [Método](company_methodology.md)

## Métricas recalculadas

| Métrica | LLY | NVO ADR |
| --- | ---: | ---: |
| Rentabilidad 2021 | 66,08 % | 63,52 % |
| Rentabilidad 2022 | 34,26 % | 22,66 % |
| Rentabilidad 2023 | 60,91 % | 54,84 % |
| Rentabilidad 2024 | 33,30 % | −15,94 % |
| Rentabilidad 2025 | 40,25 % | −39,22 % |
| Rentabilidad acumulada 2020–2025 | 570,73 % | 58,68 % |
| CAGR bursátil 2020–2025 | 46,32 % | 9,67 % |
| Crecimiento de ingresos 2021–2025 | 130,16 % | 119,51 % |
| CAGR de ingresos 2021–2025 | 23,17 % | 21,72 % |
| Margen neto 2025 | 31,67 % | 33,14 % |

Los cinco márgenes netos de cada empresa, sus fórmulas y todos los valores con la precisión de cálculo están en los CSV. [Métricas completas](company_metrics.csv)

## Estado aprobado para la siguiente fase

El equipo aprobó la auditoría para BioFinance V1 y la serie Yahoo de ambos instrumentos como insumo de la **simulación basada en repetición hipotética de rentabilidad histórica**. El CAGR aprobado de NVO es 9,67 % para presentación. La diferencia de 0,54 puntos porcentuales frente a S&P queda como limitación de comparabilidad. La muestra contiene cinco intervalos bursátiles y describe el período examinado. Los datos de entrada están listos para el Prompt 2. [Decisión V1](DECISION_V1.md) · [Tasas de entrada](company_simulation_inputs.csv)

Las siete pruebas automatizadas cubren unicidad, rangos de años, monedas, ausencias y precisión de las cifras oficiales, procedencia de cierres, eventos corporativos, cálculo de razones y reproducción byte a byte de los CSV.
