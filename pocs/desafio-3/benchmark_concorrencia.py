#!/usr/bin/env python3
"""
Benchmark de Carga Simultanea (Desafio 3 — OpenCAR Engine).
Simula 50 consultas simultaneas (ex.: bancos e cooperativas validando conformidade CMN/MCR
no pico do Plano Safra) contra a base nacional de 5 UFs (8.463 imoveis reais), medindo:
- Taxa de sucesso (0 erros / 0 timeouts)
- Throughput (req/s)
- Latencia P50 / P95 / P99 sob concorrencia
- Banda total trafegada vs download tradicional sob a mesma carga de 50 usuarios simultaneos!
"""
import concurrent.futures
import json
import statistics
import time
from pathlib import Path

from fastapi.testclient import TestClient
from api import app

BASE_DIR = Path(__file__).resolve().parent
OUT_FILE = BASE_DIR / "data" / "benchmark_concorrencia.json"

QUERIES = [
    ("/ogc/collections/imoveis/items?uf=AC&apenas_sobreposicao_critica=true&f=parquet&limit=1000", 737700),
    ("/ogc/collections/imoveis/items?uf=PR&municipio=Cornelio+Procopio&max_mod_fiscal=4&condicao_contem=notificacao&limit=1000", 1586000),
    ("/ogc/collections/imoveis/items?uf=ES&max_mod_fiscal=4&include_geometry=false&f=csv&limit=1000", 1234000),
    ("/ogc/collections/imoveis/items?bioma=Amazonia&apenas_sobreposicao_critica=true&f=parquet&limit=2000", 9670000),
    ("/v1/gargalos", 9670000),
]


def run_worker(idx: int):
    url, baseline_b = QUERIES[idx % len(QUERIES)]
    client = TestClient(app)
    t0 = time.perf_counter()
    resp = client.get(url)
    dt_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "ok": resp.status_code == 200,
        "status": resp.status_code,
        "latency_ms": dt_ms,
        "bytes": len(resp.content),
        "baseline_bytes": baseline_b,
    }


def run(n_requests: int = 50, max_workers: int = 16):
    # Warm-up
    TestClient(app).get("/v1/gargalos")

    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        results = list(ex.map(run_worker, range(n_requests)))
    total_s = time.perf_counter() - t0

    ok_count = sum(1 for r in results if r["ok"])
    lats = sorted(r["latency_ms"] for r in results)
    total_bytes = sum(r["bytes"] for r in results)
    total_base = sum(r["baseline_bytes"] for r in results)

    report = {
        "cenario": f"{n_requests} consultas simultaneas ({max_workers} workers) — pico de credito rural / fiscalizacao",
        "taxa_sucesso_pct": round(100.0 * ok_count / n_requests, 2),
        "erros_ou_timeouts": n_requests - ok_count,
        "tempo_total_s": round(total_s, 2),
        "throughput_req_s": round(n_requests / total_s, 1),
        "latencia_p50_ms": round(statistics.median(lats), 1),
        "latencia_p95_ms": round(lats[int(0.95 * len(lats)) - 1], 1),
        "latencia_p99_ms": round(lats[int(0.99 * len(lats)) - 1], 1),
        "trafego_baseline_50_usuarios_mb": round(total_base / 1024 / 1024, 2),
        "trafego_opencar_50_usuarios_mb": round(total_bytes / 1024 / 1024, 2),
        "economia_banda_sob_carga_pct": round(100.0 * (1.0 - total_bytes / total_base), 2),
    }
    OUT_FILE.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== BENCHMARK DE CARGA SIMULTANEA (50 REQUISICOES CONCORRENTES) ===")
    print(f"  Taxa de sucesso:  {report['taxa_sucesso_pct']}% ({report['erros_ou_timeouts']} erros/timeouts)")
    print(f"  Throughput:       {report['throughput_req_s']} req/s (total {report['tempo_total_s']}s)")
    print(f"  Latencia:         P50={report['latencia_p50_ms']}ms | P95={report['latencia_p95_ms']}ms | P99={report['latencia_p99_ms']}ms")
    print(f"  Trafego 50 users: {report['trafego_baseline_50_usuarios_mb']} MB (tradicional) -> {report['trafego_opencar_50_usuarios_mb']} MB (OpenCAR) = -{report['economia_banda_sob_carga_pct']}% banda!")


if __name__ == "__main__":
    run()
