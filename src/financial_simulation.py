"""Motor de simulación basada en repetición hipotética de rentabilidad histórica."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from decimal import (
    Context, Decimal, DecimalException, DivisionByZero, InvalidOperation, Overflow, Underflow, localcontext,
)
from pathlib import Path


_RATE_FILE = Path(__file__).resolve().parents[1] / "company_audit/company_simulation_inputs.csv"
_COMPANIES = {"LLY": ("Eli Lilly", "common_stock"), "NVO": ("Novo Nordisk ADR", "ADR")}
_METADATA = {
    "price_currency": "USD",
    "provider": "Yahoo Finance",
    "start_year": "2020",
    "end_year": "2025",
    "intervals": "5",
    "metric": "stock_cagr",
    "approval_status": "approved_academic_v1",
}
_MAX_CAPITAL = Decimal("1e15")
_CALCULATION = Context(prec=64, traps=[InvalidOperation, DivisionByZero, Overflow, Underflow])

Capital = Decimal | int | str | float


class RateDataError(ValueError):
    """El archivo auditado está ausente o contiene datos inconsistentes."""


@dataclass(frozen=True)
class AnnualResult:
    year: int
    capital: Decimal
    derivative: Decimal


@dataclass(frozen=True)
class SimulationResult:
    ticker: str
    company: str
    initial_capital: Decimal
    annual_rate: Decimal
    horizon: int
    annual_results: tuple[AnnualResult, ...]
    final_capital: Decimal
    nominal_gain: Decimal
    cumulative_change_pct: Decimal
    target_capital: Decimal | None
    target_years: Decimal | None


def _parse_capital(value: Capital, label: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (Decimal, int, str, float)):
        raise ValueError(f"{label} debe ser un número positivo.")
    try:
        capital = value if isinstance(value, Decimal) else Decimal(str(value))
    except (DecimalException, ValueError) as exc:
        raise ValueError(f"{label} debe ser un número positivo.") from exc
    if not capital.is_finite() or capital <= 0:
        raise ValueError(f"{label} debe ser positivo y finito.")
    if capital > _MAX_CAPITAL:
        raise ValueError(f"{label} supera el máximo de {_MAX_CAPITAL:.0f} unidades monetarias.")
    return capital


def _load_rates(path: Path) -> dict[str, Decimal]:
    rates: dict[str, Decimal] = {}
    required = {"ticker", "instrument", "cagr_decimal", "cagr_display_pct", *_METADATA}
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, strict=True)
            headers = reader.fieldnames or []
            if not required.issubset(headers) or len(set(headers)) != len(headers):
                raise RateDataError("El CSV de tasas auditadas tiene encabezados inválidos.")
            for row in reader:
                ticker = row.get("ticker")
                if ticker not in _COMPANIES or ticker in rates or None in row or None in row.values():
                    raise RateDataError("El CSV de tasas tiene una empresa inválida, duplicada o una fila incompleta.")
                if row["instrument"] != _COMPANIES[ticker][1] or any(
                    row[key] != expected for key, expected in _METADATA.items()
                ):
                    raise RateDataError(f"Los datos de origen de la tasa de {ticker} no corresponden a V1.")
                rate = Decimal(row["cagr_decimal"])
                display = Decimal(row["cagr_display_pct"])
                if not rate.is_finite() or rate <= -1:
                    raise RateDataError(f"La tasa de {ticker} debe ser finita y mayor a −100 %.")
                if not display.is_finite() or (rate * 100).quantize(Decimal("0.01")) != display:
                    raise RateDataError(f"El porcentaje mostrado para {ticker} difiere del CAGR auditado.")
                rates[ticker] = rate
    except (OSError, UnicodeError, csv.Error, DecimalException) as exc:
        raise RateDataError("No se pudo leer una tasa decimal válida del CSV auditado.") from exc
    if rates.keys() != _COMPANIES.keys():
        raise RateDataError("El CSV debe incluir una tasa para LLY y otra para NVO.")
    return rates


def _ln_one_plus(rate: Decimal) -> Decimal:
    """Evita perder precisión al sumar una variación pequeña a uno."""
    with localcontext() as guard:
        if rate.is_zero():
            return Decimal(0)
        if rate.adjusted() < -guard.prec:
            return rate  # El término cuadrático queda por debajo de la precisión de trabajo.
        guard.prec += max(0, -rate.adjusted()) + 2
        logarithm = (1 + rate).ln()
    return +logarithm


def _time_to_target(initial: Decimal, target: Decimal, log_growth: Decimal) -> Decimal | None:
    if target == initial:
        return Decimal(0)
    if log_growth.is_zero() or (target > initial) != (log_growth > 0):
        return None
    if initial / 2 <= target <= initial * Decimal("1.5"):
        log_ratio = _ln_one_plus((target - initial) / initial)
    else:
        log_ratio = target.ln() - initial.ln()
    return log_ratio / log_growth


def simulate(
    ticker: str, initial_capital: Capital, horizon: int, *, target_capital: Capital | None = None
) -> SimulationResult:
    """Simula con el CAGR aprobado y devuelve puntos anuales desde t=0."""
    if not isinstance(ticker, str) or ticker not in _COMPANIES:
        raise ValueError("La empresa debe ser LLY o NVO.")
    if type(horizon) is not int or horizon not in (5, 10):
        raise ValueError("El horizonte debe ser de 5 o 10 años enteros.")

    with localcontext(_CALCULATION):
        initial = _parse_capital(initial_capital, "El capital inicial")
        target = None if target_capital is None else _parse_capital(target_capital, "El capital objetivo")
        rate = _load_rates(_RATE_FILE)[ticker]
        try:
            factor = 1 + rate
            growth = _ln_one_plus(rate)
            schedule = [AnnualResult(0, initial, initial * growth)]
            for year in range(1, horizon + 1):
                capital = initial * factor ** year
                schedule.append(AnnualResult(year, capital, capital * growth))
            final = schedule[-1].capital
            gain = final - initial
            change = (gain / initial) * 100
            target_years = None if target is None else _time_to_target(initial, target, growth)
        except DecimalException as exc:
            raise ValueError("El resultado excede el rango numérico del motor.") from exc

    return SimulationResult(
        ticker=ticker, company=_COMPANIES[ticker][0], initial_capital=initial,
        annual_rate=rate, horizon=horizon, annual_results=tuple(schedule), final_capital=final,
        nominal_gain=gain, cumulative_change_pct=change, target_capital=target, target_years=target_years,
    )
