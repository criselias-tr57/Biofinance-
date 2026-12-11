"""Pruebas de horizontes, cortes retrospectivos y datos congelados."""

import csv
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np

from src.obesity_data import RAW_NAME, reproduce_csv
from src.obesity_models import DATA_DIR, DEFINITIVE_MODELS, Series, load_series, residuals
from src.obesity_validation import (
    current_base_year,
    generate_validation,
    projection_horizons,
    run_backtesting,
)


class ObesityValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.training, cls.held_out = load_series()
        cls.trials = run_backtesting(cls.training, cls.held_out)

    def test_automatic_year_uses_santiago(self):
        utc = timezone.utc
        self.assertEqual(current_base_year(datetime(2027, 1, 1, 2, 59, tzinfo=utc)), 2026)
        self.assertEqual(current_base_year(datetime(2027, 1, 1, 3, 0, tzinfo=utc)), 2027)
        with patch("src.obesity_validation.current_base_year", return_value=2030):
            self.assertEqual(tuple(p.target_year for p in projection_horizons()[:2]), (2035, 2040))

    def test_projections_by_query_year_and_fixed_parameters(self):
        expected = ((2031, 19.654361681396043), (2036, 22.39331534238272))
        for projection, (year, value) in zip(projection_horizons(2026)[:2], expected, strict=True):
            self.assertEqual(projection.target_year, year)
            self.assertIs(projection.model, DEFINITIVE_MODELS[0])
            self.assertAlmostEqual(projection.value, value, places=12)
        self.assertEqual(tuple(p.target_year for p in projection_horizons(2027)[:2]), (2032, 2037))
        self.assertIsNone(projection_horizons(2130)[0].value)
        self.assertIsNone(projection_horizons(2130)[0].velocity)
        with self.assertRaises(ValueError):
            projection_horizons(2022)

    def test_definitive_parameters_match_academic_reference(self):
        path = Path(__file__).resolve().parents[1] / "reports/obesity/parametros.csv"
        with path.open(encoding="utf-8", newline="") as file:
            approved = list(csv.DictReader(file))
        for model, row in zip(DEFINITIVE_MODELS, approved, strict=True):
            self.assertEqual((model.name, model.a, model.slope), (
                row["modelo"], float(row["a"]), float(row["valor_pendiente"]),
            ))
        for actual, expected in zip(self.trials[-1].evaluations, DEFINITIVE_MODELS, strict=True):
            self.assertEqual(actual.model.name, expected.name)
            np.testing.assert_allclose(
                (actual.model.a, actual.model.slope), (expected.a, expected.slope), rtol=1e-8,
            )

    def test_retrospective_windows_and_metrics(self):
        limits = ((2005, 2006, 2010), (2010, 2011, 2015), (2015, 2016, 2020), (2022, 2023, 2024))
        rmse = (0.047185802, 0.204962902, 0.265098594, 0.199263572)
        for trial, (fit_end, test_start, test_end), expected in zip(self.trials, limits, rmse, strict=True):
            np.testing.assert_array_equal(trial.training.years, np.arange(1990, fit_end + 1))
            np.testing.assert_array_equal(trial.held_out.years, np.arange(test_start, test_end + 1))
            winner = min(trial.evaluations, key=lambda result: result.held_out.rmse)
            self.assertEqual(winner.model.name, "exponencial")
            self.assertAlmostEqual(winner.held_out.rmse, expected, places=8)
            log = next(item.model for item in trial.evaluations if item.model.name == "logaritmico")
            self.assertTrue(np.all(residuals(log, trial.held_out) > 0))

    def test_future_changes_do_not_affect_fit(self):
        changes = self.training.prevalence + np.where(self.training.years > 2005, 2, 0)
        original = self.trials[0]
        changed = run_backtesting(Series(self.training.years, changes), self.held_out)[0]
        self.assertEqual(
            tuple(item.model for item in original.evaluations),
            tuple(item.model for item in changed.evaluations),
        )
        self.assertNotEqual(original.evaluations[0].held_out.rmse, changed.evaluations[0].held_out.rmse)

    def test_reports_respect_record_counts_and_time_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            generate_validation(output, 2026)
            for name, count in (("obesity_backtesting.csv", 12), ("obesity_backtesting_residuals.csv", 51),
                                ("obesity_projection_horizons.csv", 6)):
                with (output / name).open(encoding="utf-8", newline="") as file:
                    self.assertEqual(len(list(csv.DictReader(file))), count)
            with (output / "obesity_projection_horizons.csv").open(encoding="utf-8", newline="") as file:
                first = next(csv.DictReader(file))
            self.assertEqual(first["anios_desde_ajuste_al_anio_base"], "4")
            self.assertEqual(first["anios_desde_ajuste_al_anio_proyectado"], "9")
            self.assertEqual(first["anios_desde_oms_al_anio_proyectado"], "7")
            self.assertEqual(first["origen"], "extrapolacion_biofinance")
            for name in ("obesity_backtesting_errors.png", "obesity_backtesting_residuals.png",
                         "obesity_projection_horizons.png"):
                self.assertTrue((output / name).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_reproduces_approved_csvs_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            reproduce_csv(DATA_DIR / RAW_NAME, output)
            for path in output.glob("*.csv"):
                self.assertEqual(path.read_bytes(), (DATA_DIR / path.name).read_bytes())
            self.assertEqual(len(list(output.glob("*.csv"))), 2)


if __name__ == "__main__":
    unittest.main()
