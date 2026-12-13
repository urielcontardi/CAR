#!/usr/bin/env python3
"""
Auditoria Imovel-a-Imovel de Defasagem da Base Oficial de Referencia (Desafio 2 — RefCAR-EO V2).
Cruza os imoveis oficialmente aprovados da SEDAM-RO + Vegetacao Nativa da Base Oficial Antiga
contra os alertas Change-First (Sentinel-2 2024->2025) e o PRODES/INPE oficial, gerando a
Fila Priorizada da Analista Estadual (Luana) para atualizacao incremental no SICAR.
"""
import json
import math
from pathlib import Path
from shapely.geometry import shape

from refcar_eo_pipeline import RO_BBOX_WGS84, fetch_sedam_layer

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def approx_ha(g):
    if g is None or g.is_empty:
        return 0.0
    lat_rad = math.radians(g.centroid.y)
    m_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
    m_lon = 111412.84 * math.cos(lat_rad)
    return (g.area * m_lat * m_lon) / 10000.0


def run():
    print("=== AUDITORIA IMOVEL-A-IMOVEL: BASE OFICIAL ANTIGA vs SATELITE + PRODES (RO) ===")
    imoveis = fetch_sedam_layer("comrar:vw_car_area_total_imovel_aprovado_publico", RO_BBOX_WGS84)
    veg_old = fetch_sedam_layer("comrar:vw_car_remanescente_de_vegetacao_nativa_aprovada", RO_BBOX_WGS84)
    alertas_s2 = json.loads((DATA_DIR / "alertas_change_first_ro.geojson").read_text(encoding="utf-8")).get("features", [])
    prodes = json.loads((DATA_DIR / "prodes_oficial_ro.geojson").read_text(encoding="utf-8")).get("features", [])

    # Salvar camadas limpas (zero nome pessoal — LGPD!) para o mapa da analista Luana
    imoveis_clean = []
    for f in imoveis:
        p = f.get("properties") or {}
        imoveis_clean.append({
            "type": "Feature",
            "properties": {
                "cod_imovel": p.get("cod_imovel"),
                "municipio": p.get("nom_municipio"),
                "area_ha": round(float(p.get("num_area_imovel") or 0), 2),
                "mod_fiscal": round(float(p.get("num_modulo_fiscal") or 0), 2),
            },
            "geometry": f["geometry"],
        })
    (DATA_DIR / "imoveis_aprovados_ro.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": imoveis_clean}, ensure_ascii=False), encoding="utf-8"
    )
    (DATA_DIR / "veg_nativa_base_velha_ro.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": f["geometry"]} for f in veg_old]}, ensure_ascii=False),
        encoding="utf-8",
    )

    s2_geoms = [shape(f["geometry"]).buffer(0) for f in alertas_s2 if f.get("geometry")]
    prodes_geoms = [(shape(f["geometry"]).buffer(0), (f.get("properties") or {}).get("year")) for f in prodes if f.get("geometry")]
    veg_geoms = [shape(f["geometry"]).buffer(0) for f in veg_old if f.get("geometry")]

    fila = []
    for f in imoveis_clean:
        g = shape(f["geometry"]).buffer(0)
        cx, cy = g.centroid.x, g.centroid.y
        veg_ha = sum(approx_ha(g.intersection(vg)) for vg in veg_geoms if g.intersects(vg))
        s2_ha = sum(approx_ha(g.intersection(sg)) for sg in s2_geoms if g.intersects(sg))
        pr_ha = 0.0
        pr_anos = []
        for pg, yr in prodes_geoms:
            if g.intersects(pg):
                h = approx_ha(g.intersection(pg))
                if h >= 0.05:
                    pr_ha += h
                    if yr:
                        pr_anos.append(int(yr))

        if s2_ha >= 0.2 or pr_ha >= 0.2:
            prioridade = "ALTA_BASE_DEFASADA"
            acao = "Atualizar base de referencia com CBERS-4A 2m (INPE) e reprocessar SICAR"
        else:
            prioridade = "ESTAVEL_POUPAR_ANALISE"
            acao = "Base consistente — nenhuma revisao manual necessaria"

        fila.append({
            "cod_imovel": f["properties"]["cod_imovel"],
            "municipio": f["properties"]["municipio"],
            "area_imovel_ha": f["properties"]["area_ha"],
            "veg_base_antiga_ha": round(veg_ha, 2),
            "mudanca_refcar_s2_ha": round(s2_ha, 2),
            "desmatamento_prodes_ha": round(pr_ha, 2),
            "anos_prodes": sorted(set(pr_anos)),
            "prioridade": prioridade,
            "acao_recomendada": acao,
            "center": [round(cx, 5), round(cy, 5)],
        })

    fila.sort(key=lambda x: (x["mudanca_refcar_s2_ha"] + x["desmatamento_prodes_ha"]), reverse=True)
    n_defasados = sum(1 for x in fila if x["prioridade"] == "ALTA_BASE_DEFASADA")
    resumo = {
        "imoveis_aprovados_auditados": len(fila),
        "imoveis_com_base_defasada": n_defasados,
        "imoveis_poupados_revisao_manual": len(fila) - n_defasados,
        "pct_imoveis_poupados_fila_luana": round(100.0 * (len(fila) - n_defasados) / max(1, len(fila)), 1),
        "poligonos_veg_base_antiga": len(veg_old),
        "poligonos_prodes_inpe": len(prodes),
        "alertas_refcar_s2": len(alertas_s2),
        "fila_priorizada": fila,
    }
    (DATA_DIR / "fila_analista_luana_ro.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"  [OK] {len(fila)} imoveis aprovados auditados | Base defasada (revisar): {n_defasados} | "
        f"Poupados de revisao manual: {len(fila)-n_defasados} ({resumo['pct_imoveis_poupados_fila_luana']}%)"
    )
    for item in fila[:5]:
        print(f"    -> {item['cod_imovel'][:24]}... | veg_antiga={item['veg_base_antiga_ha']}ha | S2_2025={item['mudanca_refcar_s2_ha']}ha | PRODES={item['desmatamento_prodes_ha']}ha ({item['prioridade']})")


if __name__ == "__main__":
    run()
