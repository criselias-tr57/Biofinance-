"""Vistas descriptivas de BioFinance construidas sobre los archivos aprobados."""

from __future__ import annotations

import base64
import csv
from decimal import Decimal
from html import escape
from io import BytesIO
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from .diabetes_models import load_idf_series


_ROOT = Path(__file__).resolve().parents[1]
_DATA = _ROOT / "data" / "epidemiology"
_AUDIT = _ROOT / "company_audit"
_COMPANIES = {"LLY": "Eli Lilly (LLY)", "NVO": "Novo Nordisk ADR (NVO)"}
_IDF_URL = "https://diabetesatlas.org/data-by-location/global/"
_WHO_URL = "https://data.who.int/indicators/i/BEFA58B"
_WOF_URL = "https://www.worldobesity.org/resources/resource-library/world-obesity-atlas-2025"
_COLOR = "#146762"
_PROJECTION_COLOR = "#9a4e27"
_TREND_YEARS = (2021, 2022, 2023, 2024)


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, strict=True))


def _number(value: str | int | Decimal | float, places: int = 0) -> str:
    return format(value if isinstance(value, float) else Decimal(value), f",.{places}f").translate(
        str.maketrans(",.", ".,")
    )


def _table(caption: str, headers: tuple[str, ...], rows) -> str:
    headings = "".join(f'<th scope="col">{escape(header)}</th>' for header in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in row) + "</tr>"
        for row in rows
    )
    return (
        f'<div class="table-wrap" tabindex="0" aria-label="{escape(caption, quote=True)}">'
        f"<table><caption>{escape(caption)}</caption><thead><tr>{headings}</tr></thead>"
        f"<tbody>{body}</tbody></table></div>"
    )


def _plot(points, *, alt: str, unit: str, ticks=None, projection=None, connect: bool = True) -> str:
    figure = Figure(figsize=(7, 3.55), dpi=125, layout="constrained")
    canvas = FigureCanvasAgg(figure)
    axis = figure.subplots()
    years, values = zip(*points, strict=True)
    if connect:
        axis.plot(years, values, color=_COLOR, linewidth=2, zorder=2)
    axis.scatter(years, values, color=_COLOR, s=20, zorder=3, label="Estimaciones históricas")
    if projection is not None:
        axis.scatter(*projection, marker="D", color=_PROJECTION_COLOR, s=50, zorder=3, label="Proyección externa")
        axis.legend(loc="upper left", frameon=False, fontsize=11)
    if ticks is not None:
        axis.set_xticks(ticks)
    axis.set_xlabel("Año", fontsize=12)
    axis.set_ylabel(unit, fontsize=12)
    axis.tick_params(labelsize=12)
    places = 1 if unit == "Prevalencia (%)" else 0
    axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: _number(value, places)))
    axis.grid(axis="y", color="#d7e3e9")
    axis.spines[["top", "right"]].set_visible(False)
    buffer = BytesIO()
    canvas.print_png(buffer)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f'<img class="data-chart" src="data:image/png;base64,{encoded}" alt="{escape(alt, quote=True)}">'


def epidemiology_view() -> str:
    diabetes = load_idf_series()
    who = _read(_DATA / "obesity_who_global_1980_2024.csv")
    wof = _read(_DATA / "obesity_wof.csv")
    wof_projection = next(record for record in wof if record["data_type"] == "external_projection")
    idf_chart = _plot(
        [(record.year, record.people / 1e6) for record in diabetes.historical],
        alt="Cinco estimaciones históricas de diabetes y un punto separado para la proyección IDF de 2050.",
        unit="Millones de personas",
        ticks=(2000, 2011, 2019, 2024, diabetes.external.year),
        projection=(diabetes.external.year, diabetes.external.people / 1e6), connect=False,
    )
    who_chart = _plot(
        [(int(record["year"]), float(record["prevalence_pct"])) for record in who],
        alt="Serie histórica de prevalencia mundial de obesidad de la OMS entre 1980 y 2024.",
        unit="Prevalencia (%)", ticks=(1980, 1990, 2000, 2010, 2020, 2024),
    )
    idf_table = _table(
        "Estimaciones históricas de la IDF", ("Año", "Adultos con diabetes"),
        ((record.year, _number(record.people)) for record in diabetes.historical),
    )
    who_table = _table(
        "Serie histórica de la OMS", ("Año", "Prevalencia (%)", "Límite inferior (%)", "Límite superior (%)"),
        ((row["year"], *(_number(row[key], 2) for key in (
            "prevalence_pct", "uncertainty_lower_pct", "uncertainty_upper_pct",
        ))) for row in who),
    )
    wof_table = _table(
        "World Obesity Atlas 2025", ("Año", "Tipo de dato", "Adultos con obesidad"),
        ((row["year"], "Proyección externa" if row["data_type"] == "external_projection"
          else "Estimación histórica", _number(row["people_with_obesity"])) for row in wof),
    )
    return f"""
<section class="panel">
  <h2>Diabetes mundial</h2>
  <p>Federación Internacional de Diabetes (IDF) · adultos de 20 a 79 años · número de personas.</p>
  <p class="projection"><strong>{_number(diabetes.external.people)} adultos en {diabetes.external.year}</strong>
    <span>Proyección externa de la IDF · Atlas, 11.ª edición (2025)</span></p>
  {idf_chart}
  <details><summary>Ver estimaciones históricas</summary>{idf_table}</details>
  <p>Las ediciones del Atlas emplean fuentes y métodos distintos. <a href="{_IDF_URL}">Consultar la IDF</a></p>
</section>
<section class="panel">
  <h2>Obesidad mundial</h2>
  <h3>Prevalencia histórica · OMS</h3>
  <p>Adultos de 18 años o más · ambos sexos · IMC ≥ 30 kg/m² · porcentaje estandarizado por edad.</p>
  {who_chart}
  <details><summary>Ver estimaciones e intervalos de incertidumbre</summary>{who_table}</details>
  <p><a href="{_WHO_URL}">Consultar el indicador histórico de la OMS</a></p>
  <h3>Proyección de cantidad de personas · World Obesity Federation</h3>
  <p class="projection"><strong>{_number(wof_projection["people_with_obesity"])} adultos en {wof_projection["year"]}</strong>
    <span>Proyección externa · World Obesity Atlas 2025 · adultos de 20 años o más</span></p>
  <p>La proyección se expresa en personas. La serie de la OMS mide prevalencia porcentual y abarca otra población.</p>
  <details><summary>Ver registros del Atlas</summary>{wof_table}</details>
  <p><a href="{_WOF_URL}">Consultar el World Obesity Atlas 2025</a></p>
</section>
<section class="panel">
  <h2>Modelos de BioFinance</h2>
  <details><summary>Ver material educativo complementario</summary>
    <p>Las curvas ilustran qué ocurre al prolongar los supuestos de cada modelo. Las proyecciones principales de esta vista provienen de las fuentes externas citadas arriba.</p>
    <ul>
      <li>Diabetes · <a href="/material/diabetes-ajuste.png">Ajuste y proyecciones educativas</a> · <a href="/material/diabetes-derivada.png">Derivada</a></li>
      <li>Obesidad · <a href="/material/obesidad-ajuste.png">Ajustes y proyecciones educativas</a> · <a href="/material/obesidad-derivadas.png">Derivadas</a></li>
    </ul>
  </details>
</section>"""


def _company_panel(ticker: str, financials, sales, prices) -> str:
    business = [row for row in financials if row["ticker"] == ticker]
    products = [row for row in sales if row["ticker"] == ticker]
    historical_prices = [row for row in prices if row["ticker"] == ticker]
    currency = business[0]["currency"]
    operating = _table(
        f"Resultados reportados · millones de {currency}", ("Ejercicio", "Ingresos", "Beneficio neto"),
        ((row["fiscal_year"], _number(row["revenue"], 2), _number(row["net_income"], 2)) for row in business),
    )
    product_table = _table(
        f"Ventas por producto · millones de {currency}", ("Ejercicio", "Producto", "Ventas"),
        ((row["fiscal_year"], row["product"],
          "Sin comercializar" if row["status"] == "not_marketed" else
          _number(row["sales"], 2) if row["sales"] else "Sin dato publicado") for row in products),
    )
    stock = _table(
        "Último cierre ajustado de cada año · USD", ("Año", "Fecha de cierre", "Cierre ajustado"),
        ((row["year"], row["trade_date"], _number(row["adjusted_close"], 2)) for row in historical_prices),
    )
    source = escape(business[-1]["source_url"], quote=True)
    market = f"https://finance.yahoo.com/quote/{ticker}/history/"
    return f"""
<section class="panel">
  <h2>{_COMPANIES[ticker]}</h2>
  {operating}
  <details><summary>Ver ventas por producto</summary>{product_table}</details>
  <details><summary>Ver cierres bursátiles históricos</summary>{stock}</details>
  <p><a href="{source}">Consultar fuente financiera</a> · <a href="{market}">Consultar Yahoo Finance</a></p>
</section>"""


def _trend_panel(financials) -> str:
    diabetes = load_idf_series()
    obesity = _read(_DATA / "obesity_who_global_1980_2024.csv")
    charts = [
        (
            "Diabetes · IDF",
            _plot(
                [(p.year, p.people / 1e6) for p in diabetes.historical if p.year in _TREND_YEARS],
                alt="Estimaciones de diabetes de la IDF para 2021 y 2024.",
                unit="Millones de personas", ticks=_TREND_YEARS, connect=False,
            ),
        ),
        (
            "Obesidad · OMS",
            _plot(
                [(int(p["year"]), float(p["prevalence_pct"])) for p in obesity if int(p["year"]) in _TREND_YEARS],
                alt="Prevalencia histórica de obesidad de la OMS de 2021 a 2024.",
                unit="Prevalencia (%)", ticks=_TREND_YEARS,
            ),
        ),
    ]
    for ticker, company in _COMPANIES.items():
        rows = [row for row in financials if row["ticker"] == ticker and int(row["fiscal_year"]) in _TREND_YEARS]
        charts.append((
            f"Ingresos · {company}",
            _plot(
                [(int(row["fiscal_year"]), float(row["revenue"])) for row in rows],
                alt=f"Ingresos reportados de {company} de 2021 a 2024.",
                unit=f"Millones de {rows[0]['currency']}", ticks=_TREND_YEARS,
            ),
        ))
    plots = "".join(f"<section><h3>{escape(title)}</h3>{chart}</section>" for title, chart in charts)
    return f"""
<section class="panel">
  <h2>Tendencias históricas · 2021–2024</h2>
  <p>Cada gráfico conserva su propia unidad. Para diabetes hay estimaciones de la IDF en 2021 y 2024.
    Observar tendencias durante los mismos años no permite inferir causalidad ni deducir rentabilidades bursátiles.</p>
  <div class="trend-grid">{plots}</div>
</section>"""


def comparison_view() -> str:
    financials = _read(_AUDIT / "company_financials.csv")
    sales = _read(_AUDIT / "company_product_sales.csv")
    prices = _read(_AUDIT / "company_stock_prices.csv")
    return (
        '<p>Resultados reportados 2021–2025 y cierres ajustados 2020–2025. Cada empresa conserva su moneda original.</p>'
        + "".join(_company_panel(ticker, financials, sales, prices) for ticker in _COMPANIES)
        + _trend_panel(financials)
    )
