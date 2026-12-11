# BioFinance · Auditoría de farmacéuticas

Este módulo conserva el borrador recibido, los resultados auditados, las fuentes originales y las pruebas de Eli Lilly y Novo Nordisk ADR. La decisión V1 registra la aprobación para el alcance académico y referencia el archivo de entrada preparado para el Prompt 2. [Informe de auditoría](informe_auditoria.md) · [Decisión V1](DECISION_V1.md) · [Tasas de entrada](company_simulation_inputs.csv) · [Fuentes](company_sources.md) · [Metodología](company_methodology.md)

Desde la carpeta extraída, con Python 3.12 y las dependencias indicadas:

```text
python -m pip install -r requirements.txt
python -B auditar.py --check
python -B -m unittest discover -s pruebas -v
```

`auditar.py --check` reconstruye los resultados en memoria desde los originales archivados. Ejecutarlo sin `--check` genera los CSV en la carpeta actual del módulo. El archivo `SHA256SUMS.txt` contiene las huellas de todos los miembros del paquete excepto el propio manifiesto. En sistemas con `sha256sum` se puede ejecutar `sha256sum -c SHA256SUMS.txt` desde esta carpeta. En Windows, `certutil -hashfile NombreDelArchivo SHA256` verifica un archivo individual.
