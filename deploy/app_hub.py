#!/usr/bin/env python3
"""Hub Central & Relatorio Executivo InovaCAR -> https://car.contardi.dev"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"

app = FastAPI(title="InovaCAR Hub — Estrategia e Relatorio", docs_url=None, redoc_url=None)

HUB_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>InovaCAR Hub — car.contardi.dev</title>
  <style>
    :root { --bg: #0b1120; --card: #162033; --border: #26354d; --text: #f8fafc; --muted: #94a3b8; --green: #10b981; --blue: #38bdf8; --amber: #f59e0b; }
    * { box-sizing: border-box; font-family: "Inter", system-ui, -apple-system, sans-serif; }
    body { margin: 0; background: var(--bg); color: var(--text); line-height: 1.55; }
    header { background: linear-gradient(135deg, #064e3b 0%, #0f172a 60%, #1e3a8a 100%); padding: 48px 24px 38px; border-bottom: 1px solid var(--border); }
    .wrap { max-width: 1120px; margin: 0 auto; }
    .tag { display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700; background: rgba(16,185,129,0.18); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.35); }
    h1 { margin: 14px 0 8px; font-size: 2.1rem; }
    .sub { color: #cbd5e1; max-width: 760px; margin: 0; }
    main { padding: 32px 24px 60px; }
    .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    @media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; }
    .card.d3 { border-top: 4px solid var(--blue); }
    .card.d2 { border-top: 4px solid var(--green); }
    .card.d1 { border-top: 4px solid var(--amber); }
    .card h2 { margin: 8px 0 4px; font-size: 1.25rem; }
    .url { font-family: ui-monospace, monospace; font-size: 0.82rem; color: #cbd5e1; margin-bottom: 10px; }
    .card p { color: var(--muted); font-size: 0.92rem; margin-top: 0; }
    .btn { display: inline-block; margin-top: 14px; padding: 11px 16px; border-radius: 8px; text-decoration: none; font-weight: 700; text-align: center; background: var(--green); color: #052e16; }
    .btn.blue { background: var(--blue); color: #082f49; }
    .btn.amber { background: var(--amber); color: #451a03; }
    .bar { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 22px; }
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <span class="tag">InovaCAR · Ciclo 1 · Edital nº 299/2026</span>
      <h1>Central do Projeto — car.contardi.dev</h1>
      <p class="sub">Cada desafio roda agora em um serviço Docker e subdomínio HTTPS totalmente independente, pronto para demonstração limpa e gravação dos vídeos de 3 minutos.</p>
      <div class="bar">
        <a class="btn" href="/relatorio">📊 Abrir Relatório Executivo Visual</a>
      </div>
    </div>
  </header>

  <main class="wrap">
    <section class="grid">
      <article class="card d1">
        <div>
          <span class="tag" style="color:#fcd34d;border-color:rgba(245,158,11,0.4);background:rgba(245,158,11,0.12);">Desafio 1 · Pequeno Produtor</span>
          <h2>MIR-Concilia</h2>
          <div class="url">https://car1.contardi.dev</div>
          <p>Web Component Gov.br 100% offline-first (Service Worker + upload GeoJSON local), motor determinístico Art. 67/61-A, conciliação interativa de divisa (20% → 0%), +59,1 pts Flesch pt-BR e 100% WCAG 2.2 AA.</p>
        </div>
        <a class="btn amber" href="https://car1.contardi.dev" target="_blank" rel="noopener">Abrir Desafio 1 →</a>
      </article>

      <article class="card d2">
        <div>
          <span class="tag">Desafio 2 · Bases Geoespaciais</span>
          <h2>RefCAR-EO</h2>
          <div class="url">https://car-d2.contardi.dev</div>
          <p>Auditor Change-First em 3 biomas (27.183 ha · 96,56% poupado · R$ 0,00), fila priorizada da Analista Luana (79,3% dos imóveis poupados), cruzamento PRODES/INPE, 97,17% acurácia (SEDAM-RO) e fusão real INPE CBERS-4A 2m.</p>
        </div>
        <a class="btn" href="https://car-d2.contardi.dev" target="_blank" rel="noopener">Abrir Desafio 2 →</a>
      </article>

      <article class="card d3">
        <div>
          <span class="tag" style="color:#7dd3fc;border-color:rgba(56,189,248,0.4);background:rgba(56,189,248,0.12);">Desafio 3 · Acesso a Dados</span>
          <h2>OpenCAR Engine</h2>
          <div class="url">https://car-d3.contardi.dev</div>
          <p>OGC API - Features + GeoParquet (6,65 MB) sobre 16.457 imóveis em 9 UFs (5/5 Regiões · 4 Biomas) × 3.500 Embargos IBAMA × 3.012 PRODES × 107 TIs FUNAI (355 impedimentos CMN reais · -96,1% banda sob 50 usuários).</p>
        </div>
        <a class="btn blue" href="https://car-d3.contardi.dev" target="_blank" rel="noopener">Abrir Desafio 3 →</a>
      </article>
    </section>
  </main>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def hub():
    return HTMLResponse(HUB_HTML)


@app.get("/relatorio", response_class=HTMLResponse)
def relatorio():
    return HTMLResponse((DOCS_DIR / "relatorio-executivo-inovacar.html").read_text(encoding="utf-8"))
