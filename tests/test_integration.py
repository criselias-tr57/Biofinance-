from http.server import ThreadingHTTPServer
from threading import Thread
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

from app import BioFinanceHandler
from src.financial_simulation import simulate
from src.financial_simulation_ui import fmt


class IntegrationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), BioFinanceHandler)
        cls.worker = Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def page(self, path):
        with urlopen(self.base + path, timeout=10) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "text/html")
            return response.read().decode("utf-8")

    def test_home_and_three_views_have_consistent_navigation(self):
        for path in ("/", "/epidemiologia", "/comparador", "/simulador"):
            with self.subTest(path=path):
                page = self.page(path)
                for nav in ("/epidemiologia", "/comparador", "/simulador"):
                    self.assertIn(f'<a href="{nav}"', page)
                active = "/epidemiologia" if path == "/" else path
                self.assertIn(f'<a href="{active}" aria-current="page">', page)
                self.assertEqual(page.count(' aria-current="page">'), 1)

    def test_epidemiology_prioritizes_official_projections_with_separate_units(self):
        page = self.page("/epidemiologia")
        idf = page.index("852.472.100 adultos en 2050")
        who = page.index("18 años o más")
        wof = page.index("1.130.000.000 adultos en 2030")
        own = page.index("Ver material educativo complementario")
        self.assertLess(idf, who)
        self.assertLess(who, wof)
        self.assertLess(wof, own)
        self.assertIn("20 a 79 años", page)
        self.assertIn("20 años o más", page)
        self.assertIn("porcentaje estandarizado por edad", page)
        self.assertNotIn("2.672.352.597", page)
        self.assertEqual(page.count("data:image/png;base64,"), 2)

    def test_only_the_reviewed_education_assets_are_available(self):
        for material in (
            "diabetes-ajuste.png", "diabetes-derivada.png", "obesidad-ajuste.png", "obesidad-derivadas.png",
        ):
            with self.subTest(material=material), urlopen(f"{self.base}/material/{material}", timeout=10) as response:
                self.assertEqual(response.headers.get_content_type(), "image/png")
                self.assertEqual(response.read(8), b"\x89PNG\r\n\x1a\n")
        with self.assertRaises(HTTPError) as error:
            self.page("/material/../company_audit/company_simulation_inputs.csv")
        self.assertEqual(error.exception.code, 404)

    def test_comparator_preserves_currencies_absences_and_descriptive_scope(self):
        page = self.page("/comparador")
        for label in (
            "Eli Lilly (LLY)", "Novo Nordisk ADR (NVO)", "millones de USD", "millones de DKK",
            "Sin comercializar", "Último cierre ajustado de cada año · USD",
            "Tendencias históricas · 2021–2024", "no permite inferir causalidad",
        ):
            self.assertIn(label, page)
        self.assertIn(">28.318,40<", page)
        self.assertIn(">309.064,00<", page)
        self.assertIn("Estimaciones de diabetes de la IDF para 2021 y 2024.", page)
        self.assertEqual(page.count("data:image/png;base64,"), 4)

    def test_simulator_reuses_approved_motor_in_four_cases(self):
        for ticker in ("LLY", "NVO"):
            for horizon in (5, 10):
                with self.subTest(ticker=ticker, horizon=horizon):
                    page = self.page(f"/simulador?ticker={ticker}&capital=100000&horizon={horizon}")
                    result = simulate(ticker, 100000, horizon)
                    self.assertIn(f">{fmt(result.final_capital)}<", page)
                    self.assertIn(f">{fmt(result.annual_results[-1].derivative)}<", page)
                    self.assertIn("Función logarítmica", page)
                    self.assertIn('action="/simulador"', page)
                    self.assertNotIn('name="rate"', page)

    def test_simulator_ignores_arbitrary_rate_and_displays_input_errors(self):
        baseline = self.page("/simulador?ticker=NVO&capital=100&horizon=5")
        arbitrary = self.page("/simulador?ticker=NVO&capital=100&horizon=5&rate=0.99")
        self.assertEqual(baseline, arbitrary)
        invalid = self.page("/simulador?ticker=NVO&capital=-1&horizon=5")
        self.assertIn('role="alert"', invalid)
        self.assertNotIn("<polyline", invalid)

    def test_unavailable_source_returns_readable_error(self):
        with patch("app.epidemiology_view", side_effect=FileNotFoundError):
            with self.assertRaises(HTTPError) as error:
                self.page("/epidemiologia")
            self.assertEqual(error.exception.code, 503)
            self.assertIn('role="alert"', error.exception.read().decode("utf-8"))

    def test_unknown_route_returns_404(self):
        with self.assertRaises(HTTPError) as error:
            self.page("/ruta-inexistente")
        self.assertEqual(error.exception.code, 404)
