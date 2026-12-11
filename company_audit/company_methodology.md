# Metodología empresarial y bursátil

## Estados financieros y productos

Se validaron los ejercicios completos del **1 de enero al 31 de diciembre de 2021–2025** con los períodos iXBRL consolidados de los informes oficiales. Para Lilly se usan ingresos y beneficio neto US GAAP en USD millones. Para Novo Nordisk se usan ventas netas y beneficio neto IFRS en DKK millones. Las cifras son reportadas. En el 20-F 2025, Novo distingue el beneficio neto ajustado entre las medidas adicionales de desempeño. La auditoría conserva el beneficio neto del estado consolidado. [Informes y secciones](company_sources.md)

Las ventas son globales por marca. La indicación clínica y la marca comercial pueden variar por mercado. Se conservaron tres ausencias con motivo explícito, correspondientes a Mounjaro 2021 y Zepbound 2021–2022, antes de su comercialización. El valor ausente se representa con celda vacía. Cada tabla conserva su moneda y precisión. El total mundial publicado prevalece sobre una suma reconstruida de geografías redondeadas.

## Cierres de mercado y acciones corporativas

Yahoo Finance sustituye a Marilux como fuente principal porque la API devolvió y permitió archivar las dos series diarias con el campo de cierre ajustado, moneda, zona horaria, dividendos y splits. En la investigación preliminar, Marilux respaldaba el cierre con una tabla anual redondeada. Su flujo de descarga completa pasa por la cuenta del proveedor. Se conserva la tabla de Marilux como contraste de la investigación anterior.

La fecha anual corresponde al último registro diario de NYSE, en hora de Nueva York. Yahoo devolvió el mismo conjunto de 1.508 sesiones para cada ticker. Se verificó que en los seis años la fecha coincida con el último día de lunes a viernes del calendario y que ambas series reporten una sesión en él. Stock Analysis/S&P Global permitió cotejar cada cierre sin ajuste por dividendos al centavo. Su campo `a` de diciembre se comparó con Yahoo como una serie de contraste aparte. La fecha de inicio que identifica ese registro mensual se conserva solo como período, mientras que la fecha real del último cierre proviene de Yahoo.

Se tomaron de Yahoo los precios `indicators.adjclose[0].adjclose`, ya ajustados por splits y distribuciones. Para LLY se trata de la acción ordinaria de NYSE. Para NVO se trata del ADR en USD, equivalente a una acción B, con el split 2:1 confirmado al 20 de septiembre de 2023. Las 24 fechas exdividendo de LLY y las 12 de NVO coinciden entre Yahoo y Marilux. Los 24 importes de LLY coinciden. En NVO hay diferencias de importe aun comparando sobre una base de desdoblamiento equivalente. Queda pendiente atribuir esas diferencias a reglas específicas del proveedor, del emisor o del depositario. La serie auditada aplica únicamente los ajustes ya incorporados por Yahoo. [Fuentes de mercado y split](company_sources.md) · [Eventos comparados](company_corporate_actions.csv)

## Cálculos

`P` representa cierres ajustados en USD, `I` ingresos reportados y `B` beneficio neto reportado. Cada cálculo se efectúa por separado por empresa.

| Métrica | Fórmula |
| --- | --- |
| Rentabilidad anual | Pₜ / Pₜ₋₁ − 1 |
| Rentabilidad acumulada | P₂₀₂₅ / P₂₀₂₀ − 1 |
| CAGR bursátil | (P₂₀₂₅ / P₂₀₂₀)^(1/5) − 1 |
| Crecimiento acumulado de ingresos | I₂₀₂₅ / I₂₀₂₁ − 1 |
| CAGR de ingresos | (I₂₀₂₅ / I₂₀₂₁)^(1/4) − 1 |
| Margen neto en porcentaje | Bₜ / Iₜ × 100 |

Se analizaron **cinco intervalos bursátiles** y **cuatro intervalos de ingresos**. Los números se leen directamente como decimales. Los cálculos usan 50 cifras de precisión decimal. El CSV entrega la razón en `value_decimal` y su equivalente porcentual en `value_percent`. El texto y las tablas de presentación redondean al final. Las cifras monetarias de ambas empresas permanecen en sus monedas originales.

Las rentabilidades corresponden a la serie histórica ajustada del proveedor. El tratamiento personal de impuestos, retenciones, comisiones, inflación y tipo de cambio queda fuera de este cálculo. El uso aprobado es la **simulación basada en repetición hipotética de rentabilidad histórica**. Los CAGR para presentación son 46,32 % para LLY y 9,67 % para NVO ADR. Los cálculos conservan el valor decimal completo. La diferencia de 0,54 puntos porcentuales para NVO frente a S&P queda registrada como sensibilidad al proveedor. [Decisión V1](DECISION_V1.md) · [Tasas de entrada](company_simulation_inputs.csv)
