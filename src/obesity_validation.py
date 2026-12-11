"""Evalúa los modelos retrospectivamente y calcula horizontes desde el año de consulta."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from .obesity_models import (
    BASE_YEAR,
    DATA_DIR,
    DEFINITIVE_MODELS,
    HORIZONS,
    LAST_OBSERVED_YEAR,
    LAST_TRAINING_YEAR,
    Evaluation,
    Model,
    Series,
    fit_models,
    load_series,
    metrics,
    residuals,
)
from .obesity_report import (
    COLORS, LABELS, REPORT_DIR, configure_axes, plt, save_figure, write_csv,
)


BACKTEST_WINDOWS = ((2005, 2010), (2010, 2015), (2015, 2020), (2022, 2024))
OUT_OF_RANGE = "Fuera de 0–100 %. El modelo deja de ser aplicable."


@dataclass(frozen=True)
class Trial:
    number: int
    training: Series
    held_out: Series
    evaluations: tuple[Evaluation, ...]


@dataclass(frozen=True)
class Projection:
    model: Model
    base_year: int
    horizon: int
    target_year: int
    value: float | None
    velocity: float | None


def current_base_year(instant: datetime | None = None) -> int:
    timezone = ZoneInfo("America/Santiago")
    if instant is None:
        return datetime.now(timezone).year
    if instant.tzinfo is None:
        raise ValueError("La fecha de consulta debe incluir una zona horaria.")
    return instant.astimezone(timezone).year


def projection_horizons(base_year: int | None = None) -> tuple[Projection, ...]:
    """Evalúa los parámetros fijos. Los años de destino pertenecen a BioFinance."""
    base = current_base_year() if base_year is None else base_year
    if base < LAST_OBSERVED_YEAR:
        raise ValueError("El año base debe ser 2024 o posterior. Los horizontes desde 2022 se conservan por separado.")
    projections = []
    for model in DEFINITIVE_MODELS:
        for horizon in HORIZONS:
            target = base + horizon
            value = model.project(target)
            velocity = float(model.derivative(target)) if value is not None else None
            projections.append(Projection(model, base, horizon, target, value, velocity))
    return tuple(projections)


def run_backtesting(training: Series, held_out: Series) -> tuple[Trial, ...]:
    years = np.concatenate((training.years, held_out.years))
    values = np.concatenate((training.prevalence, held_out.prevalence))
    if not np.array_equal(years, np.arange(BASE_YEAR, LAST_OBSERVED_YEAR + 1)):
        raise ValueError("Para las pruebas retrospectivas se necesitan los años 1990–2024 de la misma revisión.")

    trials = []
    for number, (end_training, end_evaluation) in enumerate(BACKTEST_WINDOWS, start=1):
        fit_mask = years <= end_training
        evaluation_mask = (years > end_training) & (years <= end_evaluation)
        fit_data = Series(years[fit_mask], values[fit_mask])
        evaluation_data = Series(years[evaluation_mask], values[evaluation_mask])
        evaluations = tuple(
            Evaluation(model, metrics(model, fit_data), metrics(model, evaluation_data))
            for model in fit_models(fit_data)
        )
        trials.append(Trial(number, fit_data, evaluation_data, evaluations))
    return tuple(trials)


def residual_direction(error: float) -> str:
    if error < 0:
        return "sobreestimacion"
    if error > 0:
        return "subestimacion"
    return "coincidencia"


def write_validation_tables(
    output: Path, trials: tuple[Trial, ...], projections: tuple[Projection, ...]
) -> None:
    summary_rows = []
    error_rows = []
    for trial in trials:
        fit = trial.training
        check = trial.held_out
        for item in trial.evaluations:
            model = item.model
            errors = residuals(model, check)
            summary_rows.append((
                trial.number, fit.years[0], fit.years[-1], check.years[0], check.years[-1],
                len(fit.years), len(check.years), model.name, model.a,
                "k" if model.name == "exponencial" else "b", model.slope,
                item.training.mae, item.training.rmse, item.training.r_squared,
                item.held_out.mae, item.held_out.rmse, item.held_out.r_squared,
                float(np.mean(errors)), int(np.sum(errors < 0)), int(np.sum(errors > 0)),
            ))
            error_rows.extend(
                (trial.number, len(check.years), model.name, year, value, predicted, error,
                 residual_direction(error))
                for year, value, predicted, error in zip(
                    check.years, check.prevalence, model.predict(check.years), errors, strict=True
                )
            )
    write_csv(
        output / "obesity_backtesting.csv",
        ("prueba", "inicio_ajuste", "fin_ajuste", "inicio_evaluacion", "fin_evaluacion",
         "registros_ajuste", "horizonte_evaluacion_anios", "modelo", "a_temporal",
         "parametro_pendiente", "valor_pendiente_temporal", "mae_ajuste_pp",
         "rmse_ajuste_pp", "r2_ajuste", "mae_evaluacion_pp", "rmse_evaluacion_pp",
         "r2_evaluacion", "residuo_medio_evaluacion_pp", "sobreestimaciones", "subestimaciones"),
        summary_rows,
    )
    write_csv(
        output / "obesity_backtesting_residuals.csv",
        ("prueba", "horizonte_evaluacion_anios", "modelo", "anio", "oms_pct",
         "modelo_pct", "residuo_oms_menos_modelo_pp", "direccion"),
        error_rows,
    )
    write_csv(
        output / "obesity_projection_horizons.csv",
        ("modelo", "ultimo_anio_ajuste", "ultimo_anio_oms", "anio_base_consulta",
         "anios_desde_ajuste_al_anio_base", "horizonte_anios", "anio_proyectado",
         "anios_desde_ajuste_al_anio_proyectado", "anios_desde_oms_al_anio_proyectado",
         "prevalencia_pct", "derivada_pp_por_anio", "origen", "estado"),
        (
            (point.model.name, LAST_TRAINING_YEAR, LAST_OBSERVED_YEAR, point.base_year,
             point.base_year - LAST_TRAINING_YEAR, point.horizon, point.target_year,
             point.target_year - LAST_TRAINING_YEAR, point.target_year - LAST_OBSERVED_YEAR,
             point.value, point.velocity, "extrapolacion_biofinance",
             "educativa" if point.value is not None else OUT_OF_RANGE)
            for point in projections
        ),
    )


def plot_backtesting(output: Path, trials: tuple[Trial, ...]) -> None:
    figure, (five_years, two_years) = plt.subplots(
        1, 2, figsize=(10.6, 4.5), width_ratios=(2.3, 1), sharey=True, layout="constrained"
    )
    figure.suptitle("Error retrospectivo por período de evaluación", x=0.01, ha="left",
                    weight="bold", fontsize=15)
    for axis, title, group in (
        (five_years, "Evaluaciones de 5 años", trials[:3]),
        (two_years, "Evaluación de 2 años", trials[3:]),
    ):
        configure_axes(axis, "RMSE fuera del ajuste (pp)")
        labels = [f"{item.held_out.years[0]}–{item.held_out.years[-1]}" for item in group]
        x = np.arange(len(labels))
        for index, name in enumerate(LABELS):
            scores = [{
                item.model.name: item.held_out.rmse for item in window.evaluations
            }[name] for window in group]
            axis.bar(x + (index - 1) * 0.23, scores, width=0.21, color=COLORS[name], label=LABELS[name])
        axis.set_xticks(x, labels)
        axis.set_title(title, loc="left")
    five_years.legend(frameon=False, ncol=3, loc="upper left", fontsize=9)
    save_figure(figure, output / "obesity_backtesting_errors.png")

    figure, axes = plt.subplots(2, 2, figsize=(10.6, 6.6), layout="constrained")
    figure.suptitle("Residuos de los años reservados", x=0.01, ha="left", weight="bold", fontsize=15)
    for axis, trial in zip(axes.flat, trials, strict=True):
        window = trial.held_out
        axis.set_title(f"{window.years[0]}–{window.years[-1]} · {len(window.years)} años", loc="left")
        configure_axes(axis, "OMS menos modelo (pp)")
        axis.axhline(0, color="#768694", linewidth=1)
        for item in trial.evaluations:
            name = item.model.name
            axis.plot(window.years, residuals(item.model, window), color=COLORS[name],
                      marker="o", markersize=4, label=LABELS[name])
        axis.set_xticks(window.years)
    axes[0, 0].legend(frameon=False, loc="upper left", fontsize=8)
    save_figure(figure, output / "obesity_backtesting_residuals.png")


def plot_horizons(
    output: Path, projections: tuple[Projection, ...], training: Series, held_out: Series
) -> None:
    base = projections[0].base_year
    forecast_years = sorted({point.target_year for point in projections})
    figure, axis = plt.subplots(figsize=(10.6, 5.3), layout="constrained")
    history = np.linspace(BASE_YEAR, LAST_TRAINING_YEAR, 241)
    bridge = np.linspace(LAST_TRAINING_YEAR, LAST_OBSERVED_YEAR, 31)
    future = np.linspace(LAST_OBSERVED_YEAR, forecast_years[-1], 241)
    axis.axvspan(LAST_OBSERVED_YEAR, forecast_years[-1], color="#f2f6f8", zorder=0)
    axis.axvline(base, ls=":", color="#506c78", lw=1.5, label=f"Año base · {base}")
    axis.scatter(training.years, training.prevalence, s=15, color="#263846",
                 label="OMS · ajuste 1990–2022", zorder=4)
    axis.scatter(held_out.years, held_out.prevalence, s=42, marker="D", color="#ad560e",
                 label="OMS · evaluación 2023–2024", zorder=5)
    omitted = False
    for model in DEFINITIVE_MODELS:
        color = COLORS[model.name]
        axis.plot(history, model.predict(history), color=color, lw=2, label=LABELS[model.name])
        axis.plot(bridge, model.predict(bridge), color=color, lw=2, ls=":")
        future_values = model.predict(future)
        valid = (future_values >= 0) & (future_values <= 100)
        omitted |= not bool(np.all(valid))
        axis.plot(future, np.where(valid, future_values, np.nan), color=color, lw=2, ls="--")
        for point in projections:
            if point.model == model and point.value is not None:
                axis.scatter(point.target_year, point.value, s=42, facecolor="white",
                             edgecolor=color, linewidth=1.5, zorder=5)
    configure_axes(axis, "Prevalencia estandarizada (%)")
    axis.set_title("Horizontes educativos de BioFinance", loc="left", weight="bold")
    axis.set_xlabel("Año · línea discontinua desde el último dato OMS")
    ticks = sorted({1990, 2000, 2010, LAST_TRAINING_YEAR, LAST_OBSERVED_YEAR, base, *forecast_years})
    axis.set_xticks(ticks)
    axis.legend(ncol=2, frameon=False, loc="upper left", fontsize=9)
    if omitted:
        axis.text(0.01, 0.03, OUT_OF_RANGE, transform=axis.transAxes, fontsize=9)
    save_figure(figure, output / "obesity_projection_horizons.png")


def generate_validation(output: Path, base_year: int | None = None) -> tuple[Trial, ...]:
    training, held_out = load_series(DATA_DIR)
    trials = run_backtesting(training, held_out)
    projections = projection_horizons(base_year)
    output.mkdir(parents=True, exist_ok=True)
    write_validation_tables(output, trials, projections)
    plot_backtesting(output, trials)
    plot_horizons(output, projections, training, held_out)
    return trials


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-year", type=int, help="Año de consulta. Por defecto, el año actual en Chile.")
    parser.add_argument("--output-dir", type=Path, default=REPORT_DIR, help="Carpeta de tablas y gráficos.")
    args = parser.parse_args()
    base = current_base_year() if args.base_year is None else args.base_year
    generate_validation(args.output_dir, base)
    print(f"Base de consulta {base} → horizontes {base + HORIZONS[0]} y {base + HORIZONS[1]}.")
    print(f"Resultados retrospectivos y horizontes en {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
