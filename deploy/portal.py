#!/usr/bin/env python3
"""
Portal Unificado InovaCAR (car.contardi.dev)
Reune o Relatorio Executivo + as 3 PoCs funcionais (D1, D2 e D3) em um unico servidor FastAPI.
"""
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

ROOT_DIR = Path(__file__).resolve().parent.parent
D3_DIR = ROOT_DIR / "pocs" / "desafio-3"
D2_DIR = ROOT_DIR / "pocs" / "desafio-2"
D1_DIR = ROOT_DIR / "pocs" / "desafio-1"
DOCS_DIR = ROOT_DIR / "docs"

# Importar rotas da API real do Desafio 3 (OpenCAR Engine: /ogc/*, /v1/*)
sys.path.insert(0, str(D3_DIR))
import api as d3_api  # noqa: E402

app = FastAPI(
    title="InovaCAR Hub — Portal Unificado (D1, D2 e D3)",
    description="Portal ao vivo com as 3 PoCs funcionais sobre dados reais do CAR, relatorio executivo e OGC API - Features.",
    version="1.0.0",
)

# Reaproveitar todas as rotas /ogc/* e /v1/* da API do Desafio 3 na raiz para compatibilidade total
for route in d3_api.app.routes:
    path = getattr(route, "path", "")
    if path.startswith("/ogc") or path.startswith("/v1"):
        app.router.routes.append(route)


HUB_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>InovaCAR Hub — Soluções para o Futuro do CAR (car.contardi.dev)</title>
  <style>
    :root { --bg: #0b1120; --card: #162033; --border: #26354d; --text: #f8fafc; --muted: #94a3b8; --green: #10b981; --blue: #38bdf8; --amber: #f59e0b; }
    * { box-sizing: border-box; font-family: "Inter", system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); line-height: 1.55; }
    header { background: linear-gradient(135deg, #064e3b 0%, #0f172a 60%, #1e3a8a 100%); padding: 48px 24px 38px; border-bottom: 1px solid var(--border); }
    .wrap { max-width: 1140px; margin: 0 auto; }
    .tag { display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700; background: rgba(16,185,129,0.18); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.35); }
    h1 { margin: 14px 0 8px; font-size: 2.2rem; line-height: 1.15; }
    .sub { color: #cbd5e1; max-width: 780px; margin: 0; font-size: 1.03rem; }
    main { padding: 32px 24px 60px; }
    .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 28px; }
    @media (max-width: 850px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
    .kpi { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
    .kpi .v { font-size: 1.65rem; font-weight: 800; color: var(--green); }
    .kpi .l { font-size: 0.82rem; color: var(--muted); margin-top: 4px; }
    .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    @media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; }
    .card.d3 { border-top: 4px solid var(--blue); }
    .card.d2 { border-top: 4px solid var(--green); }
    .card.d1 { border-top: 4px solid var(--amber); }
    .card h2 { margin: 8px 0; font-size: 1.25rem; }
    .card p { color: var(--muted); font-size: 0.92rem; }
    .btn { display: inline-block; margin-top: 14px; padding: 11px 16px; border-radius: 8px; text-decoration: none; font-weight: 700; text-align: center; background: var(--green); color: #052e16; }
    .btn.blue { background: var(--blue); color: #082f49; }
    .btn.amber { background: var(--amber); color: #451a03; }
    .btn.ghost { background: transparent; border: 1px solid var(--border); color: var(--text); }
    .bar { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 24px; }
    footer { text-align: center; padding: 20px; color: var(--muted); font-size: 0.82rem; border-top: 1px solid var(--border); }
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <span class="tag">InovaCAR · Ciclo 1 · Edital nº 299/2026 (MGI · FBDS · Enap · Noruega/NICFI)</span>
      <h1>Portal Ao Vivo das Soluções — car.contardi.dev</h1>
      <p class="sub">Demonstração interativa e auditável das 3 PoCs construídas sobre dados públicos reais de 5 estados, 4 regiões e 3 biomas do Brasil — 100% código aberto, LGPD-compliant e prontas para gravação de vídeo e validação com jurados.</p>
      <div class="bar">
        <a class="btn" href="/relatorio">📊 Abrir Relatório Executivo Visual</a>
        <a class="btn ghost" href="/docs">⚙️ OpenAPI / Swagger (OGC API)</a>
        <a class="btn ghost" href="/v1/evidencias">📁 JSON de Provas & Benchmarks</a>
      </div>
    </div>
  </header>

  <main class="wrap">
    <section class="kpis">
      <div class="kpi"><div class="v">8.463</div><div class="l">Imóveis reais harmonizados (PR, ES, AC, MT, RO)</div></div>
      <div class="kpi"><div class="v">-97,2%</div><div class="l">Banda economizada sob 50 usuários simultâneos (D3)</div></div>
      <div class="kpi"><div class="v">96,56%</div><div class="l">Território poupado em 3 biomas · 27.183 ha (D2)</div></div>
      <div class="kpi"><div class="v">100% AA</div><div class="l">WCAG 2.2 AA + +59,1 pts Flesch pt-BR offline (D1)</div></div>
    </section>

    <section class="grid">
      <article class="card d3">
        <div>
          <span class="tag" style="color:#7dd3fc;border-color:rgba(56,189,248,0.4);background:rgba(56,189,248,0.12);">Desafio 3 · Acesso a Dados</span>
          <h2>OpenCAR Engine</h2>
          <p>Barramento nacional OGC API - Features + GeoParquet + DuckDB que elimina downloads completos, qualifica sobreposições críticas (até 81,8% no AC), mede gargalos MGI/SFB e entrega deltas incrementais estilo LINZ.</p>
        </div>
        <a class="btn blue" href="/d3">Abrir OpenCAR Engine ao vivo →</a>
      </article>

      <article class="card d2">
        <div>
          <span class="tag">Desafio 2 · Bases Geoespaciais</span>
          <h2>RefCAR-EO</h2>
          <p>Atualização contínua <em>Change-First</em> em 3 biomas (Amazônia/RO, Cerrado/MT, Mata Atlântica/PR) com satélites 100% gratuitos (Sentinel-2 + INPE CBERS-4A 2m), 97,17% de acurácia (SEDAM-RO) e saída OGC/PEC-PCD.</p>
        </div>
        <a class="btn" href="/d2/">Abrir Visualizador 3 Biomas →</a>
      </article>

      <article class="card d1">
        <div>
          <span class="tag" style="color:#fcd34d;border-color:rgba(245,158,11,0.4);background:rgba(245,158,11,0.12);">Desafio 1 · Retificação Produtor</span>
          <h2>MIR-Concilia</h2>
          <p>Web Component Gov.br 100% offline-first (Service Worker ativo sobre HTTPS!), motor determinístico da Lei 12.651 (Art. 67 / Art. 61-A), conciliação de divisa com polígonos reais PR/AC, voz pt-BR e 100% WCAG 2.2 AA.</p>
        </div>
        <a class="btn amber" href="/d1/">Abrir MIR-Concilia Offline →</a>
      </article>
    </section>
  </main>

  <footer>
    Ambiente de demonstração InovaCAR · 100% código aberto · Dados públicos oficiais sem informações pessoais (LGPD).
  </footer>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def hub():
    return HTMLResponse(HUB_HTML)


@app.get("/relatorio", response_class=HTMLResponse, include_in_schema=False)
def relatorio():
    return HTMLResponse((DOCS_DIR / "relatorio-executivo-inovacar.html").read_text(encoding="utf-8"))


@app.get("/d3", response_class=HTMLResponse, include_in_schema=False)
@app.get("/d3/", response_class=HTMLResponse, include_in_schema=False)
def d3_ui():
    return HTMLResponse((D3_DIR / "web" / "index.html").read_text(encoding="utf-8"))


@app.get("/d2", response_class=HTMLResponse, include_in_schema=False)
@app.get("/d2/", response_class=HTMLResponse, include_in_schema=False)
def d2_ui():
    # Ajustar caminhos relativos de ../data/ para /d2/data/
    html = (D2_DIR / "web" / "index.html").read_text(encoding="utf-8").replace("../data/", "/d2/data/")
    return HTMLResponse(html)


@app.get("/d1", response_class=HTMLResponse, include_in_schema=False)
@app.get("/d1/", response_class=HTMLResponse, include_in_schema=False)
def d1_ui():
    return HTMLResponse((D1_DIR / "web" / "index.html").read_text(encoding="utf-8"))


@app.get("/d1/sw.js", include_in_schema=False)
def d1_sw():
    return FileResponse(D1_DIR / "web" / "sw.js", media_type="application/javascript", headers={"Service-Worker-Allowed": "/d1/"})


# Arquivos estaticos das PoCs D1 e D2
app.mount("/d2/data", StaticFiles(directory=str(D2_DIR / "data")), name="d2_data")
app.mount("/d1", StaticFiles(directory=str(D1_DIR / "web")), name="d1_web")
