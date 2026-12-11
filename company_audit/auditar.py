"""Reconstruye la auditoría desde las copias originales archivadas."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from datetime import date, datetime, timedelta
from decimal import Decimal, localcontext
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from lxml import html


ROOT = Path(__file__).resolve().parent
ORIGINALS = ROOT / "originales"
REPORTS = ORIGINALS / "informes"
MARKET = ORIGINALS / "mercado"
PRELIMINARY = ORIGINALS / "investigacion_preliminar.zip"
AUDIT_DATE = "2026-12-10"
FISCAL_YEARS = range(2021, 2026)
TRADE_YEARS = range(2020, 2026)
TICKERS = {"LLY": ("USD", "US GAAP", "common_stock"), "NVO": ("DKK", "IFRS", "ADR")}
PRODUCTS = {"LLY": ("Mounjaro", "Zepbound"), "NVO": ("Ozempic", "Wegovy")}
SEC = "https://www.sec.gov/Archives/edgar/data"
SOURCES = {
    "lly23.html": f"{SEC}/59478/000005947824000065/lly-20231231.htm",
    "lly24.html": f"{SEC}/59478/000005947825000067/lly-20241231.htm",
    "lly25.html": f"{SEC}/59478/000005947826000013/lly-20251231.htm",
    "nvo-summary25.html": "https://annualreport.novonordisk.com/2025/introducing-novo-nordisk/five-year-overview.html",
    "nvo23-20f.html": f"{SEC}/353278/000162828024002635/nvo-20231231.htm",
    "nvo25-20f.html": f"{SEC}/353278/000035327826000012/nvo-20251231.htm",
    "nvo23-note.html": f"{SEC}/353278/000162828024002635/R9.htm",
    "nvo25-note.html": f"{SEC}/353278/000035327826000012/R17.htm",
    "nvo24-figures.html": "https://annualreport.novonordisk.com/2024/introducing-novo-nordisk/key-figures.html",
    "nvo-split.html": "https://www.novonordisk.com/news-and-media/news-and-ir-materials/news-details.html?id=166312",
    "stockanalysis-sources.html": "https://stockanalysis.com/data-sources/",
    "yahoo-definition.html": "https://help.yahoo.com/kb/SLN28256.html",
    "nyse.html": "https://www.nyse.com/trade/hours-calendars",
}
for symbol in TICKERS:
    SOURCES[f"yahoo-{symbol}.json"] = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        "?period1=1577836800&period2=1767225600&interval=1d&events=div%2Csplits&includeAdjustedClose=true"
    )
    SOURCES[f"spg-monthly-{symbol}.json"] = (
        f"https://api.stockanalysis.com/api/symbol/s/{symbol}/history?range=10Y&period=Monthly"
    )
    SOURCES[f"marilux-{symbol}.html"] = f"https://www.marilux.dev/en/data/{symbol}/performance"
    SOURCES[f"marilux-dividend-{symbol}.html"] = f"https://www.marilux.dev/en/data/{symbol}/dividends"
    SOURCES[f"stockanalysis-{symbol}.html"] = (
        f"https://stockanalysis.com/stocks/{symbol.lower()}/history/?p=custom&start=2020-01-01&end=2025-12-31"
    )


def require(condition, message):
    if not condition:
        raise ValueError(message)


def original_csv(name):
    with ZipFile(PRELIMINARY) as archive:
        require(archive.testzip() is None, "El ZIP preliminar falló la prueba CRC.")
        return list(csv.DictReader(io.StringIO(archive.read(name).decode("utf-8-sig"))))


def indexed(rows, fields):
    result = {tuple(str(row[field]) for field in fields): row for row in rows}
    require(len(result) == len(rows), f"Claves duplicadas en {fields}.")
    return result


@lru_cache
def tree(path):
    return html.parse(str(path))


def text(node):
    return " ".join(node.text_content().split())


def table(name, index):
    elements = tree(REPORTS / name).xpath("//table")[index].xpath(".//tr")
    return [
        [value for cell in row.xpath("./th|./td") if (value := text(cell)) not in ("", "$")]
        for row in elements
    ]


def table_row(rows, label):
    matches = [row for row in rows if row and row[0].removesuffix("®") == label]
    require(len(matches) == 1, f"Fila oficial ambigua o ausente: {label}.")
    return matches[0][1:]


def number(value):
    return None if value == "—" else Decimal(value.replace(",", ""))


def verify_fiscal_context(name, year):
    contexts = tree(REPORTS / name).xpath(
        "//*[name()='xbrli:context'][not(.//*[name()='xbrldi:explicitmember']) and "
        "not(.//*[name()='xbrldi:typedmember'])]"
    )
    require(any(
        item.xpath(".//*[name()='xbrli:startdate']/text()") == [f"{year}-01-01"]
        and item.xpath(".//*[name()='xbrli:enddate']/text()") == [f"{year}-12-31"]
        for item in contexts
    ), f"Falta el contexto fiscal consolidado de {year} en {name}.")


def financials():
    rows = []
    for ticker, (currency, standard, _) in TICKERS.items():
        for year in FISCAL_YEARS:
            if ticker == "LLY":
                detail = {
                    2021: ("lly23.html", 23, 2), 2022: ("lly23.html", 23, 1),
                    2023: ("lly23.html", 23, 0), 2024: ("lly24.html", 24, 0),
                    2025: ("lly25.html", 23, 0),
                }
                source, idx, column = detail[year]
                section = "Item 8 · Consolidated Statements of Operations"
                values = table(source, idx)
                revenue_label = "Revenue" if year == 2025 else "Revenue (Note 2)"
                profit_label = "Net income"
                fiscal_source = source
            else:
                source, idx, column = "nvo-summary25.html", 0, year - 2021
                section = "Five-year overview · Financial performance"
                values = table(source, idx)
                require(values[0][0] == "DKK million", "La unidad de Novo Nordisk cambió.")
                revenue_label, profit_label = "Net sales", "Net profit"
                fiscal_source = "nvo23-20f.html" if year <= 2023 else "nvo25-20f.html"
            verify_fiscal_context(fiscal_source, year)
            rows.append(dict(
                ticker=ticker, fiscal_year=year, fiscal_start=f"{year}-01-01", fiscal_end=f"{year}-12-31",
                currency=currency, unit="million", revenue=number(table_row(values, revenue_label)[column]),
                net_income=number(table_row(values, profit_label)[column]), accounting_standard=standard,
                basis="reported", source_url=SOURCES[source], source_section=section,
                fiscal_context_url=SOURCES[fiscal_source], access_date=AUDIT_DATE,
                notes="Precisión publicada en millones enteros." if ticker == "LLY" and year == 2025 else "",
            ))
    return rows


def product_sales():
    rows = []
    for ticker, brands in PRODUCTS.items():
        for product in brands:
            for year in FISCAL_YEARS:
                if ticker == "NVO":
                    source, idx, column = (
                        ("nvo23-note.html", 4, 2020 - year) if year <= 2023
                        else ("nvo25-note.html", 6, 2025 - year - 3)
                    )
                    section = "Note 2.2 · Net sales – segments and geographical areas · Total Novo Nordisk net sales"
                    value = number(table_row(table(source, idx), product)[column])
                elif year < (2022 if product == "Mounjaro" else 2023):
                    source = "lly23.html"
                    section = "Item 8 · Note 2 Revenue · U.S. and Outside U.S."
                    values = table_row(table(source, 30), product)
                    index = 2023 - year
                    require(values[index] == values[index + 3] == "—", "La ausencia de venta publicada cambió.")
                    value = None
                else:
                    source, index, column = {
                        2022: ("lly23.html", 20, 3), 2023: ("lly23.html", 20, 2),
                        2024: ("lly24.html", 21, 2), 2025: ("lly25.html", 20, 2),
                    }[year]
                    section = "Item 7 · Results of Operations · revenue by product · Total"
                    label = "Zepbound(1)" if product == "Zepbound" and year == 2025 else product
                    value = number(table_row(table(source, index), label)[column])
                rows.append(dict(
                    ticker=ticker, product=product, fiscal_year=year,
                    currency=TICKERS[ticker][0], unit="million", sales=value,
                    status="reported" if value is not None else "not_marketed",
                    source_url=SOURCES[source], source_section=section, access_date=AUDIT_DATE,
                    notes="Ventas mundiales por marca." if value is not None else "Anterior a la comercialización.",
                ))
    return rows


def session_date(timestamp):
    return datetime.fromtimestamp(timestamp, ZoneInfo("America/New_York")).date()


def market_data(ticker):
    primary = json.loads((MARKET / f"yahoo-{ticker}.json").read_bytes(), parse_float=Decimal)["chart"]
    require(primary["error"] is None and len(primary["result"]) == 1, "Respuesta bursátil incompleta.")
    primary = primary["result"][0]
    meta = primary["meta"]
    require(
        (meta["symbol"], meta["currency"], meta["fullExchangeName"], meta["exchangeTimezoneName"])
        == (ticker, "USD", "NYSE", "America/New_York"),
        f"Identidad del instrumento incompatible: {ticker}.",
    )
    daily = {
        session_date(stamp): (c, a)
        for stamp, c, a in zip(
            primary["timestamp"], primary["indicators"]["quote"][0]["close"],
            primary["indicators"]["adjclose"][0]["adjclose"], strict=True,
        )
    }
    require(len(daily) == len(primary["timestamp"]) == 1508, "Cobertura diaria incompleta o duplicada.")
    require(
        all(day.weekday() < 5 and day.year in TRADE_YEARS and close > 0 and adj > 0
            for day, (close, adj) in daily.items()),
        "Fecha bursátil inválida o precio ausente.",
    )
    return daily, primary.get("events", {})


def last_weekday(year):
    day = date(year, 12, 31)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return day


def market_audit():
    stocks, events = [], []
    sessions = []
    for ticker, (_, _, instrument) in TICKERS.items():
        primary_name = f"yahoo-{ticker}.json"
        contrast_name = f"spg-monthly-{ticker}.json"
        marilux_name = f"marilux-{ticker}.html"
        daily, corporate = market_data(ticker)
        sessions.append(set(daily))
        contrast = json.loads((MARKET / contrast_name).read_bytes(), parse_float=Decimal)
        require(contrast["status"] == 200, "S&P Global no devolvió el histórico solicitado.")
        stockanalysis_metadata = (MARKET / f"stockanalysis-{ticker}.html").read_text(encoding="utf-8")
        require('source:"spg"' in stockanalysis_metadata and 'price:"USD"' in stockanalysis_metadata,
                f"Proveedor de contraste o moneda incompatibles para {ticker}.")
        months = indexed(
            [dict(row, month=row["t"][:7]) for row in contrast["data"]], ("month",)
        )
        annual = json.loads(tree(MARKET / marilux_name).xpath("//*[@data-years]/@data-years")[0],
                            parse_float=Decimal)
        marilux = {int(row[0]): Decimal(row[5]) for row in annual}
        for year in TRADE_YEARS:
            day = max(day for day in daily if day.year == year)
            require(day == last_weekday(year), f"No coincide el último día hábil de {year}.")
            close, adjusted = daily[day]
            second = months[(f"{year}-12",)]
            require(Decimal(close).quantize(Decimal(".01")) == Decimal(second["c"]).quantize(Decimal(".01")),
                    f"El cierre de mercado difiere para {ticker} {year}.")
            stocks.append(dict(
                ticker=ticker, year=year, trade_date=day, adjusted_close=adjusted, close=close,
                currency="USD", exchange="NYSE", instrument=instrument, provider="Yahoo Finance",
                source_url=SOURCES[primary_name], source_field="indicators.adjclose[0].adjclose",
                access_date=AUDIT_DATE, contrast_provider="Stock Analysis / S&P Global",
                contrast_period=second["t"][:7], contrast_adjusted_close=second["a"],
                contrast_source_url=SOURCES[contrast_name], marilux_adjusted_close=marilux[year],
            ))

        dividends = {}
        for row in tree(MARKET / f"marilux-dividend-{ticker}.html").xpath("//table[1]//tr"):
            cells = [text(element) for element in row.xpath("./td")]
            if cells and cells[0][:4] in {str(year) for year in TRADE_YEARS}:
                dividends[cells[0][:10]] = Decimal(cells[-1])
        yahoo_dividends = {
            session_date(item["date"]).isoformat(): item["amount"]
            for item in corporate.get("dividends", {}).values()
        }
        require(set(dividends) == set(yahoo_dividends), f"Fechas de dividendos en conflicto para {ticker}.")
        require(all(date.fromisoformat(day) in daily for day in yahoo_dividends),
                f"Dividendo fuera de una sesión registrada para {ticker}.")
        for day, amount in yahoo_dividends.items():
            events.append(dict(ticker=ticker, event="dividend", date=day, yahoo_value=amount,
                               marilux_value=dividends[day], unit="USD", source_url=SOURCES[primary_name],
                               contrast_url=SOURCES[f"marilux-dividend-{ticker}.html"],
                               notes="Fechas coincidentes; importe por instrumento."))
        split_rows = corporate.get("splits", {}).values()
        splits = [(session_date(item["date"]).isoformat(), item["splitRatio"]) for item in split_rows]
        require(splits == ([("2023-09-20", "2:1")] if ticker == "NVO" else []), "Splits inesperados.")
        for day, ratio in splits:
            events.append(dict(ticker=ticker, event="split", date=day, yahoo_value=ratio,
                               marilux_value="", unit="ratio", source_url=SOURCES[primary_name],
                               contrast_url=SOURCES["nvo-split.html"], notes="Split de ADR confirmado por el emisor."))
    require(sessions[0] == sessions[1], "Los calendarios diarios de los dos instrumentos difieren.")
    return stocks, sorted(events, key=lambda row: (row["ticker"], row["date"]))


def all_metrics(finance, stock):
    finance = indexed(finance, ("ticker", "fiscal_year"))
    stock = indexed(stock, ("ticker", "year"))
    rows = []
    with localcontext() as context:
        context.prec = 50
        for ticker in TICKERS:
            def add(metric, start, end, value, status):
                rows.append(dict(
                    ticker=ticker, metric=metric, start_year=start, end_year=end,
                    value_decimal=value, unit="ratio", value_percent=value * 100, status=status,
                ))

            def price(year):
                return Decimal(stock[ticker, str(year)]["adjusted_close"])

            def income_statement(year):
                row = finance[ticker, str(year)]
                return Decimal(row["revenue"]), Decimal(row["net_income"])

            for year in FISCAL_YEARS:
                add("stock_annual_return", year - 1, year, price(year) / price(year - 1) - 1, "from_adjusted_close")
                revenue, profit = income_statement(year)
                add("net_margin", year, year, profit / revenue, "from_reported_values")
            ratio = price(2025) / price(2020)
            add("stock_cumulative_return", 2020, 2025, ratio - 1, "from_adjusted_close")
            add("stock_cagr", 2020, 2025, ratio ** (Decimal(1) / 5) - 1, "from_adjusted_close")
            ratio = income_statement(2025)[0] / income_statement(2021)[0]
            add("revenue_cumulative_growth", 2021, 2025, ratio - 1, "from_reported_values")
            add("revenue_cagr", 2021, 2025, ratio ** (Decimal(1) / 4) - 1, "from_reported_values")
    return rows


def discrepancies(finance, products, stocks, metrics, events):
    rows = []

    def add(category, ticker, period, field, previous, audited, difference, unit, notes):
        rows.append(dict(category=category, ticker=ticker, period=period, field=field,
                         preliminary_or_contrast=previous, audited=audited,
                         audited_minus_reference=difference, unit=unit, notes=notes))

    for name, records, keys, columns in (
        ("company_financials.csv", finance, ("ticker", "fiscal_year"), ("revenue", "net_income")),
        ("company_product_sales.csv", products, ("ticker", "product", "fiscal_year"), ("sales",)),
    ):
        old = indexed(original_csv(name), keys)
        require(set(old) == set(indexed(records, keys)), f"Faltan claves de la investigación inicial en {name}.")
        for row in records:
            key = tuple(str(row[field]) for field in keys)
            for column in columns:
                before = Decimal(old[key][column]) if old[key][column] else None
                after = row[column]
                if before != after:
                    difference = after - before if before is not None and after is not None else ""
                    add("official_value", key[0], key[-1], column, before, after, difference,
                        row["currency"] + " million", "Prevalece la cifra oficial archivada.")
            if name == "company_product_sales.csv" and (
                row["source_url"] != old[key]["source_url"] or row["sales"] is None
            ):
                add("source_reference", key[0], key[-1], key[1],
                    old[key]["source_url"] + " · " + old[key]["source_section"],
                    row["source_url"] + " · " + row["source_section"], "", "",
                    "Se enlaza a la tabla oficial que contiene la marca y los años correspondientes.")

    old = indexed(original_csv("company_stock_prices.csv"), ("ticker", "year"))
    require(set(old) == set(indexed(stocks, ("ticker", "year"))), "Inventario bursátil preliminar incompatible.")
    for row in stocks:
        ticker, year = row["ticker"], row["year"]
        before = old[ticker, str(year)]
        require(str(row["trade_date"]) == before["trade_date"], f"Fecha preliminar distinta para {ticker} {year}.")
        require(Decimal(before["adjusted_close"]) == row["marilux_adjusted_close"], "Marilux cambió respecto del ZIP.")
        audited = Decimal(row["adjusted_close"])
        for category, source, annotation in (
            ("stock_vs_preliminary", row["marilux_adjusted_close"], "Cierre de tabla Marilux frente a archivo diario Yahoo."),
            ("stock_vs_spg", row["contrast_adjusted_close"], "Cierre ajustado de diciembre en Stock Analysis / S&P Global."),
        ):
            add(category, ticker, year, "adjusted_close", source, audited, audited - Decimal(source), "USD", annotation)

    old = indexed(original_csv("company_metrics.csv"), ("ticker", "metric", "start_year", "end_year"))
    require(set(old) == set(indexed(metrics, ("ticker", "metric", "start_year", "end_year"))),
            "Inventario de métricas preliminares incompatible.")
    with localcontext() as context:
        context.prec = 50
        for row in metrics:
            key = tuple(str(row[field]) for field in ("ticker", "metric", "start_year", "end_year"))
            before = Decimal(old[key]["value_decimal"])
            difference = row["value_decimal"] - before
            if abs(difference) > Decimal("0.0000000000005"):
                add("recalculated_metric", key[0], f"{key[2]}–{key[3]}", key[1], before, row["value_decimal"],
                    difference, "ratio", "Diferencia superior al redondeo de la cifra preliminar.")
    for row in events:
        if row["event"] == "dividend" and row["yahoo_value"] != row["marilux_value"]:
            add("distribution_amount", row["ticker"], row["date"], "dividend",
                row["marilux_value"], row["yahoo_value"], row["yahoo_value"] - row["marilux_value"],
                "USD", "Fecha coincidente. La base exacta de la diferencia de importe sigue indeterminada.")
    add("publication_precision", "LLY", 2024, "revenue", "45043", "45042.7", Decimal("-0.3"),
        "USD million", "La comparativa 2025 redondea; se conserva la precisión del 10-K 2024.")
    add("publication_precision", "LLY", 2025, "Mounjaro", "22966", "22965", Decimal("-1"),
        "USD million", "La suma de las dos geografías redondeadas difiere del total publicado.")
    return rows


def audit():
    finance, products = financials(), product_sales()
    stocks, events = market_audit()
    metrics = all_metrics(finance, stocks)
    source_inventory = []
    financial_files = {p.name for p in REPORTS.iterdir()}
    for name, url in sorted(SOURCES.items()):
        path = (REPORTS if name in financial_files else MARKET) / name
        with path.open("rb") as file:
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        source_inventory.append(dict(
            original=path.relative_to(ROOT).as_posix(), url=url, date_accessed=AUDIT_DATE, sha256=digest,
        ))
    return {
        "company_financials.csv": finance,
        "company_product_sales.csv": products,
        "company_stock_prices.csv": stocks,
        "company_metrics.csv": metrics,
        "company_corporate_actions.csv": events,
        "company_discrepancies.csv": discrepancies(finance, products, stocks, metrics, events),
        "company_source_inventory.csv": source_inventory,
    }


def rendered(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Coteja los CSV existentes sin escribirlos.")
    args = parser.parse_args()
    for name, rows in audit().items():
        path, content = ROOT / name, rendered(rows)
        if args.check:
            require(path.read_bytes() == content, f"El resultado archivado difiere en {name}.")
        else:
            path.write_bytes(content)
        print(f"{name} · {len(rows)} filas")


if __name__ == "__main__":
    main()
