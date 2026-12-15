"""Ingestao completa de perimetros CAR por UF (SICAR GeoServer WFS 2.0) -> GeoParquet.

Uso:  python ingestao_uf_completa.py ES AC      # baixa (retomavel) + consolida + verifica
      python ingestao_uf_completa.py --todas   # 27 UFs, snapshot=dia de inicio, retomavel (reexecutar refaz so as falhas)
      python ingestao_uf_completa.py --check    # so reabre parquets e confere com o manifest
Deps: shapely, pyarrow, numpy (venv do repo: /Users/ucontardi/Desktop/CAR/.venv).
"""
import hashlib, json, re, shutil, ssl, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import shapely
from relayout import GEO_COLS, RG_ATTR, RG_GEO, _write
from shapely import wkb
from shapely.geometry import shape

BASE = Path(__file__).resolve().parent / "data"
RAW, LAKE = BASE / "raw" / "uf_completa", BASE / "lake"
WFS = "https://geoserver.car.gov.br/geoserver/sicar/ows"
PAGE = 5000
CTX = ssl.create_default_context()  # TLS sem verificacao, como nos outros scripts
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
CTX.set_ciphers("DEFAULT:@SECLEVEL=0")  # servidor SICAR rejeita o handshake com a seguranca padrao do OpenSSL moderno
CTX.options |= 0x4  # OP_LEGACY_SERVER_CONNECT
HEADERS = {"User-Agent": "OpenCAR-UF-Completa/1.0"}

# original (WFS) -> normalizado. Nao listados (ex.: nomes/CPF, se existissem) sao descartados.
FIELD_MAP = {"cod_imovel": "cod_imovel", "uf": "uf", "municipio": "municipio",
             "cod_municipio_ibge": "cod_municipio_ibge", "area": "area_ha", "m_fiscal": "mod_fiscal",
             "status_imovel": "status", "condicao": "condicao", "tipo_imovel": "tipo",
             "dat_criacao": "data_criacao", "data_atualizacao": "data_atualizacao"}
SCHEMA = pa.schema([("cod_imovel", pa.string()), ("uf", pa.string()), ("municipio", pa.string()),
                    ("cod_municipio_ibge", pa.int64()), ("area_ha", pa.float64()), ("mod_fiscal", pa.float64()),
                    ("status", pa.string()), ("condicao", pa.string()), ("tipo", pa.string()),
                    ("data_criacao", pa.string()), ("data_atualizacao", pa.string()),
                    ("xmin", pa.float64()), ("ymin", pa.float64()), ("xmax", pa.float64()), ("ymax", pa.float64()),
                    ("geometry", pa.binary())])


def get(url: str, tries: int = 6) -> bytes:
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=120, context=CTX) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1:
                raise RuntimeError(f"falhou apos {tries} tentativas: {url} -> {e!r}")
            wait = 2 ** (i + 1)
            print(f"   retry {i+1} ({e!r}) em {wait}s", flush=True)
            time.sleep(wait)


def url(layer: str, **kw) -> str:
    q = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": layer, **kw}
    return WFS + "?" + urllib.parse.urlencode(q)


def hilbert(x: np.ndarray, y: np.ndarray, order: int = 16) -> np.ndarray:
    """Indice de Hilbert (x,y inteiros em [0, 2^order))."""
    x, y, d = x.copy(), y.copy(), np.zeros_like(x)
    s = 1 << (order - 1)
    while s:
        rx, ry = (x & s) > 0, (y & s) > 0
        d += s * s * ((3 * rx) ^ ry)
        flip = ~ry & rx
        x = np.where(flip, s - 1 - x, x); y = np.where(flip, s - 1 - y, y)  # rotacao
        x, y = np.where(~ry, y, x), np.where(~ry, x, y)
        s >>= 1
    return d


def download(uf: str, layer: str, expected: int) -> None:
    d = RAW / uf
    d.mkdir(parents=True, exist_ok=True)
    for n, start in enumerate(range(0, expected, PAGE)):
        f = d / f"page_{n:04d}.geojson"
        if f.exists():
            continue
        data = get(url(layer, outputFormat="application/json", sortBy="cod_imovel", startIndex=start, count=PAGE))
        json.loads(data)  # valida
        tmp = f.with_suffix(".tmp"); tmp.write_bytes(data); tmp.rename(f)
        print(f"  {uf} page {n:04d} ({start}+{PAGE}/{expected})", flush=True)
        time.sleep(1)  # educado com o servidor: sequencial, 1 s entre paginas


def consolidate(uf: str, out: Path) -> tuple[int, list]:
    """Memoria limitada: 1a passada grava 1 parquet intermediario por pagina (com chave Hilbert + seq); 2a ordena com DuckDB (spill em disco)
    e grava part.parquet em lotes (multiplos de RG_GEO). attrs.parquet (sem geometria) e pequeno e ordena em memoria."""
    import duckdb
    inter = RAW / uf / "_inter"
    shutil.rmtree(inter, ignore_errors=True); inter.mkdir()
    seen_fields, n = set(), 0
    for f in sorted((RAW / uf).glob("page_*.geojson")):
        rows = {k: [] for k in SCHEMA.names}
        for ft in json.loads(f.read_bytes())["features"]:
            p = ft["properties"]; seen_fields |= set(p)
            g = shape(ft["geometry"]) if ft.get("geometry") else None
            for o, nme in FIELD_MAP.items():
                rows[nme].append(p.get(o))
            b = g.bounds if g is not None else (None,) * 4
            for k, v in zip(("xmin", "ymin", "xmax", "ymax"), b):
                rows[k].append(v)
            rows["geometry"].append(shapely.to_wkb(g) if g is not None else None)
        m = len(rows["cod_imovel"])
        # chave espacial: Hilbert do centroide da bbox
        cx = (np.array([v if v is not None else 0 for v in rows["xmin"]]) + np.array([v if v is not None else 0 for v in rows["xmax"]])) / 2
        cy = (np.array([v if v is not None else 0 for v in rows["ymin"]]) + np.array([v if v is not None else 0 for v in rows["ymax"]])) / 2
        ix = np.clip((cx + 180) / 360 * 65535, 0, 65535).astype(np.int64)
        iy = np.clip((cy + 90) / 180 * 65535, 0, 65535).astype(np.int64)
        t = pa.table({k: pa.array(v, SCHEMA.field(k).type) for k, v in rows.items()}, SCHEMA)
        t = t.append_column("hkey", pa.array(hilbert(ix, iy))).append_column("seq", pa.array(np.arange(n, n + m)))
        pq.write_table(t, inter / f.with_suffix(".parquet").name, compression="zstd")
        n += m
    geo = {"version": "1.0.0", "primary_column": "geometry", "columns": {"geometry": {
        "encoding": "WKB", "geometry_types": ["MultiPolygon", "Polygon"],
        "crs": {"$schema": "https://proj.org/schemas/v0.7/projjson.schema.json", "type": "GeographicCRS",
                "name": "SIRGAS 2000", "id": {"authority": "EPSG", "code": 4674}}}}}
    out.parent.mkdir(parents=True, exist_ok=True)
    src = f"read_parquet('{inter}/page_*.parquet')"
    con = duckdb.connect(); con.execute(f"PRAGMA temp_directory='{inter}/spill'; PRAGMA memory_limit='4GB'")
    sch = SCHEMA.with_metadata({"geo": json.dumps(geo)})
    cols = ", ".join(SCHEMA.names)
    rd = con.execute(f"SELECT {cols} FROM {src} ORDER BY hkey, seq").to_arrow_reader(50 * RG_GEO)
    with pq.ParquetWriter(out, sch, compression="zstd", write_statistics=True, write_page_index=True) as w:
        buf = pa.table({k: [] for k in SCHEMA.names}, SCHEMA)
        for b in rd:  # buffer: so grava multiplos de RG_GEO, p/ row groups identicos aos de antes
            buf = pa.concat_tables([buf, pa.Table.from_batches([b]).cast(SCHEMA)])
            k = buf.num_rows // RG_GEO * RG_GEO
            if k:
                w.write_table(buf.slice(0, k).cast(sch), row_group_size=RG_GEO); buf = buf.slice(k)
        if buf.num_rows:
            w.write_table(buf.cast(sch), row_group_size=RG_GEO)
    cols_a = [c for c in SCHEMA.names if c not in GEO_COLS]
    at = pa.concat_tables([pa.Table.from_batches([b]) for b in con.execute(f"SELECT {', '.join(cols_a)} FROM {src} ORDER BY hkey, seq").to_arrow_reader(100000)]).cast(pa.schema([SCHEMA.field(c) for c in cols_a]))
    at = at.take(pc.sort_indices(at, sort_keys=[("cod_municipio_ibge", "ascending"), ("cod_imovel", "ascending")]))
    _write(at, out.with_name("attrs.parquet"), RG_ATTR, bloom=True)
    con.close(); shutil.rmtree(inter, ignore_errors=True)
    return n, sorted(seen_fields)


def check(snap: Path, only: list | None = None) -> None:
    man = json.loads((snap / "manifest.json").read_text())
    for uf, m in man["ufs"].items():
        if not m.get("complete") and "row_count" not in m or only and uf not in only:
            continue
        t = pq.read_table(snap / f"uf={uf}" / "part.parquet")
        assert t.num_rows == m["row_count"], f"{uf}: {t.num_rows} != {m['row_count']}"
        assert t["geometry"].null_count == 0, f"{uf}: geometrias nulas"
        assert all(shapely.is_valid_input(wkb.loads(t["geometry"][i].as_py())) for i in (0, t.num_rows // 2, -1))
        print(f"CHECK OK {uf}: {t.num_rows} linhas == manifest, 0 geometrias nulas, numberMatched={m['number_matched']}")


UFS = "AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split()


def ingest_uf(uf, snap, man, dic, day):
    layer = f"sicar:sicar_imoveis_{uf.lower()}"
    t0, started = time.time(), datetime.now(timezone.utc).isoformat()
    try:
        hits = get(url(layer, resultType="hits")).decode()
        expected = int(re.search(r'numberMatched="(\d+)"', hits).group(1))
        print(f"{uf}: numberMatched={expected}", flush=True)
        stamp = RAW / uf / "_day"
        if stamp.exists() and stamp.read_text() != day:
            shutil.rmtree(RAW / uf)  # paginas de outro snapshot: refaz
        (RAW / uf).mkdir(parents=True, exist_ok=True); stamp.write_text(day)
        download(uf, layer, expected)
        out = snap / f"uf={uf}" / "part.parquet"
        n, fields = consolidate(uf, out)
    except Exception as e:
        print(f"{uf}: FALHOU {e!r}", flush=True)
        man["ufs"][uf] = {"complete": False, "error": repr(e), "fetch_started": started, "timestamp": datetime.now(timezone.utc).isoformat()}
        return
    dur = round(time.time() - t0, 1)
    dropped = [f for f in fields if f not in FIELD_MAP]
    dic[layer] = {"source": WFS, "campos": FIELD_MAP, "descartados": dropped,
                  "extras": {"xmin/ymin/xmax/ymax": "bbox da geometria", "geometry": "WKB, EPSG:4674"}}
    diff = n - expected
    man["ufs"][uf] = {"row_count": n, "number_matched": expected, "complete": diff == 0,
                      "explanation": None if diff == 0 else f"diferenca {diff:+d} (dado mudou durante o download ou duplicatas na paginacao)",
                      "bytes": out.stat().st_size, "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
                      "attrs_bytes": out.with_name("attrs.parquet").stat().st_size,
                      "download_and_build_seconds": dur, "source_url": url(layer, outputFormat="application/json"),
                      "fetch_started": started, "timestamp": datetime.now(timezone.utc).isoformat(), "page_size": PAGE}
    print(f"{uf}: {n} linhas vs {expected} ({'OK' if diff == 0 else 'DIFERE'}), {out.stat().st_size/1e6:.1f} MB, {dur}s", flush=True)


def main(ufs: list[str], todas: bool = False) -> None:
    run_day = RAW / "run_day.txt"  # dia fixo p/ toda a corrida nacional (inclusive retomadas)
    day = run_day.read_text() if todas and run_day.exists() else datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if todas:
        RAW.mkdir(parents=True, exist_ok=True); run_day.write_text(day)
    snap = LAKE / f"snapshot={day}"
    man_path = snap / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"snapshot": day, "ufs": {}}
    dic_path = LAKE / "dicionario_campos.json"
    dic = json.loads(dic_path.read_text()) if dic_path.exists() else {}
    t_all = time.time()
    for uf in ufs:
        uf = uf.upper()
        if todas and man["ufs"].get(uf, {}).get("complete"):
            print(f"{uf}: ja completo em {day}, pulando", flush=True); continue
        ingest_uf(uf, snap, man, dic, day)
        snap.mkdir(parents=True, exist_ok=True); LAKE.mkdir(parents=True, exist_ok=True)
        man_path.write_text(json.dumps(man, indent=2, ensure_ascii=False))
        dic_path.write_text(json.dumps(dic, indent=2, ensure_ascii=False))
        if man["ufs"][uf].get("complete"):
            check(snap, [uf])
            if shutil.disk_usage(BASE).free < 20e9:
                shutil.rmtree(RAW / uf, ignore_errors=True); print(f"{uf}: disco < 20 GB livres, paginas brutas removidas", flush=True)
    if todas:
        man["total_seconds_last_run"] = round(time.time() - t_all, 1)
        man["total_rows"] = sum(m.get("row_count", 0) for m in man["ufs"].values())
        man["failed"] = sorted(u for u in UFS if not man["ufs"].get(u, {}).get("complete"))
        man_path.write_text(json.dumps(man, indent=2, ensure_ascii=False))
        tabela(man)


def tabela(man) -> None:
    print("UF  rows  numberMatched  match  parquet_MB  minutes")
    for uf, m in sorted(man["ufs"].items()):
        print(uf, m.get("row_count"), m.get("number_matched"), "OK" if m.get("complete") else f"NAO ({m.get('error') or m.get('explanation')})",
              round((m.get("bytes", 0) + m.get("attrs_bytes", 0)) / 1e6, 1), round(m.get("download_and_build_seconds", 0) / 60, 1))
    print("TOTAL rows:", sum(m.get("row_count", 0) for m in man["ufs"].values()))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--check"]:
        check(sorted(LAKE.glob("snapshot=*"))[-1])
    elif args == ["--todas"]:
        main(UFS, todas=True)
    elif args:
        main(args)
    else:
        sys.exit(__doc__)
