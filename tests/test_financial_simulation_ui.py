from decimal import Decimal
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from src import financial_simulation as motor
from src.financial_simulation_ui import render, fmt, WARNING, LONG_WARNING


class FinancialSimulationUITests(TestCase):
    def test_results_match_motor(self):
        for ticker in ("LLY", "NVO"):
            for horizon in (5, 10):
                with self.subTest(ticker=ticker, horizon=horizon):
                    result = motor.simulate(ticker, "100000", horizon)
                    page = render(ticker, "100000", str(horizon))
                    for value in (result.final_capital, result.nominal_gain, result.cumulative_change_pct):
                        self.assertIn(fmt(value), page)
                    for point in result.annual_results:
                        self.assertIn(f'<tr><td>{point.year}</td><td>{fmt(point.capital)}</td><td>{fmt(point.derivative)}</td></tr>', page)
                    self.assertEqual(page.count('<polyline'), 2)
                    self.assertEqual(page.count('<circle'), 2*(horizon+1))
                    self.assertIn(WARNING, page)
                    self.assertEqual(LONG_WARNING in page, horizon == 10)
                    self.assertNotIn('name="rate"', page)

    def test_invalid_inputs(self):
        for ticker, capital, horizon in (("LLY","0","5"),("LLY","-1","5"),("LLY","NaN","5"),("NVO","1e16","5"),("BAD","100","5"),("LLY","100","4"),("LLY","1e-1000200","5")):
            with self.subTest(ticker=ticker, capital=capital, horizon=horizon):
                page = render(ticker, capital, horizon)
                self.assertIn('role="alert"', page)
                self.assertNotIn('<polyline', page)
                self.assertIn(WARNING, page)

    def test_missing_file(self):
        with TemporaryDirectory() as directory, patch.object(motor, "_RATE_FILE", Path(directory)/"missing.csv"):
            page = render()
            self.assertIn("Datos auditados no disponibles", page)
            self.assertNotIn('<polyline', page)

    def test_loss_and_zero_rate(self):
        for rate in (Decimal("-0.2"), Decimal(0)):
            with patch.object(motor, "_load_rates", return_value={"LLY":rate,"NVO":rate}):
                page = render("LLY","100","5")
                self.assertIn(fmt(motor.simulate("LLY",100,5).final_capital),page)
                self.assertEqual('class="loss"' in page, rate < 0)
                self.assertEqual(page.count('<polyline'),2)

    def test_escape_and_decimal_comma(self):
        page = render("LLY", '<script>alert(1)</script>', "5")
        self.assertNotIn('<script>', page)
        self.assertIn('&lt;script&gt;',page)
        self.assertIn(fmt(motor.simulate("NVO","10.5",5).final_capital), render("NVO","10,5","5"))
