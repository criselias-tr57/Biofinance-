from __future__ import annotations

import csv
from dataclasses import replace
from decimal import Decimal, localcontext
from math import exp
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from src.diabetes_models import (
    BASE_YEAR,
    DATA_FILE,
    EXTERNAL_YEAR,
    HORIZONS,
    PROJECTION_YEARS,
    TIME_ORIGIN,
    DiabetesModel,
    analyze_diabetes,
    load_idf_series,
)
from src.diabetes_report import generate_report


class DiabetesModelsTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = load_idf_series()
        cls.analysis = analyze_diabetes(cls.series)

    def test_csv_preserves_approved_counts_and_missing_denominators(self):
        self.assertEqual(
            [(p.year, p.people) for p in self.series.historical],
            [(2000, 151000000), (2011, 366000000), (2019, 463000000), (2021, 537000000), (2024, 588715600)],
        )
        self.assertEqual((self.series.external.year, self.series.external.people), (2050, 852472100))
        self.assertEqual([p.year for p in self.series.historical if p.reference_population is None], [2019, 2021])

    def test_csv_rejects_wrong_classification_missing_rows_and_duplicates(self):
        content = DATA_FILE.read_text(encoding="utf-8")
        header, *rows = content.splitlines()
        with TemporaryDirectory() as directory:
            fixture = Path(directory) / "idf.csv"
            for invalid_rows in (rows[1:], rows + rows[:1], [*rows[:-1], rows[-1].replace(
                "external_projection", "historical_epidemiological_estimate"
            )]):
                with self.subTest(rows=invalid_rows):
                    fixture.write_text("\n".join([header, *invalid_rows]) + "\n", encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_idf_series(fixture)

    def test_fits_match_independent_decimal_normal_equations(self):
        for model, training in (
            (self.analysis.retrospective_model, self.series.historical[:-1]),
            (self.analysis.definitive_model, self.series.historical),
        ):
            with self.subTest(training=[item.year for item in training]), localcontext() as context:
                context.prec = 50
                x = [Decimal(item.year - TIME_ORIGIN) for item in training]
                y = [Decimal(item.people).ln() for item in training]
                count = len(x)
                xy = sum(a * b for a, b in zip(x, y, strict=True))
                k = (count * xy - sum(x) * sum(y)) / (count * sum(a * a for a in x) - sum(x) ** 2)
                d0 = ((sum(y) - k * sum(x)) / count).exp()
                self.assertAlmostEqual(model.k, float(k), places=14)
                self.assertAlmostEqual(model.d0 / float(d0), 1, places=13)
                self.assertAlmostEqual(model.annual_growth_pct, 100 * float(k.exp() - 1), places=12)

    def test_2024_changes_definitive_model_but_not_retrospective_parameters(self):
        reference = self.series.historical[-1]
        changed = replace(self.series, historical=(*self.series.historical[:-1], replace(reference, people=600000000)))
        result = analyze_diabetes(changed)
        self.assertEqual(result.retrospective_model, self.analysis.retrospective_model)
        self.assertEqual(result.retrospective.estimated_people, self.analysis.retrospective.estimated_people)
        self.assertEqual(result.retrospective.reference.people, 600000000)
        self.assertNotEqual(result.definitive_model, self.analysis.definitive_model)

    def test_external_projection_affects_only_the_comparison(self):
        changed = replace(self.series, external=replace(self.series.external, people=900000000))
        result = analyze_diabetes(changed)
        self.assertEqual(result.retrospective, self.analysis.retrospective)
        self.assertEqual(result.retrospective_model, self.analysis.retrospective_model)
        self.assertEqual(result.definitive_model, self.analysis.definitive_model)
        self.assertEqual(result.external.estimated_people, self.analysis.external.estimated_people)
        self.assertNotEqual(result.external.difference_people, self.analysis.external.difference_people)
        with self.assertRaises(ValueError):
            analyze_diabetes(replace(self.series, historical=(*self.series.historical, self.series.external)))

    def test_exponential_and_derivative(self):
        model = DiabetesModel(d0=100, k=0.1)
        self.assertEqual(model.predict(2000), 100)
        self.assertAlmostEqual(model.predict(2010), 100 * exp(1))
        self.assertAlmostEqual(model.derivative(2000), 10)
        self.assertAlmostEqual(model.derivative(2010), 10 * exp(1))
        step = 0.001
        fitted = self.analysis.definitive_model
        for year in (2000, 2024, 2029, 2034):
            approximate = (fitted.predict(year + step) - fitted.predict(year - step)) / (2 * step)
            self.assertAlmostEqual(approximate / fitted.derivative(year), 1, places=8)

    def test_horizons_and_comparison_errors(self):
        self.assertEqual(PROJECTION_YEARS, (2029, 2034))
        self.assertEqual(tuple(year - BASE_YEAR for year in PROJECTION_YEARS), HORIZONS)
        for year, expected in zip(PROJECTION_YEARS, (831204271, 1097656203), strict=True):
            self.assertEqual(round(self.analysis.definitive_model.predict(year)), expected)
        self.assertEqual(round(self.analysis.retrospective.difference_people), 71501937)
        self.assertAlmostEqual(self.analysis.retrospective.difference_pct, 12.14541238107)
        self.assertEqual(self.analysis.external.reference.year, EXTERNAL_YEAR)
        self.assertEqual(round(self.analysis.external.estimated_people), 2672352597)
        self.assertAlmostEqual(self.analysis.external.difference_pct, 213.48270486540)

    def test_report_generation_is_reproducible(self):
        with TemporaryDirectory() as directory:
            first, second = Path(directory) / "first", Path(directory) / "second"
            generate_report(first)
            generate_report(second)
            self.assertEqual(
                {file.name for file in first.iterdir()},
                {"resultados.csv", "ajuste_y_proyecciones.png", "derivada.png"},
            )
            for file in first.iterdir():
                self.assertEqual(file.read_bytes(), (second / file.name).read_bytes())
                if file.suffix == ".png":
                    self.assertTrue(file.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
            with (first / "resultados.csv").open(encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual([int(row["ano"]) for row in rows], [2024, 2050, 2029, 2034])
            self.assertEqual(rows[1]["idf_personas"], "852472100")
            self.assertTrue(all(not row["idf_personas"] for row in rows[2:]))
