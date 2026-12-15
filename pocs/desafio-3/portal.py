"""OpenCAR Dados: portal de dados para desenvolvedores/pesquisadores (complementa o DSP oficial; prototipo nao oficial).
Rodar: ../../.venv/bin/uvicorn portal:app --port 8094      (deps: fastapi uvicorn duckdb pyarrow markdown)
Reusa busca_pt (interpretar/validar/compilar/executar), gargalos (resumos), changeset (--desde), criterios, dicionario.json."""
import csv, hashlib, io, json, os, re, tempfile
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import duckdb, markdown
from fastapi import Body, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

import changeset, criterios, gargalos
from busca_pt import COLS, FILTROS, LAKE, UFS, NaoSei, compilar, executar, interpretar, validar

AQUI = Path(__file__).resolve().parent
WEB = AQUI / "web_v3"
LAKE_ROOT = AQUI / "data" / "lake"
SNAP = LAKE.name.split("=")[1]
MAX_MAPA, LIM_DL = 5000, {"csv": 200000, "parquet": 200000, "geojson": 20000}
COD_RE = re.compile(r"^[A-Z]{2}-\d{4,8}-[A-Za-z0-9]{8,64}$")
DIC = json.loads((AQUI / "dicionario.json").read_text(encoding="utf-8"))
CAMPO = {c["nome"]: c for c in DIC["campos"]}

app = FastAPI(title="OpenCAR Dados - API", version="0.1",
              description="Protótipo InovaCAR (não oficial). Consulta em português compilada para um filtro (DSL) validado, "
                          "imóvel, mudanças, gargalos e dicionário sobre arquivos Parquet estáticos. Complementa o DSP/SICAR oficial.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "HEAD", "POST"], expose_headers=["Content-Range", "Accept-Ranges", "Content-Length"])


def dbq(sql, p=()):
    cur = duckdb.connect().execute(sql, list(p)); cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def lj(path):
    return json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else {}


def uf_ok(uf):
    uf = uf.upper()
    if uf not in UFS: raise HTTPException(404, f"UF '{uf}' fora da base; disponíveis: {sorted(UFS)}")
    return uf


# ---------------------------------------------------------------- consulta
def filtros_de(d): return {k: v for k, v in d.items() if k in FILTROS}


def sql_publico(sql, params, base):
    """SQL sem '?' e com URLs publicas em vez de caminhos locais (para copiar e rodar fora daqui)."""
    it = iter(params)
    lit = lambda v: f"'{str(v).replace(chr(39), chr(39) * 2)}'" if isinstance(v, str) else str(v)
    return re.sub(r"\?", lambda _: lit(next(it)), sql).replace(str(LAKE), f"{base}/lake/{LAKE.name}")


def snippets(sql_pub):
    spatial = "part.parquet" in sql_pub
    py = ("import duckdb\ncon = duckdb.connect()\n" + ("con.sql(\"INSTALL spatial; LOAD spatial\")\n" if spatial else "") +
          f'df = con.sql("""\n{sql_pub}\n""").df()   # lê só os trechos necessários do Parquet via HTTP Range\nprint(df.head())')
    r = ("library(duckdb)\ncon <- dbConnect(duckdb())\n" + ("dbExecute(con, \"INSTALL spatial; LOAD spatial\")\n" if spatial else "") +
         f'df <- dbGetQuery(con, "{sql_pub.replace(chr(34), chr(92) + chr(34))}")\nhead(df)')
    return {"python": py, "r": r, "qgis": (
        "1. Clique em 'GeoJSON' ou 'GeoParquet' acima: o arquivo já contém exatamente este filtro.\n"
        "2. No QGIS: Camada > Adicionar camada > Adicionar camada vetorial e escolha o arquivo baixado (ou arraste-o para o mapa).\n"
        "3. Para consultar o arquivo estático direto, use a fonte /vsicurl/<URL do part.parquet da UF> (GDAL 3.5+), "
        "e aplique o filtro SQL desta consulta em Propriedades > Fonte > Filtro (só colunas de atributo).")}


def rodar(dsl, base):
    d = validar(dsl)
    f = filtros_de(d)
    if "agrupar_por" in d:
        r = executar(d)
        linhas = r["linhas"]
        res = {"n": sum(x[1] for x in linhas), "grupos": len(linhas), "colunas": r["colunas"], "linhas": linhas[:100], "geojson": None, "agrupado": True}
        sql, p = compilar(d)
    else:
        n = executar({**f, "formato": "contagem"})["n"]
        t = executar({**f, "formato": "csv", "limite": 100})
        mapa = executar({**f, "formato": "geojson", "limite": MAX_MAPA})["geojson"] if n else {"type": "FeatureCollection", "features": []}
        res = {"n": n, "colunas": t["colunas"], "linhas": t["linhas"], "geojson": mapa, "agrupado": False, "mapa_truncado": n > MAX_MAPA}
        sql, p = compilar({**f, "formato": "csv", "limite": LIM_DL["csv"]})
    dl = f"dsl={quote(json.dumps(d, ensure_ascii=False))}"
    return {"dsl": d, **res, "sql": sql, "params": p, "codigo": snippets(sql_publico(sql, p, base)),
            "downloads": {k: f"/api/download?formato={k}&{dl}" for k in (["csv", "parquet"] if res["agrupado"] else ["csv", "geojson", "parquet"])},
            "limites_download": LIM_DL, "metodologia": "/evidencias#consulta"}


def erro422(e): return JSONResponse({"erro": str(e)}, status_code=422)


@app.get("/api/busca", tags=["busca"], summary="Pergunta em português -> filtro (DSL) -> resultado")
def api_busca_get(request: Request, q: str = Query(..., description="Ex.: imóveis pequenos em Linhares aguardando notificação"),
                  llm: bool = Query(False, description="usar IA (Haiku) em vez do parser por regras; exige ANTHROPIC_API_KEY")):
    if llm and not os.environ.get("ANTHROPIC_API_KEY"): return JSONResponse({"erro": "IA indisponível: ANTHROPIC_API_KEY não configurada neste servidor."}, status_code=503)
    try:
        return rodar(interpretar(q, usar_llm=llm), str(request.base_url).rstrip("/"))
    except NaoSei as e: return erro422(e)
    except Exception as e:
        if llm: return JSONResponse({"erro": f"falha ao chamar a IA: {e!r}"[:300]}, status_code=502)
        raise


@app.post("/api/busca", tags=["busca"], summary="DSL (filtro estruturado) -> resultado")
def api_busca_post(request: Request, dsl: dict = Body(..., examples=[{"uf": ["AC"], "sobrepoe": ["ti"]}])):
    try: return rodar(dsl, str(request.base_url).rstrip("/"))
    except NaoSei as e: return erro422(e)


@app.get("/api/download", tags=["busca"], summary="Baixa exatamente o filtro (CSV, GeoJSON ou GeoParquet)")
def api_download(formato: str = Query(..., pattern="^(csv|geojson|parquet)$"), dsl: str = Query(..., description="DSL em JSON")):
    try:
        d = validar(json.loads(dsl)); f = filtros_de(d)
        lim = d.get("limite") or LIM_DL[formato]
        if "agrupar_por" in d:
            if formato == "geojson": raise NaoSei("resultado agrupado não tem geometria")
            r = executar(d); cols, rows = r["colunas"], r["linhas"]
            if formato == "parquet":
                import pyarrow as pa, pyarrow.parquet as pq
                b = io.BytesIO(); pq.write_table(pa.table({c: [x[i] for x in rows] for i, c in enumerate(cols)}), b)
                return Response(b.getvalue(), media_type="application/octet-stream", headers={"Content-Disposition": 'attachment; filename="opencar.parquet"'})
        elif formato == "csv":
            r = executar({**f, "formato": "csv", "limite": lim}); cols, rows = r["colunas"], r["linhas"]
        elif formato == "geojson":
            g = executar({**f, "formato": "geojson", "limite": lim})["geojson"]
            return Response(json.dumps(g), media_type="application/geo+json", headers={"Content-Disposition": 'attachment; filename="opencar.geojson"'})
        else:  # GeoParquet: mesma consulta do geojson, mas devolve a geometria nativa (duckdb escreve metadado 'geo')
            sql, p = compilar({**f, "formato": "geojson", "limite": lim})
            sql = sql.replace("ST_AsGeoJSON(a.geometry) AS geometry_geojson", "a.geometry")
            con = duckdb.connect(); con.execute("CREATE TEMP TABLE r AS " + sql, p)
            fd, tmp = tempfile.mkstemp(suffix=".parquet"); os.close(fd)
            con.execute(f"COPY r TO '{tmp}' (FORMAT parquet, COMPRESSION zstd)")
            data = Path(tmp).read_bytes(); os.unlink(tmp)
            return Response(data, media_type="application/octet-stream", headers={"Content-Disposition": 'attachment; filename="opencar.geoparquet"'})
        s = io.StringIO(); w = csv.writer(s); w.writerow(cols); w.writerows(rows)
        return Response(s.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": 'attachment; filename="opencar.csv"'})
    except (NaoSei, json.JSONDecodeError) as e: return erro422(e)


# ---------------------------------------------------------------- imovel
def _fontes(uf): return lj(LAKE / "qualidade" / "qualidade_fontes.json").get("ufs", {}).get(uf, {})


@app.get("/api/imovel/{cod_imovel}", tags=["imóvel"], summary="Ficha de um imóvel: atributos, qualidade (indícios), geometria")
def api_imovel(cod_imovel: str):
    if not COD_RE.match(cod_imovel): raise HTTPException(422, "código de imóvel inválido (ex.: AC-1200013-0018F310993D476B...)")
    uf = cod_imovel[:2]; uf_ok(uf)
    a = dbq(f"select * exclude (geometry, xmin, ymin, xmax, ymax, snapshot), ST_AsGeoJSON(geometry) g from read_parquet('{LAKE}/uf={uf}/part.parquet') where cod_imovel = ?", [cod_imovel])
    if not a: raise HTTPException(404, "imóvel não encontrado nesta base (ES e AC, snapshot " + SNAP + ")")
    a = a[0]; geom = json.loads(a.pop("g"))
    q = dbq(f"select * from read_parquet('{LAKE}/qualidade/uf={uf}/part.parquet') where cod_imovel = ?", [cod_imovel])[0]
    fo = _fontes(uf)
    inds = []
    for k, col, nome in [("ti", "sobrepoe_ti_ha", "Terra Indígena (FUNAI)"), ("uc", "sobrepoe_uc_ha", "Unidade de Conservação (MMA/CNUC via INPE)"),
                         ("embargo", "sobrepoe_embargo_ibama_ha", "Área embargada (IBAMA)"), ("prodes", "sobrepoe_prodes_pos2008_ha", "Desmatamento PRODES pós-2008 (INPE)")]:
        ha = q[col]
        rel = None if ha is None else bool(ha >= criterios.SOBREPOE_MIN_HA and ha >= criterios.SOBREPOE_MIN_PCT_AREA / 100 * a["area_ha"])
        inds.append({"id": k, "rotulo": nome, "ha": ha, "relevante": rel, "fonte": fo.get(k, {}).get("fonte"), "data_coleta": fo.get(k, {}).get("data_coleta")})
    attrs = []
    for k, v in a.items():
        c = CAMPO.get(k, {})
        attrs.append({"campo": k, "valor": v, "explicacao": c.get("valores_permitidos", {}).get(str(v)) or c.get("descricao"), "unidade": c.get("unidade")})
    mud = []
    cs = list(LAKE_ROOT.glob("eventos/uf=*/eventos.parquet"))
    if cs: mud = dbq(f"select data_evento, op, de_condicao, para_condicao from read_parquet('{cs[0].parent.parent}/uf={uf}/eventos.parquet') where cod_imovel = ? order by 1", [cod_imovel])
    return {"cod_imovel": cod_imovel, "snapshot": SNAP, "atributos": attrs, "geometria": geom,
            "qualidade": {"aviso": "Indício para análise, não decisão.", "criterio": criterios.TEXTO, "sobreposicao_car_pct": q["sobreposicao_car_pct"],
                          "n_vizinhos_sobrepostos": q["n_vizinhos_sobrepostos"], "geometria_valida": q["geom_valida"], "indicadores": inds, "metodologia": "/evidencias#qualidade"},
            "ultima_atualizacao": a["data_atualizacao"], "mudancas": mud, "tem_changeset": bool(mud),
            "link_mudancas": f"/mudancas?uf={uf}&desde={(a['data_atualizacao'] or SNAP)[:10]}"}


# ---------------------------------------------------------------- mudancas
def artefatos(uf):
    n = dbq(f"select count(*) n from read_parquet('{LAKE}/uf={uf}/attrs.parquet')")[0]["n"]
    return [{**r, "pct": round(100 * r["n"] / n, 1)} for r in dbq(
        f"select substr(data_atualizacao,1,10) data, count(*) n from read_parquet('{LAKE}/uf={uf}/attrs.parquet') group by 1 having count(*) > 0.05*{n} order by 1")]


def arquivos_changeset():
    out = []
    for p in sorted(LAKE_ROOT.glob("changesets/uf=*/*.parquet")):
        j = p.with_suffix(".json"); rel = p.relative_to(LAKE_ROOT).as_posix()
        out.append({"uf": p.parent.name[3:], "arquivo": p.name, "url": f"/lake/{rel}", "bytes": p.stat().st_size,
                    "resumo_url": f"/lake/{j.relative_to(LAKE_ROOT).as_posix()}" if j.exists() else None, "ops": lj(j).get("ops")})
    return out


@app.get("/api/mudancas", tags=["mudanças"], summary="O que mudou desde uma data (modo rápido, APROXIMADO) + changesets diários")
def api_mudancas(uf: str = Query("ES"), desde: str = Query(None, description="AAAA-MM-DD; padrão: 30 dias antes do snapshot")):
    uf = uf_ok(uf)
    desde = desde or (date.fromisoformat(SNAP) - timedelta(days=30)).isoformat()
    try: date.fromisoformat(desde)
    except ValueError: raise HTTPException(422, "desde: use AAAA-MM-DD")
    n = changeset.desde(LAKE_ROOT, uf, SNAP, desde)
    a = f"read_parquet('{LAKE}/uf={uf}/attrs.parquet')"
    lista = dbq(f"select cod_imovel, municipio, condicao, status, area_ha, substr(data_atualizacao,1,10) data_atualizacao from {a} where data_atualizacao >= ? order by data_atualizacao desc, cod_imovel limit 100", [desde])
    por_mun = dbq(f"select municipio, count(*) n from {a} where data_atualizacao >= ? group by 1 order by 2 desc limit 10", [desde])
    por_cond = dbq(f"select condicao, count(*) n from {a} where data_atualizacao >= ? group by 1 order by 2 desc", [desde])
    av = [x for x in artefatos(uf) if x["data"] >= desde]
    return {"uf": uf, "desde": desde, "snapshot": SNAP, "n": n, "aproximado": True,
            "aviso": "Modo aproximado: conta cadastros com data_atualizacao >= data. Não captura exclusões nem edições sem data; com 1 snapshot não há diff real.",
            "artefatos": av, "por_municipio": por_mun, "por_condicao": por_cond, "lista": lista, "changesets": arquivos_changeset(), "metodologia": "/evidencias#mudancas"}


# ---------------------------------------------------------------- gargalos / dicionario
@app.get("/api/gargalos/{uf}", tags=["gargalos"], summary="Visão gerencial: funil, idade na etapa (proxy), coortes, ranking, pequenos")
def api_gargalos(uf: str):
    uf = uf_ok(uf)
    r = lj(LAKE / "gargalos" / f"resumo_{uf}.json")
    if not r: raise HTTPException(404, "rode gargalos.py " + uf)
    return {**r, "artefatos": artefatos(uf), "criterio_sobreposicao": criterios.TEXTO, "backlog": list(gargalos.BACKLOG), "metodologia": "/evidencias#gargalos"}


@app.get("/api/config", tags=["busca"], summary="Capacidades do servidor (IA disponível?)")
def api_config(): return {"llm": bool(os.environ.get("ANTHROPIC_API_KEY")), "snapshot": SNAP, "ufs": sorted(UFS)}


@app.get("/api/dicionario", tags=["dicionário"], summary="Dicionário de dados completo (JSON)")
def api_dicionario(): return DIC


@lru_cache(maxsize=256)
def _sha(path, mtime):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


@app.get("/api/dados", tags=["dados"], summary="Arquivos estáticos do lake com tamanho e sha256 + manifesto")
def api_dados():
    grupos = [("Atributos por UF (leve, sem geometria)", "snapshot=*/uf=*/attrs.parquet"), ("GeoParquet por UF (atributos + geometria)", "snapshot=*/uf=*/part.parquet"),
              ("Qualidade por UF (indícios de sobreposição)", "snapshot=*/qualidade/uf=*/part.parquet"),
              ("Qualidade: fontes e resumo", "snapshot=*/qualidade/*.json"), ("Gargalos (vistas pré-calculadas)", "snapshot=*/gargalos/*"),
              ("Manifesto", "snapshot=*/manifest.json"), ("Changesets diários", "changesets/uf=*/*"), ("Eventos (log de transições)", "eventos/uf=*/*"), ("Dicionário", "dicionario_campos.json")]
    out = []
    for nome, pat in grupos:
        for p in sorted(LAKE_ROOT.glob(pat)):
            out.append({"grupo": nome, "caminho": p.relative_to(LAKE_ROOT).as_posix(), "url": "/lake/" + p.relative_to(LAKE_ROOT).as_posix(),
                        "bytes": p.stat().st_size, "sha256": _sha(str(p), p.stat().st_mtime)})
    return {"snapshot": SNAP, "arquivos": out, "manifesto": lj(LAKE / "manifest.json"), "metodologia": "/evidencias#completude"}


# ---------------------------------------------------------------- paginas HTML
def rodape():
    fo = _fontes("AC") or {}
    ds = sorted({v.get("data_coleta") for v in fo.values() if isinstance(v, dict) and v.get("data_coleta")})
    return (f"SICAR/SFB (WFS geoserver.car.gov.br, snapshot {SNAP}); FUNAI (TIs), MMA/CNUC via INPE TerraBrasilis (UCs), IBAMA PAMGIA (embargos), "
            f"INPE PRODES (desmatamento), coletados em {', '.join(ds) or SNAP}.")


def pagina(nome, titulo, conteudo=None):
    lay = (WEB / "layout.html").read_text(encoding="utf-8")
    corpo = conteudo if conteudo is not None else (WEB / f"{nome}.html").read_text(encoding="utf-8")
    return HTMLResponse(lay.replace("{{titulo}}", titulo).replace("{{conteudo}}", corpo).replace("{{fontes}}", rodape()).replace("{{snapshot}}", SNAP))


def _tabela(cab, linhas):
    h = "".join(f"<th scope='col'>{c}</th>" for c in cab)
    return f"<div class='tbl-wrap'><table class='tbl'><thead><tr>{h}</tr></thead><tbody>" + "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas) + "</tbody></table></div>"


def evidencias_html():
    man = lj(LAKE / "manifest.json").get("ufs", {}); fo = lj(LAKE / "qualidade" / "qualidade_fontes.json"); rs = lj(LAKE / "qualidade" / "resumo.json")
    comp = _tabela(["UF", "Linhas no lake", "numberMatched (WFS)", "Completa?", "Baixado em", "Tempo (s)", "sha256 do part.parquet"],
                   [[u, f"{m['row_count']:,}".replace(",", "."), f"{m['number_matched']:,}".replace(",", "."), "sim (iguais)" if m["row_count"] == m["number_matched"] else "NÃO",
                     m["timestamp"][:19], m["download_and_build_seconds"], f"<code>{m['sha256'][:16]}…</code>"] for u, m in man.items()])
    fontes = _tabela(["UF", "Base", "Fonte / camada", "Data da coleta", "Feições"],
                     [[u, k, f"{v['fonte']} (<code>{v['camada']}</code>)", v.get("data_coleta"), v.get("n_geometrias")] for u, d in fo.get("ufs", {}).items() for k, v in d.items()])
    res = _tabela(["UF", "Imóveis", "CAR ≥20% sobreposto", "TI (indício)", "UC (indício)", "Embargo IBAMA (indício)", "PRODES pós-2008 (indício)"],
                  [[u, r["n_imoveis"], r["sobreposicao_car_ge_20pct"], r["ti_indicio"], r["uc_indicio"], r["embargo_ibama_indicio"], r["prodes_pos2008_indicio"]] for u, r in rs.get("ufs", {}).items()])
    bench = markdown.markdown((AQUI / "data" / "benchmark_v3.md").read_text(encoding="utf-8"), extensions=["tables"]).replace("<h1>", "<h3>").replace("</h1>", "</h3>")
    arts = " ".join(f"{u}: {x['n']} cadastros ({x['pct']}%) com data_atualizacao {x['data']};" for u in UFS for x in artefatos(u))
    return f"""<h1>Evidências e metodologia</h1>
<p class="lead">Única página com números de desempenho. Cada número do portal aponta para uma seção daqui. Scripts reprodutíveis estão na pasta <code>pocs/desafio-3/</code> do repositório.</p>
<nav aria-label="Seções" class="chips"><a href="#consulta">Consulta</a> <a href="#criterio">Critério de sobreposição</a> <a href="#qualidade">Camada de qualidade</a> <a href="#gargalos">Gargalos</a> <a href="#mudancas">Mudanças</a> <a href="#completude">Completude</a> <a href="#benchmark">Benchmark</a> <a href="#lgpd">LGPD</a></nav>
<section id="consulta"><h2>Como a consulta em português funciona</h2><p>O texto vira um filtro estruturado (DSL) por regras determinísticas (<code>busca_pt.py</code>). O filtro é validado contra listas brancas e compilado em SQL <em>parametrizado</em>: nenhum texto livre chega ao SQL. A opção “usar IA (Haiku)” só troca o interpretador; a saída passa pelo mesmo validador. Testes: <code>test_busca_pt.py</code>.</p></section>
<section id="criterio"><h2>Critério único de “sobreposição relevante”</h2><p>{criterios.TEXTO}. Definido uma vez em <code>criterios.py</code> e usado na busca, nos gargalos e nos resumos. É um <strong>indício para análise, não decisão</strong>: não equivale à regra do MCR nem a parecer jurídico.</p></section>
<section id="qualidade"><h2>Camada de qualidade: fontes e limiares</h2>{fontes}<p>Sobreposição entre CARs: união das interseções com os demais imóveis (IRU) da mesma UF, em projeção Albers de área igual (SIRGAS2000). Risco de CAR = sobreposição ≥ 20% da área. PRODES: apenas ano ≥ 2009 (após 22/07/2008).</p><h3>Contagens (critério acima)</h3>{res}</section>
<section id="gargalos"><h2>Gargalos</h2><p>{gargalos.SCORE_TXT}</p><p>Idade na etapa = {gargalos.ROTULO_IDADE}. Com um único snapshot só há visão transversal; transições reais exigem ≥ 2 snapshots (<code>changeset.py</code>).</p>
<p><strong>Artefato de dados:</strong> parte dos cadastros tem <code>data_atualizacao</code> igual a uma data de carga em massa ({arts or 'nenhum detectado'}). Isso distorce a “idade” desses cadastros e as contagens “desde” uma data anterior.</p></section>
<section id="mudancas"><h2>Mudanças</h2><p>Modo rápido (<code>changeset.py --desde</code>): conta cadastros com <code>data_atualizacao ≥ data</code> no snapshot mais recente. É <strong>aproximado</strong>: não vê exclusões nem edições sem data. O changeset diário real (estilo LINZ) compara dois snapshots e lista inserções, atualizações e exclusões.</p></section>
<section id="completude"><h2>Completude da ingestão</h2><p>Critério: linhas ingeridas = <code>numberMatched</code> do WFS no momento do download.</p>{comp}</section>
<section id="benchmark"><h2>Benchmark honesto</h2><div class="br-message warning" role="note"><div class="content"><strong>Onde o WFS atual ganha:</strong> em bytes transferidos nas perguntas pontuais (Q1, Q1b, Q3, Q4) o WFS ainda vence; o formato estático ganha em agregações, paginação extensa (Q5, Q6) e em carga concorrente. Medidas em loopback, 2 UFs, 1 snapshot, 1 máquina.</div></div><div class="md">{bench}</div></section>
<section id="lgpd"><h2>LGPD</h2><p>{DIC['lgpd']}</p></section>"""


for rota, nome, titulo in [("/", "consulta", "Consulta"), ("/mudancas", "mudancas", "O que mudou"), ("/gargalos", "gargalos", "Gargalos"),
                           ("/dados", "dados", "Dados abertos"), ("/dicionario", "dicionario", "Dicionário de dados")]:
    app.get(rota, response_class=HTMLResponse, include_in_schema=False)((lambda n, t: (lambda: pagina(n, t)))(nome, titulo))


@app.get("/imovel/{cod_imovel}", response_class=HTMLResponse, include_in_schema=False)
def pg_imovel(cod_imovel: str): return pagina("imovel", "Imóvel")


@app.get("/evidencias", response_class=HTMLResponse, include_in_schema=False)
def pg_evid(): return pagina("evidencias", "Evidências e metodologia", evidencias_html())


app.mount("/lake", StaticFiles(directory=LAKE_ROOT), name="lake")  # Range (206) suportado pelo Starlette
app.mount("/web", StaticFiles(directory=WEB), name="web")
