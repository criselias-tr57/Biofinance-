"""Genera tablas y gráficos del análisis educativo de obesidad."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from .obesity_models import (
    BASE_YEAR,
    DATA_DIR,
    DEFINITIVE_MODELS,
    HORIZONS,
    LAST_TRAINING_YEAR,
    Evaluation,
    Series,
    load_series,
    metrics,
    residuals,
    select_model,
)


LABELS = {"exponencial": "Exponencial", "logaritmico": "Logarítmico", "lineal": "Lineal"}
COLORS = {"exponencial": "#006a67", "logaritmico": "#8b3c83", "lineal": "#405f9a"}
PROJECTION_YEARS = tuple(LAST_TRAINING_YEAR + horizon for horizon in HORIZONS)
REPORT_DIR = Path(__file__).resolve().parents[1] / "reports" / "obesity"


def write_csv(path: Path, header, rows) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def write_tables(
    output: Path, evaluations: tuple[Evaluation, ...], training: Series, held_out: Series
) -> None:
    write_csv(
        output / "parametros.csv",
        ("modelo", "a", "parametro_pendiente", "valor_pendiente"),
        (
            (item.model.name, item.model.a, "k" if item.model.name == "exponencial" else "b", item.model.slope)
            for item in evaluations
        ),
    )
    write_csv(
        output / "metricas.csv",
        ("modelo", "periodo", "registros", "mae_pp", "rmse_pp", "r_cuadrado"),
        (
            (item.model.name, period, len(series.years), scores.mae, scores.rmse, scores.r_squared)
            for item in evaluations
            for period, series, scores in (
                ("ajuste_1990_2022", training, item.training),
                ("evaluacion_2023_2024", held_out, item.held_out),
            )
        ),
    )
    write_csv(
        output / "residuos.csv",
        ("modelo", "periodo", "year", "oms_pct", "modelo_pct", "residuo_oms_menos_modelo_pp"),
        (
            (item.model.name, period, year, observed, fitted, residual)
            for item in evaluations
            for period, series in (("ajuste", training), ("evaluacion_temporal", held_out))
            for year, observed, fitted, residual in zip(
                series.years, series.prevalence, item.model.predict(series.years),
                residuals(item.model, series), strict=True,
            )
        ),
    )
    projection_rows = []
    for item in evaluations:
        for horizon, year in zip(HORIZONS, PROJECTION_YEARS, strict=True):
            value = item.model.project(year)
            valid = value is not None
            projection_rows.append((
                item.model.name,
                LAST_TRAINING_YEAR,
                horizon,
                year,
                value,
                float(item.model.derivative(year)) if valid else None,
                "educativa" if valid else "Fuera de 0–100 %. El modelo deja de ser aplicable.",
            ))
    write_csv(
        output / "proyecciones.csv",
        ("modelo", "ano_base", "horizonte_anos", "ano_proyectado", "prevalencia_pct",
         "velocidad_pp_por_ano", "estado"),
        projection_rows,
    )


def configure_axes(axis, ylabel: str) -> None:
    axis.set_ylabel(ylabel)
    axis.set_axisbelow(True)
    axis.grid(axis="y", color="#e3e9ed", linewidth=0.8)
    axis.spines[["top", "right"]].set_visible(False)
    axis.tick_params(colors="#263846")


def save_figure(figure, path: Path) -> None:
    figure.savefig(path, dpi=180, facecolor="white", bbox_inches="tight", pad_inches=0.2)
    plt.close(figure)


def plot_prevalence(
    output: Path, evaluations: tuple[Evaluation, ...], training: Series, held_out: Series
) -> None:
    figure, axis = plt.subplots(figsize=(10.4, 5.6), layout="constrained")
    fitted_years = np.linspace(BASE_YEAR, LAST_TRAINING_YEAR, 241)
    future_years = np.linspace(LAST_TRAINING_YEAR, PROJECTION_YEARS[-1], 121)
    axis.axvspan(LAST_TRAINING_YEAR, PROJECTION_YEARS[-1], color="#f2f6f8", zorder=0)
    axis.axvline(LAST_TRAINING_YEAR, color="#b6c6d2", linewidth=1.1)
    axis.scatter(training.years, training.prevalence, color="#1e2d39", s=18, zorder=5)
    axis.scatter(
        held_out.years, held_out.prevalence, marker="D", color="#ad560e",
        edgecolors="white", linewidths=0.8, s=56, zorder=6,
    )
    omitted = False
    for item in evaluations:
        model = item.model
        color = COLORS[model.name]
        axis.plot(fitted_years, model.predict(fitted_years), color=color, linewidth=2)
        future = model.predict(future_years)
        in_range = (future >= 0) & (future <= 100)
        omitted |= not bool(np.all(in_range))
        axis.plot(future_years, np.where(in_range, future, np.nan), color=color, ls="--", lw=2)
        for year in PROJECTION_YEARS:
            value = model.project(year)
            if value is not None:
                axis.scatter(year, value, facecolor="white", edgecolors=color, s=38, linewidths=1.5, zorder=5)

    configure_axes(axis, "Prevalencia estandarizada (%)")
    axis.set_xlabel("Año")
    axis.set_title("Prevalencia mundial de obesidad adulta", loc="left", weight="bold", pad=12)
    axis.set_xlim(1989, PROJECTION_YEARS[-1] + 1)
    axis.set_xticks([1990, 1995, 2000, 2005, 2010, 2015, 2022, *PROJECTION_YEARS])
    handles = [
        Line2D([], [], color="#1e2d39", marker="o", ls="none", label="OMS · estimaciones 1990–2022"),
        Line2D([], [], color="#ad560e", marker="D", ls="none", label="OMS · evaluación 2023–2024"),
        *[Line2D([], [], color=COLORS[name], lw=2, label=label) for name, label in LABELS.items()],
        Line2D([], [], color="#546c7b", ls="--", marker="o", markerfacecolor="white", label="BioFinance · proyección educativa"),
    ]
    axis.legend(handles=handles, ncol=2, fontsize=9, frameon=False, loc="upper left")
    if omitted:
        axis.text(0.01, 0.02, "Se omiten proyecciones inaplicables fuera de 0–100 %.", transform=axis.transAxes)
    save_figure(figure, output / "ajustes_y_proyecciones.png")


def plot_residuals(
    output: Path, evaluations: tuple[Evaluation, ...], training: Series, held_out: Series
) -> None:
    figure, (historical, evaluation) = plt.subplots(
        1, 2, figsize=(10.4, 4.7), width_ratios=(2.1, 1), layout="constrained"
    )
    figure.suptitle("Residuos de los modelos", x=0.01, ha="left", weight="bold", fontsize=15)
    for axis in (historical, evaluation):
        configure_axes(axis, "OMS menos modelo (pp)")
        axis.axhline(0, color="#768694", linewidth=1)
        axis.set_xlabel("Año")
    historical.set_title("Ajuste · 1990–2022", loc="left")
    evaluation.set_title("Evaluación temporal", loc="left")
    historical.set_xticks([1990, 2000, 2010, LAST_TRAINING_YEAR])
    evaluation.set_xticks(held_out.years)
    for index, item in enumerate(evaluations):
        name = item.model.name
        historical.plot(training.years, residuals(item.model, training), lw=2, color=COLORS[name], label=LABELS[name])
        evaluation.bar(held_out.years + (index - 1) * 0.21, residuals(item.model, held_out), width=0.19, color=COLORS[name])
    historical.legend(frameon=False, ncol=3, loc="upper right", fontsize=9)
    save_figure(figure, output / "residuos.png")


def plot_derivatives(output: Path, evaluations: tuple[Evaluation, ...]) -> None:
    figure, (overview, detail) = plt.subplots(
        1, 2, figsize=(10.4, 4.7), width_ratios=(1.6, 1), layout="constrained"
    )
    figure.suptitle("Velocidad instantánea de la prevalencia estimada", x=0.01, ha="left", weight="bold", fontsize=15)
    recent_start = 2015
    for axis, start in ((overview, BASE_YEAR), (detail, recent_start)):
        history = np.linspace(start, LAST_TRAINING_YEAR, 241)
        future = np.linspace(LAST_TRAINING_YEAR, PROJECTION_YEARS[-1], 121)
        axis.axvspan(LAST_TRAINING_YEAR, PROJECTION_YEARS[-1], color="#f2f6f8", zorder=0)
        configure_axes(axis, "Puntos porcentuales por año")
        axis.set_xlabel("Año")
        axis.set_xlim(start, PROJECTION_YEARS[-1])
        for item in evaluations:
            model = item.model
            axis.plot(history, model.derivative(history), color=COLORS[model.name], lw=2, label=LABELS[model.name])
            forecast = model.predict(future)
            rates = np.where((forecast >= 0) & (forecast <= 100), model.derivative(future), np.nan)
            axis.plot(future, rates, color=COLORS[model.name], lw=2, ls="--")
    overview.set_title("Período completo", loc="left")
    overview.set_xticks([1990, 2000, 2010, 2022, *PROJECTION_YEARS])
    detail.set_title("Detalle desde 2015", loc="left")
    detail.set_xticks([2015, 2022, *PROJECTION_YEARS])
    overview.legend(frameon=False, fontsize=9)
    save_figure(figure, output / "derivadas.png")


def generate_report(output: Path, data_dir: Path = DATA_DIR) -> Evaluation:
    training, held_out = load_series(data_dir)
    evaluations = tuple(
        Evaluation(model, metrics(model, training), metrics(model, held_out))
        for model in DEFINITIVE_MODELS
    )
    output.mkdir(parents=True, exist_ok=True)
    write_tables(output, evaluations, training, held_out)
    with plt.rc_context({"font.size": 10, "axes.labelcolor": "#263846", "axes.spines.left": False}):
        plot_prevalence(output, evaluations, training, held_out)
        plot_residuals(output, evaluations, training, held_out)
        plot_derivatives(output, evaluations)
    return select_model(evaluations)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default=REPORT_DIR, type=Path, help="Carpeta para las tablas y figuras.")
    args = parser.parse_args()
    winner = generate_report(args.output_dir)
    print(f"Modelo seleccionado para uso educativo: {LABELS[winner.model.name]}")
    print(f"RMSE de 2023–2024: {winner.held_out.rmse:.6f} puntos porcentuales.")
    print(f"Tablas y gráficos: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
