"""Conserva respuestas de la OMS y reproduce los CSV desde la captura aprobada."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen

from .obesity_models import BASE_YEAR, DATA_DIR, LAST_OBSERVED_YEAR, LAST_TRAINING_YEAR


API_URL = "https://ghoapi.azureedge.net/api/NCD_BMI_30A"
RELEASE = "2026-05-27"
RAW_NAME = f"obesity_who_ncd_bmi_30a_raw_{RELEASE}.json"
RAW_SHA256 = "1ce4af9d5869d866e78742480ff28ddcd4e9b9e0083ff19e9edf1a7d6aa62b15"
WORLD_DIMENSIONS = {
    "IndicatorCode": "NCD_BMI_30A", "SpatialDimType": "GLOBAL", "SpatialDim": "GLOBAL",
    "Dim1Type": "SEX", "Dim1": "SEX_BTSX", "Dim2Type": "AGEGROUP",
    "Dim2": "AGEGROUP_YEARS18-PLUS", "TimeDimType": "YEAR",
}
HEADERS = (
    "year", "prevalence_pct", "uncertainty_lower_pct", "uncertainty_upper_pct",
    "sex", "age_min", "bmi_threshold_kg_m2", "geographic_coverage", "unit",
    "data_type", "source", "indicator_code", "methodology_version", "updated_on",
)


def archive_live_response(destination: Path) -> str:
    """Guarda el cuerpo HTTP tal como llega, en un archivo nuevo."""
    if destination.exists():
        raise FileExistsError(f"El archivo de captura ya existe: {destination}")
    request = Request(API_URL, headers={"Accept-Encoding": "identity", "Accept": "application/json"})
    with urlopen(request, timeout=45) as response:
        body = response.read()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as file:
        file.write(body)
    return hashlib.sha256(body).hexdigest()


def reproduce_csv(raw_path: Path, output: Path) -> None:
    body = raw_path.read_bytes()
    if hashlib.sha256(body).hexdigest() != RAW_SHA256:
        raise ValueError("La captura no coincide con el SHA-256 de la revisión aprobada.")
    payload = json.loads(body, parse_float=Decimal)
    if payload.get("@odata.nextLink"):
        raise ValueError("La captura de la OMS está paginada y no es una respuesta completa.")
    records = sorted(
        (row for row in payload["value"] if all(row.get(field) == value for field, value in WORLD_DIMENSIONS.items())),
        key=lambda row: row["TimeDim"],
    )
    if [row["TimeDim"] for row in records] != list(range(1980, LAST_OBSERVED_YEAR + 1)):
        raise ValueError("La captura carece de una serie mundial anual completa de 1980 a 2024.")
    for row in records:
        low, value, high = (row[field] for field in ("Low", "NumericValue", "High"))
        if low is None or value is None or high is None or not 0 <= low <= value <= high <= 100:
            raise ValueError(f"Intervalo inválido en {row['TimeDim']}.")

    historical = [row for row in records if BASE_YEAR <= row["TimeDim"] <= LAST_TRAINING_YEAR]
    outputs = (("obesity_who.csv", historical), ("obesity_who_global_1980_2024.csv", records))
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in outputs:
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(HEADERS)
        writer.writerows(
            (row["TimeDim"], row["NumericValue"], row["Low"], row["High"], "SEX_BTSX", 18, 30,
             "GLOBAL", "percent", "historical_epidemiological_estimate", "WHO_GHO",
             "NCD_BMI_30A", "NCD-RisC_2026", RELEASE)
            for row in rows
        )
        path = output / name
        encoded = buffer.getvalue().encode("utf-8")
        if path.exists():
            if path.read_bytes() != encoded:
                raise ValueError(f"El archivo existente difiere de la serie de referencia: {path}")
        else:
            with path.open("xb") as file:
                file.write(encoded)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=DATA_DIR / RAW_NAME, help="Captura original aprobada.")
    parser.add_argument("--output-dir", type=Path, default=DATA_DIR, help="Carpeta para los dos CSV.")
    parser.add_argument("--archive-live", type=Path, help="Descarga una respuesta nueva sin integrarla a la serie aprobada.")
    options = parser.parse_args()
    if options.archive_live is not None:
        digest = archive_live_response(options.archive_live)
        print(f"Respuesta archivada en {options.archive_live}. SHA-256 {digest}.")
        if digest != RAW_SHA256:
            print("La respuesta en vivo difiere de la captura aprobada y queda solo como archivo original separado.")
        return
    reproduce_csv(options.raw, options.output_dir)
    print("Verificadas o reproducidas las series OMS de 33 y 45 registros.")


if __name__ == "__main__":
    main()
