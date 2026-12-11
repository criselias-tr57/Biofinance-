# Metodología de BioFinance

## Diabetes

El Atlas de la IDF estima el número mundial de adultos de 20 a 79 años con diabetes. La serie contiene cinco estimaciones históricas (2000, 2011, 2019, 2021 y 2024) y una proyección externa (2050). El ejercicio temporal propuesto ajustaría hasta 2021 y contrastaría con 2024. Después de esa evaluación, un ajuste exploratorio podría usar las cinco estimaciones históricas. El valor de 2050 se reserva para un contraste externo. Los denominadores exactos de 2019 y 2021 siguen ausentes y las metodologías varían entre ediciones. El ajuste de diabetes queda pendiente. [Metodología de diabetes](sources/diabetes_methodology.md)

## Auditoría empresarial y alcance del futuro simulador

Los ingresos, beneficios y las ventas por producto de 2021–2025 conservan sus cifras reportadas y monedas originales. El rendimiento bursátil se calcula por instrumento con seis cierres ajustados de Yahoo Finance en USD, desde 2020 hasta 2025. El CAGR es `(P_2025/P_2020)^(1/5) − 1`. El CAGR de ingresos cubre cuatro intervalos y mide otra variable.

La futura simulación aplicará `V(t) = C₀ × (1 + r)^t` con una tasa histórica propia del instrumento y capital hipotético. Ilustrará lo que ocurriría si el mismo ritmo se repitiera. La auditoría documenta diferencias entre proveedores y el alcance de sus ajustes. Las tasas carecen de valor predictivo y la variación epidemiológica no determina el retorno de una acción. [Metodología financiera](../company_audit/company_methodology.md) · [Decisión V1](../company_audit/DECISION_V1.md)

## Obesidad

### Datos y períodos

Se ajustaron tres funciones con los **33 registros anuales de 1990 a 2022** de la revisión OMS 2026. Sea `t = año − 1990`. El valor `O(t)` representa prevalencia estandarizada por edad en porcentaje. Cada año recibió el mismo peso en los tres ajustes. Los años **2023 y 2024** se reservaron para evaluación temporal. Proceden de la misma revisión epidemiológica y sus estimaciones provienen de un modelo de la OMS que abarca el intervalo completo. Por eso, la prueba de BioFinance mide la extrapolación temporal respecto de la serie publicada y carece de independencia científica. [Serie aprobada](../data/epidemiology/obesity_who.csv) · [Fuentes y población estudiada](sources/obesity_sources.md)

### Ajuste en la escala original

En cada caso se minimizó la suma `Σ (OMSᵢ − O(tᵢ))²` en la escala porcentual. El exponencial usa mínimos cuadrados no lineales con SciPy, con `a ≥ 0`, inicialización `a = promedio de los 33 valores` y `k = 0`, y jacobiano analítico. El logarítmico y el lineal usan mínimos cuadrados ordinarios, con columnas `1` y `ln(1+t)` o `1` y `t`, respectivamente. El logaritmo se aplica al tiempo en el modelo logarítmico. La variable de prevalencia permanece en su escala original en los tres ajustes.

| Modelo | Ecuación ajustada |
| --- | --- |
| Exponencial | O(t) = 6,742973239 × exp(0,02609264198 × t) |
| Logarítmico | O(t) = 3,474567734 + 2,746437880 × ln(1+t) |
| Lineal | O(t) = 6,168374961 + 0,2740552492 × t |

Los coeficientes de la tabla se redondean para lectura. Las tablas de resultados conservan los valores de cálculo. [Parámetros completos](../reports/obesity/parametros.csv)

### Evaluación y selección

Un residuo es la estimación de la OMS menos el valor del modelo. Un residuo negativo indica que el modelo sobreestima la prevalencia publicada. El MAE es el promedio de las magnitudes de los residuos. El RMSE es la raíz cuadrada del promedio de los residuos cuadrados y da más peso a los errores grandes. Ambos se expresan en puntos porcentuales. R² se calculó como `1 − SSE/SST`, usando la variación de la OMS dentro de cada período. Con dos años reservados, R² es muy sensible a la diferencia entre esos dos valores y se informa como diagnóstico complementario.

| Modelo | MAE de ajuste (pp) | RMSE de ajuste (pp) | R² de ajuste | MAE 2023–2024 (pp) | RMSE 2023–2024 (pp) | R² 2023–2024 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exponencial | 0,085 | 0,095 | 0,9987 | 0,199 | 0,199 | 0,0422 |
| Logarítmico | 1,016 | 1,210 | 0,7864 | 2,764 | 2,769 | −183,9293 |
| Lineal | 0,176 | 0,208 | 0,9937 | 0,614 | 0,618 | −8,2029 |

Se seleccionó el exponencial para la demostración educativa porque obtuvo el RMSE más bajo en **2023–2024**, el criterio fijado antes del ajuste. También obtuvo el menor RMSE durante el ajuste. Su pendiente aumenta en el tiempo y reproduce mejor la curvatura de este tramo. El lineal conserva una pendiente constante y el logarítmico reduce su pendiente con el tiempo. El exponencial sobreestimó los dos años evaluados en **0,192 y 0,206 pp**, respectivamente. Con solo dos años de prueba, la selección se limita a esta comparación. [Métricas completas](../reports/obesity/metricas.csv) · [Residuos por año](../reports/obesity/residuos.csv) · [Gráfico de residuos](../reports/obesity/residuos.png)

### Derivadas, horizonte académico y año de consulta

- **Exponencial.** O′(t) = a × k × exp(kt) = k × O(t).
- **Logarítmico.** O′(t) = b / (1+t).
- **Lineal.** O′(t) = b.

La derivada indica a qué ritmo cambia la prevalencia estimada en ese momento. Una derivada de 0,46 pp por año significa que, cerca de ese año, el modelo pasa de un valor como 17,71 % a aproximadamente 18,17 % después de un año si el ritmo local se mantiene. Es un cambio en puntos porcentuales. La tasa relativa `k` del exponencial tiene unidades de año⁻¹. [Gráfico de la derivada](../reports/obesity/derivadas.png)

| Modelo | 2027, a 5 años (%) | Derivada 2027 (pp/año) | 2032, a 10 años (%) | Derivada 2032 (pp/año) |
| --- | ---: | ---: | ---: | ---: |
| Exponencial | 17,71 | 0,462 | 20,17 | 0,526 |
| Logarítmico | 13,46 | 0,072 | 13,80 | 0,064 |
| Lineal | 16,31 | 0,274 | 17,68 | 0,274 |

La tabla anterior conserva los horizontes académicos calculados desde **2022**, último año del ajuste. El último año publicado en la serie OMS utilizada es **2024**. Para consultas nuevas, Python toma el año actual de Chile en la zona `America/Santiago`, con una opción de indicar explícitamente un año base desde 2024. El modelo se evalúa en el año base más 5 y más 10, usando siempre `t = año evaluado − 1990` y los mismos parámetros definitivos. La salida registra cuántos años separan al año base y al año objetivo del último año de ajuste. [Horizontes académicos](../reports/obesity/proyecciones.csv) · [Horizontes de consulta](../reports/obesity/obesity_projection_horizons.csv) · [Gráfico de consulta](../reports/obesity/obesity_projection_horizons.png)

Los valores posteriores a **2024** son extrapolaciones educativas de BioFinance. Su divergencia muestra la sensibilidad a la forma de la curva, sobre todo al prolongar el horizonte desde 2022. Los intervalos del archivo fuente corresponden a las estimaciones de la OMS. BioFinance presenta proyecciones puntuales sin intervalos predictivos propios. Si una extrapolación sale de **0–100 %**, la tabla la marca como inaplicable y la figura omite ese tramo.

### Evaluaciones retrospectivas

Se vuelve a ajustar temporalmente cada modelo solo con el tramo inicial de cada prueba. Los tres primeros cortes evalúan cinco años posteriores y el último evalúa dos. Las métricas y los residuos usan la escala original porcentual. Los parámetros y las métricas de cada ajuste temporal se registran por separado. El año de consulta y las retrospectivas operan con rutas distintas en el código para preservar los parámetros definitivos. [Informe retrospectivo](../reports/obesity/obesity_backtesting_report.md) · [Resultados completos](../reports/obesity/obesity_backtesting.csv)

### Reproducción

Desde la carpeta raíz, `python -m src.obesity_report` reproduce el respaldo académico y `python -m src.obesity_validation` genera retrospectivas y horizontes desde el año actual. Usa `--output-dir` para reproducir tablas y figuras fuera del directorio aprobado `reports/obesity/`. El [README](../README.md) reúne los comandos para verificar la captura y ejecutar las pruebas.
