#!/usr/bin/env python3
"""
RefCAR-EO Multi-Bioma (Desafio 2 - InovaCAR) — Benchmark Imediato em 3 Biomas Reais:
1) Amazonia Legal (Rondonia)          -> ja processado (12.132 ha)
2) Cerrado (Mato Grosso - Sinop/Sorriso/fronteira agricola) -> processado ao vivo agora!
3) Mata Atlantica (Parana - Cornelio Procopio / Bandeirantes) -> processado ao vivo agora!

Usa 100% imagens gratuitas (Sentinel-2 L2A COG + verificacao CBERS-4A 2m no INPE BDC).
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from pystac_client import Client
from rasterio.features import shapes
from rasterio.warp import transform_geom
from shapely.geometry import shape

from refcar_eo_pipeline import (
    STAC_EARTH_SEARCH,
    build_composite,
    check_inpe_bdc_cbers4a,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

BIOMA_RECORTES = [
    {
        "id": "cerrado_mt",
        "uf": "MT",
        "bioma": "Cerrado",
        "local": "Fronteira Cerrado (MT)",
        "bbox": (-55.65, -13.10, -55.57, -13.02),  # ~8km x 8km (~6.400 ha)
    },
    {
        "id": "mata_atlantica_pr",
        "uf": "PR",
        "bioma": "Mata Atlantica",
        "local": "Norte Pioneiro (PR)",
        "bbox": (-50.68, -23.22, -50.60, -23.14),  # ~8km x 8km (~6.400 ha)
    },
]


def run_bioma(recorte: dict) -> dict:
    t0 = time.perf_counter()
    bbox = recorte["bbox"]
    print(f"\n=== PROCESSANDO {recorte['bioma'].upper()} ({recorte['uf']} — {recorte['local']}) ===")

    bdc = check_inpe_bdc_cbers4a(bbox)
    print(f"  [INPE BDC CBERS-4A 2m] disponivel={bdc.get('disponivel')} | cenas={bdc.get('cenas_encontradas')} | datas={bdc.get('datas_amostra', [])[:3]}")

    cat = Client.open(STAC_EARTH_SEARCH)
    items_t1 = list(cat.search(
        collections=["sentinel-2-l2a"], bbox=list(bbox),
        datetime="2024-06-01/2024-09-30", query={"eo:cloud_cover": {"lt": 15}}, max_items=3
    ).items())[:2]
    items_t2 = list(cat.search(
        collections=["sentinel-2-l2a"], bbox=list(bbox),
        datetime="2025-06-01/2025-09-30", query={"eo:cloud_cover": {"lt": 15}}, max_items=3
    ).items())[:2]

    if not items_t1 or not items_t2:
        raise RuntimeError(f"Poucas cenas Sentinel-2 em {recorte['id']}")

    c1 = build_composite(items_t1, bbox)
    c2 = build_composite(items_t2, bbox)

    both = c1["valid"] & c2["valid"]
    d_ndvi = c2["ndvi"] - c1["ndvi"]
    d_nbr = c2["nbr"] - c1["nbr"]

    # Deteccao de perda de cobertura vegetal (limiar ajustado para vegetacao densa/natural)
    perda = both & (c1["ndvi"] > 0.60) & (d_ndvi < -0.18) & (d_nbr < -0.15)
    ganho = both & (c1["ndvi"] < 0.45) & (d_ndvi > 0.20) & (d_nbr > 0.15)
    mudou = perda | ganho

    area_ha = round(float(both.sum()) * 0.01, 1)
    perda_ha = round(float(perda.sum()) * 0.01, 2)
    ganho_ha = round(float(ganho.sum()) * 0.01, 2)
    pct_mudou = round(100.0 * float(mudou.sum()) / max(1, int(both.sum())), 2)
    pct_poupado = round(100.0 - pct_mudou, 2)

    alerts = []
    for geom_proj, val in shapes(perda.astype("uint8"), mask=perda, transform=c2["transform"]):
        if val != 1:
            continue
        ah = shape(geom_proj).area / 10000.0
        if ah >= 0.5:
            alerts.append({
                "type": "Feature",
                "properties": {
                    "bioma": recorte["bioma"],
                    "uf": recorte["uf"],
                    "area_ha": round(ah, 2),
                    "periodo": "seca-2024 -> seca-2025",
                },
                "geometry": transform_geom(c2["crs"].to_string(), "EPSG:4326", geom_proj),
            })
    alerts.sort(key=lambda f: f["properties"]["area_ha"], reverse=True)
    (DATA_DIR / f"alertas_{recorte['id']}.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": alerts[:100]}, ensure_ascii=False), encoding="utf-8"
    )

    dt = round(time.perf_counter() - t0, 2)
    print(
        f"  [OK] {recorte['bioma']}: area={area_ha} ha | tempo={dt}s | limpa_t2={c2['pct_cobertura_limpa']}% | "
        f"mudou={pct_mudou}% (poupado={pct_poupado}%) | alertas>=0.5ha={len(alerts)}"
    )
    return {
        "id": recorte["id"],
        "uf": recorte["uf"],
        "bioma": recorte["bioma"],
        "local": recorte["local"],
        "area_analisada_ha": area_ha,
        "tempo_s": dt,
        "custo_licenca_reais": 0.0,
        "cobertura_limpa_t1_pct": c1["pct_cobertura_limpa"],
        "cobertura_limpa_t2_pct": c2["pct_cobertura_limpa"],
        "pct_mudanca_real": pct_mudou,
        "pct_poupado_remapeamento": pct_poupado,
        "area_supressao_ha": perda_ha,
        "area_regeneracao_ha": ganho_ha,
        "alertas_ogc_ge_0_5ha": len(alerts),
        "inpe_cbers4a_2m_cenas": bdc.get("cenas_encontradas", 0),
        "inpe_cbers4a_2m_datas": bdc.get("datas_amostra", [])[:3],
    }


def run():
    results = []
    # Incluir RO (Amazonia Legal) ja medido
    ro_path = DATA_DIR / "relatorio_refcar_eo.json"
    if ro_path.exists():
        ro = json.loads(ro_path.read_text(encoding="utf-8"))
        results.append({
            "id": "amazonia_ro",
            "uf": "RO",
            "bioma": "Amazonia Legal",
            "local": "Arco de Fronteira (RO)",
            "area_analisada_ha": ro["regiao_teste"]["area_analisada_ha"],
            "tempo_s": ro["soberania_e_custo"]["tempo_total_pipeline_s"],
            "custo_licenca_reais": 0.0,
            "cobertura_limpa_t1_pct": 100.0,
            "cobertura_limpa_t2_pct": 100.0,
            "pct_mudanca_real": ro["ganho_change_first"]["pct_territorio_com_mudanca_real"],
            "pct_poupado_remapeamento": ro["ganho_change_first"]["pct_territorio_poupado_de_remapeamento"],
            "area_supressao_ha": ro["ganho_change_first"]["area_supressao_detectada_ha"],
            "area_regeneracao_ha": ro["ganho_change_first"]["area_regeneracao_detectada_ha"],
            "alertas_ogc_ge_0_5ha": ro["ganho_change_first"]["poligonos_alerta_ge_0_5ha"],
            "inpe_cbers4a_2m_cenas": ro["soberania_e_custo"]["inpe_bdc_cbers4a_2m"].get("cenas_encontradas", 0),
            "inpe_cbers4a_2m_datas": ro["soberania_e_custo"]["inpe_bdc_cbers4a_2m"].get("datas_amostra", [])[:3],
            "acuracia_ground_truth_pct": ro["auditoria_acuracia_e_pec_pcd"].get("acuracia_global_pct"),
            "kappa_ground_truth": ro["auditoria_acuracia_e_pec_pcd"].get("kappa"),
        })

    for rec in BIOMA_RECORTES:
        results.append(run_bioma(rec))

    total_ha = round(sum(r["area_analisada_ha"] for r in results), 1)
    media_poupado = round(sum(r["pct_poupado_remapeamento"] for r in results) / len(results), 2)
    summary = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "biomas_validados": len(results),
        "area_total_validada_ha": total_ha,
        "media_territorio_poupado_pct": media_poupado,
        "custo_total_licenciamento_reais": 0.0,
        "resultados_por_bioma": results,
    }
    out = DATA_DIR / "benchmark_multi_bioma.json"
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== BENCHMARK 3 BIOMAS CONCLUIDO: {total_ha} ha validados | Media poupada: {media_poupado}% | R$ 0,00 ===")


if __name__ == "__main__":
    run()
