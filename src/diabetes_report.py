"""Genera las tablas y figuras del análisis educativo de diabetes."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from .diabetes_models import (
    BASE_YEAR,
    EXTERNAL_YEAR,
    HORIZONS,
    PROJECTION_YEARS,
    TIME_ORIGIN,
    DiabetesAnalysis,
    IdfSeries,
    analyze_diabetes,
    load_idf_series,
)


REPORT_DIR = Path(__file__).resolve().parents[1] / "reports" / "diabetes"
_MODEL_COLOR = "#146d71"
_IDF_COLOR = "#302a54"
_EXTERNAL_COLOR = "#ae582b"


def _write_results(output: Path, analysis: DiabetesAnalysis) -> None:
    model = analysis.definitive_model
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow((
            "ejercicio", "ano", "horizonte_desde_2024", "modelo_personas", "idf_personas",
            "diferencia_modelo_menos_idf_personas", "diferencia_pct",
            "diferencia_absoluta_personas", "diferencia_absoluta_pct", "derivada_personas_por_ano",
        ))
        for exercise, comparison, fitted in (
            ("validacion_retrospectiva", analysis.retrospective, analysis.retrospective_model),
            ("contraste_externo", analysis.external, model),
        ):
            year = comparison.reference.year
            writer.writerow((
                exercise, year, year - BASE_YEAR, comparison.estimated_people, comparison.reference.people,
                comparison.difference_people, comparison.difference_pct,
                abs(comparison.difference_people), abs(comparison.difference_pct), fitted.derivative(year),
            ))
        for horizon, year in zip(HORIZONS, PROJECTION_YEARS, strict=True):
            writer.writerow((
                "proyeccion_educativa", year, horizon, model.predict(year), "", "", "", "", "",
                model.derivative(year),
            ))


def _millions(value: float, _position: int) -> str:
    return f"{value / 1e6:,.0f}".replace(",", ".")


def _plot_population(output: Path, series: IdfSeries, analysis: DiabetesAnalysis) -> None:
    model = analysis.definitive_model
    figure = Figure(figsize=(9, 5), layout="constrained")
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    axis.set_title("Diabetes mundial en adultos de 20 a 79 años")
    years = range(TIME_ORIGIN, BASE_YEAR + 1)
    axis.plot(years, [model.predict(year) for year in years], color=_MODEL_COLOR, label="Ajuste de BioFinance")
    projected_years = range(BASE_YEAR, EXTERNAL_YEAR + 1)
    axis.plot(
        projected_years, [model.predict(year) for year in projected_years],
        color=_MODEL_COLOR, linestyle="--", label="Extrapolación educativa",
    )
    axis.scatter(
        [item.year for item in series.historical], [item.people for item in series.historical],
        color=_IDF_COLOR, zorder=3, label="Estimaciones históricas de la IDF",
    )
    axis.scatter(
        (*PROJECTION_YEARS, EXTERNAL_YEAR), [model.predict(year) for year in (*PROJECTION_YEARS, EXTERNAL_YEAR)],
        color=_MODEL_COLOR, zorder=3,
    )
    axis.scatter(
        series.external.year, series.external.people, color=_EXTERNAL_COLOR, marker="D",
        zorder=3, label="Proyección externa de la IDF",
    )
    axis.set_xticks([TIME_ORIGIN, 2011, BASE_YEAR, *PROJECTION_YEARS, EXTERNAL_YEAR])
    axis.set(xlabel="Año", ylabel="Millones de personas", ylim=(0, None))
    axis.yaxis.set_major_formatter(FuncFormatter(_millions))
    axis.grid(axis="y", alpha=0.25)
    axis.legend(loc="upper left")
    figure.savefig(output, dpi=150)


def _plot_derivative(output: Path, analysis: DiabetesAnalysis) -> None:
    model = analysis.definitive_model
    figure = Figure(figsize=(9, 4.8), layout="constrained")
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    axis.set_title("Velocidad de cambio en el modelo de diabetes")
    years = range(TIME_ORIGIN, BASE_YEAR + 1)
    axis.plot(years, [model.derivative(year) for year in years], color=_MODEL_COLOR, label="Derivada del ajuste")
    future_years = range(BASE_YEAR, PROJECTION_YEARS[-1] + 1)
    axis.plot(
        future_years, [model.derivative(year) for year in future_years],
        color=_MODEL_COLOR, linestyle="--", label="Derivada de la extrapolación",
    )
    axis.scatter(PROJECTION_YEARS, [model.derivative(year) for year in PROJECTION_YEARS], color=_MODEL_COLOR)
    axis.set_xticks([TIME_ORIGIN, 2011, BASE_YEAR, *PROJECTION_YEARS])
    axis.set(xlabel="Año", ylabel="Millones de personas por año", ylim=(0, None))
    axis.yaxis.set_major_formatter(FuncFormatter(_millions))
    axis.grid(axis="y", alpha=0.25)
    axis.legend(loc="upper left")
    figure.savefig(output, dpi=150)


def generate_report(output: Path) -> None:
    series = load_idf_series()
    analysis = analyze_diabetes(series)
    output.mkdir(parents=True, exist_ok=True)
    _write_results(output / "resultados.csv", analysis)
    _plot_population(output / "ajuste_y_proyecciones.png", series, analysis)
    _plot_derivative(output / "derivada.png", analysis)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=REPORT_DIR)
    generate_report(parser.parse_args().output_dir)
