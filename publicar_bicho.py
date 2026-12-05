import json, sys, re, math, html
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
WEB = ROOT.parent / "bicho-investor-live"

def leer(nombre):
    p = DATA / (nombre + ".jsonl")
    if not p.exists():
        return []
    texto = p.read_text()
    return [json.loads(x) for x in texto.split("\n")[:-1] if x.strip()]

def e(x):
    if not isinstance(x, str):
        x = json.dumps(x, ensure_ascii=False, indent=2)
    c = DATA / "cartera.json"
    if c.exists():
        wallet = json.loads(c.read_text()).get("direccion", "")
        if wallet:
            x = re.sub(re.escape(wallet), "[wallet]", x, flags=re.I)
    x = re.sub(r"(?:sk-|tvly-|gho_|ghp_)[A-Za-z0-9_-]{16,}", "[redacted]", x)
    return html.escape(x)

def texto(x):
    s = e(x)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return "<div class=prose>" + s + "</div>"

def fecha(r):
    s = str(r.get("fecha_utc", r.get("fecha", r.get("dia", ""))))
    return s[:19].replace("T", " ") + (" UTC" if "T" in s else "")

def item(titulo, contenido, abierto=False):
    return "<details" + (" open" if abierto else "") + "><summary>" + e(titulo) + "</summary>" + contenido + "</details>"

def historia(registros, clave):
    return "".join(item(fecha(r), texto(r.get(clave, "")), i == 0) for i,r in enumerate(reversed(registros))) or "<p>No records yet.</p>"

def grafico(rs):
    series = [("Bicho", "#77e4b7"), ("BTC", "#f2b66b"), ("ETH", "#90aaff"), ("50_50", "#c5a5ec")]
    filas = []
    for r in rs:
        t = datetime.fromisoformat(r["fecha_utc"]).timestamp()
        refs = r.get("referencias") or {}
        v = [float(r["indice"])] + [float(refs[k]) if refs.get(k) is not None else None for k,_ in series[1:]]
        v = [x if x is not None and math.isfinite(x) else None for x in v]
        if v[0] is not None:
            filas.append((t,v))
    if not filas:
        return ""
    filas.sort()
    valores = [100] + [v for _,vs in filas for v in vs if v is not None]
    bajo, alto = min(valores)-0.25, max(valores)+0.25
    t0,t1 = filas[0][0],filas[-1][0]
    def x(t): return 62+810*(t-t0)/max(t1-t0,1)
    def y(v): return 248-216*(v-bajo)/(alto-bajo)
    g = ["<svg viewBox=\"0 0 900 285\" role=img aria-label=\"Performance index over time\">"]
    for j in range(5):
        v = bajo+(alto-bajo)*j/4
        yy = y(v)
        g.append(f"<path d=\"M62 {yy:.2f} H872\" stroke=\"#2c3c4d\"/><text x=8 y=\"{yy+4:.2f}\">{v:.2f}</text>")
    g.append(f"<path d=\"M62 {y(100):.2f} H872\" stroke=\"#73879a\" stroke-dasharray=\"5 5\"/>")
    for t,anchor in ((t0,"start"),(t1,"end")):
        etiqueta = datetime.fromtimestamp(t,timezone.utc).strftime("%d %b %H:%M UTC")
        g.append(f"<text x=\"{x(t):.2f}\" y=270 text-anchor=\"{anchor}\">{etiqueta}</text>")
    for i,(_,color) in enumerate(series):
        disponibles = [(t,v) for t,v in filas if v[i] is not None]
        if not disponibles:
            continue
        pts = " ".join(f"{x(t):.2f},{y(v[i]):.2f}" for t,v in disponibles)
        g.append(f"<polyline points=\"{pts}\" fill=none stroke=\"{color}\" stroke-width=2.5/>")
        t,v=disponibles[-1]
        g.append(f"<circle cx=\"{x(t):.2f}\" cy=\"{y(v[i]):.2f}\" r=3 fill=\"{color}\"/>")
    g.append("</svg><div class=legend>" + "".join(f"<span style=\"color:{c}\">● {n.replace(chr(95),chr(47))}: {round(filas[-1][1][i],4) if filas[-1][1][i] is not None else chr(8212)}</span>" for i,(n,c) in enumerate(series)) + "</div>")
    return "".join(g)

def render():
    rs = leer("patrimonio")
    r = rs[-1]
    ciclos = leer("ciclos")
    ultimo = ciclos[-1] if ciclos else {}
    ops = leer("operaciones")
    finales = {x["hash"]:x for x in ops if x["estado"] in ("incluida","revertida")}
    tabla = ""
    for o in reversed(ops):
        if o["estado"] != "preparada": continue
        f = finales.get(o["hash"],{})
        gas = sum(int(f.get(k) or 0) for k in ("gas_l1_wei","gas_l2_wei"))
        accion = o.get("accion","comprar")
        tabla += "<tr>" + "".join("<td>"+e(v)+"</td>" for v in (fecha(o),accion,o.get("motivo",""),f.get("estado","pending"),str(Decimal(gas)/10**18) if f else "—")) + "</tr>"
    verificaciones = ""
    for i,v in enumerate(reversed(leer("verificaciones"))):
        cuerpo = "".join("<h3>"+e(q.get("estado",""))+" · "+e(q.get("afirmacion",""))+"</h3>"+texto(q.get("justificacion",""))+texto("\n".join(q.get("urls",[]))) for q in v.get("resultados",[]))
        verificaciones += item(fecha(v),cuerpo,i==0)
    experiencias = leer("experiencias")
    preguntas = leer("educacion")
    estudios = leer("revisiones")
    proximo = "—"
    if (DATA/"vida.json").exists():
        from ciclo_bicho import horas
        vida=json.loads((DATA/"vida.json").read_text())
        proximo=datetime.fromtimestamp(vida["origen"]+horas(vida["siguiente"])*3600,timezone.utc).strftime("%d %b %H:%M UTC")
    pagina = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="120"><title>Bicho Investor | Live journal</title><style>
:root{color-scheme:dark;--bg:#0b141e;--panel:#132231;--ink:#e7edf3;--muted:#9aafbf;--accent:#77e4b7}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,sans-serif}main{max-width:1060px;margin:auto;padding:36px 22px 70px}header{border-bottom:1px solid #2c3c4d;padding-bottom:24px}small,.muted{color:var(--muted)}h1{font-size:clamp(2.4rem,7vw,4.2rem);line-height:1.04;margin:12px 0;color:var(--accent);letter-spacing:-.06em}h2{font-size:1.35rem;margin:0 0 18px}h3{font-size:1rem;color:var(--accent)}nav{display:flex;flex-wrap:wrap;gap:14px;margin:20px 0}a{color:var(--accent)}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:20px 0}.metric,section{background:var(--panel);border:1px solid #293d4d;border-radius:16px;padding:20px}.metric b{display:block;font-size:1.65rem;line-height:1.3;margin:8px 0;font-variant-numeric:tabular-nums}section{margin:18px 0}svg{width:100%;height:auto}svg text{fill:var(--muted);font:12px system-ui}.legend{display:flex;flex-wrap:wrap;gap:18px;font-size:.9rem}details{border-top:1px solid #314151;padding:12px 0}summary{cursor:pointer;color:var(--accent);font-weight:600}.prose{white-space:pre-wrap;overflow-wrap:anywhere;margin:12px 0;color:#dce7ed;font-size:.94rem}.prose strong{color:white}table{border-collapse:collapse;width:100%;font-size:.86rem}th,td{text-align:left;padding:10px;border-bottom:1px solid #314151}th{color:var(--muted)}.scroll{overflow-x:auto}footer{color:var(--muted);font-size:.86rem} </style></head><body><main><header><small>ETHGLOBAL · AGENTIC MARKETS 2026 / EXPERIMENT</small><h1>Bicho Investor</h1><p>An autonomous investor with real capital, a memory and a long-term horizon.</p><small>Live journal · Original agent texts in Spanish · Read-only public view</small></header><nav><a href="#decisions">Decisions</a><a href="#world">World intelligence</a><a href="#learning">Learning</a><a href="#trades">Transactions</a></nav>"""
    pagina += "<div class=metrics>"
    for k,v in (("Real portfolio",f"€{float(r['valor_eur']):.4f}"),("Return since birth",f"{float(r['rentabilidad_pct']):+.2f}%"),("Completed cycles",str(sum(c.get("codigo")==0 for c in ciclos))),("Next scheduled cycle",proximo)):
        pagina += "<div class=metric><small>"+e(k)+"</small><b>"+e(v)+"</b></div>"
    pagina += "</div><section><h2>Performance · birth = 100</h2>"+grafico(rs)+"<p class=muted>Last valuation: "+e(fecha(r))+". Last cycle exit code: "+e(ultimo.get("codigo","—"))+".</p></section>"
    pagina += "<section id=decisions><h2>Investment decisions &amp; theses</h2>"+historia(experiencias,"respuesta")+"</section>"
    pagina += "<section id=world><h2>World intelligence</h2>"+historia(leer("informes"),"informe")+"<h2>Fact checks</h2>"+verificaciones+"</section>"
    pagina += "<section id=learning><h2>Learning journal</h2><h3>Completed reviews</h3>"+historia(estudios,"resultado")+"<h3>Research questions</h3>"+"".join(item(fecha(q)+" · "+str(q.get("estado","")),texto(q.get("pregunta","")),i==0) for i,q in enumerate(reversed(preguntas)))+"</section>"
    pagina += "<section id=trades><h2>Transactions</h2><p class=muted>Technical tests are distinguished from autonomous decisions. Gas: L1 + L2, in ETH.</p><div class=scroll><table><thead><tr><th>UTC</th><th>Action</th><th>Origin</th><th>Status</th><th>Gas (ETH)</th></tr></thead><tbody>"+tabla+"</tbody></table></div></section><footer>Experimental investor · Real capital, not a simulation · The public journal does not contain wallet credentials. </footer></main></body></html>"
    return pagina

def publicar():
    p = WEB/"index.html"
    pagina = render()
    if p.exists() and p.read_text()==pagina:
        return
    p.write_text(pagina)
    print("Dashboard generated:",p,flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["--render"]:
        publicar()
    else:
        raise SystemExit("Use --render")
