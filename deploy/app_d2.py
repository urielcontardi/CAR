#!/usr/bin/env python3
"""Servico isolado Desafio 2 (RefCAR-EO) -> https://car-d2.contardi.dev"""
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

ROOT_DIR = Path(__file__).resolve().parent.parent
D2_DIR = ROOT_DIR / "pocs" / "desafio-2"
DATA_DIR = D2_DIR / "data"

app = FastAPI(title="RefCAR-EO — Desafio 2 InovaCAR", version="1.0.0")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index():
    html = (D2_DIR / "web" / "index.html").read_text(encoding="utf-8").replace("../data/", "/data/")
    return HTMLResponse(html)


@app.get("/v1/benchmark", tags=["Provas Multi-Bioma & PEC-PCD"])
def benchmark():
    p = DATA_DIR / "benchmark_multi_bioma.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


app.mount("/data", StaticFiles(directory=str(DATA_DIR)), name="d2_data")
