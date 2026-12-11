# Metodología de la serie de obesidad

## Definición y extracción

La serie representa la prevalencia mundial anual de obesidad, en porcentaje estandarizado por edad, en adultos de **18 años o más** de ambos sexos. La OMS define el umbral de obesidad como **IMC ≥ 30 kg/m²**. La población de la serie corresponde a la ficha del indicador OMS. Los análisis de adultos del artículo de *Nature* usan un umbral de edad de **20 años**. [Ficha de la OMS](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/2389) · [Artículo en Nature](https://doi.org/10.1038/s41586-026-10383-0)

Se seleccionaron los registros mundiales publicados por la OMS con `SpatialDimType = GLOBAL`, `SpatialDim = GLOBAL`, `Dim1Type = SEX`, `Dim1 = SEX_BTSX`, `Dim2Type = AGEGROUP`, `Dim2 = AGEGROUP_YEARS18-PLUS`, `TimeDimType = YEAR` e `IndicatorCode = NCD_BMI_30A`. Se trasladaron `TimeDim`, `NumericValue`, `Low` y `High` sin redondear ni interpolar. En los CSV, `WHO_GHO` identifica la fuente, `NCD-RisC_2026` identifica la revisión metodológica y `updated_on` registra la fecha informada por la API. Todas las filas son estimaciones epidemiológicas históricas. [API de la OMS](https://ghoapi.azureedge.net/api/NCD_BMI_30A) · [Procedencia y fechas](obesity_sources.md)

La OMS documenta una metarregresión bayesiana jerárquica sobre estudios con mediciones de peso y estatura. Los límites de incertidumbre proceden de la distribución posterior. Para el agregado mundial, la OMS pondera por población los resultados de los países dentro de cada grupo de edad. La prevalencia estandarizada usa los pesos de la población estándar de la OMS. BioFinance conserva el agregado mundial publicado. [Método de estimación y agregación de la OMS](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/2389)

## Períodos y uso previsto

- [Serie principal](../../data/epidemiology/obesity_who.csv). 33 estimaciones anuales entre **1990 y 2022**. Este es el período autorizado para el ajuste futuro.
- [Serie completa de referencia](../../data/epidemiology/obesity_who_global_1980_2024.csv). 45 estimaciones anuales entre **1980 y 2024** de la misma revisión. **2023 y 2024** alimentan exclusivamente la evaluación temporal. El período de ajuste sigue siendo 1990–2022.

Los tres modelos y el protocolo de evaluación se describen en el documento metodológico del proyecto. [Modelos matemáticos de obesidad](../METHODOLOGY.md)

## Diferencias entre las revisiones de 2024 y 2026

Las cifras de 2024 se comprobaron en el CSV adjuntado por el equipo y en el libro homónimo descargado del portal oficial. Ambos contienen los 33 registros de 1990–2022 para el indicador `NCD_BMI_30A`, código mundial M49 `1`, ambos sexos `TOTAL` y edad `Y_GE18`. Se cotejaron el valor central y los dos límites de los 33 años. Las diferencias de representación decimal entre CSV y Excel son como máximo de 10⁻¹⁵ puntos porcentuales. Las cifras de 2026 proceden de la respuesta archivada de la API. La diferencia corresponde a **2026 menos 2024**, en puntos porcentuales. [Procedencia y hashes de ambos archivos](obesity_sources.md)

- **1990.** 6,596880 % en la versión 2024 y 6,667749600 % en la versión 2026. Diferencia de **+0,070869600 puntos porcentuales**.
- **2022.** 15,785228 % en la versión 2024 y 15,368867000 % en la versión 2026. Diferencia de **−0,416361000 puntos porcentuales**.

Los cambios son compatibles con una revisión de las estimaciones. Cuantificar la contribución de cada cambio de insumos o metodología requeriría cotejar la documentación y las series completas de ambas revisiones. Los CSV contienen exclusivamente valores de la extracción OMS de 2026. Las cifras absolutas del World Obesity Atlas 2025 se registran por separado en la documentación de fuentes. [Antecedentes de ambas revisiones y del Atlas](obesity_sources.md)

## Validaciones ejecutadas

- Ambas series tienen exactamente un registro por año en su intervalo, sin años faltantes, duplicados ni campos vacíos.
- Cada fila cumple `0 ≤ uncertainty_lower_pct ≤ prevalence_pct ≤ uncertainty_upper_pct ≤ 100`. Los tres valores se cotejaron con el JSON original usando decimales.
- Se verificaron la cobertura mundial, ambos sexos, la edad mínima de 18 años, el umbral de 30 kg/m² y la estandarización por edad asociada al código del indicador.
- Las 33 filas de la serie principal coinciden con el subconjunto 1990–2022 de la serie completa y con la selección mundial cotejada previamente contra la API. El JSON original conserva su SHA-256.
