#!/usr/bin/env python3
"""
OpenCAR Engine — Pipeline ETL Cloud-Native (GeoParquet + DuckDB + Qualificacao + Gargalos).
Converte recortes brutos do CAR em GeoParquet particionado/ordenado espacialmente com
bbox pushdown, score de qualidade topologica, clusterizacao automatica e funil de gargalos.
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
    """
    Score deterministico de qualidade/prontidao (0 a 100) + cluster operacional.
    Sem dado pessoal (100% aderente a LGPD).
    """
    score = 100
    if flags.get("topologia_invalida"):
        score -= 35
    if flags.get("divergencia_area_gt_5pct"):
        score -= 20
    qtd_ov = int(flags.get("qtd_vizinhos_sobrepostos", 0))
    if qtd_ov > 0:
        score -= min(40, 15 + 5 * qtd_ov)
    condic = (props.get("des_condic") or "").lower()
    if "notificacao" in condic and "aguardando atendimento" in condic:
        score -= 15
    if props.get("ind_status") in ("PE", "SU", "CA"):
        score -= 25
    score = max(0, score)

    mf = float(props.get("mod_fiscal") or 999.0)
    if flags.get("topologia_invalida") or flags.get("divergencia_area_gt_5pct"):
        cluster = "ANOMALIA_GEOMETRICA"
    elif "aguardando atendimento a notificacao" in condic and mf <= 4.0:
        cluster = "PEQUENO_NOTIFICADO_PRIORITARIO"
    elif qtd_ov > 0:
        cluster = "CONFLITO_DIVISA_SOBREPOSICAO"
    elif "aguardando regularizacao ambiental" in condic:
        cluster = "PASSIVO_PRA"
    elif "em conformidade" in condic:
        cluster = "CONFORME_LIMPO"
    else:
        cluster = "FILA_ANALISE"
    return score, cluster


def build_geoparquet():
    raw_path = RAW_DIR / "iat_pr_5_municipios.geojson"
    flags_path = RAW_DIR / "flags_qualidade.json"
    if not raw_path.exists():
        raise FileNotFoundError(f"Execute coleta_e_auditoria.py primeiro: {raw_path}")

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
        rows.append({
            "cod_imovel": code,
            "municipio": p.get("municipio"),
            "cod_estado": p.get("cod_estado"),
            "ind_status": p.get("ind_status"),
            "ind_tipo": p.get("ind_tipo"),
            "des_condic": p.get("des_condic"),
            "mod_fiscal": float(p["mod_fiscal"]) if p.get("mod_fiscal") is not None else None,
            "num_area": float(p["num_area"]) if p.get("num_area") is not None else None,
            "eh_pequeno_4mf": (float(p["mod_fiscal"]) <= 4.0) if p.get("mod_fiscal") is not None else False,
            "topologia_invalida": bool(fl.get("topologia_invalida", False)),
            "divergencia_area_gt_5pct": bool(fl.get("divergencia_area_gt_5pct", False)),
            "tem_sobreposicao": bool(fl.get("tem_sobreposicao", False)),
            "qtd_vizinhos_sobrepostos": int(fl.get("qtd_vizinhos_sobrepostos", 0)),
            "quality_score": score,
            "cluster": cluster,
            "bbox_minx": minx,
            "bbox_miny": miny,
            "bbox_maxx": maxx,
            "bbox_maxy": maxy,
            "geometry_wkb": g.wkb,
        })

    # Ordenacao espacial (municipio + faixa geografica) para otimizar row-group pruning no Parquet
    rows.sort(key=lambda r: (r["municipio"] or "", round(r["bbox_minx"], 2), round(r["bbox_miny"], 2)))

    table = pa.Table.from_pylist(rows)
    # Metadado padrao GeoParquet 1.1.0 para compatibilidade direta com QGIS, DuckDB e GeoPandas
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
    existing_meta = table.schema.metadata or {}
    new_meta = {**existing_meta, b"geo": json.dumps(geo_meta).encode("utf-8")}
    table = table.replace_schema_metadata(new_meta)

    out_parquet = PROC_DIR / "car_pr_5munis.parquet"
    pq.write_table(table, out_parquet, compression="zstd", compression_level=6, row_group_size=500)

    # Tabela leve sem geometria para agregacoes e dashboards instantaneos
    table_attr = table.drop(["geometry_wkb"])
    out_attr = PROC_DIR / "car_pr_5munis_atributos.parquet"
    pq.write_table(table_attr, out_attr, compression="zstd", compression_level=6)

    # Tabela agregada de gargalos por municipio (Dashboard MGI/SFB)
    con = duckdb.connect()
    out_gargalos = PROC_DIR / "gargalos_municipios.parquet"
    con.execute(f"""
        COPY (
            SELECT
                municipio,
                COUNT(*) AS total_imoveis,
                SUM(CASE WHEN eh_pequeno_4mf THEN 1 ELSE 0 END) AS pequenos_4mf,
                SUM(CASE WHEN des_condic = 'Aguardando analise' THEN 1 ELSE 0 END) AS aguardando_analise,
                SUM(CASE WHEN des_condic = 'Analisado, aguardando atendimento a notificacao' THEN 1 ELSE 0 END) AS aguardando_notificacao,
                SUM(CASE WHEN des_condic LIKE 'Analisado, aguardando regularizacao%' THEN 1 ELSE 0 END) AS aguardando_pra,
                SUM(CASE WHEN des_condic LIKE 'Analisado, em conformidade%' THEN 1 ELSE 0 END) AS em_conformidade,
                SUM(CASE WHEN tem_sobreposicao THEN 1 ELSE 0 END) AS com_sobreposicao,
                ROUND(AVG(quality_score), 1) AS score_medio_qualidade,
                ROUND(SUM(num_area), 1) AS area_declarada_ha
            FROM read_parquet('{out_attr}')
            GROUP BY municipio
            ORDER BY total_imoveis DESC
        ) TO '{out_gargalos}' (FORMAT PARQUET, COMPRESSION ZSTD);
    """)
    con.close()

    dt = round(time.perf_counter() - t0, 2)
    raw_mb = raw_path.stat().st_size / 1024 / 1024
    pq_mb = out_parquet.stat().st_size / 1024 / 1024
    attr_kb = out_attr.stat().st_size / 1024
    reduction = 100 * (1 - pq_mb / raw_mb)

    print(f"=== ETL CLOUD-NATIVE CONCLUIDO EM {dt}s ===")
    print(f"  GeoJSON bruto:  {raw_mb:.2f} MB")
    print(f"  GeoParquet ZSTD:{pq_mb:.2f} MB  (reducao de {reduction:.1f}% em disco/rede!)")
    print(f"  Atributos only: {attr_kb:.1f} KB")
    print(f"  Saidas: {out_parquet}, {out_attr}, {out_gargalos}")


if __name__ == "__main__":
    build_geoparquet()
