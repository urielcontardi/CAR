#!/usr/bin/env python3
"""
OpenCAR Engine — API Aberta de Alta Performance para o CAR (Desafio 3 - InovaCAR).

Padroes implementados:
- OGC API - Features (Parte 1: Core) -> interoperavel com QGIS, ArcGIS, Python e bancos (CMN/MCR)
- Cloud-Native Geospatial (GeoParquet + DuckDB com predicate pushdown)
- LGPD-by-design: zero dados pessoais (sem CPF/CNPJ/nome do proprietario)
- Filtros granulares pre-download + Classificacao/Clusterizacao + Dashboard de Gargalos (MGI/SFB)
"""
import io
import json
import time
from pathlib import Path
from typing import Optional

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from shapely import wkb
from shapely.geometry import mapping

BASE_DIR = Path(__file__).resolve().parent
PROC_DIR = BASE_DIR / "data" / "processed"
PARQUET_GEO = PROC_DIR / "car_pr_5munis.parquet"
PARQUET_ATTR = PROC_DIR / "car_pr_5munis_atributos.parquet"
PARQUET_GARGALOS = PROC_DIR / "gargalos_municipios.parquet"
AUDITORIA_JSON = BASE_DIR / "data" / "auditoria_evidencias.json"
BENCHMARK_JSON = BASE_DIR / "data" / "benchmark_resultados.json"
WEB_INDEX = BASE_DIR / "web" / "index.html"

app = FastAPI(
    title="OpenCAR Engine — API Interoperavel do CAR (InovaCAR Desafio 3)",
    description=(
        "Acesso granular, interoperavel (OGC API - Features) e de alta performance "
        "ao acervo publico do CAR via GeoParquet + DuckDB, eliminando downloads completos "
        "e sobrecarga no SICAR. 100% codigo aberto e conforme LGPD."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _ensure_data():
    if not PARQUET_GEO.exists():
        raise HTTPException(
            status_code=503,
            detail="Base processada nao encontrada. Execute coleta_e_auditoria.py e etl.py.",
        )


def _build_where(
    municipio: Optional[str],
    ind_status: Optional[str],
    condicao_contem: Optional[str],
    max_mod_fiscal: Optional[float],
    cluster: Optional[str],
    apenas_sobreposicao: Optional[bool],
    min_score: Optional[int],
    bbox: Optional[str],
) -> tuple[str, list]:
    clauses = []
    params = []
    if municipio:
        clauses.append("LOWER(municipio) = LOWER(?)")
        params.append(municipio)
    if ind_status:
        clauses.append("UPPER(ind_status) = UPPER(?)")
        params.append(ind_status)
    if condicao_contem:
        clauses.append("LOWER(des_condic) LIKE LOWER(?)")
        params.append(f"%{condicao_contem}%")
    if max_mod_fiscal is not None:
        clauses.append("mod_fiscal <= ?")
        params.append(max_mod_fiscal)
    if cluster:
        clauses.append("UPPER(cluster) = UPPER(?)")
        params.append(cluster)
    if apenas_sobreposicao is True:
        clauses.append("tem_sobreposicao = TRUE")
    elif apenas_sobreposicao is False:
        clauses.append("tem_sobreposicao = FALSE")
    if min_score is not None:
        clauses.append("quality_score >= ?")
        params.append(min_score)
    if bbox:
        try:
            minx, miny, maxx, maxy = [float(x.strip()) for x in bbox.split(",")]
        except Exception as exc:
            raise HTTPException(status_code=400, detail="bbox deve ser minx,miny,maxx,maxy") from exc
        clauses.append("bbox_maxx >= ? AND bbox_minx <= ? AND bbox_maxy >= ? AND bbox_miny <= ?")
        params.extend([minx, maxx, miny, maxy])

    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    return where_sql, params


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def root_ui():
    if WEB_INDEX.exists():
        return HTMLResponse(WEB_INDEX.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>OpenCAR Engine</h1><p>Acesse <a href='/docs'>/docs</a> ou <a href='/ogc'>/ogc</a>.</p>")


# -------------------- OGC API - Features Core --------------------


@app.get("/ogc", tags=["OGC API - Features"])
def ogc_landing():
    return {
        "title": "OpenCAR Engine — OGC API Features",
        "description": "Acesso padronizado e de alta performance aos perimetros publicos do CAR (sem dados pessoais - LGPD).",
        "links": [
            {"href": "/ogc", "rel": "self", "type": "application/json"},
            {"href": "/ogc/conformance", "rel": "conformance", "type": "application/json"},
            {"href": "/ogc/collections", "rel": "data", "type": "application/json"},
            {"href": "/docs", "rel": "service-doc", "type": "text/html"},
        ],
    }


@app.get("/ogc/conformance", tags=["OGC API - Features"])
def ogc_conformance():
    return {
        "conformsTo": [
            "http://www.opengis.net/spec/ogcapi-features-1/1.0/conf/core",
            "http://www.opengis.net/spec/ogcapi-features-1/1.0/conf/oas30",
            "http://www.opengis.net/spec/ogcapi-features-1/1.0/conf/geojson",
        ]
    }


@app.get("/ogc/collections", tags=["OGC API - Features"])
def ogc_collections():
    _ensure_data()
    con = duckdb.connect()
    stats = con.execute(
        f"SELECT COUNT(*), MIN(bbox_minx), MIN(bbox_miny), MAX(bbox_maxx), MAX(bbox_maxy) FROM read_parquet('{PARQUET_ATTR}')"
    ).fetchone()
    con.close()
    return {
        "collections": [
            {
                "id": "imoveis",
                "title": "Imoveis Rurais CAR (PR — Amostra Real 5 Municipios)",
                "description": "Perimetros declaratorios publicos do CAR enriquecidos com score de qualidade, clusterizacao e flags de sobreposicao.",
                "itemCount": stats[0],
                "extent": {"spatial": {"bbox": [[stats[1], stats[2], stats[3], stats[4]]]}},
                "links": [
                    {"href": "/ogc/collections/imoveis/items", "rel": "items", "type": "application/geo+json"}
                ],
            }
        ]
    }


@app.get("/ogc/collections/imoveis/items", tags=["OGC API - Features"])
def ogc_items(
    municipio: Optional[str] = Query(None, description="Ex.: Cornelio Procopio, Bandeirantes, Urai"),
    ind_status: Optional[str] = Query(None, description="AT, PE, SU, CA"),
    condicao_contem: Optional[str] = Query(None, description="Filtro textual em des_condic (ex.: notificacao, conformidade)"),
    max_mod_fiscal: Optional[float] = Query(None, description="Ex.: 4 para agricultura familiar (<= 4 MF)"),
    cluster: Optional[str] = Query(None, description="Ex.: PEQUENO_NOTIFICADO_PRIORITARIO, CONFLITO_DIVISA_SOBREPOSICAO"),
    apenas_sobreposicao: Optional[bool] = Query(None, description="Filtrar apenas imoveis com sobreposicao detectada"),
    min_score: Optional[int] = Query(None, ge=0, le=100, description="Score minimo de qualidade (0-100)"),
    bbox: Optional[str] = Query(None, description="Recorte espacial: minx,miny,maxx,maxy (EPSG:4326)"),
    include_geometry: bool = Query(True, description="Desativar para consultas analiticas ultra-leves"),
    f: str = Query("geojson", pattern="^(geojson|csv|parquet)$", description="Formato de exportacao pre-filtrada"),
    limit: int = Query(100, ge=1, le=5000),
    offset: int = Query(0, ge=0),
):
    _ensure_data()
    t0 = time.perf_counter()
    where_sql, params = _build_where(
        municipio, ind_status, condicao_contem, max_mod_fiscal, cluster, apenas_sobreposicao, min_score, bbox
    )

    source = PARQUET_GEO if (include_geometry or f == "parquet") else PARQUET_ATTR
    cols = (
        "cod_imovel, municipio, cod_estado, ind_status, ind_tipo, des_condic, "
        "mod_fiscal, num_area, eh_pequeno_4mf, topologia_invalida, "
        "divergencia_area_gt_5pct, tem_sobreposicao, qtd_vizinhos_sobrepostos, "
        "quality_score, cluster"
    )
    if include_geometry or f == "parquet":
        cols += ", geometry_wkb"

    con = duckdb.connect()
    total_matched = con.execute(f"SELECT COUNT(*) FROM read_parquet('{PARQUET_ATTR}') {where_sql}", params).fetchone()[0]
    sql = f"SELECT {cols} FROM read_parquet('{source}') {where_sql} LIMIT ? OFFSET ?"
    cur = con.execute(sql, params + [limit, offset])
    col_names = [d[0] for d in cur.description]
    rows = cur.fetchall()
    con.close()

    if f == "parquet":
        dict_rows = [dict(zip(col_names, r)) for r in rows]
        tbl = pa.Table.from_pylist(dict_rows) if dict_rows else pa.table({})
        buf = io.BytesIO()
        pq.write_table(tbl, buf, compression="zstd")
        return Response(
            content=buf.getvalue(),
            media_type="application/vnd.apache.parquet",
            headers={
                "Content-Disposition": "attachment; filename=car_recorte.parquet",
                "X-Query-Time-Ms": str(round((time.perf_counter() - t0) * 1000, 2)),
                "X-Total-Matched": str(total_matched),
            },
        )

    if f == "csv":
        out_cols = [c for c in col_names if c != "geometry_wkb"]
        lines = [",".join(out_cols)]
        for r in rows:
            d = dict(zip(col_names, r))
            vals = ['"' + str(d[c]).replace('"', '""') + '"' for c in out_cols]
            lines.append(",".join(vals))
        return Response(
            content="\n".join(lines).encode("utf-8"),
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": "attachment; filename=car_recorte.csv",
                "X-Query-Time-Ms": str(round((time.perf_counter() - t0) * 1000, 2)),
                "X-Total-Matched": str(total_matched),
            },
        )

    features = []
    for r in rows:
        d = dict(zip(col_names, r))
        geom_bytes = d.pop("geometry_wkb", None)
        geom_json = mapping(wkb.loads(bytes(geom_bytes))) if (include_geometry and geom_bytes) else None
        features.append({"type": "Feature", "id": d["cod_imovel"], "properties": d, "geometry": geom_json})

    dt_ms = round((time.perf_counter() - t0) * 1000, 2)
    payload = {
        "type": "FeatureCollection",
        "numberMatched": total_matched,
        "numberReturned": len(features),
        "queryTimeMs": dt_ms,
        "features": features,
    }
    return JSONResponse(
        content=payload,
        media_type="application/geo+json",
        headers={"X-Query-Time-Ms": str(dt_ms), "X-Total-Matched": str(total_matched)},
    )


# -------------------- Analytics, Qualificacao & Gargalos MGI/SFB --------------------


@app.get("/v1/gargalos", tags=["Dashboard Gerencial MGI/SFB"])
def get_gargalos():
    _ensure_data()
    t0 = time.perf_counter()
    con = duckdb.connect()
    cur = con.execute(f"SELECT * FROM read_parquet('{PARQUET_GARGALOS}')")
    cols = [d[0] for d in cur.description]
    items = [dict(zip(cols, r)) for r in cur.fetchall()]
    con.close()
    return {
        "queryTimeMs": round((time.perf_counter() - t0) * 1000, 2),
        "municipios": items,
    }


@app.get("/v1/qualidade/clusters", tags=["Qualificacao e Clusterizacao"])
def get_clusters(municipio: Optional[str] = None):
    _ensure_data()
    t0 = time.perf_counter()
    con = duckdb.connect()
    where = "WHERE LOWER(municipio) = LOWER(?)" if municipio else ""
    params = [municipio] if municipio else []
    cur = con.execute(
        f"""
        SELECT
            cluster,
            COUNT(*) AS quantidade,
            ROUND(AVG(quality_score), 1) AS score_medio,
            ROUND(SUM(num_area), 1) AS area_total_ha,
            SUM(CASE WHEN eh_pequeno_4mf THEN 1 ELSE 0 END) AS pequenos_4mf
        FROM read_parquet('{PARQUET_ATTR}')
        {where}
        GROUP BY cluster
        ORDER BY quantidade DESC
        """,
        params,
    )
    cols = [d[0] for d in cur.description]
    clusters = [dict(zip(cols, r)) for r in cur.fetchall()]
    con.close()
    return {"queryTimeMs": round((time.perf_counter() - t0) * 1000, 2), "clusters": clusters}


@app.get("/v1/evidencias", tags=["Provas & Benchmark"])
def get_evidencias():
    out = {}
    if AUDITORIA_JSON.exists():
        out["auditoria"] = json.loads(AUDITORIA_JSON.read_text(encoding="utf-8"))
    if BENCHMARK_JSON.exists():
        out["benchmark"] = json.loads(BENCHMARK_JSON.read_text(encoding="utf-8"))
    return out
