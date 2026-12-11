# Instrucciones para trabajar en BioFinance

- Trabaja en español y lee [contexto](docs/CONTEXT.md), [requisitos](docs/REQUIREMENTS.md), [metodología](docs/METHODOLOGY.md), [decisiones](docs/DECISIONS.md) y [pauta académica](docs/ACADEMIC_REQUIREMENTS.md).
- Conserva los datos aprobados, sus fuentes originales y sus precisiones de cálculo. Registra cambios autorizados de alcance o metodología en `docs/DECISIONS.md`. Archiva nuevas capturas por separado hasta su aprobación.
- Mantén las poblaciones y unidades epidemiológicas de cada serie, los resultados financieros en su moneda original y los cierres bursátiles ajustados del proveedor aprobado. Conserva como ausentes los datos sin respaldo.
- Consulta [la decisión financiera V1](company_audit/DECISION_V1.md) y [la entrada auditada](company_audit/company_simulation_inputs.csv). Usa sus tasas completas para futuros cálculos y redondea únicamente al presentar. El nombre aprobado es «simulación basada en repetición hipotética de rentabilidad histórica».
- Reproduce los análisis en carpetas de salida temporales y verifica con las instrucciones del [README](README.md). Usa `auditar.py --check` para cotejar los CSV empresariales.
- Antes de iniciar el Prompt 2, espera la confirmación del estudiante de que recuperó el respaldo maestro. Aplica luego el alcance autorizado en ese prompt.
