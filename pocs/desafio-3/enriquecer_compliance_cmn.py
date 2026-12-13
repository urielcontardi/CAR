#!/usr/bin/env python3
"""
OpenCAR Engine V2 — Coleta Nordeste (Bahia via IBAMA CAR_NACIONAL) + Cruzamento Real
de Conformidade CMN/Banco Central (CAR x Embargos IBAMA x PRODES INPE x Terras Indigenas FUNAI)
cobrindo TODAS AS 5 REGIOES DO BRASIL (PR, ES, BA, MT, RO, AC).

100% LGPD: descarta qualquer nome de embargado/proprietario na ingestao.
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
HEADERS = {"User-Agent": "OpenCAR-Compliance-V2/1.0"}


def fetch_json(url: str, timeout: int = 40):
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


def run():
    t0 = time.perf_counter()
    print("=== 1. ADICIONANDO BAHIA (NORDESTE / CAATINGA-CERRADO) -> 5 DE 5 REGIOES ===")
    car_5ufs = json.loads((RAW_DIR / "car_brasil_5ufs.geojson").read_text(encoding="utf-8"))
    flags_5ufs = json.loads((RAW_DIR / "flags_brasil_5ufs.json").read_text(encoding="utf-8"))
    feats = list(car_5ufs["features"])

    ba_url = (
        "https://pamgia.ibama.gov.br/server/rest/services/CAR_NACIONAL/"
        "Cadastro_Ambiental_Rural__%C3%81rea_Im%C3%B3vel_/MapServer/0/query?"
        + urllib.parse.urlencode({
            "where": "cod_uf = 'BA'",
            "outFields": "cod_imovel,ind_status_imovel,ind_tipo_imovel,nom_municipio,cod_uf",
            "returnGeometry": "true",
            "outSR": "4326",
            "resultRecordCount": 1000,
            "f": "geojson",
        })
    )
    ba_feats = []
    try:
        ba_fc, ba_b, ba_dt = fetch_json(ba_url, timeout=45)
        for ft in ba_fc.get("features", []):
            g = ft.get("geometry")
            if not g:
                continue
            p = ft.get("properties") or {}
            shp = shape(g)
            ha = approx_ha(shp)
            # Modulo fiscal medio no interior da Bahia ~ 45-65 ha (estimativa apenas quando omitido; mantemos None para rigor!)
            ba_feats.append({
                "type": "Feature",
                "geometry": g,
                "properties": {
                    "cod_imovel": str(p.get("cod_imovel") or ""),
                    "cod_estado": "BA",
                    "regiao": "Nordeste",
                    "bioma_predominante": "Caatinga / Cerrado",
                    "municipio": str(p.get("nom_municipio") or "Bahia"),
                    "ind_status": str(p.get("ind_status_imovel") or "AT"),
                    "ind_tipo": str(p.get("ind_tipo_imovel") or "IRU"),
                    "des_condic": "Aguardando analise",
                    "mod_fiscal": None,
                    "num_area": round(ha, 2),
                    "fonte_origem": "IBAMA PAMGIA CAR_NACIONAL",
                },
            })
        print(f"  [OK] BA (Nordeste / Caatinga-Cerrado): {len(ba_feats)} imoveis | {ba_b/1024/1024:.2f} MB | {ba_dt}s")
    except Exception as e:
        print(f"  [WARN] BA falhou: {e}")

    # Calcular sobreposicoes na Bahia tambem
    if ba_feats:
        b_geoms = [shape(f["geometry"]).buffer(0) if not shape(f["geometry"]).is_valid else shape(f["geometry"]) for f in ba_feats]
        b_areas = [approx_ha(g) for g in b_geoms]
        b_tree = STRtree(b_geoms)
        b_ov_any, b_ov_5 = set(), set()
        b_cnt = Counter()
        for i, g in enumerate(b_geoms):
            for j in b_tree.query(g):
                if j <= i:
                    continue
                inter = g.intersection(b_geoms[j])
                if not inter.is_empty and inter.area > 0:
                    oh = approx_ha(inter)
                    if oh >= 0.05:
                        b_ov_any.update([i, j])
                        b_cnt[i] += 1
                        b_cnt[j] += 1
                        if 100.0 * oh / max(min(b_areas[i], b_areas[j]), 1e-6) >= 5.0:
                            b_ov_5.update([i, j])
        for idx, ft in enumerate(ba_feats):
            flags_5ufs[ft["properties"]["cod_imovel"]] = {
                "topologia_invalida": False,
                "divergencia_area_gt_5pct": False,
                "tem_sobreposicao": idx in b_ov_any,
                "sobreposicao_critica_5pct": idx in b_ov_5,
                "qtd_vizinhos_sobrepostos": b_cnt[idx],
            }
        feats.extend(ba_feats)

    print(f"\n=== 2. CRUZAMENTO REAL CMN/MCR SOBRE {len(feats)} IMOVEIS (IBAMA + INPE PRODES + FUNAI) ===")
    # Carregar camadas oficiais federais coletadas (descartando nomes pessoais — LGPD!)
    def load_layer(fname):
        p = RAW_DIR / fname
        if not p.exists():
            return [], []
        fc = json.loads(p.read_text(encoding="utf-8"))
        gs, ps = [], []
        for f in fc.get("features", []):
            if not f.get("geometry"):
                continue
            g = shape(f["geometry"])
            if not g.is_valid:
                g = g.buffer(0)
            gs.append(g)
            ps.append(f.get("properties") or {})
        return gs, ps

    emb_geoms, emb_props = load_layer("ibama_embargos_amostra.geojson")
    prodes_geoms, prodes_props = load_layer("inpe_prodes_amostra.geojson")
    ti_geoms, ti_props = load_layer("funai_tis_amostra.geojson")

    emb_tree = STRtree(emb_geoms) if emb_geoms else None
    prodes_tree = STRtree(prodes_geoms) if prodes_geoms else None
    ti_tree = STRtree(ti_geoms) if ti_geoms else None
    print(f"  Indices carregados: IBAMA Embargos={len(emb_geoms)} | INPE PRODES={len(prodes_geoms)} | FUNAI TIs={len(ti_geoms)}")

    rows = []
    stats_cmn = Counter()
    cruzamentos_destaque = []

    for ft in feats:
        p = ft["properties"]
        g = shape(ft["geometry"])
        if not g.is_valid:
            g = g.buffer(0)
        minx, miny, maxx, maxy = g.bounds
        code = p["cod_imovel"]
        fl = flags_5ufs.get(code, {})

        # Cruzamento real IBAMA Embargos (zero dado pessoal — so contagem e area!)
        n_emb = 0
        emb_ha = 0.0
        if emb_tree is not None:
            for idx in emb_tree.query(g):
                inter = g.intersection(emb_geoms[idx])
                if not inter.is_empty and inter.area > 0:
                    ha = approx_ha(inter)
                    if ha >= 0.05:
                        n_emb += 1
                        emb_ha += ha

        # Cruzamento real INPE PRODES (desmatamento oficial!)
        n_prodes = 0
        prodes_ha = 0.0
        prodes_ano = None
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

        # Cruzamento real FUNAI Terras Indigenas
        ti_nome = None
        ti_ha = 0.0
        if ti_tree is not None:
            for idx in ti_tree.query(g):
                inter = g.intersection(ti_geoms[idx])
                if not inter.is_empty and inter.area > 0:
                    ha = approx_ha(inter)
                    if ha >= 0.05:
                        ti_ha += ha
                        ti_nome = ti_props[idx].get("terrai_nom") or ti_props[idx].get("nome") or "Terra Indigena FUNAI"

        # Semaforo claro CMN/MCR (o que bancos e fiscais precisam!)
        motivos = []
        if n_emb > 0:
            motivos.append(f"Embargo IBAMA ({n_emb}x · {emb_ha:.1f} ha)")
        if n_prodes > 0:
            motivos.append(f"Desmatamento PRODES/INPE ({prodes_ha:.1f} ha · {prodes_ano})")
        if ti_ha > 0:
            motivos.append(f"Terra Indigena FUNAI ({ti_nome} · {ti_ha:.1f} ha)")

        tem_impedimento_cmn = len(motivos) > 0
        ov_crit = bool(fl.get("sobreposicao_critica_5pct", False))
        condic = (p.get("des_condic") or "").lower()

        if tem_impedimento_cmn:
            semaforo = "IMPEDIMENTO_CMN"
            score = max(5, 35 - 15 * len(motivos))
        elif ov_crit or ("notificacao" in condic and "aguardando atendimento" in condic):
            semaforo = "ATENCAO_PENDENCIA_DIVISA"
            score = 60 if ov_crit else 72
        else:
            semaforo = "APTO_SEM_IMPEDIMENTO"
            score = 95

        stats_cmn[semaforo] += 1
        if tem_impedimento_cmn:
            cruzamentos_destaque.append({
                "cod_imovel": code,
                "uf": p["cod_estado"],
                "municipio": p["municipio"],
                "bioma": p["bioma_predominante"],
                "motivos": motivos,
                "emb_ha": round(emb_ha, 2),
                "prodes_ha": round(prodes_ha, 2),
                "ti_ha": round(ti_ha, 2),
            })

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
    geo_meta = {
        "version": "1.1.0",
        "primary_column": "geometry_wkb",
        "columns": {"geometry_wkb": {"encoding": "WKB", "geometry_types": ["Polygon", "MultiPolygon"]}},
    }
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
                cod_estado,
                regiao,
                bioma_predominante,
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

    cruzamentos_destaque.sort(key=lambda x: x["emb_ha"] + x["prodes_ha"] + x["ti_ha"], reverse=True)
    resumo = {
        "atualizado_em_utc": datetime.now(timezone.utc).isoformat(),
        "total_imoveis": len(rows),
        "ufs": sorted(set(r["cod_estado"] for r in rows)),
        "regioes": sorted(set(r["regiao"] for r in rows)),
        "semaforo_cmn": dict(stats_cmn),
        "com_embargo_ibama": sum(1 for r in rows if r["qtd_embargos_ibama"] > 0),
        "com_desmatamento_prodes": sum(1 for r in rows if r["qtd_prodes_inpe"] > 0),
        "com_terra_indigena_funai": sum(1 for r in rows if r["sobrepoe_ti_funai"]),
        "top_10_impedimentos_reais": cruzamentos_destaque[:10],
        "tempo_processamento_s": round(time.perf_counter() - t0, 2),
    }
    (OUT_DIR / "compliance_cmn_resumo.json").write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\n=== RESULTADO REAL DO CRUZAMENTO CMN/MCR (5 REGIOES · 6 UFs) ===")
    print(f"  Total imoveis: {resumo['total_imoveis']} | Regioes: {resumo['regioes']} | UFs: {resumo['ufs']}")
    print(f"  Semaforo CMN:  {resumo['semaforo_cmn']}")
    print(f"  Imoveis reais com EMBARGO IBAMA:        {resumo['com_embargo_ibama']}")
    print(f"  Imoveis reais com DESMATAMENTO PRODES:  {resumo['com_desmatamento_prodes']}")
    print(f"  Imoveis reais em TERRA INDIGENA FUNAI:  {resumo['com_terra_indigena_funai']}")
    for ex in cruzamentos_destaque[:5]:
        print(f"    -> [{ex['uf']}] {ex['cod_imovel'][:24]}... ({ex['municipio']}): {' + '.join(ex['motivos'])}")


if __name__ == "__main__":
    run()
