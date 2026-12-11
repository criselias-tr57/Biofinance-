import csv
from decimal import Decimal, localcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from src import financial_simulation as motor


class FinancialSimulationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        with motor._RATE_FILE.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            cls.headers = reader.fieldnames
            cls.rows = list(reader)

    def simulate_with_rows(self, rows, *, initial="100", target=None):
        with TemporaryDirectory() as directory:
            filename = Path(directory) / "rates.csv"
            with filename.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=self.headers)
                writer.writeheader()
                writer.writerows(rows)
            with patch.object(motor, "_RATE_FILE", filename):
                return motor.simulate("LLY", initial, 5, target_capital=target)

    def simulate_with_rate(self, rate, display, *, target=None):
        rows = [dict(row) for row in self.rows]
        rows[0].update(cagr_decimal=rate, cagr_display_pct=display)
        return self.simulate_with_rows(rows, target=target)

    def test_approved_companies_and_horizons(self):
        cases = {
            ("LLY", 5): "670729.39", ("LLY", 10): "4498779.19",
            ("NVO", 5): "158676.91", ("NVO", 10): "251783.62",
        }
        for (ticker, horizon), expected in cases.items():
            with self.subTest(ticker=ticker, horizon=horizon):
                result = motor.simulate(ticker, "100000", horizon)
                rate = Decimal(next(row["cagr_decimal"] for row in self.rows if row["ticker"] == ticker))
                self.assertEqual(result.ticker, ticker)
                self.assertEqual(result.initial_capital, 100000)
                self.assertEqual(result.horizon, horizon)
                self.assertEqual(result.annual_rate, rate)
                self.assertEqual(result.final_capital.quantize(Decimal("0.01")), Decimal(expected))
                self.assertEqual([point.year for point in result.annual_results], list(range(horizon + 1)))
                with localcontext() as context:
                    context.prec = 80
                    amount = result.initial_capital
                    for point in result.annual_results:
                        self.assertLess(abs(point.capital - amount), Decimal("1e-55"))
                        amount *= 1 + rate
                    self.assertLess(abs(result.nominal_gain - (result.final_capital - result.initial_capital)), Decimal("1e-55"))
                    expected_change = 100 * (result.final_capital / result.initial_capital - 1)
                    self.assertLess(abs(result.cumulative_change_pct - expected_change), Decimal("1e-55"))

    def test_derivative_against_central_difference(self):
        result = motor.simulate("LLY", 100, 5)
        with localcontext() as context:
            context.prec = 80
            factor = 1 + result.annual_rate
            step = Decimal("0.0000001")
            for point in result.annual_results:
                difference = 100 * (factor ** (point.year + step) - factor ** (point.year - step)) / (2 * step)
                self.assertLess(abs(point.derivative - difference), Decimal("1e-12"))

    def test_inverse_formula_recovers_fractional_time(self):
        initial = Decimal(100)
        time = Decimal("2.5")
        rate = motor.simulate("NVO", initial, 5).annual_rate
        with localcontext() as context:
            context.prec = 80
            target = initial * (1 + rate) ** time
        result = motor.simulate("NVO", initial, 5, target_capital=target)
        self.assertLess(abs(result.target_years - time), Decimal("1e-61"))

    def test_goal_reachability_and_year_zero(self):
        self.assertIsNone(motor.simulate("LLY", 100, 5).target_capital)
        self.assertIsNone(motor.simulate("LLY", 100, 5, target_capital=99).target_years)
        self.assertEqual(motor.simulate("LLY", 100, 5, target_capital=100).target_years, 0)
        self.assertGreater(motor.simulate("LLY", 100, 5, target_capital=100000).target_years, 5)

    def test_negative_rate(self):
        result = self.simulate_with_rate("-0.2", "-20.00", target=64)
        self.assertEqual(result.final_capital, Decimal("32.768"))
        self.assertEqual(result.nominal_gain, Decimal("-67.232"))
        self.assertEqual(result.cumulative_change_pct, Decimal("-67.232"))
        self.assertTrue(all(point.derivative < 0 for point in result.annual_results))
        self.assertLess(abs(result.target_years - 2), Decimal("1e-61"))
        self.assertIsNone(self.simulate_with_rate("-0.2", "-20", target=101).target_years)

    def test_zero_rate(self):
        result = self.simulate_with_rate("0", "0", target=101)
        self.assertTrue(all(point.capital == 100 and point.derivative == 0 for point in result.annual_results))
        self.assertEqual(result.cumulative_change_pct, 0)
        self.assertIsNone(result.target_years)
        self.assertEqual(self.simulate_with_rate("0", "0", target=100).target_years, 0)

    def test_small_positive_rate_and_close_target(self):
        result = self.simulate_with_rate("1e-50", "0.00", target="100.000000000000000000000000000000000000000000000001")
        self.assertGreater(result.annual_results[0].derivative, 0)
        self.assertLess(abs(result.target_years - 1), Decimal("1e-61"))

    def test_invalid_capitals_and_objectives(self):
        for value in (0, -1, "1e16", "NaN", "Infinity", "-Infinity", "abc", True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    motor.simulate("LLY", value, 5)
                with self.assertRaises(ValueError):
                    motor.simulate("LLY", 100, 5, target_capital=value)
        self.assertEqual(motor.simulate("LLY", "1e15", 5).initial_capital, Decimal("1e15"))

    def test_invalid_horizons_and_company(self):
        for horizon in (0, 4, 6, 11, 5.0, "5", True):
            with self.subTest(horizon=horizon), self.assertRaises(ValueError):
                motor.simulate("NVO", 100, horizon)
        with self.assertRaises(ValueError):
            motor.simulate("SNY", 100, 5)

    def test_arbitrary_rate_is_not_an_input(self):
        with self.assertRaises(TypeError):
            motor.simulate("LLY", 100, 5, rate="0.1")

    def test_missing_or_inconsistent_rates(self):
        for rows in (
            self.rows[:1], self.rows + self.rows[:1],
            [dict(self.rows[0], provider="otro"), self.rows[1]],
            [dict(self.rows[0], cagr_display_pct="0"), self.rows[1]],
        ):
            with self.subTest(rows=rows), self.assertRaises(motor.RateDataError):
                self.simulate_with_rows(rows)
        for rate in ("", "-1", "-1.5", "NaN", "Infinity"):
            with self.subTest(rate=rate), self.assertRaises(motor.RateDataError):
                self.simulate_with_rate(rate, "0")
        with TemporaryDirectory() as directory:
            with patch.object(motor, "_RATE_FILE", Path(directory) / "missing.csv"):
                with self.assertRaises(motor.RateDataError):
                    motor.simulate("LLY", 100, 5)

    def test_unrepresentable_output_raises_clear_error(self):
        with self.assertRaisesRegex(ValueError, "rango numérico"):
            motor.simulate("LLY", "1e-1000200", 5)
