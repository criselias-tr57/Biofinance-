# Validación del respaldo maestro de BioFinance V1

Corte del 11 de diciembre de 2026. La consolidación se verificó con Python 3.12.14 en un entorno virtual nuevo de Linux, a partir de archivos copiados y con salidas temporales separadas.

## Cotejos

| Comprobación | Resultado |
| --- | --- |
| Diabetes | Seis filas sin duplicados, cinco estimaciones históricas y una proyección externa para 2050. Adultos de 20 a 79 años, cantidades positivas y denominadores de 2019 y 2021 ausentes. CSV y ambos documentos idénticos a su respaldo. |
| Obesidad | JSON original verificado por SHA-256. Los dos CSV se reprodujeron byte por byte desde la captura. Se confirmaron 33 años de ajuste, 45 de referencia, 2023–2024 reservados, límites de incertidumbre coherentes y archivos independientes de la OMS 2024 y WOF. |
| Modelos y gráficos | Se reprodujeron las siete tablas de resultados, con tolerancia numérica absoluta y relativa de 1e-9. Los seis PNG generados coincidieron byte por byte con los archivados. Las salidas incluyen derivadas, evaluación retrospectiva y horizontes. |
| Auditoría empresarial | `auditar.py --check` cotejó sus siete CSV derivados. Se verificaron 23 originales identificados en el inventario, incluidas dos series diarias de Yahoo con 1.508 observaciones cada una. Se conservan las discrepancias, los eventos y los datos de contraste. |
| Tasas V1 | Coinciden dígito por dígito con las métricas de origen: LLY `0.4632194577491145773815021903583640579253606927565`, NVO `0.0967376383602197041202932404410296745301897494591`. Ambas usan cinco intervalos de Yahoo en USD. |
| Rutas y formatos | Se abrieron todos los Markdown como UTF-8, se resolvieron sus enlaces a archivos internos y se leyó cada CSV con comprobación estricta de encabezado y columnas. Se verificaron las copias de los originales académicos. |
| Pruebas existentes | 15 de obesidad y 7 de auditoría aprobadas, con dependencias instaladas de nuevo. |
| Integridad del respaldo | Se comprobó la apertura y el CRC del ZIP, su raíz única, el inventario de rutas y el SHA-256 de cada archivo después de extraerlo. Los análisis y las suites también se ejecutaron desde la copia extraída. |
| Datos y ZIP anteriores | Los archivos previamente aprobados de datos, modelos, gráficos, fuentes y auditoría conservan sus bytes. Se cotejaron los SHA-256 de los tres ZIP anteriores antes y después de la consolidación. |

[Inventario maestro](master_file_inventory.csv) · [Salida de pruebas](master_test_results.txt) · [Manifiesto SHA-256](../SHA256SUMS.txt)

## Consolidación

- Se ampliaron los documentos de contexto, metodología y decisiones, y se añadieron instrucciones para agentes, requisitos y pauta académica con rúbrica y plantilla originales.
- La exportación preliminar de cuatro columnas de obesidad se retiró de la raíz consolidada tras constatar que repetía los mismos 33 registros de esas columnas de la serie aprobada. Se conservó una copia fuera del ZIP maestro. El original de la OMS, la serie aprobada, la serie ampliada y la revisión 2024 siguen disponibles.
- El ZIP recibido en `company_audit/originales/` es evidencia de la investigación preliminar. Los CSV de uso V1 están directamente en `company_audit/`. Las series de contraste mantienen su procedencia, y en NVO queda registrada la diferencia de 0,54 puntos porcentuales del CAGR frente a S&P Global.
- Se adaptó exclusivamente el empaquetador auxiliar de obesidad para verificar su conjunto de archivos dentro del nuevo manifiesto maestro y proteger el ZIP anterior. El código de análisis, los parámetros y las cifras conservan su contenido.
- El inventario incluye sus rutas y la del manifiesto. Las dos filas llevan campos de tamaño y hash vacíos para evitar referencias circulares. El manifiesto sí incorpora la huella del inventario y cubre todos los archivos del ZIP excepto el propio manifiesto. Las huellas completas del ZIP se entregan por separado.

## Pendientes

La serie de diabetes conserva dos denominadores ausentes y su modelo exploratorio está pendiente. La evaluación 2023–2024 de obesidad procede de la misma revisión OMS. La causa del ajuste diferente del ADR NVO entre proveedores sigue sin atribución específica. La interfaz integrada y el simulador quedan para después de recuperar y confirmar este respaldo. La verificación de ejecución se hizo en Linux.
