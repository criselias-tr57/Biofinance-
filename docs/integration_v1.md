# BioFinance V1 · Guía e informe de integración

## Ejecutar en Windows

Abre una terminal en la raíz del repositorio con la rama `biofinance-v1-integracion` seleccionada. Se verificó con Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B app.py
```

Abre `http://127.0.0.1:8501` en el navegador. Si el puerto está ocupado, agrega `--port 8502` al último comando y usa el puerto nuevo en la dirección. Detén la aplicación con Ctrl+C. En Linux o macOS usa `python3.12 -m venv .venv` y `.venv/bin/python` en lugar del ejecutable de Windows.

## Decisiones de integración

- **Epidemiología.** Diabetes usa las estimaciones históricas y la proyección oficial de 2050 de la IDF para adultos de 20 a 79 años. Obesidad presenta la prevalencia histórica estandarizada de la OMS para adultos de 18 años o más y, por separado, la proyección del World Obesity Atlas para adultos de 20 años o más, en personas. Los ajustes de BioFinance se consultan en material educativo complementario. [Diabetes](sources/diabetes_sources.md) · [Obesidad](sources/obesity_sources.md)
- **Comparador.** Conserva las cifras reportadas y los cierres ajustados de Eli Lilly y Novo Nordisk ADR. USD y DKK se presentan en paneles separados. Las tendencias usan los años comunes 2021–2024. Los puntos de diabetes corresponden a 2021 y 2024. Cada gráfico conserva su unidad y la coincidencia temporal se interpreta de forma descriptiva. [Auditoría](../company_audit/informe_auditoria.md)
- **Simulador.** Reutiliza la interfaz del Prompt 2B y el motor con las tasas originales. El ejemplo exponencial, la gráfica de la derivada y la explicación logarítmica responden al capital, la empresa y el horizonte seleccionados. La repetición hipotética de rentabilidad histórica tiene un propósito exclusivamente educativo. [Modelo financiero](financial_simulation_methodology.md)

## Archivos de esta etapa

| Archivo | Cambio |
| --- | --- |
| `app.py` | Entrada local, navegación, rutas y entrega de gráficos educativos |
| `src/integration_views.py` | Lectura de los datos aprobados y presentación de Epidemiología y Comparador |
| `src/financial_simulation_ui.py` | Reutilización del contenido y el formulario bajo la navegación común. La vista independiente conserva su entrada |
| `tests/test_integration.py` | Ocho pruebas de navegación, datos, aislamiento de secciones y simulación |
| `docs/integration_v1.md` | Guía de ejecución, decisiones e informe |
| `reports/integration/` | Seis capturas del navegador en escritorio y móvil |

Los archivos del respaldo maestro, incluidos su README, sus decisiones históricas y sus manifiestos, permanecen intactos. La rama incorpora como antecedentes completos los commits aprobados de diabetes y de la interfaz independiente.

## Informe de pruebas

Se ejecutaron **55 pruebas automatizadas**. Pasaron 48 desde la raíz, incluidas las 8 nuevas, y 7 de la auditoría. Los controles adicionales cotejaron los CSV de auditoría y las 88 huellas del manifiesto maestro. También se compararon los archivos de diabetes, obesidad y del motor financiero con sus commits aprobados.

```bash
python -B -m unittest discover -s tests -v
python -B -m src.obesity_package --verify
cd company_audit
python -B -m unittest discover -s pruebas -v
python -B auditar.py --check
```

Las pruebas de auditoría requieren las dependencias de `company_audit/requirements.txt`, además de las dependencias de la raíz. Chromium 156 de Linux verificó navegación, legibilidad de los gráficos, monedas, estados de ausencia, acceso al material complementario, el cálculo de NVO a 10 años y el rechazo de capital negativo. Las pruebas usaron dos tamaños de ventana y emulación táctil para móvil.

| Evidencia | Escritorio · 1366 × 900 | Móvil · 390 × 844 |
| --- | --- | --- |
| Epidemiología | [Captura](../reports/integration/escritorio-epidemiologia.png) | [Captura](../reports/integration/movil-epidemiologia.png) |
| Comparador, sección de tendencias | [Captura](../reports/integration/escritorio-tendencias.png) | [Captura](../reports/integration/movil-tendencias.png) |
| Simulador | [Captura](../reports/integration/escritorio-simulador.png) | [Captura](../reports/integration/movil-simulador.png) |

## Límites de la verificación

El servidor se ejecuta solo en la interfaz local del equipo. La comprobación móvil fue emulada en Chromium bajo Linux. No se ejecutó la aplicación en un teléfono físico, Safari ni Windows. Las tendencias históricas reúnen fuentes con poblaciones, períodos y unidades diferentes y se deben interpretar dentro del alcance de cada panel.
