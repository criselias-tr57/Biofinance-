"""Ajuste exponencial educativo sobre las estimaciones mundiales de diabetes."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from math import exp, expm1, log
from pathlib import Path
from statistics import linear_regression


DATA_FILE = Path(__file__).resolve().parents[1] / "data/epidemiology/diabetes_idf.csv"
TIME_ORIGIN = 2000
BASE_YEAR = 2024
HORIZONS = (5, 10)
PROJECTION_YEARS = tuple(BASE_YEAR + horizon for horizon in HORIZONS)
EXTERNAL_YEAR = 2050

_HISTORICAL_YEARS = (2000, 2011, 2019, 2021, BASE_YEAR)
_HISTORICAL = "historical_epidemiological_estimate"
_EXTERNAL = "external_projection"
_HEADERS = (
    "year", "people_with_diabetes", "reference_population", "age_min", "age_max",
    "data_type", "edition", "publication_year",
)


@dataclass(frozen=True)
class IdfEstimate:
    year: int
    people: int
    reference_population: int | None


@dataclass(frozen=True)
class IdfSeries:
    historical: tuple[IdfEstimate, ...]
    external: IdfEstimate


@dataclass(frozen=True)
class DiabetesModel:
    d0: float
    k: float

    def predict(self, year: float) -> float:
        """Devuelve la población estimada, en personas, para un año calendario."""
        return self.d0 * exp(self.k * (year - TIME_ORIGIN))

    def derivative(self, year: float) -> float:
        """Devuelve la tasa instantánea de cambio en personas por año."""
        return self.k * self.predict(year)

    @property
    def annual_growth_pct(self) -> float:
        """Devuelve la variación porcentual efectiva durante un año."""
        return 100 * expm1(self.k)


@dataclass(frozen=True)
class Comparison:
    reference: IdfEstimate
    estimated_people: float

    @property
    def difference_people(self) -> float:
        return self.estimated_people - self.reference.people

    @property
    def difference_pct(self) -> float:
        return 100 * self.difference_people / self.reference.people


@dataclass(frozen=True)
class DiabetesAnalysis:
    retrospective_model: DiabetesModel
    retrospective: Comparison
    definitive_model: DiabetesModel
    external: Comparison


def load_idf_series(path: Path = DATA_FILE) -> IdfSeries:
    """Lee el CSV aprobado y comprueba año, clasificación y unidades."""
    records: dict[int, IdfEstimate] = {}
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if tuple(reader.fieldnames or ()) != _HEADERS:
            raise ValueError("El CSV de diabetes tiene encabezados inesperados.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Fila incompleta o con columnas extra en la línea {reader.line_num}.")
            year = int(row["year"])
            if year in records or year not in (*_HISTORICAL_YEARS, EXTERNAL_YEAR):
                raise ValueError(f"Año duplicado o inesperado en el CSV de diabetes: {year}.")
            expected_type = _EXTERNAL if year == EXTERNAL_YEAR else _HISTORICAL
            if row["data_type"] != expected_type or (row["age_min"], row["age_max"]) != ("20", "79"):
                raise ValueError(f"Clasificación o rango de edad inválido para {year}.")
            people = int(row["people_with_diabetes"])
            reference = int(row["reference_population"]) if row["reference_population"] else None
            if people <= 0 or (reference is not None and reference < people):
                raise ValueError(f"Cantidad de personas o población de referencia inválida para {year}.")
            records[year] = IdfEstimate(year, people, reference)

    if records.keys() != {*_HISTORICAL_YEARS, EXTERNAL_YEAR}:
        raise ValueError("Faltan años requeridos en el CSV de diabetes.")
    return IdfSeries(tuple(records[year] for year in _HISTORICAL_YEARS), records[EXTERNAL_YEAR])


def _fit(records: tuple[IdfEstimate, ...]) -> DiabetesModel:
    years = [record.year - TIME_ORIGIN for record in records]
    log_people = [log(record.people) for record in records]
    k, log_d0 = linear_regression(years, log_people)
    return DiabetesModel(d0=exp(log_d0), k=k)


def analyze_diabetes(series: IdfSeries) -> DiabetesAnalysis:
    """Ejecuta la evaluación temporal, el ajuste histórico y el contraste externo."""
    if tuple(record.year for record in series.historical) != _HISTORICAL_YEARS or series.external.year != EXTERNAL_YEAR:
        raise ValueError("El análisis requiere los cinco años históricos de la IDF y un contraste externo para 2050.")
    training = tuple(record for record in series.historical if record.year < BASE_YEAR)
    held_out = next(record for record in series.historical if record.year == BASE_YEAR)
    retrospective = _fit(training)
    definitive = _fit(series.historical)
    return DiabetesAnalysis(
        retrospective_model=retrospective,
        retrospective=Comparison(held_out, retrospective.predict(BASE_YEAR)),
        definitive_model=definitive,
        external=Comparison(series.external, definitive.predict(EXTERNAL_YEAR)),
    )
