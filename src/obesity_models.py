"""Ajuste y evaluación de modelos educativos de prevalencia de obesidad."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.optimize import least_squares


BASE_YEAR = 1990
LAST_TRAINING_YEAR = 2022
EVALUATION_YEARS = (2023, 2024)
LAST_OBSERVED_YEAR = EVALUATION_YEARS[-1]
HORIZONS = (5, 10)
DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "epidemiology"

ModelName = Literal["exponencial", "logaritmico", "lineal"]
RealArray = NDArray[np.float64]


def _elapsed(years: ArrayLike) -> RealArray:
    elapsed = np.asarray(years, dtype=float) - BASE_YEAR
    if np.any(~np.isfinite(elapsed)) or np.any(elapsed < 0):
        raise ValueError("El modelo requiere años finitos a partir de 1990.")
    return elapsed


@dataclass(frozen=True)
class Series:
    years: NDArray[np.int_]
    prevalence: RealArray


@dataclass(frozen=True)
class Model:
    name: ModelName
    a: float
    slope: float

    def predict(self, years: ArrayLike) -> RealArray:
        """Evalúa la ecuación en porcentaje, antes de controlar la extrapolación."""
        t = _elapsed(years)
        with np.errstate(over="ignore"):
            if self.name == "exponencial":
                return self.a * np.exp(self.slope * t)
            if self.name == "logaritmico":
                return self.a + self.slope * np.log1p(t)
            return self.a + self.slope * t

    def derivative(self, years: ArrayLike) -> RealArray:
        """Devuelve el cambio instantáneo en puntos porcentuales por año."""
        t = _elapsed(years)
        if self.name == "exponencial":
            return self.slope * self.predict(years)
        if self.name == "logaritmico":
            return self.slope / (1 + t)
        return np.full_like(t, self.slope)

    def project(self, year: int) -> float | None:
        """Omite el valor cuando la prevalencia extrapolada pierde validez."""
        if year <= LAST_TRAINING_YEAR:
            raise ValueError("El año de proyección debe ser posterior a 2022.")
        value = float(self.predict(year))
        return value if 0 <= value <= 100 else None


# Valores completos del ajuste aprobado para 1990–2022.
DEFINITIVE_MODELS = (
    Model("exponencial", 6.742973238556183, 0.026092641981276237),
    Model("logaritmico", 3.4745677339500545, 2.7464378799923783),
    Model("lineal", 6.168374960784307, 0.27405524923128344),
)


@dataclass(frozen=True)
class Metrics:
    mae: float
    rmse: float
    r_squared: float | None


@dataclass(frozen=True)
class Evaluation:
    model: Model
    training: Metrics
    held_out: Metrics


def load_series(data_dir: Path = DATA_DIR) -> tuple[Series, Series]:
    """Carga el intervalo aprobado y los dos años reservados de la misma revisión."""
    with (data_dir / "obesity_who.csv").open(encoding="utf-8", newline="") as file:
        training = list(csv.DictReader(file))
    with (data_dir / "obesity_who_global_1980_2024.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        complete = list(csv.DictReader(file))

    training_years = tuple(range(BASE_YEAR, LAST_TRAINING_YEAR + 1))
    if tuple(int(row["year"]) for row in complete) != tuple(range(1980, 2025)):
        raise ValueError("La serie mundial completa debe abarcar 1980–2024.")
    if tuple(int(row["year"]) for row in training) != training_years or training != [
        row for row in complete if BASE_YEAR <= int(row["year"]) <= LAST_TRAINING_YEAR
    ]:
        raise ValueError("La serie de ajuste debe coincidir con 1990–2022 de la serie completa.")

    held_out = [row for row in complete if int(row["year"]) in EVALUATION_YEARS]
    expected = {
        "source": "WHO_GHO",
        "indicator_code": "NCD_BMI_30A",
        "methodology_version": "NCD-RisC_2026",
        "updated_on": "2026-05-27",
        "sex": "SEX_BTSX",
        "age_min": "18",
        "bmi_threshold_kg_m2": "30",
        "geographic_coverage": "GLOBAL",
        "unit": "percent",
        "data_type": "historical_epidemiological_estimate",
    }
    for row in (*training, *held_out):
        if any(row[key] != value for key, value in expected.items()):
            raise ValueError(f"Metadatos epidemiológicos incompatibles en {row['year']}.")
        low, value, high = (
            float(row[key]) for key in ("uncertainty_lower_pct", "prevalence_pct", "uncertainty_upper_pct")
        )
        if not 0 <= low <= value <= high <= 100:
            raise ValueError(f"Prevalencia o intervalo inválido en {row['year']}.")

    return (
        Series(np.array(training_years), np.array([float(row["prevalence_pct"]) for row in training])),
        Series(np.array(EVALUATION_YEARS), np.array([float(row["prevalence_pct"]) for row in held_out])),
    )


def fit_models(training: Series) -> tuple[Model, ...]:
    """Minimiza la suma de residuos cuadrados en la escala original para los tres modelos."""
    t = _elapsed(training.years)
    observed = training.prevalence

    def exponential_residuals(parameters: RealArray) -> RealArray:
        a, k = parameters
        return a * np.exp(k * t) - observed

    def exponential_jacobian(parameters: RealArray) -> RealArray:
        a, k = parameters
        exponential = np.exp(k * t)
        return np.column_stack((exponential, a * t * exponential))

    result = least_squares(
        exponential_residuals,
        x0=(float(np.mean(observed)), 0.0),
        jac=exponential_jacobian,
        bounds=([0.0, -np.inf], [np.inf, np.inf]),
        ftol=1e-13,
        xtol=1e-13,
        gtol=1e-13,
    )
    if not result.success:
        raise RuntimeError(f"El ajuste exponencial no convergió: {result.message}")
    exp_a, exp_k = result.x
    ones = np.ones_like(t)
    log_a, log_b = np.linalg.lstsq(np.column_stack((ones, np.log1p(t))), observed, rcond=None)[0]
    linear_a, linear_b = np.linalg.lstsq(np.column_stack((ones, t)), observed, rcond=None)[0]
    return (
        Model("exponencial", float(exp_a), float(exp_k)),
        Model("logaritmico", float(log_a), float(log_b)),
        Model("lineal", float(linear_a), float(linear_b)),
    )


def residuals(model: Model, series: Series) -> RealArray:
    """Devuelve estimación publicada por la OMS menos valor del modelo."""
    return series.prevalence - model.predict(series.years)


def metrics(model: Model, series: Series) -> Metrics:
    errors = residuals(model, series)
    sse = float(errors @ errors)
    centered = series.prevalence - np.mean(series.prevalence)
    sst = float(centered @ centered)
    return Metrics(
        mae=float(np.mean(np.abs(errors))),
        rmse=float(np.sqrt(sse / len(errors))),
        r_squared=1 - sse / sst if sst > 0 else None,
    )


def select_model(evaluations: tuple[Evaluation, ...]) -> Evaluation:
    """Aplica el criterio fijado en el registro de decisiones antes de ajustar."""
    return min(evaluations, key=lambda item: (item.held_out.rmse, item.held_out.mae, item.training.rmse))
