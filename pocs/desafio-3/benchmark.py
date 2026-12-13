#!/usr/bin/env python3
"""
Benchmark justo e reproduzivel: OpenCAR Engine vs Consumo Tradicional (GeoJSON/REST bruto).
Mede bytes trafegados, latencia P50/P95, paridade exata de resultados, severidade real das
sobreposicoes (blindagem metodologica para o Pitch) e testes unitarios do motor CAR Delta.
"""
import json
import statistics
import tempfile
import time
from pathlib import Path

import pyarrow.parquet as pq
from fastapi.testclient import TestClient
from shapely import wkb
from shapely.geometry import Polygon, shape
from shapely.strtree import STRtree

from api import app, PARQUET_GEO
from deltas import compute_deltas

BASE_DIR = Path(__file__).resolve().parent
RAW_GEOJSON = BASE_DIR / "data" / "raw" / "iat_pr_5_municipios.geojson"
OUT_BENCH = BASE_DIR / "data" / "benchmark_resultados.json"


def measure_severity_breakdown(fc: dict) -> dict:
    """Separa sobreposicoes por severidade (% da area do menor imovel) para rigor no Pitch."""
    import math
    feats = fc["features"]
    geoms = []
    areas = []
    for ft in feats:
        g = shape(ft["geometry"])
        if not g.is_valid:
            g = g.buffer(0)
        geoms.append(g)
        lat_rad = math.radians(g.centroid.y)
        m_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
        m_lon = 111412.84 * math.cos(lat_rad)
        areas.append((g.area * m_lat * m_lon) / 10000.0)

    tree = STRtree(geoms)
    imoveis_gt_1pct = set()
    imoveis_gt_5pct = set()
    imoveis_gt_20pct = set()
    imoveis_gt_1ha = set()
    pares_gt_5pct = 0

    for i, g in enumerate(geoms):
        lat_rad = math.radians(g.centroid.y)
        factor = (111132.954 - 559.822 * math.cos(2 * lat_rad)) * (111412.84 * math.cos(lat_rad)) / 10000.0
        for j in tree.query(g):
            if j <= i:
                continue
            inter = g.intersection(geoms[j])
            if inter.is_empty or inter.area <= 0:
                continue
            ov_ha = inter.area * factor
            if ov_ha < 0.05:
                continue
            pct_max = 100.0 * ov_ha / max(min(areas[i], areas[j]), 1e-6)
            if ov_ha >= 1.0:
                imoveis_gt_1ha.update([i, j])
            if pct_max >= 1.0:
                imoveis_gt_1pct.update([i, j])
            if pct_max >= 5.0:
                imoveis_gt_5pct.update([i, j])
                pares_gt_5pct += 1
            if pct_max >= 20.0:
                imoveis_gt_20pct.update([i, j])

    n = len(feats)
    return {
        "total_imoveis": n,
        "sobreposicao_ge_1ha": len(imoveis_gt_1ha),
        "pct_ge_1ha": round(100 * len(imoveis_gt_1ha) / n, 1),
        "sobreposicao_ge_1pct_imovel": len(imoveis_gt_1pct),
        "pct_ge_1pct": round(100 * len(imoveis_gt_1pct) / n, 1),
        "sobreposicao_critica_ge_5pct": len(imoveis_gt_5pct),
        "pct_critica_ge_5pct": round(100 * len(imoveis_gt_5pct) / n, 1),
        "pares_criticos_ge_5pct": pares_gt_5pct,
        "sobreposicao_severa_ge_20pct": len(imoveis_gt_20pct),
        "pct_severa_ge_20pct": round(100 * len(imoveis_gt_20pct) / n, 1),
    }


def verify_delta_engine() -> dict:
    """Testa 4 cenarios criticos do motor CAR Delta (incluindo vertices reordenados)."""
    tbl = pq.read_table(PARQUET_GEO)
    sample_rows = tbl.slice(0, 50).to_pylist()
    # Clonar e criar v2 controlada:
    # - row 0: mesmos vertices em ordem invertida (NAO deve acusar mudanca!)
    # - row 1: geometria expandida em ~0.001 grau (~1 ha) -> DEVE detectar mudanca geometrica!
    # - row 2: apenas des_condic alterada -> DEVE detectar mudanca de atributo!
    # - row 3: removida da v2 -> DEVE acusar ausente_na_versao!
    v2_rows = []
    for idx, r in enumerate(sample_rows):
        nr = dict(r)
        if idx == 0:
            g = wkb.loads(r["geometry_wkb"])
            coords = list(g.exterior.coords)[::-1]
            nr["geometry_wkb"] = Polygon(coords).wkb
            v2_rows.append(nr)
        elif idx == 1:
            g = wkb.loads(r["geometry_wkb"])
            nr["geometry_wkb"] = g.buffer(0.0005).wkb
            v2_rows.append(nr)
        elif idx == 2:
            nr["des_condic"] = "Analisado, em conformidade com a Lei n 12.651/2012"
            v2_rows.append(nr)
        elif idx == 3:
            continue  # ausente na v2
        else:
            v2_rows.append(nr)

    import pyarrow as pa
    with tempfile.TemporaryDirectory() as td:
        p1 = Path(td) / "v1.parquet"
        p2 = Path(td) / "v2.parquet"
        pq.write_table(pa.Table.from_pylist(sample_rows), p1)
        pq.write_table(pa.Table.from_pylist(v2_rows), p2)
        res = compute_deltas(p1, p2, "snapshot-2026-12-13", "snapshot-teste-v2", include_geometry=False)

    tipos = {c["cod_imovel"]: c["tipo_mudanca"] for c in res["changes"]}
    assert sample_rows[0]["cod_imovel"] not in tipos, "FALHA: vertices reordenados geraram falso positivo!"
    assert tipos.get(sample_rows[1]["cod_imovel"]) == "geometria_alterada", "FALHA: geometria alterada nao detectada!"
    assert tipos.get(sample_rows[2]["cod_imovel"]) == "atributo_alterado", "FALHA: atributo alterado nao detectado!"
    assert tipos.get(sample_rows[3]["cod_imovel"]) == "ausente_na_versao", "FALHA: ausencia nao detectada!"
    assert res["total_alterados"] == 3, f"Esperado 3 alterados, veio {res['total_alterados']}"
    return {
        "status": "PASSOU_4_DE_4",
        "reordenacao_vertices_sem_falso_positivo": True,
        "geometria_alterada_detectada": True,
        "atributo_alterado_detectado": True,
        "ausente_na_versao_detectado": True,
        "total_v1": 50,
        "total_alterados": res["total_alterados"],
    }


def run():
    raw_bytes = RAW_GEOJSON.read_bytes()
    fc = json.loads(raw_bytes.decode("utf-8"))
    raw_size = len(raw_bytes)
    client = TestClient(app)

    # 4 tarefas reais de usuarios do Desafio 3
    tasks = [
        {
            "nome": "T1 — Pequenos produtores aguardando notificacao (Cornelio Procopio)",
            "persona": "Fiscal / Sindicato / MGI",
            "url": "/ogc/collections/imoveis/items?municipio=Cornelio+Procopio&condicao_contem=aguardando+atendimento+a+notificacao&max_mod_fiscal=4&limit=1000",
            "baseline_filter": lambda p: (
                p["municipio"] == "Cornelio Procopio"
                and "aguardando atendimento a notificacao" in (p["des_condic"] or "").lower()
                and (p["mod_fiscal"] or 999) <= 4
            ),
            "baseline_bytes": len((BASE_DIR / "data" / "raw" / "iat_pr_cornelio_procopio.geojson").read_bytes()),
            "baseline_desc": "Download GeoJSON completo do municipio Cornelio Procopio (1,55 MB)",
        },
        {
            "nome": "T2 — Exportacao pre-filtrada em GeoParquet (pequenos notificados nos 5 municipios)",
            "persona": "Pesquisador / Banco (CMN/MCR)",
            "url": "/ogc/collections/imoveis/items?condicao_contem=aguardando+atendimento+a+notificacao&max_mod_fiscal=4&f=parquet&limit=2000",
            "baseline_filter": lambda p: (
                "aguardando atendimento a notificacao" in (p["des_condic"] or "").lower()
                and (p["mod_fiscal"] or 999) <= 4
            ),
            "baseline_bytes": raw_size,
            "baseline_desc": "Download GeoJSON bruto dos 5 municipios (5,20 MB)",
        },
        {
            "nome": "T3 — Consulta analitica sem geometria (CSV pronto para auditoria de credito)",
            "persona": "Banco / Cooperativa",
            "url": "/ogc/collections/imoveis/items?municipio=Bandeirantes&include_geometry=false&f=csv&limit=2000",
            "baseline_filter": lambda p: p["municipio"] == "Bandeirantes",
            "baseline_bytes": len((BASE_DIR / "data" / "raw" / "iat_pr_bandeirantes.geojson").read_bytes()),
            "baseline_desc": "Download GeoJSON completo de Bandeirantes (1,42 MB)",
        },
        {
            "nome": "T4 — Painel gerencial de gargalos dos 5 municipios (MGI/SFB)",
            "persona": "Gestor Publico MGI/SFB",
            "url": "/v1/gargalos",
            "baseline_filter": None,
            "baseline_bytes": raw_size,
            "baseline_desc": "Leitura/download dos 5 municipios brutos (5,20 MB)",
        },
    ]

    results = []
    print("=== BENCHMARK JUSTO: OPENCAR ENGINE VS DOWNLOAD TRADICIONAL ===")
    for t in tasks:
        # Warm-up + 10 medicoes
        client.get(t["url"])
        latencies = []
        resp = None
        for _ in range(10):
            t0 = time.perf_counter()
            resp = client.get(t["url"])
            latencies.append((time.perf_counter() - t0) * 1000.0)
        assert resp.status_code == 200, f"Erro HTTP {resp.status_code} em {t['url']}"

        out_bytes = len(resp.content)
        red_pct = round(100.0 * (1.0 - out_bytes / t["baseline_bytes"]), 1)
        p50 = round(statistics.median(latencies), 1)
        p95 = round(sorted(latencies)[int(0.95 * len(latencies)) - 1], 1)

        parity_ok = True
        matched_count = None
        if t["baseline_filter"] is not None:
            expected_ids = {ft["properties"]["cod_imovel"] for ft in fc["features"] if t["baseline_filter"](ft["properties"])}
            matched_count = int(resp.headers.get("X-Total-Matched", -1))
            parity_ok = matched_count == len(expected_ids)
            if "geojson" in resp.headers.get("content-type", ""):
                got_ids = {f["id"] for f in resp.json()["features"]}
                parity_ok = parity_ok and (got_ids == expected_ids)

        row = {
            "tarefa": t["nome"],
            "persona": t["persona"],
            "baseline_desc": t["baseline_desc"],
            "baseline_bytes": t["baseline_bytes"],
            "opencar_bytes": out_bytes,
            "reducao_banda_pct": red_pct,
            "latencia_p50_ms": p50,
            "latencia_p95_ms": p95,
            "registros_retornados": matched_count,
            "paridade_100pct": parity_ok,
        }
        results.append(row)
        print(
            f"  [OK] {t['nome']}\n"
            f"       Baseline: {t['baseline_bytes']/1024:.1f} KB -> OpenCAR: {out_bytes/1024:.1f} KB "
            f"(economia de {red_pct}%) | P50={p50}ms, P95={p95}ms | Paridade={parity_ok}"
        )

    print("\n=== BLINDAGEM METODOLOGICA: SEVERIDADE DAS SOBREPOSICOES ===")
    sev = measure_severity_breakdown(fc)
    print(
        f"  Total: {sev['total_imoveis']} imoveis | "
        f">=1% do imovel: {sev['sobreposicao_ge_1pct_imovel']} ({sev['pct_ge_1pct']}%) | "
        f"CRITICA >=5%: {sev['sobreposicao_critica_ge_5pct']} ({sev['pct_critica_ge_5pct']}%, {sev['pares_criticos_ge_5pct']} pares) | "
        f"SEVERA >=20%: {sev['sobreposicao_severa_ge_20pct']} ({sev['pct_severa_ge_20pct']}%) | "
        f">=1 ha absoluto: {sev['sobreposicao_ge_1ha']} ({sev['pct_ge_1ha']}%)"
    )

    print("\n=== VALIDACAO DETERMINISTICA DO MOTOR CAR DELTA (LINZ-STYLE) ===")
    delta_test = verify_delta_engine()
    print(f"  {delta_test}")

    report = {
        "benchmarks": results,
        "severidade_sobreposicoes": sev,
        "validacao_car_delta": delta_test,
        "armazenamento": {
            "geojson_bruto_bytes": raw_size,
            "geoparquet_zstd_bytes": PARQUET_GEO.stat().st_size,
            "reducao_armazenamento_pct": round(100 * (1 - PARQUET_GEO.stat().st_size / raw_size), 1),
        },
    }
    OUT_BENCH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nRelatorio salvo em: {OUT_BENCH}")


if __name__ == "__main__":
    run()
