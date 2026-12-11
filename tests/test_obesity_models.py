import csv
import hashlib
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

from src.obesity_models import (
    DATA_DIR,
    Evaluation,
    Model,
    fit_models,
    load_series,
    metrics,
    residuals,
    select_model,
)
from src.obesity_report import generate_report, write_tables


class ObesityModelsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.training, cls.held_out = load_series()
        cls.models = fit_models(cls.training)

    def test_training_and_evaluation_periods(self):
        np.testing.assert_array_equal(self.training.years, np.arange(1990, 2023))
        np.testing.assert_array_equal(self.held_out.years, [2023, 2024])
        np.testing.assert_allclose(self.held_out.prevalence, [15.759692, 16.166909])
        self.assertTrue(set(self.training.years).isdisjoint(self.held_out.years))

    def test_source_hash_and_wof_are_separate(self):
        data = (DATA_DIR / "obesity_who_ncd_bmi_30a_raw_2026-05-27.json").read_bytes()
        self.assertEqual(
            hashlib.sha256(data).hexdigest(),
            "1ce4af9d5869d866e78742480ff28ddcd4e9b9e0083ff19e9edf1a7d6aa62b15",
        )
        with (DATA_DIR / "obesity_wof.csv").open(encoding="utf-8", newline="") as file:
            historical, projection = list(csv.DictReader(file))
        self.assertEqual((historical["year"], historical["people_with_obesity"]), ("2010", "524000000"))
        self.assertEqual((projection["year"], projection["people_with_obesity"]), ("2030", "1130000000"))
        self.assertEqual(projection["data_type"], "external_projection")
        self.assertEqual(historical["unit"], projection["unit"])
        self.assertEqual(projection["unit"], "people")

    def test_exponential_optimum_in_percentage_scale(self):
        model = self.models[0]
        t = self.training.years - 1990
        y = self.training.prevalence

        def profile(k):
            z = np.exp(k * t)
            a = (z @ y) / (z @ z)
            error = y - a * z
            return error @ error

        independent = minimize_scalar(profile, bounds=(-0.05, 0.1), method="bounded",
                                      options={"xatol": 1e-12})
        self.assertTrue(independent.success)
        self.assertAlmostEqual(model.slope, independent.x, places=8)
        errors = residuals(model, self.training)
        self.assertAlmostEqual(float(errors @ errors), independent.fun, places=10)

    def test_linear_and_logarithmic_residuals_are_orthogonal(self):
        t = self.training.years - 1990
        for model, predictor in ((self.models[1], np.log1p(t)), (self.models[2], t)):
            with self.subTest(model=model.name):
                errors = residuals(model, self.training)
                self.assertAlmostEqual(float(sum(errors)), 0, places=9)
                self.assertAlmostEqual(float(errors @ predictor), 0, places=9)

    def test_derivatives_match_centered_differences(self):
        years = np.array([2001, 2022, 2027, 2032])
        step = 0.0001
        for model in self.models:
            with self.subTest(model=model.name):
                numeric = (model.predict(years + step) - model.predict(years - step)) / (2 * step)
                np.testing.assert_allclose(model.derivative(years), numeric, rtol=1e-8)

    def test_held_out_metrics_and_selection(self):
        evaluations = tuple(
            Evaluation(model, metrics(model, self.training), metrics(model, self.held_out))
            for model in self.models
        )
        winner = select_model(evaluations)
        self.assertEqual(winner.model.name, "exponencial")
        self.assertAlmostEqual(winner.held_out.rmse, 0.199263572, places=8)
        self.assertAlmostEqual(winner.held_out.mae, 0.199132007, places=8)
        self.assertAlmostEqual(winner.held_out.r_squared, 0.042223861, places=8)
        np.testing.assert_allclose(
            residuals(winner.model, self.held_out), [-0.191892187, -0.206371827], atol=1e-8
        )

    def test_projections_and_range_limits(self):
        model = self.models[0]
        self.assertAlmostEqual(model.project(2027), 17.706445295, places=6)
        self.assertAlmostEqual(model.project(2032), 20.173945077, places=6)
        self.assertIsNone(model.project(2130))
        declining = Model("lineal", 10, -1)
        self.assertIsNone(declining.project(2027))
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            item = Evaluation(declining, metrics(declining, self.training), metrics(declining, self.held_out))
            write_tables(output, (item,), self.training, self.held_out)
            with (output / "proyecciones.csv").open(encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertTrue(all(row["prevalencia_pct"] == "" for row in rows))
            self.assertTrue(all("El modelo deja de ser aplicable" in row["estado"] for row in rows))

    def test_report_generation(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            generate_report(output)
            for filename, expected in (("parametros.csv", 3), ("metricas.csv", 6),
                                       ("residuos.csv", 105), ("proyecciones.csv", 6)):
                with (output / filename).open(encoding="utf-8", newline="") as file:
                    self.assertEqual(len(list(csv.DictReader(file))), expected)
            for name in ("ajustes_y_proyecciones.png", "residuos.png", "derivadas.png"):
                self.assertTrue((output / name).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
