# Interfaz del simulador financiero — Prompt 2B

Interfaz web local en español, separada de los módulos epidemiológicos. Python 3.12 o posterior; servidor HTTP y SVG con biblioteca estándar, sin dependencias nuevas. Se eligió esta alternativa a Streamlit para mantener la instalación mínima. No hay APIs, cuentas, dinero real ni persistencia de entradas.

Desde la raíz del repositorio:

```bash
python -B -m src.financial_simulation_ui
```

Abre http://127.0.0.1:8501 en tu navegador. Pulsa Calcular simulación después de elegir empresa, capital y plazo. Usa punto o coma decimal, sin separadores de miles. Para detener el servidor, Ctrl+C. El servidor se limita al equipo local y no está diseñado para producción.

La interfaz consume exclusivamente simulate() y sus resultados; los gráficos representan puntos anuales, unidos por segmentos para lectura. La tabla conserva la presentación a dos decimales; el motor mantiene la precisión auditada. El logaritmo se explica a partir del capital final y el plazo del ejercicio, sin añadir un control de objetivo. Las pérdidas y tasas nulas se prueban con tasas ficticias aisladas; las dos tasas aprobadas son positivas. Las advertencias, el período histórico y las fuentes son visibles. No se cambian datos, motor ni documentos aprobados.

```bash
python -B -m unittest discover -s tests -p 'test_financial_simulation*.py' -v
```

El respaldo maestro anterior conserva su manifiesto histórico; esta fase añade archivos nuevos sin modificar dicho respaldo. La integración general sigue pendiente.
