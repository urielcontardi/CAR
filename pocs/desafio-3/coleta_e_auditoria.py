#!/usr/bin/env python3
"""
Coleta reproduzivel de municipios reais do CAR (IAT-PR) + auditoria quantitativa
das dores concretas (sobreposicoes, erros topologicos, divergencia de area,
funil de gargalos e custo de banda/latencia no formato tradicional).
"""
import json
import math
import time
import urllib.parse
import urllib.request
import ssl
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone

from shapely.geometry import shape
from shapely.strtree import STRtree

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUT_DIR = BASE_DIR / "data"
RAW_DIR.mkdir(parents=True, exist_ok=True)

IAT_QUERY_URL = "https://geopr.iat.pr.gov.br/server/rest/services/Geoprocessamento/imoveis_car/MapServer/0/query"
MUNICIPIOS_ALVO = [
    "Cornelio Procopio",
    "Santa Mariana",
    "Bandeirantes",
    "Urai",
    "Nova Fatima",
]

CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "OpenCAR-Engine-Audit/1.0"}


def fetch_municipio_geojson(municipio: str) -> dict:
    params = urllib.parse.urlencode({
        "where": f"municipio = '{municipio}'",
        "outFields": "objectid,cod_imovel,mod_fiscal,num_area,ind_status,ind_tipo,des_condic,municipio,cod_estado",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    })
    url = f"{IAT_QUERY_URL}?{params}"
    t0 = time.perf_counter()
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30, context=CTX) as resp:
        raw = resp.read()
    dt = time.perf_counter() - t0
    fc = json.loads(raw.decode("utf-8"))
    out_file = RAW_DIR / f"iat_pr_{municipio.lower().replace(' ', '_')}.geojson"
    out_file.write_bytes(raw)
    return {
        "municipio": municipio,
        "features": fc.get("features", []),
        "bytes": len(raw),
        "elapsed_s": round(dt, 3),
        "file": str(out_file),
    }


def approx_area_ha(geom) -> float:
    """Aproximacao geodesica local (latitude media do poligono) em hectares."""
    if geom.is_empty:
        return 0.0
    lat_rad = math.radians(geom.centroid.y)
    m_per_deg_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
    m_per_deg_lon = 111412.84 * math.cos(lat_rad)
    return (geom.area * m_per_deg_lat * m_per_deg_lon) / 10000.0


def count_vertices(geom_dict: dict) -> int:
    t = geom_dict.get("type")
    c = geom_dict.get("coordinates", [])
    if t == "Polygon":
        return sum(len(r) for r in c)
    if t == "MultiPolygon":
        return sum(len(r) for p in c for r in p)
    return 0


def run():
    print("=== COLETA REAL MULTI-MUNICIPIO (IAT-PR) ===")
    all_features = []
    coleta_log = []

    for muni in MUNICIPIOS_ALVO:
        res = fetch_municipio_geojson(muni)
        n = len(res["features"])
        print(f"  [OK] {muni:20s}: {n:4d} imoveis | {res['bytes']/1024/1024:.2f} MB | {res['elapsed_s']:.2f}s")
        coleta_log.append({
            "municipio": muni,
            "imoveis": n,
            "bytes_geojson": res["bytes"],
            "elapsed_s": res["elapsed_s"],
        })
        all_features.extend(res["features"])

    # Salvar combinado bruto
    combined_path = RAW_DIR / "iat_pr_5_municipios.geojson"
    combined_bytes = json.dumps({"type": "FeatureCollection", "features": all_features}).encode("utf-8")
    combined_path.write_bytes(combined_bytes)

    print(f"\n=== AUDITORIA TOPOLOGICA E DE DORES ({len(all_features)} imoveis reais) ===")
    t_audit = time.perf_counter()

    geoms = []
    props_list = []
    invalid_indices = set()
    area_div_indices = set()
    total_vertices = 0

    for idx, ft in enumerate(all_features):
        props = ft["properties"]
        gdict = ft["geometry"]
        total_vertices += count_vertices(gdict)
        g = shape(gdict)
        if not g.is_valid:
            invalid_indices.add(idx)
            g = g.buffer(0)
        geoms.append(g)
        props_list.append(props)

        calc_ha = approx_area_ha(g)
        decl_ha = float(props.get("num_area") or 0.0)
        if decl_ha > 0 and abs(calc_ha - decl_ha) / decl_ha > 0.05:
            area_div_indices.add(idx)

    # Deteccao exata de sobreposicoes com indice espacial STRtree
    tree = STRtree(geoms)
    overlap_pairs = []
    imoveis_sobrepostos = set()
    total_overlap_ha = 0.0
    overlap_count_per_imovel = Counter()

    for i, g in enumerate(geoms):
        for j in tree.query(g):
            if j <= i:
                continue
            inter = g.intersection(geoms[j])
            if not inter.is_empty and inter.area > 0:
                ov_ha = approx_area_ha(inter)
                if ov_ha >= 0.05:  # >= 500 m2 (exclui ruído de fronteira sub-métrico)
                    imoveis_sobrepostos.add(i)
                    imoveis_sobrepostos.add(j)
                    overlap_count_per_imovel[i] += 1
                    overlap_count_per_imovel[j] += 1
                    total_overlap_ha += ov_ha
                    area_i = max(approx_area_ha(g), 1e-6)
                    area_j = max(approx_area_ha(geoms[j]), 1e-6)
                    overlap_pairs.append({
                        "car_a": props_list[i]["cod_imovel"],
                        "car_b": props_list[j]["cod_imovel"],
                        "muni_a": props_list[i]["municipio"],
                        "muni_b": props_list[j]["municipio"],
                        "mf_a": props_list[i]["mod_fiscal"],
                        "mf_b": props_list[j]["mod_fiscal"],
                        "overlap_ha": round(ov_ha, 3),
                        "pct_a": round(100 * ov_ha / area_i, 2),
                        "pct_b": round(100 * ov_ha / area_j, 2),
                    })

    overlap_pairs.sort(key=lambda x: x["overlap_ha"], reverse=True)
    dt_audit = round(time.perf_counter() - t_audit, 2)

    n_total = len(all_features)
    n_pequenos = sum(1 for p in props_list if (p.get("mod_fiscal") or 999) <= 4.0)
    n_pequenos_sobrepostos = sum(1 for i in imoveis_sobrepostos if (props_list[i].get("mod_fiscal") or 999) <= 4.0)
    status_dist = dict(Counter(p.get("ind_status") for p in props_list))
    condic_dist = dict(Counter(p.get("des_condic") for p in props_list))
    muni_funil = {}
    for muni in MUNICIPIOS_ALVO:
        sub = [p for p in props_list if p.get("municipio") == muni]
        sub_idx = [i for i, p in enumerate(props_list) if p.get("municipio") == muni]
        muni_funil[muni] = {
            "total": len(sub),
            "pequenos_ate_4mf": sum(1 for p in sub if (p.get("mod_fiscal") or 999) <= 4.0),
            "com_sobreposicao": sum(1 for i in sub_idx if i in imoveis_sobrepostos),
            "topologia_invalida": sum(1 for i in sub_idx if i in invalid_indices),
            "condicoes": dict(Counter(p.get("des_condic") for p in sub)),
        }

    evidencias = {
        "coletado_em_utc": datetime.now(timezone.utc).isoformat(),
        "fonte": IAT_QUERY_URL,
        "municipios": coleta_log,
        "totais": {
            "imoveis": n_total,
            "vertices_totais": total_vertices,
            "bytes_geojson_bruto": len(combined_bytes),
            "mb_geojson_bruto": round(len(combined_bytes) / 1024 / 1024, 2),
            "tempo_coleta_total_s": round(sum(c["elapsed_s"] for c in coleta_log), 2),
            "tempo_auditoria_topologica_s": dt_audit,
        },
        "provas_de_dor": {
            "pequenos_produtores_ate_4mf": n_pequenos,
            "pct_pequenos_produtores": round(100 * n_pequenos / max(1, n_total), 1),
            "pares_sobrepostos_ge_0_05ha": len(overlap_pairs),
            "imoveis_afetados_por_sobreposicao": len(imoveis_sobrepostos),
            "pct_imoveis_com_sobreposicao": round(100 * len(imoveis_sobrepostos) / max(1, n_total), 1),
            "pequenos_afetados_por_sobreposicao": n_pequenos_sobrepostos,
            "area_total_em_conflito_ha": round(total_overlap_ha, 2),
            "geometrias_topologicamente_invalidas": len(invalid_indices),
            "divergencia_area_gt_5pct": len(area_div_indices),
            "imoveis_aguardando_notificacao": condic_dist.get("Analisado, aguardando atendimento a notificacao", 0),
            "imoveis_aguardando_analise": condic_dist.get("Aguardando analise", 0),
            "imoveis_em_conformidade": (
                condic_dist.get("Analisado, em conformidade com a Lei n 12.651/2012", 0)
                + condic_dist.get("Analisado, em conformidade com a Lei n 12.651/2012, com ativos ambientais", 0)
            ),
        },
        "distribuicao_status": status_dist,
        "distribuicao_condicao": condic_dist,
        "funil_por_municipio": muni_funil,
        "top_10_sobreposicoes": overlap_pairs[:10],
    }

    ev_path = OUT_DIR / "auditoria_evidencias.json"
    ev_path.write_text(json.dumps(evidencias, indent=2, ensure_ascii=False), encoding="utf-8")

    # Salvar flags por imovel para o ETL usar
    flags = {}
    for idx, p in enumerate(props_list):
        flags[p["cod_imovel"]] = {
            "topologia_invalida": idx in invalid_indices,
            "divergencia_area_gt_5pct": idx in area_div_indices,
            "tem_sobreposicao": idx in imoveis_sobrepostos,
            "qtd_vizinhos_sobrepostos": overlap_count_per_imovel[idx],
        }
    (RAW_DIR / "flags_qualidade.json").write_text(json.dumps(flags), encoding="utf-8")

    print("\n=== RESUMO CONCRETO PARA O PITCH ===")
    pd = evidencias["provas_de_dor"]
    print(f"  Imoveis reais auditados: {n_total} ({evidencias['totais']['mb_geojson_bruto']} MB GeoJSON | {total_vertices:,} vertices)")
    print(f"  Pequenos produtores (<=4 MF): {pd['pequenos_produtores_ate_4mf']} ({pd['pct_pequenos_produtores']}%)")
    print(f"  Imoveis com sobreposicao real (>=0.05 ha): {pd['imoveis_afetados_por_sobreposicao']} ({pd['pct_imoveis_com_sobreposicao']}%) em {pd['pares_sobrepostos_ge_0_05ha']} pares!")
    print(f"  Area total em sobreposicao: {pd['area_total_em_conflito_ha']} ha | Pequenos <=4 MF afetados: {pd['pequenos_afetados_por_sobreposicao']}")
    print(f"  Geometrias invalidas (auto-intersecao): {pd['geometrias_topologicamente_invalidas']} | Divergencia area >5%: {pd['divergencia_area_gt_5pct']}")
    print(f"  Aguardando analise: {pd['imoveis_aguardando_analise']} | Aguardando notificacao: {pd['imoveis_aguardando_notificacao']} | Em conformidade: {pd['imoveis_em_conformidade']}")
    print(f"  Salvo em: {ev_path}")


if __name__ == "__main__":
    run()
