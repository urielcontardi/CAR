#!/usr/bin/env python3
"""
Monitor Continuo de Disponibilidade + Coletor de Snapshots Datados com SHA-256 (InovaCAR D3).

Projetado para rodar diariamente (ou via cron / /schedule) por 14-21 dias antes da submissao:
1) Registra disponibilidade e latencia real de endpoints oficiais (GeoServer SICAR, Consulta Publica,
   IAT-PR, Geobases-ES, SEDAM-RO) em `data/monitoring/uptime_log.jsonl` -> gera prova incontestavel
   de instabilidade do modelo legado para o Pitch.
2) Salva snapshots diarios padronizados (GeoParquet + manifesto SHA-256) de recortes fixos
   (Cornelio Procopio/PR e amostra fixa ES/RO) em `data/snapshots/YYYY-MM-DD/`.
3) Quando existirem >= 2 datas na mesma serie, executa automaticamente `compute_deltas`
   para detectar alteracoes reais ocorridas entre publicacoes oficiais!
"""
import hashlib
import json
import ssl
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from shapely.geometry import shape

from deltas import compute_deltas

BASE_DIR = Path(__file__).resolve().parent
MON_DIR = BASE_DIR / "data" / "monitoring"
SNAP_DIR = BASE_DIR / "data" / "snapshots"
MON_DIR.mkdir(parents=True, exist_ok=True)
SNAP_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
HEADERS = {"User-Agent": "OpenCAR-Uptime-Snapshot-Monitor/1.0"}

UPTIME_ENDPOINTS = [
    ("SICAR_GeoServer_WFS", "https://geoserver.car.gov.br/geoserver/sicar/ows?service=WFS&version=1.0.0&request=GetCapabilities"),
    ("SICAR_Consulta_Publica", "https://consulta.car.gov.br/"),
    ("IAT_PR_ArcGIS_REST", "https://geopr.iat.pr.gov.br/server/rest/services/Geoprocessamento/imoveis_car/MapServer/0?f=json"),
    ("Geobases_ES_WFS", "https://ide.geobases.es.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=geonode:AREA_IMOVEL_1&maxFeatures=1&outputFormat=application/json"),
    ("SEDAM_RO_WFS", "https://geoportal.sedam.ro.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=comrar:vw_car_area_total_imovel_declarada_publico&maxFeatures=1&outputFormat=application/json"),
]

# Recorte fixo deterministico (mesmo municipio completo) para serie historica real comparavel!
SERIES_SNAPSHOTS = [
    (
        "pr_cornelio_procopio",
        "PR",
        "https://geopr.iat.pr.gov.br/server/rest/services/Geoprocessamento/imoveis_car/MapServer/0/query?"
        + urllib.parse.urlencode({
            "where": "municipio = 'Cornelio Procopio'",
            "outFields": "objectid,cod_imovel,mod_fiscal,num_area,ind_status,ind_tipo,des_condic,municipio,cod_estado",
            "returnGeometry": "true",
            "outSR": "4326",
            "f": "geojson",
        }),
    ),
    (
        "es_afonso_claudio",
        "ES",
        "https://ide.geobases.es.gov.br/geoserver/ows?"
        + urllib.parse.urlencode({
            "service": "WFS",
            "version": "1.0.0",
            "request": "GetFeature",
            "typeName": "geonode:AREA_IMOVEL_1",
            "CQL_FILTER": "municipio='Afonso Claudio'",
            "srsName": "EPSG:4326",
            "maxFeatures": "2000",
            "outputFormat": "application/json",
        }),
    ),
]


def probe_uptime() -> list[dict]:
    now = datetime.now(timezone.utc).isoformat()
    entries = []
    for name, url in UPTIME_ENDPOINTS:
        t0 = time.perf_counter()
        rec = {"ts_utc": now, "service": name, "url": url}
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15, context=CTX) as r:
                raw = r.read(65536)
                rec.update({
                    "ok": True,
                    "http_status": r.status,
                    "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                    "sample_bytes": len(raw),
                    "error": None,
                })
        except Exception as e:
            rec.update({
                "ok": False,
                "http_status": getattr(e, "code", None),
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                "sample_bytes": 0,
                "error": f"{type(e).__name__}: {str(e)[:120]}",
            })
        entries.append(rec)

    log_file = MON_DIR / "uptime_log.jsonl"
    with log_file.open("a", encoding="utf-8") as fp:
        for e in entries:
            fp.write(json.dumps(e, ensure_ascii=False) + "\n")
    return entries


def capture_snapshots() -> list[dict]:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    day_dir = SNAP_DIR / today
    day_dir.mkdir(parents=True, exist_ok=True)
    manifests = []

    for series_id, uf, url in SERIES_SNAPSHOTS:
        t0 = time.perf_counter()
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=40, context=CTX) as r:
                raw = r.read()
            sha = hashlib.sha256(raw).hexdigest()
            fc = json.loads(raw.decode("utf-8", "ignore"))
            feats = fc.get("features", [])
            rows = []
            for ft in feats:
                g = ft.get("geometry")
                p = ft.get("properties") or {}
                if not g:
                    continue
                rows.append({
                    "cod_imovel": str(p.get("cod_imovel") or ""),
                    "cod_estado": uf,
                    "municipio": str(p.get("municipio") or p.get("nom_municipio") or ""),
                    "ind_status": str(p.get("ind_status") or p.get("ind_status_imovel") or ""),
                    "des_condic": str(p.get("des_condic") or ""),
                    "mod_fiscal": float(p["mod_fiscal"]) if p.get("mod_fiscal") is not None else None,
                    "num_area": float(p["num_area"]) if p.get("num_area") is not None else None,
                    "geometry_wkb": shape(g).wkb,
                })
            pq_path = day_dir / f"{series_id}.parquet"
            if rows:
                pq.write_table(pa.Table.from_pylist(rows), pq_path, compression="zstd")
            manifest = {
                "series_id": series_id,
                "uf": uf,
                "captured_at_utc": datetime.now(timezone.utc).isoformat(),
                "date": today,
                "url": url,
                "imoveis": len(rows),
                "raw_bytes": len(raw),
                "parquet_bytes": pq_path.stat().st_size if pq_path.exists() else 0,
                "sha256_raw": sha,
                "elapsed_s": round(time.perf_counter() - t0, 2),
            }
            (day_dir / f"{series_id}_manifest.json").write_text(
                json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            manifests.append(manifest)
            print(f"  [SNAP OK] {series_id} ({today}): {len(rows)} imoveis | sha256={sha[:12]}... | {manifest['elapsed_s']}s")
        except Exception as e:
            print(f"  [SNAP ERR] {series_id}: {type(e).__name__}: {str(e)[:120]}")

    # Se ja houver >=2 datas para uma serie, calcular automaticamente o delta real!
    all_dates = sorted(p.name for p in SNAP_DIR.iterdir() if p.is_dir())
    if len(all_dates) >= 2:
        d_prev, d_curr = all_dates[-2], all_dates[-1]
        for series_id, _, _ in SERIES_SNAPSHOTS:
            p1 = SNAP_DIR / d_prev / f"{series_id}.parquet"
            p2 = SNAP_DIR / d_curr / f"{series_id}.parquet"
            if p1.exists() and p2.exists():
                res = compute_deltas(p1, p2, f"{series_id}@{d_prev}", f"{series_id}@{d_curr}", include_geometry=False)
                out_delta = MON_DIR / f"delta_real_{series_id}_{d_prev}_to_{d_curr}.json"
                out_delta.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
                print(f"  [DELTA REAL] {series_id} ({d_prev} -> {d_curr}): {res['total_alterados']} imoveis alterados!")
    return manifests


def run():
    print("=== 1. PROBE DE DISPONIBILIDADE / LATENCIA ===")
    entries = probe_uptime()
    for e in entries:
        status = f"OK HTTP {e['http_status']}" if e["ok"] else f"FALHA ({e['error']})"
        print(f"  {e['service']:25s}: {status} | {e['latency_ms']} ms")

    print("\n=== 2. CAPTURA DE SNAPSHOTS DATADOS (SHA-256) ===")
    capture_snapshots()


if __name__ == "__main__":
    run()
