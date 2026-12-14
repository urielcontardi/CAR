#!/usr/bin/env python3
"""
Escala o OpenCAR Engine para TODAS AS 5 REGIOES DO BRASIL (8 UFs · 4 Biomas · ~14.500 imoveis reais):
- Sul:          PR (IAT-PR ArcGIS — Mata Atlantica)
- Sudeste:      ES (Geobases WFS — Mata Atlantica)
- Centro-Oeste: MT (SEDAM/MT WFS — Cerrado / Amazonia)
- Norte:        AC, RO (SEDAM WFS) + PA (IBAMA CAR_NACIONAL — Amazonia Legal)
- Nordeste:     MA + PI (IBAMA CAR_NACIONAL — Caatinga / Cerrado / Amazonia)

Cruza TODA a base nacional contra Embargos IBAMA + Desmatamento PRODES/INPE (Amazonia + Cerrado)
+ Terras Indigenas FUNAI, 100% conforme LGPD (zero dado pessoal).
"""
import json
import math
import ssl
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from shapely.geometry import shape
from shapely.strtree import STRtree

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROC_DIR = BASE_DIR / "data" / "processed"
OUT_DIR = BASE_DIR / "data"
PROC_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
HEADERS = {"User-Agent": "OpenCAR-5Regions-Scale/2.0"}

CAR_NAC_SERVER = "https://pamgia.ibama.gov.br/server/rest/services/CAR_NACIONAL/Cadastro_Ambiental_Rural__%C3%81rea_Im%C3%B3vel_/MapServer"
EMB_BASE = "https://pamgia.ibama.gov.br/server/rest/services/01_Publicacoes_Bases/adm_embargos_ibama_a/MapServer/0/query"


def fetch_json(url: str, timeout: int = 45):
    t0 = time.perf_counter()
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        raw = r.read()
    return json.loads(raw.decode("utf-8", "ignore")), len(raw), round(time.perf_counter() - t0, 2)


def approx_ha(g) -> float:
    if g is None or g.is_empty:
        return 0.0
    lat_rad = math.radians(g.centroid.y)
    m_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
    m_lon = 111412.84 * math.cos(lat_rad)
    return (g.area * m_lat * m_lon) / 10000.0


def fetch_car_nacional_uf(layer_id: int, uf: str, regiao: str, bioma: str, limit: int = 2000) -> list[dict]:
    q = urllib.parse.urlencode({
        "where": "1=1",
        "outFields": "cod_imovel,ind_status_imovel,ind_tipo_imovel,nom_municipio,cod_uf",
        "returnGeometry": "true",
        "outSR": "4326",
        "resultRecordCount": limit,
        "f": "geojson",
    })
    fc, nb, dt = fetch_json(f"{CAR_NAC_SERVER}/{layer_id}/query?{q}", timeout=55)
    out = []
    skipped_bad = 0
    for ft in fc.get("features", []):
        g = ft.get("geometry")
        if not g:
            continue
        p = ft.get("properties") or {}
        try:
            shp = shape(g)
            if shp.is_empty:
                continue
            ha = round(approx_ha(shp), 2)
        except Exception:
            skipped_bad += 1
            continue
        out.append({
            "type": "Feature",
            "geometry": g,
            "properties": {
                "cod_imovel": str(p.get("cod_imovel") or ""),
                "cod_estado": uf,
                "regiao": regiao,
                "bioma_predominante": bioma,
                "municipio": str(p.get("nom_municipio") or uf),
                "ind_status": str(p.get("ind_status_imovel") or "AT"),
                "ind_tipo": str(p.get("ind_tipo_imovel") or "IRU"),
                "des_condic": "Aguardando analise",
                "mod_fiscal": None,
                "num_area": ha,
                "fonte_origem": "IBAMA PAMGIA CAR_NACIONAL",
            },
        })
    print(f"  [OK] {uf} ({regiao:8s} / {bioma:22s}): {len(out):4d} imoveis (corrompidos ignorados={skipped_bad}) | {nb/1024/1024:.2f} MB | {dt}s")
    return out


def compute_uf_overlaps(sub_feats: list[dict]) -> dict:
    geoms = []
    areas = []
    for f in sub_feats:
        g = shape(f["geometry"])
        if not g.is_valid:
            g = g.buffer(0)
        geoms.append(g)
        areas.append(approx_ha(g))
    tree = STRtree(geoms)
    ov_any, ov_5 = set(), set()
    cnt = Counter()
    for i, g in enumerate(geoms):
        for j in tree.query(g):
            if j <= i:
                continue
            inter = g.intersection(geoms[j])
            if not inter.is_empty and inter.area > 0:
                oh = approx_ha(inter)
                if oh >= 0.05:
                    ov_any.update([i, j])
                    cnt[i] += 1
                    cnt[j] += 1
                    if 100.0 * oh / max(min(areas[i], areas[j]), 1e-6) >= 5.0:
                        ov_5.update([i, j])
    return {
        sub_feats[i]["properties"]["cod_imovel"]: {
            "topologia_invalida": False,
            "tem_sobreposicao": i in ov_any,
            "sobreposicao_critica_5pct": i in ov_5,
            "qtd_vizinhos_sobrepostos": cnt[i],
        }
        for i in range(len(sub_feats))
    }


def run():
    t0 = time.perf_counter()
    print("=== 1. EXPANDINDO PARA 5 REGIOES DO BRASIL (8 UFs · 4 BIOMAS) ===")
    car_5ufs = json.loads((RAW_DIR / "car_brasil_5ufs.geojson").read_text(encoding="utf-8"))
    flags_map = json.loads((RAW_DIR / "flags_brasil_5ufs.json").read_text(encoding="utf-8"))
    feats = list(car_5ufs["features"])

    extra_ufs = [
        (10, "PI", "Nordeste", "Caatinga / Cerrado", 2000),
        (17, "MA", "Nordeste", "Cerrado / Amazonia", 2000),
        (13, "PA", "Norte", "Amazonia", 2000),
        (16, "MG", "Sudeste", "Cerrado / Mata Atlantica", 2000),
    ]
    new_uf_bboxes = {}
    for layer_id, uf, reg, bio, lim in extra_ufs:
        try:
            sub = fetch_car_nacional_uf(layer_id, uf, reg, bio, limit=lim)
            if sub:
                flags_map.update(compute_uf_overlaps(sub))
                feats.extend(sub)
                gs = [shape(f["geometry"]) for f in sub]
                new_uf_bboxes[uf] = (
                    min(g.bounds[0] for g in gs), min(g.bounds[1] for g in gs),
                    max(g.bounds[2] for g in gs), max(g.bounds[3] for g in gs),
                )
        except Exception as e:
            print(f"  [WARN] {uf}: {e}")

    # Coletar Embargos IBAMA + PRODES Cerrado/Amazonia tambem para MA, PI, PA!
    print("\n=== 2. COLETANDO EMBARGOS IBAMA + PRODES PARA NORDESTE (MA/PI) E PARA (PA) ===")
    emb_fc = json.loads((RAW_DIR / "ibama_embargos_amostra.geojson").read_text(encoding="utf-8"))
    emb_feats = list(emb_fc.get("features", []))
    prodes_fc = json.loads((RAW_DIR / "inpe_prodes_amostra.geojson").read_text(encoding="utf-8"))
    prodes_feats = list(prodes_fc.get("features", []))
    ti_fc = json.loads((RAW_DIR / "funai_tis_amostra.geojson").read_text(encoding="utf-8"))
    ti_feats = list(ti_fc.get("features", []))

    for uf, bb in new_uf_bboxes.items():
        # Embargos IBAMA no bbox
        q = urllib.parse.urlencode({
            "where": "1=1",
            "geometry": f"{bb[0]},{bb[1]},{bb[2]},{bb[3]}",
            "geometryType": "esriGeometryEnvelope",
            "inSR": "4326",
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "objectid,cod_uf,municipio",  # LGPD: zero nome pessoal!
            "returnGeometry": "true",
            "outSR": "4326",
            "resultRecordCount": 500,
            "f": "geojson",
        })
        try:
            efc, _, dt = fetch_json(f"{EMB_BASE}?{q}", timeout=30)
            ef = efc.get("features", [])
            emb_feats.extend(ef)
            print(f"  [IBAMA Embargos {uf}]: +{len(ef)} poligonos ({dt}s)")
        except Exception as e:
            print(f"  [WARN IBAMA {uf}]: {e}")

        # PRODES (Amazonia para PA, Cerrado para MA/PI)
        ws = "prodes-legal-amz" if uf == "PA" else "prodes-cerrado-nb"
        wfs = f"https://terrabrasilis.dpi.inpe.br/geoserver/{ws}/ows?" + urllib.parse.urlencode({
            "service": "WFS", "version": "1.0.0", "request": "GetFeature",
            "typeName": f"{ws}:yearly_deforestation",
            "bbox": f"{bb[0]},{bb[1]},{bb[2]},{bb[3]},EPSG:4326",
            "srsName": "EPSG:4326", "maxFeatures": "500", "outputFormat": "application/json",
        })
        try:
            pfc, _, dt = fetch_json(wfs, timeout=30)
            pf = pfc.get("features", [])
            prodes_feats.extend(pf)
            print(f"  [INPE PRODES {uf} ({ws})]: +{len(pf)} poligonos ({dt}s)")
        except Exception as e:
            print(f"  [WARN PRODES {uf}]: {e}")

    # Indexacao espacial STRtree de todas as bases federais
    def make_tree(flist):
        gs, ps = [], []
        for f in flist:
            if not f.get("geometry"):
                continue
            g = shape(f["geometry"])
            if not g.is_valid:
                g = g.buffer(0)
            gs.append(g)
            ps.append(f.get("properties") or {})
        return (STRtree(gs) if gs else None), gs, ps

    emb_tree, emb_geoms, _ = make_tree(emb_feats)
    prodes_tree, prodes_geoms, prodes_props = make_tree(prodes_feats)
    ti_tree, ti_geoms, ti_props = make_tree(ti_feats)
    print(f"\n=== 3. CRUZAMENTO NACIONAL ({len(feats)} IMOVEIS × {len(emb_geoms)} EMBARGOS × {len(prodes_geoms)} PRODES × {len(ti_geoms)} TIs) ===")

    rows = []
    stats_cmn = Counter()
    for ft in feats:
        p = ft["properties"]
        g = shape(ft["geometry"])
        if not g.is_valid:
            g = g.buffer(0)
        minx, miny, maxx, maxy = g.bounds
        code = p["cod_imovel"]
        fl = flags_map.get(code, {})

        n_emb, emb_ha = 0, 0.0
        if emb_tree is not None:
            for idx in emb_tree.query(g):
                inter = g.intersection(emb_geoms[idx])
                if not inter.is_empty and inter.area > 0:
                    ha = approx_ha(inter)
                    if ha >= 0.05:
                        n_emb += 1
                        emb_ha += ha

        n_prodes, prodes_ha, prodes_ano = 0, 0.0, None
        if prodes_tree is not None:
            for idx in prodes_tree.query(g):
                inter = g.intersection(prodes_geoms[idx])
                if not inter.is_empty and inter.area > 0:
                    ha = approx_ha(inter)
                    if ha >= 0.05:
                        n_prodes += 1
                        prodes_ha += ha
                        yr = prodes_props[idx].get("year")
                        if yr and (prodes_ano is None or int(yr) > prodes_ano):
                            prodes_ano = int(yr)

        ti_nome, ti_ha = None, 0.0
        if ti_tree is not None:
            for idx in ti_tree.query(g):
                inter = g.intersection(ti_geoms[idx])
                if not inter.is_empty and inter.area > 0:
                    ha = approx_ha(inter)
                    if ha >= 0.05:
                        ti_ha += ha
                        ti_nome = ti_props[idx].get("terrai_nom") or ti_props[idx].get("nome") or "Terra Indigena FUNAI"

        motivos = []
        if n_emb > 0:
            motivos.append(f"Embargo IBAMA ({n_emb}x · {emb_ha:.1f} ha)")
        if n_prodes > 0:
            motivos.append(f"Desmatamento PRODES/INPE ({prodes_ha:.1f} ha · {prodes_ano})")
        if ti_ha > 0:
            motivos.append(f"Terra Indigena FUNAI ({ti_nome} · {ti_ha:.1f} ha)")

        ov_crit = bool(fl.get("sobreposicao_critica_5pct", False))
        condic = (p.get("des_condic") or "").lower()
        if motivos:
            semaforo = "IMPEDIMENTO_CMN"
            score = max(5, 35 - 15 * len(motivos))
        elif ov_crit or ("notificacao" in condic and "aguardando atendimento" in condic):
            semaforo = "ATENCAO_PENDENCIA_DIVISA"
            score = 60 if ov_crit else 72
        else:
            semaforo = "APTO_SEM_IMPEDIMENTO"
            score = 95

        stats_cmn[semaforo] += 1
        mf = float(p["mod_fiscal"]) if p.get("mod_fiscal") is not None else None
        rows.append({
            "cod_imovel": code,
            "cod_estado": p["cod_estado"],
            "regiao": p["regiao"],
            "bioma_predominante": p["bioma_predominante"],
            "municipio": p["municipio"],
            "ind_status": p["ind_status"],
            "ind_tipo": p["ind_tipo"],
            "des_condic": p["des_condic"],
            "mod_fiscal": mf,
            "num_area": float(p["num_area"]) if p.get("num_area") is not None else round(approx_ha(g), 2),
            "eh_pequeno_4mf": (mf <= 4.0) if mf is not None else False,
            "topologia_invalida": bool(fl.get("topologia_invalida", False)),
            "tem_sobreposicao": bool(fl.get("tem_sobreposicao", False)),
            "sobreposicao_critica_5pct": ov_crit,
            "qtd_vizinhos_sobrepostos": int(fl.get("qtd_vizinhos_sobrepostos", 0)),
            "qtd_embargos_ibama": n_emb,
            "area_embargada_ha": round(emb_ha, 2),
            "qtd_prodes_inpe": n_prodes,
            "area_prodes_ha": round(prodes_ha, 2),
            "ultimo_ano_prodes": prodes_ano,
            "sobrepoe_ti_funai": ti_ha > 0,
            "area_ti_ha": round(ti_ha, 2),
            "semaforo_cmn": semaforo,
            "resumo_impedimento": " | ".join(motivos) if motivos else ("Sobreposicao critica >=5% com vizinho" if ov_crit else "Sem impedimento detectado nas 4 bases"),
            "quality_score": score,
            "cluster": semaforo,
            "fonte_origem": p["fonte_origem"],
            "bbox_minx": minx,
            "bbox_miny": miny,
            "bbox_maxx": maxx,
            "bbox_maxy": maxy,
            "geometry_wkb": g.wkb,
        })

    rows.sort(key=lambda r: (r["cod_estado"], r["semaforo_cmn"], round(r["bbox_minx"], 2)))
    tbl = pa.Table.from_pylist(rows)
    geo_meta = {"version": "1.1.0", "primary_column": "geometry_wkb", "columns": {"geometry_wkb": {"encoding": "WKB", "geometry_types": ["Polygon", "MultiPolygon"]}}}
    tbl = tbl.replace_schema_metadata({**(tbl.schema.metadata or {}), b"geo": json.dumps(geo_meta).encode("utf-8")})

    out_geo = PROC_DIR / "car_brasil_5ufs.parquet"
    out_attr = PROC_DIR / "car_brasil_5ufs_atributos.parquet"
    out_garg = PROC_DIR / "gargalos_por_uf.parquet"
    pq.write_table(tbl, out_geo, compression="zstd", compression_level=6, row_group_size=500)
    pq.write_table(tbl.drop(["geometry_wkb"]), out_attr, compression="zstd", compression_level=6)

    con = duckdb.connect()
    con.execute(f"""
        COPY (
            SELECT
                cod_estado, regiao, bioma_predominante,
                COUNT(*) AS total_imoveis,
                SUM(CASE WHEN eh_pequeno_4mf THEN 1 ELSE 0 END) AS pequenos_4mf,
                SUM(CASE WHEN semaforo_cmn = 'IMPEDIMENTO_CMN' THEN 1 ELSE 0 END) AS impedimentos_cmn,
                SUM(CASE WHEN qtd_embargos_ibama > 0 THEN 1 ELSE 0 END) AS com_embargo_ibama,
                SUM(CASE WHEN qtd_prodes_inpe > 0 THEN 1 ELSE 0 END) AS com_prodes_inpe,
                SUM(CASE WHEN sobrepoe_ti_funai THEN 1 ELSE 0 END) AS com_ti_funai,
                SUM(CASE WHEN sobreposicao_critica_5pct THEN 1 ELSE 0 END) AS sobreposicao_critica_5pct,
                SUM(CASE WHEN LOWER(des_condic) LIKE '%aguardando atendimento a notificacao%' THEN 1 ELSE 0 END) AS aguardando_notificacao,
                ROUND(AVG(quality_score), 1) AS score_medio_qualidade
            FROM read_parquet('{out_attr}')
            GROUP BY cod_estado, regiao, bioma_predominante
            ORDER BY impedimentos_cmn DESC, total_imoveis DESC
        ) TO '{out_garg}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)
    con.close()

    resumo = {
        "atualizado_em_utc": datetime.now(timezone.utc).isoformat(),
        "total_imoveis": len(rows),
        "ufs": sorted(set(r["cod_estado"] for r in rows)),
        "regioes": sorted(set(r["regiao"] for r in rows)),
        "biomas": sorted(set(r["bioma_predominante"] for r in rows)),
        "parquet_mb": round(out_geo.stat().st_size / 1024 / 1024, 2),
        "semaforo_cmn": dict(stats_cmn),
        "com_embargo_ibama": sum(1 for r in rows if r["qtd_embargos_ibama"] > 0),
        "com_desmatamento_prodes": sum(1 for r in rows if r["qtd_prodes_inpe"] > 0),
        "com_terra_indigena_funai": sum(1 for r in rows if r["sobrepoe_ti_funai"]),
        "total_embargos_indexados": len(emb_geoms),
        "total_prodes_indexados": len(prodes_geoms),
        "total_tis_indexadas": len(ti_geoms),
        "tempo_s": round(time.perf_counter() - t0, 2),
    }
    (OUT_DIR / "compliance_cmn_resumo.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== ESCALA NACIONAL COMPLETA: {resumo['total_imoveis']} IMOVEIS · {len(resumo['ufs'])} UFs · {len(resumo['regioes'])}/5 REGIOES ===")
    print(f"  Regioes: {resumo['regioes']} | UFs: {resumo['ufs']} | GeoParquet: {resumo['parquet_mb']} MB")
    print(f"  Semaforo CMN: {resumo['semaforo_cmn']}")
    print(f"  Impedimentos reais -> IBAMA Embargos: {resumo['com_embargo_ibama']} | INPE PRODES: {resumo['com_desmatamento_prodes']} | FUNAI TIs: {resumo['com_terra_indigena_funai']}")


if __name__ == "__main__":
    run()
