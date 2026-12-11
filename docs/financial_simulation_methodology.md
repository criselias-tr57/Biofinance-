# Motor matemático financiero de BioFinance V1

El motor ofrece una **simulación basada en repetición hipotética de rentabilidad histórica** para Eli Lilly (LLY) y Novo Nordisk ADR (NVO). Usa la tasa anualizada histórica de cada instrumento, calculada con cierres ajustados de Yahoo Finance en USD entre 2020 y 2025. Lee `cagr_decimal` con toda la precisión del CSV aprobado. El porcentaje redondeado sirve para presentación y para detectar inconsistencias en el archivo. [Tasas aprobadas](../company_audit/company_simulation_inputs.csv) · [Decisión V1](../company_audit/DECISION_V1.md) · [Metodología bursátil](../company_audit/company_methodology.md)

## Fórmulas

- **Capital acumulado.** $C(t)=C_0(1+r)^t$. $C_0$ es el capital ficticio inicial, $r$ es el CAGR expresado como fracción y $t$ son los años transcurridos. El motor devuelve un punto por año desde $t=0$ hasta el año 5 o 10.
- **Derivada.** $C'(t)=C_0(1+r)^t\ln(1+r)$. Es la velocidad instantánea de cambio en unidades monetarias por año si se prolonga el modelo a tiempos fraccionarios. Con una tasa negativa es negativa, y con tasa cero vale cero. Una derivada positiva indica crecimiento local de la curva bajo el supuesto de repetición.
- **Tiempo hasta un objetivo.** $t=\ln(C_{\mathrm{objetivo}}/C_0)/\ln(1+r)$. El logaritmo permite despejar el tiempo del exponente. Si el objetivo es igual al capital inicial, se alcanza en el año cero. Si la tasa es cero y el objetivo es distinto, o si la curva se mueve en sentido opuesto, el objetivo es inalcanzable para $t\geq0$. Los tiempos alcanzables pueden ser fraccionarios y superar el horizonte de la tabla. Esos valores prolongan matemáticamente el mismo supuesto.
- **Ganancia o pérdida nominal.** $C(t)-C_0$ al final del horizonte. La variación acumulada es $100\,(C(t)-C_0)/C_0$.

## Uso desde Python

```python
from src.financial_simulation import simulate

result = simulate("LLY", "100000", 5, target_capital="250000")
```

La función recibe el ticker, el capital inicial, un horizonte entero de 5 o 10 años y, opcionalmente, un objetivo. Para representar importes con decimales exactos, se pueden pasar cadenas con punto decimal o valores `Decimal`. El resultado incluye la tasa auditada, una tabla anual con capital y derivada, el capital final, la ganancia o pérdida nominal, la variación acumulada y el tiempo al objetivo. Si `target_capital` es `None`, no se solicitó un objetivo. Si hay un objetivo y `target_years` es `None`, la curva no llega a ese valor para tiempos no negativos. Los datos de tasa ausentes o inconsistentes producen `RateDataError` y detienen el cálculo.

Se usa aritmética decimal con 64 cifras significativas y no se redondea a centavos en el motor. Los importes iniciales y los objetivos deben ser positivos, finitos y como máximo **10¹⁵ unidades monetarias**, un límite técnico elegido para el prototipo. Se rechazan las entradas fuera del dominio y los cálculos que exceden el rango numérico. Las pruebas de tasas negativas y nulas usan CSV temporales ficticios. La función pública toma siempre la tasa del instrumento que figura en el CSV de V1.

## Alcance y límites

Un CAGR resume el rendimiento de un período pasado. Repetirlo durante 5 o 10 años es un supuesto educativo, sin valor predictivo. El modelo tiene una tasa constante y puede producir valores elevados al repetirla. El cálculo omite la volatilidad, los impuestos, las comisiones, la inflación y las conversiones de moneda. El capital se mantiene en la unidad monetaria de entrada. Las estimaciones epidemiológicas carecen de efecto sobre esta fórmula. [Auditoría y discrepancias](../company_audit/informe_auditoria.md)

## Pruebas

Desde la raíz del repositorio ejecuta `python -B -m unittest discover -s tests -p test_financial_simulation.py -v`. El motor usa la biblioteca estándar de Python.
