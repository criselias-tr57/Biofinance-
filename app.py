"""Punto de entrada local para las tres vistas de BioFinance V1."""

from __future__ import annotations

import argparse
import csv
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from src.financial_simulation_ui import CSS, render_content
from src.integration_views import comparison_view, epidemiology_view


_VIEWS = {"/epidemiologia": "Epidemiología", "/comparador": "Comparador", "/simulador": "Simulador"}
_REPORTS = Path(__file__).resolve().parent / "reports"
_MATERIAL = {
    "/material/diabetes-ajuste.png": _REPORTS / "diabetes/ajuste_y_proyecciones.png",
    "/material/diabetes-derivada.png": _REPORTS / "diabetes/derivada.png",
    "/material/obesidad-ajuste.png": _REPORTS / "obesity/ajustes_y_proyecciones.png",
    "/material/obesidad-derivadas.png": _REPORTS / "obesity/derivadas.png",
}
_APP_CSS = """
nav{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}
nav a{display:inline-block;padding:8px 12px;border:1px solid #8fa7b1;border-radius:8px;text-decoration:none}
nav a[aria-current="page"]{background:#096d65;border-color:#096d65;color:#fff;font-weight:700}
a:focus-visible,summary:focus-visible,.table-wrap:focus-visible{outline:3px solid #16958b;outline-offset:2px}
.projection{border-left:4px solid #9a4e27;background:#fdf2e9;padding:12px 14px}
.projection strong,.projection span{display:block}.projection strong{font-size:1.2rem}
.data-chart{display:block;width:100%;max-width:820px;height:auto;margin:14px auto}
.trend-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.trend-grid h3{margin-bottom:4px}.trend-grid .data-chart{margin:0 auto}
details{margin:12px 0}summary{cursor:pointer;font-weight:650}
caption{text-align:left;font-weight:650;margin:8px 0}
@media(max-width:680px){.trend-grid{grid-template-columns:1fr}}
"""


def _layout(path: str, content: str) -> bytes:
    title = _VIEWS[path]
    items = []
    for href, label in _VIEWS.items():
        current = ' aria-current="page"' if href == path else ""
        items.append(f'<a href="{href}"{current}>{label}</a>')
    navigation = f'<nav aria-label="Vistas de BioFinance">{"".join(items)}</nav>'
    # The simulator already supplies its own page heading and introductory text.
    heading = "" if path == "/simulador" else f"<header><h1>{title}</h1></header>"
    return (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{title} · BioFinance V1</title><style>{CSS}{_APP_CSS}</style></head>"
        f"<body><main>{navigation}{heading}{content}</main></body></html>"
    ).encode("utf-8")


class BioFinanceHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        path = "/epidemiologia" if request.path == "/" else request.path
        if path in _MATERIAL:
            try:
                image = _MATERIAL[path].read_bytes()
            except FileNotFoundError:
                self.send_error(404)
                return
            self._send(200, "image/png", image)
            return
        if path not in _VIEWS:
            self.send_error(404)
            return
        if path == "/simulador":
            try:
                query = parse_qs(request.query, keep_blank_values=True, max_num_fields=12)
            except ValueError:
                self.send_error(400)
                return
            content = render_content(
                query.get("ticker", ["LLY"])[0],
                query.get("capital", ["100000"])[0],
                query.get("horizon", ["5"])[0],
                form_action=path,
            )
        else:
            try:
                view = epidemiology_view if path == "/epidemiologia" else comparison_view
                content = view()
            except (OSError, ValueError, KeyError, IndexError, StopIteration, ArithmeticError, csv.Error):
                message = "Los datos aprobados de esta vista no están disponibles o tienen un formato inesperado."
                self._send(503, "text/html; charset=utf-8", _layout(path, f'<p role="alert">{escape(message)}</p>'))
                return
        self._send(200, "text/html; charset=utf-8", _layout(path, content))

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass  # Los parámetros del simulador no se registran.


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8501)
    options = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", options.port), BioFinanceHandler) as server:
        print(f"BioFinance V1 · http://127.0.0.1:{server.server_port} (Ctrl+C para detener)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
