# Modelo exponencial educativo de diabetes

## Fuentes y población

La serie aprobada contiene cinco estimaciones históricas de la IDF (2000, 2011, 2019, 2021 y 2024) y la proyección externa de 2050. Todas corresponden a cantidades mundiales estimadas de personas de 20 a 79 años. Los cambios en las fuentes, su cobertura y los métodos de estimación entre ediciones limitan la interpretación de la curva como cambio epidemiológico comparable. Los denominadores exactos de 2019 y 2021 siguen ausentes. El ajuste usa el número de personas, por lo que no necesita completar esas celdas ni convertir las cifras en prevalencias. [CSV aprobado](../../data/epidemiology/diabetes_idf.csv) · [Fuentes de cada edición](diabetes_sources.md) · [Comparabilidad y unidades](diabetes_methodology.md) · [Portal mundial de la IDF](https://diabetesatlas.org/data-by-location/global/)

## Fórmulas y ajuste

Sea $t=\mathrm{año}-2000$. Se ajusta $\ln D=a+kt$ por mínimos cuadrados ordinarios, dando el mismo peso a cada registro, aunque los intervalos entre años sean distintos. El procedimiento minimiza $\sum_i(\ln D_i-a-kt_i)^2$, la suma de errores cuadrados en **escala logarítmica**. Las diferencias multiplicativas son las que determinan el ajuste. Una vez calculados $a$ y $k$, se aplica la exponencial para volver a personas.

- **Población estimada.** $D(t)=D_0e^{kt}$, con $D_0=e^a$. $D_0$ es la población ajustada para el año 2000.
- **Crecimiento.** $k$ es la tasa continua en año⁻¹. La variación porcentual que implica un año de la curva es $100(e^k-1)$.
- **Derivada.** $D'(t)=kD_0e^{kt}=kD(t)$, en personas por año. Describe la velocidad instantánea de la curva. El gráfico la expresa en millones de personas por año para facilitar la lectura.

| Ajuste | Datos usados | $D_0$ (personas) | $k$ (año⁻¹) | Variación efectiva anual | MAE en personas durante el ajuste | RMSE en personas durante el ajuste |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Retrospectivo | 2000, 2011, 2019, 2021 | 162.665.368,43 | 0,05836976027459 | 6,0107 % | 28.950.776 | 33.805.006 |
| Definitivo | 2000, 2011, 2019, 2021, 2024 | 165.694.487,92 | 0,05561137655163 | 5,7187 % | 26.772.357 | 33.886.257 |

El MAE es la media de las magnitudes de las diferencias y el RMSE es la raíz cuadrada de la media de sus cuadrados. Ambas métricas se calcularon en personas después de aplicar la exponencial, para facilitar la interpretación. El RMSE en escala logarítmica, la escala del ajuste, fue **0,09876** para el retrospectivo y **0,09662** para el definitivo. Las cifras de la tabla se redondearon para su presentación.

## Validación y extrapolaciones

La comparación retrospectiva ajusta con los cuatro puntos hasta 2021 y evalúa 2024 en un paso separado. El ajuste definitivo incorpora los cinco puntos históricos y mantiene el registro de 2050 fuera del entrenamiento y de la selección de parámetros. En las comparaciones, la diferencia se calcula como modelo menos IDF y el porcentaje divide esa diferencia por la cantidad IDF.

| Ejercicio | Año | BioFinance (personas) | Referencia IDF (personas) | Diferencia en personas | Diferencia porcentual |
| --- | ---: | ---: | ---: | ---: | ---: |
| Validación retrospectiva | 2024 | 660.217.537 | 588.715.600 | +71.501.937 | +12,15 % |
| Proyección educativa a 5 años | 2029 | 831.204.271 | | | |
| Proyección educativa a 10 años | 2034 | 1.097.656.203 | | | |
| Contraste con proyección externa | 2050 | 2.672.352.597 | 852.472.100 | +1.819.880.497 | +213,48 % |

Las diferencias de la validación retrospectiva son positivas. Por lo tanto, el error absoluto de 2024 es de **71.501.937 personas** y el error porcentual absoluto es de **12,15 %**. El ejercicio usa un solo año reservado. Los horizontes de **2029 y 2034** se cuentan desde **2024**. La derivada del ajuste definitivo es de **46.224.414 personas por año** en 2029 y **61.042.172 personas por año** en 2034.

La brecha de 2050 mide la diferencia entre dos proyecciones. El tamaño de la brecha muestra cuánto puede amplificarse el supuesto de crecimiento constante cuando se extrapola durante décadas. Estas cantidades son ejercicios educativos y carecen de intervalos predictivos propios. Con cinco puntos, intervalos irregulares y cambios de metodología entre ediciones, la trayectoria exponencial debe interpretarse con cautela. [Proyección externa de la IDF](https://pubmed.ncbi.nlm.nih.gov/41412135/)

## Reproducción

Desde la raíz del proyecto, `python -B -m src.diabetes_report` reproduce los tres archivos en `reports/diabetes/`. Usa `--output-dir` para generar una copia de los resultados en otro directorio. Las pruebas específicas se ejecutan con `python -B -m unittest discover -s tests -p test_diabetes_models.py -v`. [Resultados](../../reports/diabetes/resultados.csv) · [Ajuste y proyecciones](../../reports/diabetes/ajuste_y_proyecciones.png) · [Derivada](../../reports/diabetes/derivada.png)
