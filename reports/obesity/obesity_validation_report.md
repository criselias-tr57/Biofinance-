# Validación final del módulo de obesidad

## Horizontes de esta entrega

El ajuste termina en **2022** y el último dato publicado en la revisión archivada corresponde a **2024**. El año base de consulta se obtuvo de la fecha del **8 de diciembre de 2026** en Chile. La base está a **4 años del fin de ajuste**. Los años objetivo **2031** y **2036** quedan, respectivamente, a **9 y 14 años del fin de ajuste** y a **7 y 12 años del último dato OMS**.

| Modelo | 2031, +5 años (%) | 2036, +10 años (%) |
| --- | ---: | ---: |
| Exponencial | 19,65 | 22,39 |
| Logarítmico | 13,74 | 14,05 |
| Lineal | 17,40 | 18,77 |

Los resultados posteriores a 2024 proceden de las ecuaciones de BioFinance. La distancia desde el último año de ajuste obliga a interpretar con cautela la extrapolación, incluso cuando el valor queda entre 0 y 100 %. Esta entrega contiene puntos estimados por el modelo con fines educativos. Los límites de incertidumbre de la OMS corresponden a sus estimaciones históricas. [Horizontes de consulta, con derivadas](obesity_projection_horizons.csv) · [Gráfico](obesity_projection_horizons.png) · [Respaldo académico 2027 y 2032](proyecciones.csv)

## Comprobaciones ejecutadas

- Las **15 pruebas unitarias** pasaron. Cubren las derivadas, el ajuste en escala original, las divisiones temporales, una prueba de fuga de información futura, el cambio de año en la zona de Chile, la protección de proyecciones fuera de rango, la generación de reportes y la reproducción de los CSV desde el JSON.
- Se mantuvieron los valores de precisión completa de los tres modelos definitivos. El reporte de parámetros previo y las proyecciones académicas se conservaron como respaldo. Los parámetros retrospectivos están en un archivo separado. [Parámetros definitivos](parametros.csv) · [Evaluación retrospectiva](obesity_backtesting_report.md)
- Se cotejaron los hashes del JSON original, los dos CSV aprobados y las dos copias de respaldo de 2024. El CSV proviene del adjunto. El Excel procede del enlace oficial de la OMS con el mismo nombre y fecha. Se verificó la concordancia de los 33 años y los dos límites de los datos mundiales dentro de la precisión numérica de los archivos. El límite de transferencia impidió cotejar el Excel adjunto byte a byte con la copia oficial. [Procedencia y hashes](../../docs/sources/obesity_sources.md)
- Los tres archivos del módulo de diabetes se compararon byte a byte con su respaldo. El ZIP de esta entrega se limita al módulo de obesidad. El manifiesto `SHA256SUMS.txt` permite verificar los archivos incluidos.
