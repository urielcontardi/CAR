#!/usr/bin/env python3
"""
Enriquece `web/casos_reais.json` com as geometrias reais WGS84 (GeoJSON) de
Bandeirantes/PR (Mata Atlantica) e Acrelandia/AC (Amazonia) + geometrias reais
de conciliacao calculadas em Shapely (`difference` = recuo na divisa e divisao
da faixa de conflito), alem de gerar um arquivo `.car` (ZIP) real anonimizado
para teste 100% offline no navegador.
"""
import json
import math
import zipfile
from pathlib import Path
from shapely.geometry import shape, mapping, box
from shapely.ops import unary_union

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
RAW_CAR = BASE_DIR.parent / "desafio-3" / "data" / "raw" / "car_brasil_5ufs.geojson"


def approx_ha(g) -> float:
    if g is None or g.is_empty:
        return 0.0
    lat_rad = math.radians(g.centroid.y)
    m_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
    m_lon = 111412.84 * math.cos(lat_rad)
    return (g.area * m_lat * m_lon) / 10000.0


def find_pair(feats, uf: str, prefix: str):
    a_ft = next(f for f in feats if f["properties"].get("cod_estado") == uf and prefix in str(f["properties"].get("cod_imovel", "")))
    ga = shape(a_ft["geometry"])
    if not ga.is_valid:
        ga = ga.buffer(0)
    best_b, best_ha = None, 0.0
    for f in feats:
        if f is a_ft or f["properties"].get("cod_estado") != uf:
            continue
        gb = shape(f["geometry"])
        if not gb.is_valid:
            gb = gb.buffer(0)
        if not ga.intersects(gb):
            continue
        inter = ga.intersection(gb)
        h = approx_ha(inter)
        if h > best_ha:
            best_ha = h
            best_b = (f, gb, inter)
    return a_ft, ga, best_b[0], best_b[1], best_b[2]


def split_conflict_half(ga, gb, inter):
    """Divide a faixa de conflito ao meio pelo eixo de menor largura usando buffer/bbox deterministico."""
    # Encontra o recuo parcial (~50% da area de conflito) deslocando a fronteira de B
    minx, miny, maxx, maxy = inter.bounds
    cx, cy = inter.centroid.x, inter.centroid.y
    # Verifica qual lado de inter esta mais proximo do centroide de A
    if (maxx - minx) >= (maxy - miny):
        # Corta horizontalmente ou verticalmente pela metade que favorece A
        half1 = inter.intersection(box(minx, miny, cx, maxy))
        half2 = inter.intersection(box(cx, miny, maxx, maxy))
    else:
        half1 = inter.intersection(box(minx, miny, maxx, cy))
        half2 = inter.intersection(box(minx, cy, maxx, maxy))
    keep_half = half1 if half1.centroid.distance(ga.centroid) <= half2.centroid.distance(ga.centroid) else half2
    a_meio = unary_union([ga.difference(gb), keep_half]).buffer(0)
    b_meio = gb.difference(a_meio).buffer(0)
    return a_meio, b_meio


def run():
    fc = json.loads(RAW_CAR.read_text(encoding="utf-8"))
    feats = fc["features"]
    casos = json.loads((WEB_DIR / "casos_reais.json").read_text(encoding="utf-8"))

    targets = [("pr", "PR", "81C67"), ("ac", "AC", "241B1")]
    for key, uf, prefix in targets:
        a_ft, ga, b_ft, gb, inter = find_pair(feats, uf, prefix)
        a_recuo = ga.difference(gb).buffer(0)
        a_meio, b_meio = split_conflict_half(ga, gb, inter)

        ha_a = round(approx_ha(ga), 2)
        ha_b = round(approx_ha(gb), 2)
        ha_inter = round(approx_ha(inter), 2)
        ha_recuo = round(approx_ha(a_recuo), 2)
        ha_meio = round(approx_ha(a_meio), 2)
        pct_orig = round(100.0 * ha_inter / max(ha_a, 1e-6), 1)
        union_bounds = unary_union([ga, gb]).bounds

        casos[key]["area_ha"] = ha_a
        casos[key]["vizinho_area_ha"] = ha_b
        casos[key]["area_sobreposta_ha"] = ha_inter
        casos[key]["pct_sobreposicao"] = pct_orig
        casos[key]["area_pos_recuo_ha"] = ha_recuo
        casos[key]["area_pos_divisao_ha"] = ha_meio
        casos[key]["center"] = [round(inter.centroid.x, 6), round(inter.centroid.y, 6)]
        casos[key]["bbox"] = [round(v, 6) for v in union_bounds]
        casos[key]["geojson"] = {
            "imovel_a": mapping(ga),
            "vizinho_b": mapping(gb),
            "conflito": mapping(inter),
            "conciliado_recuo": mapping(a_recuo),
            "conciliado_meio_a": mapping(a_meio),
            "conciliado_meio_b": mapping(b_meio),
        }
        print(
            f"[{uf}] A={ha_a}ha | B={ha_b}ha | Conflito={ha_inter}ha ({pct_orig}%) | "
            f"Recuo={ha_recuo}ha (0% conflito) | Meio-a-meio={ha_meio}ha (0% conflito)"
        )

    (WEB_DIR / "casos_reais.json").write_text(json.dumps(casos, ensure_ascii=False, indent=2), encoding="utf-8")

    # Gerar tambem um arquivo `.car` (ZIP padrao SICAR) real anonimizado para teste offline!
    sample_gj = json.loads((WEB_DIR / "amostra_real_bandeirantes_pr.geojson").read_text(encoding="utf-8"))
    car_zip = WEB_DIR / "amostra_real_bandeirantes_pr.car"
    recibo_meta = {
        "cod_imovel": "PR-4102406-81C67-AMOSTRA-REAL",
        "municipio": "Bandeirantes",
        "uf": "PR",
        "modulos_fiscais": 0.45,
        "area_ha": casos["pr"]["area_ha"],
        "formato": "Pacote .car demonstrativo anonimizado (zero dado pessoal — LGPD)",
    }
    with zipfile.ZipFile(car_zip, "w", compression=zipfile.ZIP_STORED) as zf:
        zf.writestr("AREA_IMOVEL.geojson", json.dumps(sample_gj, ensure_ascii=False))
        zf.writestr("RECIBO_CAR.json", json.dumps(recibo_meta, ensure_ascii=False, indent=2))
    print(f"SALVO: {car_zip} ({car_zip.stat().st_size} bytes)")


if __name__ == "__main__":
    run()
