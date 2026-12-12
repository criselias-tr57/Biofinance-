"""Interfaz web local de BioFinance V1; solo consume el motor aprobado."""
from decimal import Decimal
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from src.financial_simulation import RateDataError, simulate

WARNING = "Esta simulación supone que la rentabilidad histórica anualizada observada entre 2020 y 2025 se repite hipotéticamente durante el horizonte seleccionado. No constituye una predicción financiera, no garantiza rentabilidad futura y no representa una recomendación de inversión."
LONG_WARNING = "La incertidumbre aumenta al extender una tasa histórica constante durante diez años."
CSS = """
*{box-sizing:border-box}body{margin:0;background:#f2f6f8;color:#173343;font:16px/1.5 system-ui,sans-serif}main{max-width:1080px;margin:auto;padding:28px 20px 44px}header{border-bottom:1px solid #c8d8df;padding-bottom:20px}h1{font-size:clamp(28px,5vw,40px);margin:0;letter-spacing:-1px}h2{font-size:21px;margin:0 0 12px}p{margin:8px 0 12px}small,.muted{color:#4d6470}.tag{color:#08776e;font-weight:700;letter-spacing:1px;font-size:13px}.panel{background:white;border:1px solid #d4e0e5;border-radius:12px;padding:20px;margin-top:18px}.warning{background:#fff5dc;border-left:4px solid #a76c00;padding:12px 16px;margin:16px 0}.controls,.metrics,.charts{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr))}label{display:block;font-weight:600;margin:0 0 6px}input,select,button{font:inherit;border:1px solid #8198a4;border-radius:7px;padding:10px;width:100%;background:white;color:inherit}button{background:#096d65;color:white;font-weight:700;border:none;margin-top:16px;cursor:pointer;width:auto}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #16958b;outline-offset:2px}.metric{border:1px solid #d4e0e5;padding:12px;border-radius:8px;min-width:0}.metric strong{display:block;font-size:clamp(18px,2.5vw,26px);overflow-wrap:anywhere}.loss{color:#a52333}.gain{color:#086f59}.chart{min-width:0}.chart svg{width:100%;height:auto;display:block}.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{padding:8px 10px;text-align:right;border-bottom:1px solid #dce5e9;white-space:nowrap}th:first-child,td:first-child{text-align:left}th{background:#edf4f5}.error{color:#921e31;background:#fff0f2;padding:12px;border-radius:8px}.formula{font-family:monospace;overflow-wrap:anywhere;color:#096d65}footer{margin-top:22px;color:#4d6470;font-size:14px}a{color:#096d65}@media(max-width:600px){main{padding:16px 12px}.panel{padding:14px}.charts{grid-template-columns:1fr}}
"""


def fmt(value: Decimal) -> str:
    return format(value, ',.2f').translate(str.maketrans(',.', '.,'))


def graph(points, attribute, title, unit, color):
    values = [getattr(point, attribute) for point in points]
    low, high = min(Decimal(0), *values), max(Decimal(0), *values)
    if low == high:
        high = low + 1
    def y(value):
        return 205 - 175 * float((value - low) / (high - low))
    def x(year):
        return 100 + 430 * year / points[-1].year
    lines = []
    for i in range(5):
        value = low + (high - low) * Decimal(i) / 4
        pos = y(value)
        tick = "0" if not value else format(value, ",.0f").replace(",", ".") if 1 <= abs(value) < 100000000 else format(value, ".2g")
        lines.append(f'<line x1="100" y1="{pos:.2f}" x2="530" y2="{pos:.2f}" stroke="#d4e0e5"/><text x="94" y="{pos+4:.2f}" text-anchor="end" font-size="10">{escape(tick)}</text>')
    coords = ' '.join(f'{x(p.year):.2f},{y(v):.2f}' for p,v in zip(points, values))
    dots = ''.join(f'<circle cx="{x(p.year):.2f}" cy="{y(v):.2f}" r="3" fill="{color}"><title>Año {p.year}: {fmt(v)} {unit}</title></circle><text x="{x(p.year):.2f}" y="224" text-anchor="middle" font-size="10">{p.year}</text>' for p,v in zip(points, values))
    return f'<section class="chart"><h3>{title}</h3><p class="muted">{unit} · puntos anuales</p><svg viewBox="0 0 550 250" role="img" aria-label="{title}"><title>{title}</title>{"".join(lines)}<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"/>{dots}<text x="315" y="246" text-anchor="middle" font-size="12">Años transcurridos</text></svg></section>'


def render_content(ticker="LLY", capital="100000", horizon="5", *, form_action="/"):
    result, error = None, ""
    try:
        if horizon not in ("5", "10"):
            raise ValueError("Selecciona un horizonte de 5 o 10 años.")
        if len(capital) > 80:
            raise ValueError("El capital ingresado es demasiado largo.")
        result = simulate(ticker, capital.replace(',', '.'), int(horizon))
    except RateDataError as exc:
        error = f"Datos auditados no disponibles: {exc}"
    except ValueError as exc:
        error = str(exc)
    options = ''.join(f'<option value="{k}"{" selected" if ticker == k else ""}>{name}</option>' for k,name in (("LLY","Eli Lilly (LLY)"),("NVO","Novo Nordisk ADR (NVO)")))
    horizons = ''.join(f'<option value="{h}"{" selected" if horizon == h else ""}>{h} años</option>' for h in ("5","10"))
    extra = f'<p>{LONG_WARNING}</p>' if horizon == "10" else ""
    body = f'<div class="error" role="alert">{escape(error)}</div>' if error else ""
    if result is not None:
        r = result
        sign = "loss" if r.nominal_gain < 0 else "gain" if r.nominal_gain > 0 else ""
        metrics = (("Capital inicial",fmt(r.initial_capital),""),("Tasa histórica anualizada",fmt(r.annual_rate*100)+" %",""),("Capital final hipotético",fmt(r.final_capital),""),("Ganancia o pérdida nominal",fmt(r.nominal_gain),sign),("Variación acumulada",fmt(r.cumulative_change_pct)+" %",sign))
        cards = ''.join(f'<div class="metric"><small>{label}</small><strong class="{cls}">{value}</strong></div>' for label,value,cls in metrics)
        rows = ''.join(f'<tr><td>{p.year}</td><td>{fmt(p.capital)}</td><td>{fmt(p.derivative)}</td></tr>' for p in r.annual_results)
        charts = graph(r.annual_results,"capital","Evolución hipotética del capital","Unidades monetarias","#096d65") + graph(r.annual_results,"derivative","Tasa instantánea de cambio","Unidades monetarias por año","#355b9b")
        log_example = (f"En este ejemplo, usando el capital final de la tabla como objetivo se recuperan los {r.horizon} años del ejercicio." if r.annual_rate else "En este ejemplo, el capital es constante y no existe un tiempo único para alcanzar el mismo valor.")
        body = f'<section class="panel"><h2>{escape(r.company)} · {r.ticker}</h2><p class="muted">Horizonte: {r.horizon} años · referencia histórica: 2020–2025 · Yahoo Finance · unidades monetarias ficticias</p><div class="metrics">{cards}</div></section><section class="panel"><h2>Visualización matemática</h2><div class="charts">{charts}</div></section><section class="panel"><h2>Evolución anual</h2><div class="table-wrap"><table><thead><tr><th scope="col">Año</th><th scope="col">Capital</th><th scope="col">Derivada (u.m./año)</th></tr></thead><tbody>{rows}</tbody></table></div></section><section class="panel"><h2>¿Cómo se calcula?</h2><p><b>CAGR histórico:</b> resume el ritmo compuesto de los cierres bursátiles ajustados de 2020 a 2025. Para este ejercicio es {fmt(r.annual_rate*100)} % anual. No es una tasa futura.</p><p><b>Función exponencial e interés compuesto:</b> <span class="formula">C(t) = C₀(1 + r)<sup>t</sup></span>. El capital ficticio de {fmt(r.initial_capital)} cambia sobre el saldo acumulado cada año.</p><p><b>Derivada:</b> <span class="formula">C′(t) = C₀(1 + r)<sup>t</sup> ln(1 + r)</span>. Mide la velocidad instantánea del cambio bajo el supuesto de tasa constante; al inicio vale {fmt(r.annual_results[0].derivative)} unidades monetarias por año.</p><p><b>Función logarítmica:</b> <span class="formula">t = ln(Cobjetivo/C₀) / ln(1 + r)</span>. Permite despejar el tiempo si la tasa no es cero y el objetivo es alcanzable. {log_example} Si la tasa es cero, el capital no cambia.</p><p class="muted">El modelo omite volatilidad, comisiones, impuestos, inflación y conversiones monetarias. La evolución epidemiológica no determina la tasa bursátil.</p></section>'
    return f'<header><div class="tag">BIOFINANCE V1 · EDUCACIÓN MATEMÁTICA</div><h1>Simulador de capital ficticio</h1><p>Simulación basada en repetición hipotética de rentabilidad histórica.</p></header><aside class="warning" role="note"><b>Alcance educativo</b><p>{WARNING}</p>{extra}</aside><form class="panel" method="get" action="{escape(form_action, quote=True)}"><h2>Configurar simulación</h2><div class="controls"><div><label for="ticker">Empresa</label><select name="ticker" id="ticker">{options}</select></div><div><label for="capital">Capital ficticio inicial (u.m.)</label><input id="capital" name="capital" inputmode="decimal" maxlength="80" required value="{escape(capital, quote=True)}"><small>Mayor que cero; máximo 10¹⁵. Sin separador de miles.</small></div><div><label for="horizon">Horizonte</label><select name="horizon" id="horizon">{horizons}</select></div></div><button type="submit">Calcular simulación</button></form>{body}<footer>Fuente bursátil principal: Yahoo Finance · contraste: Stock Analysis / S&amp;P Global. La diferencia de NVO es de 0,54 puntos porcentuales en el CAGR histórico. No se consultan mercados en tiempo real.</footer>'


def render(ticker="LLY", capital="100000", horizon="5"):
    content = render_content(ticker, capital, horizon)
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BioFinance V1 · Simulador educativo</title><style>{CSS}</style></head><body><main>{content}</main></body></html>'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path != "/":
            self.send_error(404)
            return
        try:
            params = parse_qs(request.query, keep_blank_values=True, max_num_fields=12)
        except ValueError:
            self.send_error(400)
            return
        page = render(params.get("ticker", ["LLY"])[0], params.get("capital", ["100000"])[0], params.get("horizon", ["5"])[0]).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def log_message(self, format, *args):
        pass  # No registrar parámetros del formulario.


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8501), Handler)
    print("BioFinance V1: http://127.0.0.1:8501 (Ctrl+C para detener)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
