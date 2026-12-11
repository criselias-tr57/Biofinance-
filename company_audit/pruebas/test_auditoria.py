import unittest
from decimal import Decimal, localcontext
from zipfile import ZipFile

from auditar import (
    FISCAL_YEARS, PRELIMINARY, ROOT, TICKERS, TRADE_YEARS,
    audit, indexed, market_data, original_csv, rendered,
)


class AuditarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = audit()

    def test_integridad_y_orden_de_finanzas(self):
        rows = self.outputs["company_financials.csv"]
        self.assertEqual(
            [(row["ticker"], row["fiscal_year"]) for row in rows],
            [(ticker, year) for ticker in TICKERS for year in FISCAL_YEARS],
        )
        source = indexed(original_csv("company_financials.csv"), ("ticker", "fiscal_year"))
        for row in rows:
            year, ticker = row["fiscal_year"], row["ticker"]
            old = source[ticker, str(year)]
            self.assertEqual((row["fiscal_start"], row["fiscal_end"]), (f"{year}-01-01", f"{year}-12-31"))
            self.assertEqual((row["currency"], row["unit"], row["basis"]), (TICKERS[ticker][0], "million", "reported"))
            self.assertEqual((row["revenue"], row["net_income"]), (Decimal(old["revenue"]), Decimal(old["net_income"])))

    def test_productos_ausentes_sin_ceros(self):
        rows = self.outputs["company_product_sales.csv"]
        self.assertEqual(len(indexed(rows, ("ticker", "product", "fiscal_year"))), 20)
        preliminary = indexed(original_csv("company_product_sales.csv"), ("ticker", "product", "fiscal_year"))
        self.assertEqual(
            {(row["ticker"], row["product"], row["fiscal_year"]) for row in rows if row["sales"] is None},
            {("LLY", "Mounjaro", 2021), ("LLY", "Zepbound", 2021), ("LLY", "Zepbound", 2022)},
        )
        for row in rows:
            self.assertEqual(row["currency"], TICKERS[row["ticker"]][0])
            old = preliminary[row["ticker"], row["product"], str(row["fiscal_year"])]["sales"]
            self.assertEqual(row["sales"], Decimal(old) if old else None)
            if row["sales"] is None:
                self.assertEqual(row["status"], "not_marketed")
                self.assertTrue(row["notes"])
            else:
                self.assertGreater(row["sales"], 0)
                self.assertEqual(row["status"], "reported")

    def test_cierres_de_calendario_y_proveedor_unico(self):
        rows = self.outputs["company_stock_prices.csv"]
        self.assertEqual(len(indexed(rows, ("ticker", "year"))), 12)
        self.assertEqual({row["provider"] for row in rows}, {"Yahoo Finance"})
        self.assertEqual({row["contrast_provider"] for row in rows}, {"Stock Analysis / S&P Global"})
        for ticker in TICKERS:
            daily, _ = market_data(ticker)
            self.assertEqual(len(daily), 1508)
            local = [row for row in rows if row["ticker"] == ticker]
            self.assertEqual([row["year"] for row in local], list(TRADE_YEARS))
            self.assertEqual([str(row["trade_date"]) for row in local], [
                "2020-12-31", "2021-12-31", "2022-12-30", "2023-12-29", "2024-12-31", "2025-12-31",
            ])
            for row in local:
                day = row["trade_date"]
                self.assertEqual(day, max(candidate for candidate in daily if candidate.year == row["year"]))
                self.assertEqual(row["adjusted_close"], daily[day][1])
                self.assertEqual((row["currency"], row["exchange"], row["instrument"]), ("USD", "NYSE", TICKERS[ticker][2]))

    def test_eventos_corporativos(self):
        events = self.outputs["company_corporate_actions.csv"]
        self.assertEqual(len(events), 37)
        for ticker, count in (("LLY", 24), ("NVO", 12)):
            entries = [row for row in events if row["ticker"] == ticker and row["event"] == "dividend"]
            self.assertEqual(len(entries), count)
            self.assertEqual(len({row["date"] for row in entries}), count)
            self.assertEqual(sum(row["yahoo_value"] == row["marilux_value"] for row in entries), 24 if ticker == "LLY" else 0)
        self.assertEqual(
            [(row["ticker"], row["date"], row["yahoo_value"]) for row in events if row["event"] == "split"],
            [("NVO", "2023-09-20", "2:1")],
        )

    def test_metricas_y_numero_de_intervalos(self):
        metrics = self.outputs["company_metrics.csv"]
        actual = indexed(metrics, ("ticker", "metric", "start_year", "end_year"))
        balances = indexed(self.outputs["company_financials.csv"], ("ticker", "fiscal_year"))
        self.assertEqual(len(actual), 28)
        with localcontext() as context:
            context.prec = 50
            for ticker in TICKERS:
                cumulative = actual[ticker, "stock_cumulative_return", "2020", "2025"]["value_decimal"] + 1
                stock_cagr = actual[ticker, "stock_cagr", "2020", "2025"]["value_decimal"] + 1
                revenue_cagr = actual[ticker, "revenue_cagr", "2021", "2025"]["value_decimal"] + 1
                factors = [
                    actual[ticker, "stock_annual_return", str(year - 1), str(year)]["value_decimal"] + 1
                    for year in FISCAL_YEARS
                ]
                product = Decimal(1)
                for factor in factors:
                    product *= factor
                self.assertLess(abs(stock_cagr ** 5 - cumulative), Decimal("1e-47"))
                self.assertLess(abs(product - cumulative), Decimal("1e-47"))
                self.assertLess(abs(revenue_cagr ** 4 - balances[ticker, "2025"]["revenue"]
                                    / balances[ticker, "2021"]["revenue"]), Decimal("1e-47"))
                for year in FISCAL_YEARS:
                    row = balances[ticker, str(year)]
                    self.assertEqual(actual[ticker, "net_margin", str(year), str(year)]["value_percent"],
                                     row["net_income"] / row["revenue"] * 100)

    def test_discrepancia_nvo_y_contraste_lly(self):
        comparisons = [row for row in self.outputs["company_discrepancies.csv"] if row["category"] == "stock_vs_spg"]
        self.assertEqual(len(comparisons), 12)
        for row in comparisons:
            difference = abs(row["audited_minus_reference"])
            if row["ticker"] == "NVO":
                self.assertGreater(difference, Decimal(".7"))
            else:
                self.assertLess(difference, Decimal(".001"))

    def test_reproducibilidad_de_los_csv(self):
        for name, rows in self.outputs.items():
            with self.subTest(name=name):
                self.assertEqual((ROOT / name).read_bytes(), rendered(rows))
        with ZipFile(PRELIMINARY) as archive:
            self.assertIsNone(archive.testzip())


if __name__ == "__main__":
    unittest.main()
