#!/usr/bin/env python3
"""
Extrai 2 pares REAIS de pequenos produtores (<= 4 MF) com sobreposicao critica nitida
(1 no PR / Mata Atlantica e 1 no AC / Amazonia Legal) diretamente da base publica coletada,
convertendo as geometrias reais (Imovel A, Vizinho B e Intersecao exata A∩B) para SVG offline
sem expor nenhum dado pessoal (LGPD).
"""
import json
import math
from pathlib import Path

from shapely.geometry import shape
from shapely.strtree import STRtree

from motor_codigo_florestal import diagnosticar_imovel

BASE_DIR = Path(__file__).resolve().parent
RAW_5UFS = BASE_DIR.parent / "desafio-3" / "data" / "raw" / "car_brasil_5ufs.geojson"
OUT_JSON = BASE_DIR / "web" / "casos_reais.json"


def approx_ha(g):
    lat_rad = math.radians(g.centroid.y)
    m_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
    m_lon = 111412.84 * math.cos(lat_rad)
    return (g.area * m_lat * m_lon) / 10000.0


def geom_to_svg_polygons(geom, bounds, w=560, h=240, pad=20) -> list[str]:
    minx, miny, maxx, maxy = bounds
    span_x = max(maxx - minx, 1e-9)
    span_y = max(maxy - miny, 1e-9)
    scale = min((w - 2 * pad) / span_x, (h - 2 * pad) / span_y)
    ox = (w - span_x * scale) / 2.0
    oy = (h - span_y * scale) / 2.0

    def to_pts(ring):
        pts = []
        for x, y in ring.coords:
            sx = ox + (x - minx) * scale
            sy = h - (oy + (y - miny) * scale)
            pts.append(f"{sx:.1f},{sy:.1f}")
        return " ".join(pts)

    polys = []
    if geom.geom_type == "Polygon":
        polys.append(to_pts(geom.exterior))
    elif geom.geom_type in ("MultiPolygon", "GeometryCollection"):
        for part in geom.geoms:
            if part.geom_type == "Polygon":
                polys.append(to_pts(part.exterior))
    return polys


def pick_best_pair(features: list[dict], uf: str) -> dict:
    sub = [
        f for f in features
        if f["properties"]["cod_estado"] == uf
        and f["properties"]["mod_fiscal"] is not None
        and 0.3 <= f["properties"]["mod_fiscal"] <= 4.0
    ]
    geoms = []
    for f in sub:
        g = shape(f["geometry"])
        if not g.is_valid:
            g = g.buffer(0)
        geoms.append(g)

    tree = STRtree(geoms)
    best = None
    for i, g1 in enumerate(geoms):
        a1 = approx_ha(g1)
        if a1 < 5.0:
            continue
        for j in tree.query(g1):
            if j <= i:
                continue
            g2 = geoms[j]
            inter = g1.intersection(g2)
            if inter.is_empty or inter.area <= 0:
                continue
            ov_ha = approx_ha(inter)
            pct = 100.0 * ov_ha / a1
            # Buscar caso visualmente nitido (10% a 35% de sobreposicao)
            if 10.0 <= pct <= 35.0 and ov_ha >= 1.0:
                score = abs(pct - 20.0)
                if best is None or score < best[0]:
                    best = (score, i, j, g1, g2, inter, a1, ov_ha, pct)
    if best is None:
        raise RuntimeError(f"Nenhum par nitido encontrado para {uf}")

    _, i, j, g1, g2, inter, a1, ov_ha, pct = best
    p1 = sub[i]["properties"]
    p2 = sub[j]["properties"]
    union_bounds = g1.union(g2).bounds

    # Anonimiza parte final do codigo CAR para exibicao didatica (mantendo prefixo real UF-IBGE)
    cod_mascarado = p1["cod_imovel"][:16] + "…(REAL)"
    diag = diagnosticar_imovel(
        cod_imovel=cod_mascarado,
        uf=uf,
        bioma=p1["bioma_predominante"],
        municipio=p1["municipio"],
        modulos_fiscais=float(p1["mod_fiscal"]),
        area_ha=a1,
        des_condic=p1["des_condic"],
        tem_sobreposicao_critica=True,
        qtd_vizinhos_sobrepostos=1,
        area_sobreposta_ha=ov_ha,
    )
    diag["area_sobreposta_ha"] = round(ov_ha, 2)
    diag["pct_sobreposicao"] = round(pct, 1)
    diag["vizinho_area_ha"] = round(approx_ha(g2), 2)
    diag["vizinho_mf"] = round(float(p2["mod_fiscal"]), 2)
    diag["svg"] = {
        "imovel_a": geom_to_svg_polygons(g1, union_bounds),
        "vizinho_b": geom_to_svg_polygons(g2, union_bounds),
        "conflito": geom_to_svg_polygons(inter, union_bounds),
    }
    return diag


def run():
    fc = json.loads(RAW_5UFS.read_text(encoding="utf-8"))
    feats = fc["features"]
    casos = {
        "pr": pick_best_pair(feats, "PR"),
        "ac": pick_best_pair(feats, "AC"),
    }
    OUT_JSON.write_text(json.dumps(casos, indent=2, ensure_ascii=False), encoding="utf-8")
    for k, v in casos.items():
        print(
            f"  [CASO REAL {k.upper()}] {v['municipio']}/{v['uf']} | {v['modulos_fiscais']} MF ({v['area_ha']} ha) | "
            f"Conflito real={v['area_sobreposta_ha']} ha ({v['pct_sobreposicao']}%) | Art.61-A={v['faixa_app_consolidada_art_61a_m']}m"
        )
    print(f"Salvo em: {OUT_JSON}")


if __name__ == "__main__":
    run()
