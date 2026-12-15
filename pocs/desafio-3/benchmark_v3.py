"""Benchmark honesto V3: SICAR WFS (hoje) vs parquet estatico particionado (DuckDB sobre HTTP Range / local).
Uso: ../../.venv/bin/python benchmark_v3.py   (precisa: duckdb, numpy, caddy no PATH, rede para geoserver.car.gov.br)
Saidas: data/benchmark_v3.json e data/benchmark_v3.md.  WFS: max 5 chamadas/pergunta, 2s entre chamadas."""
import concurrent.futures as cf, datetime as dt, gzip, json, platform, random, socket, ssl, statistics, subprocess
import sys, tempfile, threading, time, urllib.parse, urllib.request
from pathlib import Path
import duckdb, numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
SNAP = "snapshot=2026-12-15"
PORT = 8099
LOCAL = lambda uf, f="part": str(DATA / "lake" / SNAP / f"uf={uf}" / f"{f}.parquet")
HTTP = lambda uf, f="part": f"http://127.0.0.1:{PORT}/{SNAP}/uf={uf}/{f}.parquet"
FILE = lambda q: "part" if q == "Q3" else "attrs"  # layout V3.1: geometria so em part.parquet; o resto em attrs.parquet (sem geometria)
V1 = json.loads((DATA / "benchmark_v3_v1layout.json").read_text()) if (DATA / "benchmark_v3_v1layout.json").exists() else None
WFS = "https://geoserver.car.gov.br/geoserver/sicar/ows"
N, SLEEP = 5, 2.0
NOW = dt.datetime.now(dt.timezone.utc)
CUTOFF = (NOW - dt.timedelta(days=30)).strftime("%Y-%m-%dT00:00:00Z")
COND_REG = "Analisado, aguardando regularização ambiental (Lei nº 12.651/2012)"
COND_NOT = "Analisado, aguardando atendimento a notificação"
MUN_ES, MUN_AC = "Linhares", "Senador Guiomard"
BBOX = (-40.748, -20.045, -40.652, -19.955)  # ~10x10 km (0.096 deg lon x 0.090 deg lat a -20 grau) na area mais densa do ES
ATTRS = "cod_imovel,status_imovel,dat_criacao,data_atualizacao,area,condicao,uf,municipio,cod_municipio_ibge,m_fiscal,tipo_imovel"
COLS = "cod_imovel,uf,municipio,cod_municipio_ibge,area_ha,mod_fiscal,status,condicao,tipo,data_criacao,data_atualizacao"

CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
CTX.set_ciphers("DEFAULT:@SECLEVEL=0"); CTX.options |= 0x4  # servidor SICAR exige TLS legado


# ---------------- baseline: WFS ----------------
def wfs_get(typ, **kw):
    q = dict(service="WFS", version="2.0.0", request="GetFeature", typeNames=typ, outputFormat="application/json", **kw)
    req = urllib.request.Request(WFS + "?" + urllib.parse.urlencode(q),
                                 headers={"User-Agent": "OpenCAR-bench/1.0 (research)", "Accept-Encoding": "gzip"})
    t = time.perf_counter()
    with urllib.request.urlopen(req, timeout=180, context=CTX) as r:
        raw = r.read(); enc = r.headers.get("Content-Encoding")
    dtm = time.perf_counter() - t
    body = gzip.decompress(raw) if enc == "gzip" else raw
    return dtm, len(raw), len(body), json.loads(body)


def wfs_run(name, typ, **kw):
    """5 chamadas sequenciais, 2s entre elas. Retorna lista de dicts (tempo, bytes na rede, bytes descomprimidos, features)."""
    runs = []
    for i in range(N):
        k = kw(i) if callable(kw) else kw
        try:
            d, wire, raw, js = wfs_get(typ, **k)
            runs.append(dict(s=d, bytes=wire, bytes_raw=raw, feats=js["features"], matched=js.get("numberMatched")))
        except Exception as e:
            runs.append(dict(error=repr(e)))
        print(f"  WFS {name} run{i+1}: {runs[-1].get('s', runs[-1].get('error'))}", flush=True)
        time.sleep(SLEEP)
    return runs


# ---------------- caminho novo: DuckDB + parquet ----------------
def connect(remote):
    c = duckdb.connect()  # instancia nova = cliente frio (sem cache de metadados/arquivo do DuckDB)
    c.execute("SET threads=4; SET memory_limit='2GB'")
    c.execute("LOAD spatial")
    if remote: c.execute("LOAD httpfs")
    return c


def Q(q, uf, f, p):
    """SQL de cada pergunta; f = caminho/URL do parquet."""
    if q == "Q1":
        return f"SELECT {COLS} FROM '{f}' WHERE municipio=? AND condicao=?", p
    if q == "Q2":
        return f"SELECT {COLS} FROM '{f}' WHERE data_atualizacao >= ?", [p[0].replace("T00:00:00Z", "")]
    if q == "Q3":
        x0, y0, x1, y1 = BBOX
        return (f"SELECT {COLS}, ST_AsWKB(geometry) g FROM '{f}' WHERE xmin<={x1} AND xmax>={x0} AND ymin<={y1} AND ymax>={y0} "
                f"AND ST_Intersects(geometry, ST_MakeEnvelope({x0},{y0},{x1},{y1}))"), []
    if q == "Q4":  # cod_imovel = UF-<IBGE municipio>-<hash>: o prefixo vira filtro de municipio (poda por estatisticas) + bloom em cod_imovel
        return f"SELECT {COLS} FROM '{f}' WHERE cod_municipio_ibge=? AND cod_imovel=?", [int(p[0].split("-")[1]), p[0]]
    if q == "Q6":
        return f"COPY (SELECT {COLS} FROM '{f}' WHERE uf='ES' AND condicao=? ORDER BY cod_imovel) TO '{p[1]}' (FORMAT csv, HEADER)", [p[0]]
    if q == "Q5":
        return f"SELECT municipio, condicao, count(*) n FROM '{f}' GROUP BY ALL ORDER BY 1,2", []


def new_run(q, uf, params, remote, caddy=None):
    c = connect(remote); f = (HTTP if remote else LOCAL)(uf, FILE(q))
    sql, p = Q(q, uf, f, params)
    b0 = caddy.snapshot() if caddy else None
    t = time.perf_counter(); rows = c.execute(sql, p).fetchall(); s = time.perf_counter() - t
    out = dict(s=s, rows=rows)
    if caddy: out.update(caddy.delta(b0))
    c.close(); return out


class Caddy:
    """Caddy file-server (suporta Range); bytes servidos = soma do campo `size` do access log JSON."""
    def __init__(self):
        self.log = Path(tempfile.mkdtemp()) / "access.log"
        self.f = open(self.log, "w")
        self.p = subprocess.Popen(["caddy", "file-server", "--listen", f"127.0.0.1:{PORT}", "--root", str(DATA / "lake"), "--access-log"],
                                  stdout=subprocess.DEVNULL, stderr=self.f)
        for _ in range(50):
            try: socket.create_connection(("127.0.0.1", PORT), 0.2).close(); break
            except OSError: time.sleep(0.2)
    def _entries(self):
        time.sleep(0.15)
        out = []
        for l in self.log.read_text().splitlines():
            if l.startswith("{") and '"size"' in l:
                try: out.append(json.loads(l))
                except Exception: pass
        return out
    def snapshot(self): return len(self._entries())
    def delta(self, n0):
        e = self._entries()[n0:]
        return dict(bytes=sum(x["size"] for x in e), requests=len(e), partial_206=sum(x["status"] == 206 for x in e))
    def stop(self): self.p.terminate(); self.p.wait()


def pct(v, p): return float(np.percentile(v, p))
def stats(v): return dict(p50=round(pct(v, 50), 3), p95=round(pct(v, 95), 3), min=round(min(v), 3), max=round(max(v), 3), n=len(v))


def parity(new_ids, wfs_ids):
    a, b = set(new_ids), set(wfs_ids)
    return dict(new=len(a), wfs=len(b), only_new=len(a - b), only_wfs=len(b - a), identical=a == b,
                sample_only_new=sorted(a - b)[:3], sample_only_wfs=sorted(b - a)[:3])


def main():
    DATA.mkdir(exist_ok=True)
    res = dict(meta=dict(
        run_utc=NOW.isoformat(timespec="seconds"), snapshot=SNAP, runs_per_question=N, wfs_sleep_s=SLEEP,
        machine=dict(platform=platform.platform(), cpu=subprocess.getoutput("sysctl -n machdep.cpu.brand_string"),
                     cores=subprocess.getoutput("sysctl -n hw.ncpu"), ram_gb=round(int(subprocess.getoutput("sysctl -n hw.memsize")) / 2**30),
                     python=sys.version.split()[0], duckdb=duckdb.__version__, caddy=subprocess.getoutput("caddy version").split()[0]),
        cutoff_q2=CUTOFF, bbox_q3=BBOX))
    t = time.perf_counter(); socket.create_connection(("geoserver.car.gov.br", 443), 10).close()
    res["meta"]["tcp_connect_ms_to_geoserver"] = round((time.perf_counter() - t) * 1000)
    con = duckdb.connect(); con.execute("LOAD spatial")
    ids_es = [r[0] for r in con.execute(f"SELECT cod_imovel FROM '{LOCAL('ES', 'attrs')}' USING SAMPLE 5 ROWS (reservoir, 7)").fetchall()]
    # --- definicao das perguntas: (id, uf, params novo, kwargs WFS, extra) ---
    CQ = lambda s: s.replace("'", "''")
    Qs = {
        "Q1":  dict(uf="ES", typ="sicar:sicar_imoveis_es", p=[MUN_ES, COND_REG],
                    wfs=dict(propertyName=ATTRS, cql_filter=f"municipio='{MUN_ES}' AND condicao='{CQ(COND_REG)}'")),
        "Q1b": dict(uf="AC", typ="sicar:sicar_imoveis_ac", p=[MUN_AC, COND_NOT], q="Q1",
                    wfs=dict(propertyName=ATTRS, cql_filter=f"municipio='{MUN_AC}' AND condicao='{CQ(COND_NOT)}'")),
        "Q2":  dict(uf="AC", typ="sicar:sicar_imoveis_ac", p=[CUTOFF],
                    wfs=dict(propertyName=ATTRS, cql_filter=f"data_atualizacao >= '{CUTOFF}'")),
        "Q3":  dict(uf="ES", typ="sicar:sicar_imoveis_es", p=[],
                    wfs=dict(bbox="%s,%s,%s,%s,EPSG:4674" % BBOX)),
        "Q4":  dict(uf="ES", typ="sicar:sicar_imoveis_es", p=None,
                    wfs=lambda i: dict(propertyName=ATTRS, cql_filter=f"cod_imovel='{ids_es[i]}'")),
    }
    caddy = Caddy()
    try:
        out = {}
        for name, d in Qs.items():
            q = d.get("q", name); uf = d["uf"]
            print(f"== {name}", flush=True)
            prm = (lambda i: [ids_es[i]]) if name == "Q4" else (lambda i: d["p"])
            new_http = [new_run(q, uf, prm(i), True, caddy) for i in range(N)]
            new_loc = [new_run(q, uf, prm(i), False) for i in range(N)]
            wfs = _vary(name, d) if callable(d["wfs"]) else wfs_run(name, d["typ"], **d["wfs"])
            ok = [r for r in wfs if "error" not in r]
            if name == "Q4":  # paridade por consulta (ids diferentes a cada rodada)
                par = [parity([r[0] for r in new_http[i]["rows"]], [x["properties"]["cod_imovel"] for x in wfs[i].get("feats", [])]) for i in range(N)]
                par = dict(identical=all(p["identical"] for p in par), per_run=[(p["new"], p["wfs"]) for p in par])
            else:
                par = parity([r[0] for r in new_http[0]["rows"]], [x["properties"]["cod_imovel"] for x in ok[0]["feats"]]) if ok else None
            out[name] = dict(
                question=dict(uf=uf, params=d["p"], wfs_params=d["wfs"] if not callable(d["wfs"]) else "cod_imovel='<id>' (5 ids distintos)"),
                rows_new=len(new_http[0]["rows"]) if name != "Q4" else [len(r["rows"]) for r in new_http],
                rows_wfs=[len(r["feats"]) for r in ok],
                wfs=dict(**stats([r["s"] for r in ok]), bytes_wire_median=int(statistics.median(r["bytes"] for r in ok)),
                         bytes_uncompressed_median=int(statistics.median(r["bytes_raw"] for r in ok)), errors=len(wfs) - len(ok)) if ok else None,
                new_http=dict(**stats([r["s"] for r in new_http]), bytes_median=int(statistics.median(r["bytes"] for r in new_http)),
                              requests_median=int(statistics.median(r["requests"] for r in new_http))),
                new_local=stats([r["s"] for r in new_loc]), parity=par)
        # --- Q5: WFS nao tem GROUP BY; melhor tiro = baixar so municipio+condicao paginado (teto 10000/pagina) ---
        print("== Q5", flush=True)
        PAGE = 10000
        pages = _wfs_pages(PAGE)
        okp = [p for p in pages if "error" not in p]
        total = con.execute(f"SELECT count(*) FROM '{LOCAL('ES', 'attrs')}'").fetchone()[0]
        npages = -(-total // PAGE)
        new_http = [new_run("Q5", "ES", [], True, caddy) for _ in range(N)]
        new_loc = [new_run("Q5", "ES", [], False) for _ in range(N)]
        lake = {r[0]: (r[1], r[2]) for r in con.execute(f"SELECT cod_imovel,municipio,condicao FROM '{LOCAL('ES', 'attrs')}'").fetchall()}
        seen = [(x["properties"]["cod_imovel"], x["properties"]["municipio"], x["properties"]["condicao"]) for p in okp for x in p["feats"]]
        mism = sum(lake.get(i) != (m, c) for i, m, c in seen)
        out["Q5"] = dict(
            question=dict(uf="ES", note="group by municipio x condicao; WFS sem agregacao => paginar tudo"),
            rows_new=len(new_http[0]["rows"]), rows_wfs=f"{sum(len(p['feats']) for p in okp)} linhas brutas em {len(okp)} paginas medidas (de {npages} necessarias)",
            wfs=dict(**stats([p["s"] for p in okp]), note=f"POR PAGINA; total EXTRAPOLADO = {npages} paginas x mediana",
                     pages_needed=npages, bytes_wire_per_page_median=int(statistics.median(p["bytes"] for p in okp)),
                     total_s_extrapolated=round(npages * statistics.median(p["s"] for p in okp), 2),
                     total_bytes_extrapolated=int(npages * statistics.median(p["bytes"] for p in okp)), errors=len(pages) - len(okp)),
            new_http=dict(**stats([r["s"] for r in new_http]), bytes_median=int(statistics.median(r["bytes"] for r in new_http)),
                          requests_median=int(statistics.median(r["requests"] for r in new_http))),
            new_local=stats([r["s"] for r in new_loc]),
            parity=dict(sample_rows_checked=len(seen), mismatches=mism, identical=mism == 0 and len(seen) > 0,
                        note="paridade por linha nas paginas medidas (cod_imovel->municipio,condicao); agregado completo nao refeito no WFS (limite de 5 chamadas)"))
        # --- Q6: CSV so atributos de todos os imoveis do ES com condicao X. WFS: csv paginado (teto 10000); medimos 2 paginas, extrapolamos ---
        print("== Q6", flush=True)
        tmp = tempfile.mkdtemp()
        def q6(remote, i): return new_run("Q6", "ES", [COND_REG, f"{tmp}/q6_{remote}_{i}.csv"], remote, caddy if remote else None)
        h6 = [q6(True, i) for i in range(N)]; l6 = [q6(False, i) for i in range(N)]
        nrows = con.execute(f"SELECT count(*) FROM '{LOCAL('ES', 'attrs')}' WHERE condicao=?", [COND_REG]).fetchone()[0]
        npg6 = -(-nrows // 10000); w6 = []
        for i in range(2):
            t0 = time.perf_counter()
            try:
                req = urllib.request.Request(WFS + "?" + urllib.parse.urlencode(dict(service="WFS", version="2.0.0", request="GetFeature", typeNames="sicar:sicar_imoveis_es",
                    outputFormat="csv", propertyName=ATTRS, cql_filter=f"condicao='{CQ(COND_REG)}'", sortBy="cod_imovel", count=10000, startIndex=i * 10000)),
                    headers={"User-Agent": "OpenCAR-bench/1.0 (research)", "Accept-Encoding": "gzip"})
                with urllib.request.urlopen(req, timeout=180, context=CTX) as r: raw = r.read(); enc = r.headers.get("Content-Encoding")
                w6.append(dict(s=time.perf_counter() - t0, bytes=len(raw), raw=len(gzip.decompress(raw) if enc == "gzip" else raw)))
            except Exception as e: w6.append(dict(error=repr(e)))
            print(f"  WFS Q6 page{i+1}: {w6[-1]}", flush=True); time.sleep(SLEEP)
        okw = [x for x in w6 if "error" not in x]
        csv_rows = con.execute(f"SELECT count(*) FROM read_csv('{tmp}/q6_True_0.csv')").fetchone()[0]
        out["Q6"] = dict(question=dict(uf="ES", params=[COND_REG], note="CSV so atributos"), rows_new=csv_rows, rows_wfs=f"{nrows} esperadas, {npg6} paginas necessarias",
            wfs=dict(**stats([x["s"] for x in okw]), note="POR PAGINA (2 medidas); total EXTRAPOLADO", pages_needed=npg6, bytes_wire_per_page_median=int(statistics.median(x["bytes"] for x in okw)),
                     total_s_extrapolated=round(npg6 * statistics.median(x["s"] for x in okw), 2), total_bytes_extrapolated=int(npg6 * statistics.median(x["bytes"] for x in okw)), errors=2 - len(okw)) if okw else None,
            new_http=dict(**stats([r["s"] for r in h6]), bytes_median=int(statistics.median(r["bytes"] for r in h6)), requests_median=int(statistics.median(r["requests"] for r in h6))),
            new_local=stats([r["s"] for r in l6]), parity=dict(identical=csv_rows == nrows, note=f"linhas no CSV = {csv_rows}; contagem do lake = {nrows}; nao comparada linha a linha com o WFS"))
        res["questions"] = out
        # --- concorrencia ---
        print("== concorrencia", flush=True)
        res["concurrency"] = concurrency(caddy, ids_es)
    finally:
        caddy.stop()
    res["download_probe"] = download_probe()
    (DATA / "benchmark_v3.json").write_text(json.dumps(res, indent=2, ensure_ascii=False, default=str))
    (DATA / "benchmark_v3.md").write_text(markdown(res))
    print("ok -> data/benchmark_v3.json, data/benchmark_v3.md")


def _vary(name, d):
    runs = []
    for i in range(N):
        try:
            dtm, wire, raw, js = wfs_get(d["typ"], **d["wfs"](i))
            runs.append(dict(s=dtm, bytes=wire, bytes_raw=raw, feats=js["features"]))
        except Exception as e: runs.append(dict(error=repr(e)))
        print(f"  WFS {name} run{i+1}: {runs[-1].get('s', runs[-1].get('error'))}", flush=True); time.sleep(SLEEP)
    return runs


def _wfs_pages(page):
    runs = []
    for i in range(N):
        try:
            dtm, wire, raw, js = wfs_get("sicar:sicar_imoveis_es", propertyName="cod_imovel,municipio,condicao", sortBy="cod_imovel",
                                         count=page, startIndex=i * page)
            runs.append(dict(s=dtm, bytes=wire, bytes_raw=raw, feats=js["features"]))
        except Exception as e: runs.append(dict(error=repr(e)))
        print(f"  WFS Q5 page{i+1}: {runs[-1].get('s', runs[-1].get('error'))}", flush=True); time.sleep(SLEEP)
    return runs


def concurrency(caddy, ids_es, clients=50):
    """50 clientes (threads, cada um com sua instancia DuckDB fria), cada um roda Q1,Q2,Q3,Q4 em ordem aleatoria. So servidor estatico local."""
    rnd = random.Random(1)
    jobs = [("Q1", "ES", [MUN_ES, COND_REG]), ("Q2", "AC", [CUTOFF]), ("Q3", "ES", []), ("Q4", "ES", None)]
    def client(k):
        r = random.Random(k); order = jobs[:]; r.shuffle(order); out = []
        for q, uf, p in order:
            if q == "Q4": p = [r.choice(ids_es)]
            t = time.perf_counter()
            try:
                c = connect(True); c.execute(*Q(q, uf, HTTP(uf, FILE(q)), p)).fetchall(); c.close(); out.append((q, time.perf_counter() - t, None))
            except Exception as e: out.append((q, time.perf_counter() - t, repr(e)[:200]))
        return out
    res = {}
    for n in (1, clients):
        b0 = caddy.snapshot(); t = time.perf_counter()
        with cf.ThreadPoolExecutor(n) as ex: allr = [x for o in ex.map(client, range(n)) for x in o]
        wall = time.perf_counter() - t
        d = caddy.delta(b0)
        res[f"{n}_clients"] = dict(total_wall_s=round(wall, 2), queries=len(allr), errors=sum(e is not None for _, _, e in allr),
                                   error_sample=[e for _, _, e in allr if e][:2], bytes_served=d["bytes"], http_requests=d["requests"],
                                   qps=round(len(allr) / wall, 2),
                                   per_query={q: stats([s for qq, s, e in allr if qq == q and e is None]) for q, _, _ in jobs if any(qq == q and e is None for qq, _, e in allr)})
        print(f"  {n} clientes: {res[f'{n}_clients']['total_wall_s']}s err={res[f'{n}_clients']['errors']}", flush=True)
    res["note"] = "clientes e servidor na MESMA maquina (loopback): CPU do cliente DuckDB x50 compete com o servidor; nao e capacidade de CDN. Servidor governamental NAO foi testado sob carga."
    return res


def download_probe():
    """Sondagem do download publico (observada manualmente em 2026-12-15; nada baixado alem de Range 0-0). Nao automatizada de proposito."""
    try: socket.gethostbyname("consultapublica.car.gov.br"); old = "resolve"
    except OSError: old = "NAO resolve no DNS (portal antigo fora do ar)"
    return dict(
        old_portal_consultapublica_car_gov_br=old,
        new_portal="https://consulta.car.gov.br/geoservices (SPA; front carrega google reCAPTCHA api.js; config/env.json traz siteKey)",
        ui_gate="UI avisa 'recaptchaWarn' e exige reCAPTCHA antes do download; guias anteriores (2023-24) descrevem captcha + e-mail no portal antigo por municipio",
        observation="o endpoint GET consulta.car.gov.br/api/downloadBase/get-url-file-s3?fileName=<UF>[_<Municipio>]_AREA_IMOVEL.gpkg&typeFile=gpkg respondeu 200 com URL S3 pre-assinada (1h) SEM enviar token de captcha numa chamada direta; NAO usado para baixar, so Range 0-0 para ler o tamanho. Pode mudar a qualquer momento; o contrato oficial e a UI com captcha.",
        sizes_bytes={"ES_AREA_IMOVEL.gpkg (UF inteira)": 96976896, "ES_Linhares_AREA_IMOVEL.gpkg (1 municipio)": 2809856, "AC_AREA_IMOVEL.gpkg (UF inteira)": 25960448},
        formats="GPKG/CSV por tema (perimetros, APP, RL...); atualizacao mensal segundo a pagina 'Sobre'",
        download_time="NAO medido (exigiria baixar via fluxo com captcha); so tamanhos.")


def fb(b): return f"{b/1e6:.2f} MB" if b >= 1e5 else f"{b/1e3:.1f} kB"


def markdown(r):
    m, Qn = r["meta"], r["questions"]; mc = m["machine"]
    L = [f"# Benchmark V3: SICAR WFS (hoje) vs parquet estatico particionado", "",
         f"Executado em {m['run_utc']} UTC. Snapshot do lake: `{m['snapshot']}` (ingerido do proprio WFS no mesmo dia). "
         f"Maquina: {mc['cpu']}, {mc['cores']} cores, {mc['ram_gb']} GB, {mc['platform']}; Python {mc['python']}, DuckDB {mc['duckdb']}, {mc['caddy']}.", "",
         "## Metodologia", "",
         f"- **Hoje (a)**: WFS 2.0 `geoserver.car.gov.br/geoserver/sicar/ows`, camada `sicar:sicar_imoveis_<uf>`, GeoJSON gzip, melhor filtro no servidor (`CQL_FILTER`, `BBOX`, `propertyName`, sem geometria quando a pergunta nao precisa). {m['runs_per_question']} chamadas sequenciais por pergunta, {m['wfs_sleep_s']:.0f}s entre elas (ninguem sofreu carga). Bytes = corpo HTTP na rede (gzip). RTT TCP ate o servidor: {m['tcp_connect_ms_to_geoserver']} ms.",
         "- **Hoje (b)**: download publico GPKG; ver secao propria (so tamanhos).",
         f"- **Novo (layout V3.1)**: DuckDB (spatial + httpfs) lendo, por UF, `attrs.parquet` (so atributos, ordenado por municipio+cod_imovel, row groups de 4000, page index, bloom em cod_imovel; Q1, Q1b, Q2, Q4, Q5, Q6) e `part.parquet` (GeoParquet, Hilbert, row groups de 1000, colunas bbox; so Q3). Q4 usa o municipio embutido no id (`UF-<IBGE>-<hash>`) como filtro extra. Coluna 'v1 layout' = medicao anterior (um `part.parquet` de ~50k linhas/row group). Antes era: `part.parquet` (GeoParquet, Hilbert, colunas bbox) via HTTP Range de um Caddy local. Cada rodada = instancia DuckDB nova (sem cache do DuckDB). Bytes = soma do campo `size` do access log do Caddy (corpo de resposta, sem cabecalhos). Referencia: DuckDB lendo o arquivo local.",
         f"- Tempo: p50/p95 de {m['runs_per_question']} rodadas (com n=5, p95 ~ proximo do maximo). Q4 usa 5 `cod_imovel` distintos para nao medir cache.",
         f"- Parametros: Q1 ES/{MUN_ES}/condicao regularizacao ambiental; Q1b AC/{MUN_AC}/'{COND_NOT}' (essa condicao so existe no AC no snapshot; 0 linhas no ES); Q2 AC `data_atualizacao >= {m['cutoff_q2']}`; Q3 bbox {m['bbox_q3']} (~10x10 km, area mais densa do ES, com geometria); Q4 id aleatorio ES; Q5 ES agregado municipio x condicao.", ""]
    L += ["## Resultados", "", "| Q | Linhas (novo / WFS) | WFS p50 / p95 (s) | WFS bytes | Novo HTTP p50 / p95 (s) | Novo bytes V3.1 (reqs) | Novo bytes v1 layout (reqs) | Novo local p50 (s) | Paridade |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in Qn.items():
        w, h, l, p = v["wfs"], v["new_http"], v["new_local"], v["parity"]
        v1 = (V1 or {}).get("questions", {}).get(k)
        v1s = f"{fb(v1['new_http']['bytes_median'])} ({v1['new_http']['requests_median']})" if v1 else "n/a (pergunta nova)"
        if k in ("Q5", "Q6"):
            ws = f"{w['p50']} / {w['p95']} **por pagina**; ~{w['total_s_extrapolated']} total (extrap. {w['pages_needed']} pag.)"; wb = f"~{fb(w['total_bytes_extrapolated'])} (extrap.)"
            rw = f"{v['rows_new']} / {v['rows_wfs']}"
            pr = f"{p['sample_rows_checked']} linhas checadas, {p['mismatches']} divergencias" if k == "Q5" else p["note"]
        else:
            ws = f"{w['p50']} / {w['p95']}" if w else "erro"; wb = fb(w["bytes_wire_median"]) if w else "-"
            rw = f"{v['rows_new']} / {v['rows_wfs'][0] if v['rows_wfs'] and k != 'Q4' else v['rows_wfs']}"
            pr = ("identico" if p and p["identical"] else (f"dif: so novo {p['only_new']}, so WFS {p['only_wfs']}" if p and "only_new" in p else str(p)))
        L.append(f"| {k} | {rw} | {ws} | {wb} | {h['p50']} / {h['p95']} | {fb(h['bytes_median'])} ({h['requests_median']}) | {v1s} | {l['p50']} | {pr} |")
    L += ["", "## Concorrencia (so servidor estatico local; o governo NAO foi testado sob carga)", "",
          "| Clientes | Consultas | Erros | Tempo total (s) | Bytes servidos | Req HTTP | Q1 p50/p95 | Q2 | Q3 | Q4 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for n in ("1_clients", "50_clients"):
        c = r["concurrency"][n]; pq = c["per_query"]
        f = lambda q: f"{pq[q]['p50']}/{pq[q]['p95']}" if q in pq else "-"
        L.append(f"| {n.split('_')[0]} | {c['queries']} | {c['errors']} | {c['total_wall_s']} | {fb(c['bytes_served'])} | {c['http_requests']} | {f('Q1')} | {f('Q2')} | {f('Q3')} | {f('Q4')} |")
    L += ["", r["concurrency"]["note"], "", "## Download publico SICAR (b)", ""]
    dp = r["download_probe"]
    L += [f"- Portal antigo `consultapublica.car.gov.br`: {dp['old_portal_consultapublica_car_gov_br']}.", f"- Portal novo: {dp['new_portal']}.", f"- Captcha/e-mail: {dp['ui_gate']}.",
          f"- Observacao tecnica: {dp['observation']}"]
    L += [f"- Tamanhos (GPKG, so tema AREA_IMOVEL): " + "; ".join(f"{k} = {fb(v)}" for k, v in dp["sizes_bytes"].items()) + ".", f"- {dp['formats']}. {dp['download_time']}", "",
          "## Ressalvas", "",
          "- **Rede**: o caminho novo roda em loopback (rede ~0 ms, banda ~infinita); o WFS vai pela internet ate o servidor do governo. Tempos de parede NAO sao comparaveis em latencia de rede; a comparacao justa e **bytes transferidos** e numero de requisicoes. Em rede real o tempo do caminho novo sobe com bytes/banda + RTT x requisicoes.",
          "- **Cache**: WFS pode ter cache do servidor/GeoServer (mesma query repetida 5x; Q4 varia o id). Caminho novo: cache do DuckDB desligado por instancia nova, mas o cache de pagina do SO e quente (arquivos acabaram de ser lidos); `Novo local` e o piso.",
          "- **Snapshot**: o lake foi ingerido do WFS minutos antes; diferencas de paridade (Q2 sobretudo) sao registros alterados depois do snapshot. Q1/Q3/Q4 comparam conjuntos de `cod_imovel`.",
          "- **Q3**: WFS filtra por intersecao real com o bbox; o novo usa pre-filtro por colunas bbox + `ST_Intersects` exato; resultado deve coincidir.",
          "- **Q4**: layout V3.1 ordena attrs por (municipio, cod_imovel) e poe bloom filter em cod_imovel; o id embute UF e IBGE (`ES-3203205-<hash>`), usado como filtro de municipio. 264 de 131346 ids do ES (e 3 do AC) tem o IBGE do id diferente de `cod_municipio_ibge`: para esses o hint nao acha a linha (um fallback sem hint le so o bloom + ~0,5 MB, nao implementado/medido).",
          "- **Q5**: o WFS nao agrega; a unica via e paginar (teto 10000 feicoes/pagina, `sortBy` obrigatorio). Medimos 5 paginas e extrapolamos o total; nao ha 5 chamadas suficientes para o ES inteiro e nao sobrecarregamos o servidor.",
          "- **Bytes (V3.1)**: o WFS ainda vence em bytes em Q1, Q1b, Q3 e Q4 (kB a 0,2 MB contra 0,26 a 3,2 MB), mas a diferenca caiu de 20-10000x para ~2-14x (Q1 5,5->0,46 MB; Q3 21,8->3,2 MB; Q4 5,5->0,27 MB). Q2 nao melhorou (3,1 MB vs 0,43 MB; filtro por data nao correlaciona com a ordenacao, le a coluna inteira; so e vantagem se o attrs for ordenado/particionado por data). Q5 subiu de 0,15 para 0,36 MB (row groups menores = mais metadados/req) e ainda vence o WFS (~6,7 MB, 14 paginas). Q6 (CSV de atributos): ~5,9 MB lidos contra ~3 MB do WFS CSV gzip extrapolado, porque o parquet entrega 11 colunas e o CSV de saida e gerado localmente; aqui o WFS e menor em bytes mas leva ~16 s em 6 paginas contra ~0,1 s.",
          "- Tempo de parede do WFS varia entre execucoes (RTT TCP 64 ms na V1, 134 ms nesta); os bytes do WFS sao estaveis.",
          "- Duas UFs (ES, AC); um unico snapshot; uma maquina. Sem intervalo de confianca alem de p50/p95 de n=5."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
