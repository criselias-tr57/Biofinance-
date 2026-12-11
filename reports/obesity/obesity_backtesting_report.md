# Evaluaciones retrospectivas de obesidad

Para cada corte se ajustaron los tres modelos únicamente con los años indicados en la columna de ajuste. La evaluación utiliza los años posteriores reservados. Se trabajó sobre la prevalencia porcentual de la revisión OMS 2026, con la misma función objetivo de mínimos cuadrados para los tres modelos. Los parámetros de cada corte se guardan como temporales. [Método y ecuaciones definitivas](../../docs/METHODOLOGY.md) · [Parámetros y métricas por corte](obesity_backtesting.csv)

## Resultados fuera del período de ajuste

MAE y RMSE se expresan en puntos porcentuales. El residuo es la estimación de la OMS menos el modelo. Un residuo negativo indica sobreestimación y uno positivo indica subestimación.

| Prueba | Ajuste | Evaluación | Modelo | MAE (pp) | RMSE (pp) | R² | Sobreestima / subestima |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1990–2005 | 2006–2010 · 5 años | Exponencial | 0,035 | 0,047 | 0,986 | 4 / 1 |
| 1 | 1990–2005 | 2006–2010 · 5 años | Logarítmico | 1,409 | 1,442 | −11,986 | 0 / 5 |
| 1 | 1990–2005 | 2006–2010 · 5 años | Lineal | 0,294 | 0,304 | 0,425 | 0 / 5 |
| 2 | 1990–2010 | 2011–2015 · 5 años | Exponencial | 0,193 | 0,205 | 0,768 | 5 / 0 |
| 2 | 1990–2010 | 2011–2015 · 5 años | Logarítmico | 1,794 | 1,823 | −17,400 | 0 / 5 |
| 2 | 1990–2010 | 2011–2015 · 5 años | Lineal | 0,312 | 0,322 | 0,426 | 0 / 5 |
| 3 | 1990–2015 | 2016–2020 · 5 años | Exponencial | 0,255 | 0,265 | 0,683 | 5 / 0 |
| 3 | 1990–2015 | 2016–2020 · 5 años | Logarítmico | 2,303 | 2,332 | −23,500 | 0 / 5 |
| 3 | 1990–2015 | 2016–2020 · 5 años | Lineal | 0,448 | 0,461 | 0,044 | 0 / 5 |
| 4 | 1990–2022 | 2023–2024 · 2 años | Exponencial | 0,199 | 0,199 | 0,042 | 2 / 0 |
| 4 | 1990–2022 | 2023–2024 · 2 años | Logarítmico | 2,764 | 2,769 | −183,929 | 0 / 2 |
| 4 | 1990–2022 | 2023–2024 · 2 años | Lineal | 0,614 | 0,618 | −8,203 | 0 / 2 |

El exponencial obtuvo el menor RMSE en cada corte y sobreestimó en 16 de los 17 años evaluados entre las cuatro pruebas. El lineal subestimó en los 17. El logarítmico también subestimó en los 17 y obtuvo el mayor RMSE en cada corte. Su pendiente decreciente describe mal el crecimiento de estos intervalos. El resultado se registra como limitación del modelo logarítmico, cuyas ecuación y derivada se conservan para el trabajo académico.

Los tres horizontes de cinco años se muestran por separado del de dos años, sin combinar sus métricas en una puntuación común. El R² de 2023–2024 usa solo dos valores y puede cambiar mucho ante variaciones pequeñas. Todos los puntos provienen de estimaciones de una misma revisión de la OMS. Las pruebas separan los años utilizados por BioFinance, pero el suavizado y las fuentes de la serie OMS pueden vincular los períodos. La evaluación es temporal y educativa. Carece de independencia científica y no garantiza la precisión fuera de los años examinados.

[Gráfico de RMSE](obesity_backtesting_errors.png) · [Gráfico de residuos](obesity_backtesting_residuals.png) · [51 residuos de evaluación](obesity_backtesting_residuals.csv)
