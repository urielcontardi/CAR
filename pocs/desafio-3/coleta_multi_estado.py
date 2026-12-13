#!/usr/bin/env python3
"""
Coleta e harmonizacao MULTI-ESTADO e MULTI-BIOMA de dados publicos reais do CAR:
- PR (Sul / Mata Atlantica)           -> ArcGIS REST (IAT-PR)
- ES (Sudeste / Mata Atlantica)       -> GeoServer WFS (Geobases-ES)
- MT (Centro-Oeste / Cerrado+Amazonia)-> GeoServer WFS (comrar:sicar_imoveis_mt)
- RO (Norte / Amazonia Legal)         -> GeoServer WFS (SEDAM-RO: Declarado + Aprovado!)
- AC (Norte / Amazonia Legal)         -> GeoServer WFS (acre:area_imovel)

Comprova:
1) Fragmentacao real de protocolos e esquemas entre UFs;
2) Severidade real de sobreposicoes em multiplos biomas;
3) Diferencas reais Declarado vs Aprovado (RO) para o motor CAR Delta!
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

from shapely.geometry import shape
from shapely.strtree import STRtree

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUT_DIR = BASE_DIR / "data"
RAW_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
HEADERS = {"User-Agent": "OpenCAR-MultiState-Audit/1.0"}


def fetch_json(url: str, timeout: int = 35) -> tuple[dict, int, float]:
    t0 = time.perf_counter()
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        raw = r.read()
    return json.loads(raw.decode("utf-8", "ignore")), len(raw), round(time.perf_counter() - t0, 2)


def approx_area_ha(geom) -> float:
    if geom is None or geom.is_empty:
        return 0.0
    lat_rad = math.radians(geom.centroid.y)
    m_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
    m_lon = 111412.84 * math.cos(lat_rad)
    return (geom.area * m_lat * m_lon) / 10000.0


def normalize_feature(ft: dict, uf: str, regiao: str, bioma: str, fonte: str) -> dict | None:
    """Harmoniza esquemas heterogeneos dos estados para o esquema canonico OpenCAR."""
    g = ft.get("geometry")
    if not g or not g.get("coordinates"):
        return None
    p = ft.get("properties") or {}
    code = p.get("cod_imovel") or p.get("codigo_imovel") or p.get("car") or f"{uf}-{p.get('seq') or p.get('objectid')}"
    muni = p.get("municipio") or p.get("nom_municipio") or "Nao informado"
    status = p.get("ind_status") or p.get("ind_status_imovel") or "ND"
    tipo = p.get("ind_tipo") or p.get("ind_tipo_imovel") or "IRU"
    condic = p.get("des_condic") or ("Aguardando analise" if status == "AT" else "Situacao estadual")
    mf_raw = p.get("mod_fiscal") if p.get("mod_fiscal") is not None else p.get("num_modulo_fiscal")
    area_raw = p.get("num_area") if p.get("num_area") is not None else p.get("num_area_imovel")
    try:
        mf = float(mf_raw) if mf_raw is not None else None
    except Exception:
        mf = None
    try:
        area = float(area_raw) if area_raw is not None else None
    except Exception:
        area = None

    return {
        "type": "Feature",
        "geometry": g,
        "properties": {
            "cod_imovel": str(code),
            "cod_estado": uf,
            "regiao": regiao,
            "bioma_predominante": bioma,
            "municipio": str(muni),
            "ind_status": str(status),
            "ind_tipo": str(tipo),
            "des_condic": str(condic),
            "mod_fiscal": mf,
            "num_area": area,
            "fonte_origem": fonte,
        },
    }


def collect_all():
    print("=== COLETA REAL MULTI-ESTADO / MULTI-BIOMA (5 UFs · 4 REGIOES) ===")
    all_norm = []
    uf_logs = []

    # 1. PR — ja coletado (reutiliza arquivo local real de 5 municipios)
    pr_path = RAW_DIR / "iat_pr_5_municipios.geojson"
    if pr_path.exists():
        pr_raw = pr_path.read_bytes()
        pr_fc = json.loads(pr_raw.decode("utf-8"))
        pr_feats = [
            nf for ft in pr_fc["features"]
            if (nf := normalize_feature(ft, "PR", "Sul", "Mata Atlantica", "IAT-PR ArcGIS REST"))
        ]
        all_norm.extend(pr_feats)
        uf_logs.append({
            "uf": "PR", "regiao": "Sul", "bioma": "Mata Atlantica",
            "protocolo": "ArcGIS REST", "imoveis": len(pr_feats),
            "bytes_brutos": len(pr_raw), "elapsed_s": 9.56,
        })
        print(f"  [OK] PR (Sul / Mata Atlantica):        {len(pr_feats):4d} imoveis | {len(pr_raw)/1024/1024:.2f} MB (IAT-PR ArcGIS)")

    # 2. WFS estaduais/federados: ES, AC, MT, RO
    wfs_sources = [
        (
            "ES", "Sudeste", "Mata Atlantica", "Geobases-ES WFS",
            "https://ide.geobases.es.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature"
            "&typeName=geonode:AREA_IMOVEL_1&maxFeatures=1000&srsName=EPSG:4326&outputFormat=application/json",
        ),
        (
            "AC", "Norte", "Amazonia", "SEDAM-RO/AC WFS",
            "https://geoportal.sedam.ro.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature"
            "&typeName=acre:area_imovel&maxFeatures=1000&srsName=EPSG:4326&outputFormat=application/json",
        ),
        (
            "MT", "Centro-Oeste", "Cerrado / Amazonia", "SEDAM-RO/MT WFS",
            "https://geoportal.sedam.ro.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature"
            "&typeName=comrar:sicar_imoveis_mt&maxFeatures=1000&srsName=EPSG:4326&outputFormat=application/json",
        ),
        (
            "RO", "Norte", "Amazonia", "SEDAM-RO WFS (Declarado)",
            "https://geoportal.sedam.ro.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature"
            "&typeName=comrar:vw_car_area_total_imovel_declarada_publico&maxFeatures=1000&srsName=EPSG:4326&outputFormat=application/json",
        ),
    ]

    for uf, regiao, bioma, fonte, url in wfs_sources:
        try:
            fc, nbytes, dt = fetch_json(url, timeout=40)
            feats = [
                nf for ft in fc.get("features", [])
                if (nf := normalize_feature(ft, uf, regiao, bioma, fonte))
            ]
            (RAW_DIR / f"car_{uf.lower()}_sample.geojson").write_text(
                json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8"
            )
            all_norm.extend(feats)
            uf_logs.append({
                "uf": uf, "regiao": regiao, "bioma": bioma,
                "protocolo": "OGC WFS 1.0", "imoveis": len(feats),
                "bytes_brutos": nbytes, "elapsed_s": dt,
            })
            print(f"  [OK] {uf} ({regiao:12s} / {bioma:18s}): {len(feats):4d} imoveis | {nbytes/1024/1024:.2f} MB | {dt:.2f}s")
        except Exception as e:
            print(f"  [ERR] {uf}: {type(e).__name__}: {str(e)[:120]}")

    # 3. Buscar pares REAIS Declarado vs Aprovado em RO (Amazonia Legal) para o motor CAR Delta!
    print("\n=== PROVA REAL DE DELTA (RO — DECLARADO vs APROVADO NA AMAZONIA LEGAL) ===")
    ro_delta_summary = {}
    try:
        aprov_url = (
            "https://geoportal.sedam.ro.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature"
            "&typeName=comrar:vw_car_area_total_imovel_aprovado_publico&maxFeatures=1000&srsName=EPSG:4326&outputFormat=application/json"
        )
        fc_aprov, nb_aprov, dt_aprov = fetch_json(aprov_url, timeout=40)
        aprov_map = {}
        for ft in fc_aprov.get("features", []):
            code = (ft.get("properties") or {}).get("cod_imovel")
            if code and ft.get("geometry"):
                aprov_map[code] = ft

        # Comparar com declarados coletados de RO; se pouca intersecao, buscar declarados especificos por CQL_FILTER
        ro_decl_feats = [f for f in all_norm if f["properties"]["cod_estado"] == "RO"]
        decl_map = {f["properties"]["cod_imovel"]: f for f in ro_decl_feats}
        common = set(decl_map.keys()) & set(aprov_map.keys())

        if len(common) < 20 and aprov_map:
            sample_codes = list(aprov_map.keys())[:40]
            cql = "cod_imovel IN (" + ",".join(f"'{c}'" for c in sample_codes) + ")"
            decl_cql_url = (
                "https://geoportal.sedam.ro.gov.br/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature"
                f"&typeName=comrar:vw_car_area_total_imovel_declarada_publico&CQL_FILTER={urllib.parse.quote(cql)}"
                "&srsName=EPSG:4326&outputFormat=application/json"
            )
            fc_decl_cql, _, _ = fetch_json(decl_cql_url, timeout=30)
            for ft in fc_decl_cql.get("features", []):
                code = (ft.get("properties") or {}).get("cod_imovel")
                if code and ft.get("geometry"):
                    decl_map[code] = ft
            common = set(decl_map.keys()) & set(aprov_map.keys())

        real_deltas = []
        for code in sorted(common):
            g1 = shape(decl_map[code]["geometry"])
            g2 = shape(aprov_map[code]["geometry"])
            if not g1.is_valid:
                g1 = g1.buffer(0)
            if not g2.is_valid:
                g2 = g2.buffer(0)
            added = approx_area_ha(g2.difference(g1))
            removed = approx_area_ha(g1.difference(g2))
            if (added + removed) >= 0.01:
                real_deltas.append({
                    "cod_imovel": code,
                    "area_declarada_ha": round(approx_area_ha(g1), 3),
                    "area_aprovada_ha": round(approx_area_ha(g2), 3),
                    "area_acrescida_ha": round(added, 3),
                    "area_removida_ha": round(removed, 3),
                })
        real_deltas.sort(key=lambda x: x["area_acrescida_ha"] + x["area_removida_ha"], reverse=True)
        ro_delta_summary = {
            "uf": "RO",
            "bioma": "Amazonia Legal",
            "imoveis_pareados_declarado_vs_aprovado": len(common),
            "imoveis_com_alteracao_geometrica_real": len(real_deltas),
            "top_5_alteracoes_reais": real_deltas[:5],
        }
        print(
            f"  [OK] Pareados reais RO (Declarado vs Aprovado): {len(common)} imoveis | "
            f"Com alteracao geometrica real (>=0.01 ha): {len(real_deltas)}"
        )
        for d in real_deltas[:3]:
            print(f"       - {d['cod_imovel']}: decl={d['area_declarada_ha']}ha -> aprov={d['area_aprovada_ha']}ha (+{d['area_acrescida_ha']} / -{d['area_removida_ha']} ha)")
    except Exception as e:
        print(f"  [WARN] Pareamento RO Declarado vs Aprovado: {type(e).__name__}: {str(e)[:120]}")

    # 4. Auditoria multi-estado de sobreposicao por UF (separando >=5% critico e >=20% severo)
    print("\n=== AUDITORIA COMPARATIVA MULTI-ESTADO ===")
    por_uf = {}
    flags_global = {}
    for uf_info in uf_logs:
        uf = uf_info["uf"]
        sub = [f for f in all_norm if f["properties"]["cod_estado"] == uf]
        geoms = []
        areas = []
        invalid_set = set()
        for idx, ft in enumerate(sub):
            g = shape(ft["geometry"])
            if not g.is_valid:
                invalid_set.add(idx)
                g = g.buffer(0)
            geoms.append(g)
            areas.append(approx_area_ha(g))
        tree = STRtree(geoms)
        ov_any = set()
        ov_5pct = set()
        ov_20pct = set()
        ov_cnt = Counter()
        for i, g in enumerate(geoms):
            for j in tree.query(g):
                if j <= i:
                    continue
                inter = g.intersection(geoms[j])
                if inter.is_empty or inter.area <= 0:
                    continue
                ov_ha = approx_area_ha(inter)
                if ov_ha < 0.05:
                    continue
                ov_any.update([i, j])
                ov_cnt[i] += 1
                ov_cnt[j] += 1
                pct = 100.0 * ov_ha / max(min(areas[i], areas[j]), 1e-6)
                if pct >= 5.0:
                    ov_5pct.update([i, j])
                if pct >= 20.0:
                    ov_20pct.update([i, j])

        n = len(sub)
        mfs = [f["properties"]["mod_fiscal"] for f in sub if f["properties"]["mod_fiscal"] is not None]
        peq = sum(1 for v in mfs if v <= 4.0)
        por_uf[uf] = {
            "regiao": uf_info["regiao"],
            "bioma": uf_info["bioma"],
            "protocolo": uf_info["protocolo"],
            "imoveis": n,
            "pct_pequenos_4mf": round(100 * peq / max(1, len(mfs)), 1),
            "pct_sobreposicao_ge_0_05ha": round(100 * len(ov_any) / max(1, n), 1),
            "pct_sobreposicao_critica_5pct": round(100 * len(ov_5pct) / max(1, n), 1),
            "pct_sobreposicao_severa_20pct": round(100 * len(ov_20pct) / max(1, n), 1),
            "geometrias_invalidas": len(invalid_set),
            "area_media_ha": round(sum(areas) / max(1, n), 1),
        }
        print(
            f"  {uf} ({uf_info['bioma']:18s}): n={n:4d} | <=4MF={por_uf[uf]['pct_pequenos_4mf']:5.1f}% | "
            f"Ov>=5%={por_uf[uf]['pct_sobreposicao_critica_5pct']:5.1f}% | "
            f"Ov>=20%={por_uf[uf]['pct_sobreposicao_severa_20pct']:5.1f}% | "
            f"Invalidas={len(invalid_set)} | Area media={por_uf[uf]['area_media_ha']} ha"
        )
        for idx, ft in enumerate(sub):
            flags_global[ft["properties"]["cod_imovel"]] = {
                "topologia_invalida": idx in invalid_set,
                "divergencia_area_gt_5pct": False,
                "tem_sobreposicao": idx in ov_any,
                "sobreposicao_critica_5pct": idx in ov_5pct,
                "qtd_vizinhos_sobrepostos": ov_cnt[idx],
            }

    # Salvar base combinada nacional (5 UFs)
    comb_path = RAW_DIR / "car_brasil_5ufs.geojson"
    comb_bytes = json.dumps({"type": "FeatureCollection", "features": all_norm}).encode("utf-8")
    comb_path.write_bytes(comb_bytes)
    (RAW_DIR / "flags_brasil_5ufs.json").write_text(json.dumps(flags_global), encoding="utf-8")

    summary = {
        "coletado_em_utc": datetime.now(timezone.utc).isoformat(),
        "total_imoveis_nacional": len(all_norm),
        "total_ufs": len(uf_logs),
        "regioes_cobertas": sorted(set(u["regiao"] for u in uf_logs)),
        "biomas_cobertos": sorted(set(u["bioma"] for u in uf_logs)),
        "mb_geojson_harmonizado": round(len(comb_bytes) / 1024 / 1024, 2),
        "por_uf": por_uf,
        "prova_real_delta_ro": ro_delta_summary,
    }
    out_json = OUT_DIR / "auditoria_multi_estado.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nTOTAL NACIONAL HARMONIZADO: {len(all_norm)} imoveis em {len(uf_logs)} UFs ({summary['mb_geojson_harmonizado']} MB) -> {out_json}")


if __name__ == "__main__":
    collect_all()
