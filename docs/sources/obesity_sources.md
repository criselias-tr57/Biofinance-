# Fuentes de epidemiología de obesidad

## Fuente principal aprobada

- **Organización Mundial de la Salud, Global Health Observatory (OMS/GHO).** La API OData publica el indicador `NCD_BMI_30A`, prevalencia de obesidad con IMC ≥ 30 kg/m² estandarizada por edad. El equipo aprobó la revisión metodológica de 2026 como fuente principal de BioFinance el 8 de diciembre de 2026. [Respuesta del indicador](https://ghoapi.azureedge.net/api/NCD_BMI_30A) · [Documentación de la API](https://www.who.int/data/gho/info/gho-odata-api)
- **Captura original.** El cuerpo JSON sin filtrar se extrajo el **7 de diciembre de 2026**, en horario de Chile. Contiene 28.350 registros de 1980 a 2024 para todas las desagregaciones disponibles. El campo `Date` de la respuesta indica **27 de mayo de 2026** y conserva la marca horaria `2026-05-27T16:07:31.457+02:00`. La captura se conserva byte por byte en [el JSON original](../../data/epidemiology/obesity_who_ncd_bmi_30a_raw_2026-05-27.json). Su SHA-256 es `1ce4af9d5869d866e78742480ff28ddcd4e9b9e0083ff19e9edf1a7d6aa62b15`.
- **Metadatos de la OMS.** La ficha define el indicador para adultos de **18 años o más** y documenta el modelo, la estandarización por edad y la agregación mundial. [Registro de metadatos de la OMS](https://www.who.int/data/gho/indicator-metadata-registry/imr-details/2389)

## Antecedentes científicos por revisión

- **NCD-RisC, Nature, 2026.** El estudio analiza 1980–2024 con **4.050 estudios poblacionales** y alrededor de **232 millones de participantes** con mediciones de peso y estatura. La cifra de participantes abarca a personas desde los 5 años. El artículo presenta por separado los análisis de adultos de **20 años o más**. El repositorio asociado conserva los datos y el código estadístico. [Artículo en Nature](https://doi.org/10.1038/s41586-026-10383-0) · [Datos y código en Zenodo](https://doi.org/10.5281/zenodo.20161247)
- **NCD-RisC, The Lancet, 2024.** Esta investigación anterior abarca 1990–2022 y reúne **3.663 estudios representativos** con **222 millones de participantes**, entre niños, adolescentes y adultos. Se conserva como antecedente de la revisión histórica. [Artículo en The Lancet](https://doi.org/10.1016/S0140-6736(23)02750-2)

## Respaldo de datos OMS 2024

- **CSV original.** Se conserva `BEFA58B_ALL_LATEST.csv` tal como lo adjuntó el equipo. SHA-256 `3208c671394a17193b043a6d70ef28b618d794a573062c664317ac27fb2bf2dd`. [CSV original](../../data/epidemiology/who_2024_originals/BEFA58B_ALL_LATEST.csv) · [Indicador de la OMS](https://data.who.int/indicators/i/BEFA58B)
- **Libro oficial.** `be2beee_20240603_0.xlsx` supera el límite de 32 MiB del mecanismo de transferencia de adjuntos. Se archivó el original servido por la OMS con el mismo nombre y fecha de publicación del archivo. SHA-256 `b46dc1869d73f07b603f00f3969a9a458602003595951e9b841991673ab67192`. La comparación byte a byte con el adjunto sigue sin verificarse. El cotejo de datos se hizo entre esta copia oficial y el CSV recibido. [Libro conservado](../../data/epidemiology/who_2024_originals/be2beee_20240603_0.xlsx) · [Descarga oficial de la OMS](https://datasafe-h5afbhf4gwctabaa.z01.azurefd.net/api/Download/STR/BE2BEEE/2024-06-03/be2beee_20240603_0.xlsx)

## World Obesity Atlas 2025

La World Obesity Federation presenta cantidades absolutas de adultos de **20 años o más**, expresadas en **personas**. Estos registros se mantienen en un archivo independiente de los CSV de la OMS. [CSV del World Obesity Atlas](../../data/epidemiology/obesity_wof.csv)

- **2010, estimación histórica.** 524 millones de adultos con obesidad.
- **2030, proyección externa.** 1.130 millones de adultos con obesidad.

El Atlas reúne estimaciones de NCD-RisC de 2024, datos de población de la ONU y proyecciones de la World Obesity Federation. La cantidad absoluta de personas y la prevalencia estandarizada de la OMS representan magnitudes distintas. El dato de 2030 queda reservado como proyección externa. [World Obesity Atlas 2025](https://www.worldobesity.org/resources/resource-library/world-obesity-atlas-2025) · [Tabla 1.1 del informe](https://s3-eu-west-1.amazonaws.com/wof-files/World_Obesity_Atlas_2025_rev1.pdf)
