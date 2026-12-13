#!/usr/bin/env python3
"""
OpenCAR Engine — Pipeline ETL Cloud-Native Multi-Estado (5 UFs / 4 Regioes / 3 Biomas).
Converte a base nacional harmonizada (8.463 imoveis reais: PR, ES, AC, MT, RO) em
GeoParquet ordenado espacialmente (ZSTD) + score de qualidade + clusters + gargalos por UF/municipio.
"""
import json
import time
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from shapely.geometry import shape

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROC_DIR = BASE_DIR / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def classify_imovel(props: dict, flags: dict) -> tuple[int, str]:
    score = 100
    if flags.get("topologia_invalida"):
        score -= 35
    if flags.get("divergencia_area_gt_5pct"):
        score -= 20
    qtd_ov = int(flags.get("qtd_vizinhos_sobrepostos", 0))
    if flags.get("sobreposicao_critica_5pct"):
        score -= min(45, 25 + 5 * qtd_ov)
    elif qtd_ov > 0:
        score -= min(25, 10 + 3 * qtd_ov)
    condic = (props.get("des_condic") or "").lower()
    if "notificacao" in condic and "aguardando atendimento" in condic:
        score -= 15
    if props.get("ind_status") in ("PE", "SU", "CA"):
        score -= 25
    score = max(0, score)

    mf = float(props["mod_fiscal"]) if props.get("mod_fiscal") is not None else 999.0
    if flags.get("topologia_invalida") or flags.get("divergencia_area_gt_5pct"):
        cluster = "ANOMALIA_GEOMETRICA"
    elif "aguardando atendimento a notificacao" in condic and mf <= 4.0:
        cluster = "PEQUENO_NOTIFICADO_PRIORITARIO"
    elif flags.get("sobreposicao_critica_5pct"):
        cluster = "CONFLITO_DIVISA_CRITICO_5PCT"
    elif qtd_ov > 0:
        cluster = "SOBREPOSICAO_BORDA_AJUSTE"
    elif "aguardando regularizacao ambiental" in condic:
        cluster = "PASSIVO_PRA"
    elif "em conformidade" in condic:
        cluster = "CONFORME_LIMPO"
    else:
        cluster = "FILA_ANALISE"
    return score, cluster


def build_geoparquet():
    raw_path = RAW_DIR / "car_brasil_5ufs.geojson"
    flags_path = RAW_DIR / "flags_brasil_5ufs.json"
    if not raw_path.exists():
        raise FileNotFoundError(f"Execute coleta_multi_estado.py primeiro: {raw_path}")

    t0 = time.perf_counter()
    fc = json.loads(raw_path.read_text(encoding="utf-8"))
    flags_map = json.loads(flags_path.read_text(encoding="utf-8")) if flags_path.exists() else {}

    rows = []
    for ft in fc["features"]:
        p = ft["properties"]
        g = shape(ft["geometry"])
        minx, miny, maxx, maxy = g.bounds
        code = p["cod_imovel"]
        fl = flags_map.get(code, {})
        score, cluster = classify_imovel(p, fl)
        mf = float(p["mod_fiscal"]) if p.get("mod_fiscal") is not None else None
        rows.append({
            "cod_imovel": code,
            "cod_estado": p.get("cod_estado"),
            "regiao": p.get("regiao"),
            "bioma_predominante": p.get("bioma_predominante"),
            "municipio": p.get("municipio"),
            "ind_status": p.get("ind_status"),
            "ind_tipo": p.get("ind_tipo"),
            "des_condic": p.get("des_condic"),
            "mod_fiscal": mf,
            "num_area": float(p["num_area"]) if p.get("num_area") is not None else None,
            "eh_pequeno_4mf": (mf <= 4.0) if mf is not None else False,
            "topologia_invalida": bool(fl.get("topologia_invalida", False)),
            "divergencia_area_gt_5pct": bool(fl.get("divergencia_area_gt_5pct", False)),
            "tem_sobreposicao": bool(fl.get("tem_sobreposicao", False)),
            "sobreposicao_critica_5pct": bool(fl.get("sobreposicao_critica_5pct", False)),
            "qtd_vizinhos_sobrepostos": int(fl.get("qtd_vizinhos_sobrepostos", 0)),
            "quality_score": score,
            "cluster": cluster,
            "fonte_origem": p.get("fonte_origem"),
            "bbox_minx": minx,
            "bbox_miny": miny,
            "bbox_maxx": maxx,
            "bbox_maxy": maxy,
            "geometry_wkb": g.wkb,
        })

    rows.sort(key=lambda r: (r["cod_estado"] or "", r["municipio"] or "", round(r["bbox_minx"], 2), round(r["bbox_miny"], 2)))

    table = pa.Table.from_pylist(rows)
    geo_meta = {
        "version": "1.1.0",
        "primary_column": "geometry_wkb",
        "columns": {
            "geometry_wkb": {
                "encoding": "WKB",
                "geometry_types": ["Polygon", "MultiPolygon"],
                "crs": {
                    "$schema": "https://proj.org/schemas/v0.7/projjson.schema.json",
                    "type": "GeographicCRS",
                    "name": "WGS 84",
                    "id": {"authority": "EPSG", "code": 4326},
                },
            }
        },
    }
    table = table.replace_schema_metadata({**(table.schema.metadata or {}), b"geo": json.dumps(geo_meta).encode("utf-8")})

    out_parquet = PROC_DIR / "car_brasil_5ufs.parquet"
    pq.write_table(table, out_parquet, compression="zstd", compression_level=6, row_group_size=500)

    out_attr = PROC_DIR / "car_brasil_5ufs_atributos.parquet"
    pq.write_table(table.drop(["geometry_wkb"]), out_attr, compression="zstd", compression_level=6)

    con = duckdb.connect()
    out_gargalos_uf = PROC_DIR / "gargalos_por_uf.parquet"
    con.execute(f"""
        COPY (
            SELECT
                cod_estado,
                regiao,
                bioma_predominante,
                COUNT(*) AS total_imoveis,
                SUM(CASE WHEN eh_pequeno_4mf THEN 1 ELSE 0 END) AS pequenos_4mf,
                SUM(CASE WHEN des_condic = 'Aguardando analise' THEN 1 ELSE 0 END) AS aguardando_analise,
                SUM(CASE WHEN LOWER(des_condic) LIKE '%aguardando atendimento a notificacao%' THEN 1 ELSE 0 END) AS aguardando_notificacao,
                SUM(CASE WHEN LOWER(des_condic) LIKE '%em conformidade%' THEN 1 ELSE 0 END) AS em_conformidade,
                SUM(CASE WHEN sobreposicao_critica_5pct THEN 1 ELSE 0 END) AS sobreposicao_critica_5pct,
                ROUND(AVG(quality_score), 1) AS score_medio_qualidade
            FROM read_parquet('{out_attr}')
            GROUP BY cod_estado, regiao, bioma_predominante
            ORDER BY total_imoveis DESC
        ) TO '{out_gargalos_uf}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)
    con.close()

    dt = round(time.perf_counter() - t0, 2)
    raw_mb = raw_path.stat().st_size / 1024 / 1024
    pq_mb = out_parquet.stat().st_size / 1024 / 1024
    attr_kb = out_attr.stat().st_size / 1024
    red = 100 * (1 - pq_mb / raw_mb)
    print(f"=== ETL NACIONAL (5 UFs / 8.463 IMOVEIS) CONCLUIDO EM {dt}s ===")
    print(f"  GeoJSON bruto 5 UFs: {raw_mb:.2f} MB")
    print(f"  GeoParquet ZSTD:     {pq_mb:.2f} MB (reducao de {red:.1f}%!)")
    print(f"  Atributos only:      {attr_kb:.1f} KB")


if __name__ == "__main__":
    build_geoparquet()
