#!/usr/bin/env python3
"""Servico isolado Desafio 1 (MIR-Concilia) -> https://car-d1.contardi.dev"""
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

ROOT_DIR = Path(__file__).resolve().parent.parent
D1_DIR = ROOT_DIR / "pocs" / "desafio-1"
WEB_DIR = D1_DIR / "web"

app = FastAPI(title="MIR-Concilia — Desafio 1 InovaCAR", version="1.0.0")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index():
    return HTMLResponse((WEB_DIR / "index.html").read_text(encoding="utf-8"))


@app.get("/sw.js", include_in_schema=False)
def sw():
    return FileResponse(WEB_DIR / "sw.js", media_type="application/javascript", headers={"Service-Worker-Allowed": "/"})


@app.get("/v1/auditoria", tags=["Provas WCAG & Linguagem Simples"])
def auditoria():
    p = D1_DIR / "auditoria_wcag_legibilidade.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


app.mount("/", StaticFiles(directory=str(WEB_DIR)), name="d1_static")
