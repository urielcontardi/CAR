"""Busca em português -> DSL de filtros restrita e validada -> SQL DuckDB parametrizado.
Nunca há SQL livre: todo texto (regras ou LLM) vira DSL, validar() confere, compilar() só usa listas brancas.
CLI: python busca_pt.py "imóveis pequenos em Linhares aguardando notificação" [--llm]"""
import json, os, re, sys, unicodedata, urllib.request, difflib, hashlib
from datetime import date, timedelta
from pathlib import Path
import duckdb
from criterios import sobrepoe_sql

AQUI = Path(__file__).parent
LAKE = max((AQUI / "data/lake").glob("snapshot=*"))
UFS = {"ES": "Espírito Santo", "AC": "Acre"}
STATUS = {"AT": "Ativo", "PE": "Pendente", "SU": "Suspenso", "CA": "Cancelado"}
TIPOS = {"IRU": "imóvel rural", "AST": "assentamento", "PCT": "povos e comunidades tradicionais"}
CONDICOES = ["Aguardando análise", "Em análise",
             "Analisado, aguardando atendimento a notificação",
             "Analisado, aguardando regularização ambiental (Lei nº 12.651/2012)",
             "Analisado, em regularização ambiental (Lei nº 12.651/2012)",
             "Analisado, em conformidade com a Lei nº 12.651/2012", "Analisado sem pendências",
             "Cancelado por decisão administrativa", "Cancelado por decisão judicial",
             "Cancelado por solicitação do proprietário/possuidor"]
SOBREPOE = {"embargo": "sobrepoe_embargo_ibama_ha", "ti": "sobrepoe_ti_ha", "uc": "sobrepoe_uc_ha", "prodes": "sobrepoe_prodes_pos2008_ha"}
AGRUPAR = {"municipio": "a.municipio", "uf": "a.uf", "status": "a.status", "condicao": "a.condicao", "tipo": "a.tipo"}
FORMATOS = ["csv", "geojson", "parquet", "contagem"]
CHAVES = {"uf", "municipio", "status", "condicao", "tipo", "mod_fiscal_min", "mod_fiscal_max", "area_min_ha", "area_max_ha",
          "atualizado_desde", "criado_desde", "sobreposicao_min_pct", "sobrepoe", "bbox", "agrupar_por", "formato", "limite"}
FILTROS = CHAVES - {"agrupar_por", "formato", "limite"}
MSG_NAO_SEI = ("não sei filtrar isso ainda. Sei filtrar por: uf (ES, AC), município, status (AT/PE/SU/CA), condição da análise, "
               "tipo (IRU/AST/PCT), módulos fiscais, área (ha), data de atualização/criação, sobreposição com outros CARs (%), "
               "sobreposição com embargo IBAMA, terra indígena, unidade de conservação ou desmatamento PRODES, e caixa (bbox). "
               "Posso agrupar por município/uf/status/condição/tipo e devolver csv, geojson, parquet ou contagem.")


class NaoSei(ValueError):
    """Pedido fora do que a DSL suporta (ou DSL inválida)."""


def norm(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()).strip()


def _q(sql, params=()):
    return duckdb.connect().execute(sql, list(params)).fetchall()


_MUN = None
def municipios():
    """{nome normalizado: (nome real, uf)} lido da base."""
    global _MUN
    if _MUN is None:
        rows = _q(f"select distinct municipio, uf from read_parquet('{LAKE}/uf=*/attrs.parquet') where municipio is not null")
        _MUN = {norm(m): (m, u) for m, u in rows}
    return _MUN


# ---------------------------------------------------------------- validação
def validar(dsl):
    """Confere a DSL contra listas brancas; devolve cópia normalizada ou levanta NaoSei."""
    if not isinstance(dsl, dict):
        raise NaoSei("DSL deve ser um objeto JSON")
    ruim = set(dsl) - CHAVES
    if ruim:
        raise NaoSei(f"campos não suportados: {sorted(ruim)}. " + MSG_NAO_SEI)
    o = {}
    def lista(k, v):
        v = v if isinstance(v, list) else [v]
        if not v or not all(isinstance(x, str) for x in v): raise NaoSei(f"{k}: esperava texto ou lista de textos")
        return v
    def num(k, v, lo=0, hi=1e9):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi: raise NaoSei(f"{k}: número inválido ({v!r})")
        return v
    def data(k, v):
        if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v): raise NaoSei(f"{k}: use AAAA-MM-DD")
        try: date.fromisoformat(v)
        except ValueError: raise NaoSei(f"{k}: data inexistente ({v})")
        return v
    for k, v in dsl.items():
        if v is None: continue
        if k == "uf":
            o[k] = [x.upper() for x in lista(k, v)]
            if not set(o[k]) <= set(UFS): raise NaoSei(f"uf: só há {sorted(UFS)} na base")
        elif k == "municipio":
            res = []
            for x in lista(k, v):
                if norm(x) not in municipios(): raise NaoSei(f"município '{x}' não existe na base (só ES e AC)")
                res.append(municipios()[norm(x)][0])
            o[k] = res
        elif k == "status":
            o[k] = [x.upper() for x in lista(k, v)]
            if not set(o[k]) <= set(STATUS): raise NaoSei(f"status: use {sorted(STATUS)}")
        elif k == "condicao":
            o[k] = lista(k, v)
            if not set(o[k]) <= set(CONDICOES): raise NaoSei(f"condicao desconhecida; valores: {CONDICOES}")
        elif k == "tipo":
            o[k] = [x.upper() for x in lista(k, v)]
            if not set(o[k]) <= set(TIPOS): raise NaoSei(f"tipo: use {sorted(TIPOS)}")
        elif k in ("mod_fiscal_min", "mod_fiscal_max", "area_min_ha", "area_max_ha"): o[k] = num(k, v)
        elif k == "sobreposicao_min_pct": o[k] = num(k, v, 0, 100)
        elif k in ("atualizado_desde", "criado_desde"): o[k] = data(k, v)
        elif k == "sobrepoe":
            o[k] = lista(k, v)
            if not set(o[k]) <= set(SOBREPOE): raise NaoSei(f"sobrepoe: use {sorted(SOBREPOE)}")
        elif k == "bbox":
            if not (isinstance(v, list) and len(v) == 4): raise NaoSei("bbox: [xmin, ymin, xmax, ymax] em graus")
            x0, y0, x1, y1 = (num("bbox", c, -180, 180) for c in v)
            if x0 > x1 or y0 > y1: raise NaoSei("bbox: mínimo maior que máximo")
            o[k] = [x0, y0, x1, y1]
        elif k == "agrupar_por":
            if v not in AGRUPAR: raise NaoSei(f"agrupar_por: use {sorted(AGRUPAR)}")
            o[k] = v
        elif k == "formato":
            if v not in FORMATOS: raise NaoSei(f"formato: use {FORMATOS}")
            o[k] = v
        elif k == "limite":
            if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 1_000_000: raise NaoSei("limite: inteiro de 1 a 1000000")
            o[k] = v
    if not (set(o) & FILTROS):
        raise NaoSei("nenhum filtro reconhecido. " + MSG_NAO_SEI)
    o.setdefault("formato", "contagem" if "agrupar_por" in o else "csv")
    if "agrupar_por" in o and o["formato"] != "contagem":
        raise NaoSei("agrupar_por só funciona com formato 'contagem'")
    return o


# ---------------------------------------------------------------- compilação
COLS = ["cod_imovel", "uf", "municipio", "cod_municipio_ibge", "area_ha", "mod_fiscal", "status", "condicao", "tipo", "data_criacao", "data_atualizacao"]
QCOLS = ["sobreposicao_car_pct", "sobrepoe_ti_ha", "sobrepoe_uc_ha", "sobrepoe_embargo_ibama_ha", "sobrepoe_prodes_pos2008_ha"]

def compilar(dsl):
    """DSL -> (sql, params). Só identificadores de listas brancas entram no texto do SQL; valores vão como parâmetros."""
    d = validar(dsl)
    w, p = [], []
    def em(col, vals):
        w.append(f"{col} IN ({','.join('?' * len(vals))})"); p.extend(vals)
    if "uf" in d: em("a.uf", d["uf"])
    if "municipio" in d: em("a.municipio", d["municipio"])
    if "status" in d: em("a.status", d["status"])
    if "condicao" in d: em("a.condicao", d["condicao"])
    if "tipo" in d: em("a.tipo", d["tipo"])
    for k, col, op in [("mod_fiscal_min", "a.mod_fiscal", ">="), ("mod_fiscal_max", "a.mod_fiscal", "<="), ("area_min_ha", "a.area_ha", ">="),
                       ("area_max_ha", "a.area_ha", "<="), ("sobreposicao_min_pct", "q.sobreposicao_car_pct", ">=")]:
        if k in d: w.append(f"{col} {op} ?"); p.append(d[k])
    for k, col in [("atualizado_desde", "a.data_atualizacao"), ("criado_desde", "a.data_criacao")]:
        if k in d: w.append(f"{col} >= ?"); p.append(d[k])  # datas ISO em texto comparam corretamente
    if "sobrepoe" in d:
        w.append("(" + " OR ".join(sobrepoe_sql(f"q.{SOBREPOE[s]}", "a.area_ha") for s in d["sobrepoe"]) + ")")
    if "bbox" in d:  # imóvel cuja caixa intersecta a caixa pedida
        x0, y0, x1, y1 = d["bbox"]
        w.append("a.xmax >= ? AND a.xmin <= ? AND a.ymax >= ? AND a.ymin <= ?"); p.extend([x0, x1, y0, y1])
    geo = d["formato"] == "geojson" or "bbox" in d
    ufs = d.get("uf", list(UFS))
    arq = "part" if geo else "attrs"
    paths = ", ".join(f"'{LAKE}/uf={u}/{arq}.parquet'" for u in ufs)  # u vem da lista branca UFS
    needq = any(k in d for k in ("sobreposicao_min_pct", "sobrepoe"))
    frm = f"FROM read_parquet([{paths}]) a"
    if needq:
        qp = ", ".join(f"'{LAKE}/qualidade/uf={u}/part.parquet'" for u in ufs)
        frm += f" JOIN read_parquet([{qp}]) q ON q.cod_imovel = a.cod_imovel"
    where = (" WHERE " + " AND ".join(w)) if w else ""
    if d["formato"] == "contagem":
        if "agrupar_por" in d:
            g = AGRUPAR[d["agrupar_por"]]
            sql = f"SELECT {g} AS grupo, count(*) AS n {frm}{where} GROUP BY 1 ORDER BY n DESC, grupo"
        else:
            sql = f"SELECT count(*) AS n {frm}{where}"
    else:
        sel = [f"a.{c}" for c in COLS] + ([f"q.{c}" for c in QCOLS] if needq else []) + (["ST_AsGeoJSON(a.geometry) AS geometry_geojson"] if d["formato"] == "geojson" else [])
        sql = f"SELECT {', '.join(sel)} {frm}{where} ORDER BY a.cod_imovel LIMIT {d.get('limite', 10000)}"
    return sql, p


def executar(dsl, saida=None):
    """Valida, compila e roda. Devolve dict com dsl, sql, params, colunas, linhas, n (e geojson/arquivo)."""
    d = validar(dsl)
    sql, p = compilar(d)
    cur = duckdb.connect().execute(sql, p)
    cols = [c[0] for c in cur.description]
    rows = cur.fetchall()
    r = {"dsl": d, "sql": sql, "params": p, "colunas": cols, "linhas": rows, "n": rows[0][0] if d["formato"] == "contagem" and "agrupar_por" not in d else len(rows)}
    if d["formato"] == "geojson":
        gi = cols.index("geometry_geojson")
        r["geojson"] = {"type": "FeatureCollection", "features": [
            {"type": "Feature", "geometry": json.loads(x[gi]), "properties": {c: v for c, v in zip(cols, x) if c != "geometry_geojson"}} for x in rows]}
    elif d["formato"] == "parquet":
        import pyarrow as pa, pyarrow.parquet as pq
        arq = Path(saida or AQUI / "data" / f"busca_{hashlib.sha1(json.dumps([sql, p], default=str).encode()).hexdigest()[:10]}.parquet")
        pq.write_table(pa.table({c: [x[i] for x in rows] for i, c in enumerate(cols)}), arq)
        r["arquivo"] = str(arq)
    return r


# ---------------------------------------------------------------- parser por regras
MESES = {m: i + 1 for i, m in enumerate("janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro".split())}
NUM = r"(\d+(?:[.,]\d+)?)"
def _n(s):
    return float(s.replace(".", "").replace(",", ".")) if re.search(r"\.\d{3}\b", s) else float(s.replace(",", "."))

# ordem importa: frases mais específicas primeiro; cada frase achada é removida do texto
CONDICAO_RE = [
    (r"aguardando (?:o )?atendimento (?:a|da|de|das) notifica\w*|aguardando notifica\w*|notificad\w*", CONDICOES[2]),
    (r"aguardando regulariza\w*", CONDICOES[3]), (r"em regulariza\w*", CONDICOES[4]),
    (r"em conformidade|regulares?\b", CONDICOES[5]), (r"sem pendencias", CONDICOES[6]),
    (r"aguardando analise", CONDICOES[0]), (r"em analise", CONDICOES[1]),
]

def _data_desde(t, hoje):
    m = re.search(r"ultimos? (\d+) (dias?|semanas?|mes(?:es)?)", t)
    if m:
        k = int(m.group(1)); u = m.group(2)
        return hoje - timedelta(days=k * (1 if u.startswith("d") else 7 if u.startswith("s") else 30))
    if re.search(r"ultim[oa] mes|mes passado|ultimos 30 dias", t): return hoje - timedelta(days=30)
    if re.search(r"ultima semana|semana passada", t): return hoje - timedelta(days=7)
    if re.search(r"ultimo ano|ano passado", t): return hoje - timedelta(days=365)
    m = re.search(r"desde (\d{1,2})/(\d{1,2})/(\d{4})", t)
    if m: return date(int(m[3]), int(m[2]), int(m[1]))
    m = re.search(r"desde (?:o dia )?(?:\d{1,2} de )?(" + "|".join(MESES) + r")(?: de (\d{4}))?", t)
    if m:
        mes = MESES[m.group(1)]; ano = int(m.group(2)) if m.group(2) else (hoje.year if mes <= hoje.month else hoje.year - 1)
        return date(ano, mes, 1)
    m = re.search(r"desde (\d{4})\b", t)
    return date(int(m[1]), 1, 1) if m else None

def _regras(texto, hoje):
    t = norm(texto); d = {}
    if re.search(r"\bdono|\bcpf|\bcnpj|telefone|\bquem e\b|\bnomes? d[eao]s? (?:proprietari|titular|dono)|\b(?:dos|do) (?:proprietari|titular)\w* d|\bem nome d", t):
        raise NaoSei("dados de pessoas (nome, CPF/CNPJ) não são publicados (LGPD). " + MSG_NAO_SEI)
    # UF
    ufs = [u for u in UFS if re.search(rf"\b{u}\b", texto)] + [u for u, n in UFS.items() if re.search(rf"\b{norm(n)}\b", t)]
    # município: nome inteiro na frase (o mais longo vence), senão aproximado por janelas de palavras
    mun = None
    for n in sorted(municipios(), key=len, reverse=True):
        if re.search(rf"\b{re.escape(n)}\b", t): mun = n; break
    if not mun:
        pal = t.split()
        melhor = (0.88, None)
        for i in range(len(pal)):
            for j in range(i + 1, min(i + 4, len(pal)) + 1):
                c = " ".join(pal[i:j])
                if len(c) < 5: continue
                for n in municipios():
                    r = difflib.SequenceMatcher(None, c, n).ratio()
                    if r > melhor[0] and n not in (norm(v) for v in UFS.values()): melhor = (r, n)
        mun = melhor[1]
    if not mun:  # "em Cuiabá" com nome próprio desconhecido -> avisar em vez de ignorar
        m = re.search(r"\b(?:em|no municipio de|do municipio de)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ]\w+(?: d[aeo]s? [A-ZÁÉÍÓÚÂÊÔÃÕÇ]\w+| [A-ZÁÉÍÓÚÂÊÔÃÕÇ]\w+)*)", texto)
        if m and norm(m.group(1)) not in (norm(x) for x in list(UFS) + list(UFS.values())) and not set(norm(m.group(1)).split()) & {"espirito", "santo"}:
            raise NaoSei(f"município '{m.group(1)}' não existe na base (só ES e AC). " + MSG_NAO_SEI)
    if mun:
        d["municipio"] = municipios()[mun][0]; ufs = ufs or [municipios()[mun][1]]
    if ufs: d["uf"] = sorted(set(ufs))
    # condição (remove as frases achadas para não confundir com status)
    conds = []
    for rx, val in CONDICAO_RE:
        if re.search(rx, t): conds.append(val); t = re.sub(rx, " ", t)
    if conds: d["condicao"] = conds
    st = [c for c, rx in [("AT", r"\bativ[oa]s?\b"), ("PE", r"\bpendentes?\b"), ("SU", r"\bsuspens[oa]s?\b"), ("CA", r"\bcancelad[oa]s?\b")] if re.search(rx, t)]
    if st: d["status"] = st
    tp = [c for c, rx in [("AST", r"assentament"), ("PCT", r"povos e comunidades|comunidades tradicionais|\bpct\b")] if re.search(rx, t)]
    if tp: d["tipo"] = tp
    # tamanho
    if re.search(r"pequen[oa]s? (?:produtor|propriet|imove|propriedade|cadastro)\w*|pequen[oa]s\b|agricultura familiar", t): d["mod_fiscal_max"] = 4
    if re.search(r"grandes? (?:produtor|propriet|imove|propriedade)\w*|grandes\b", t): d["mod_fiscal_min"] = 15  # Lei 8.629/93: grande > 15 MF
    m = re.search(rf"(?:ate|no maximo|menos de|abaixo de) {NUM} modulos?", t)
    if m: d["mod_fiscal_max"] = _n(m[1])
    m = re.search(rf"(?:acima de|mais de|maior(?:es)? que|pelo menos|superior a) {NUM} modulos?", t)
    if m: d["mod_fiscal_min"] = _n(m[1])
    m = re.search(rf"(?:ate|no maximo|menos de|abaixo de) {NUM} (?:hectares?|ha)\b", t)
    if m: d["area_max_ha"] = _n(m[1])
    m = re.search(rf"(?:acima de|mais de|maior(?:es)? que|pelo menos|superior a) {NUM} (?:hectares?|ha)\b", t)
    if m: d["area_min_ha"] = _n(m[1])
    # sobreposições
    sob = [k for k, rx in [("ti", r"terras? indigenas?|indigena|\bti\b|funai"), ("uc", r"unidades? de conservacao|\buc\b|\bucs\b"),
                           ("embargo", r"embarg\w*"), ("prodes", r"desmat\w*|prodes")] if re.search(rx, t)]
    if sob: d["sobrepoe"] = sob
    m = re.search(rf"sobreposi\w+ (?:\w+ ){{0,3}}?(?:acima de|mais de|maior(?:es)? que|superior a|de pelo menos|pelo menos|>=?) {NUM} ?(?:%|por ?cento)", t) \
        or re.search(rf"sobreposi\w+ (?:\w+ ){{0,3}}?{NUM} ?(?:%|por ?cento)", t) \
        or re.search(rf"(?:acima de|mais de|maior(?:es)? que) {NUM} ?(?:%|por ?cento) de sobreposi", t)
    if m: d["sobreposicao_min_pct"] = _n(m[1])
    elif re.search(r"sobreposi\w+|sobrepostos?", t) and not sob: d["sobreposicao_min_pct"] = 20  # "com sobreposição" sem número
    # datas
    desde = _data_desde(t, hoje)
    if desde:
        d["criado_desde" if re.search(r"criad|cadastrad|novos", t) and not re.search(r"atualiz|mudou|mudanc|alterad", t) else "atualizado_desde"] = desde.isoformat()
    elif re.search(r"mudou|mudanc|atualizad|alterad", t): raise NaoSei("diga o período (ex.: 'no último mês', 'desde março'). " + MSG_NAO_SEI)
    # bbox
    m = re.search(r"(?:bbox|caixa|retangulo)\D*(-?\d+\.?\d*)\D+?(-?\d+\.?\d*)\D+?(-?\d+\.?\d*)\D+?(-?\d+\.?\d*)", t)
    if m: d["bbox"] = [float(x) for x in m.groups()]
    # saída
    g = re.search(r"\bpor (municipio|uf|estado|status|situacao|condicao|tipo)\b", t)
    if g: d["agrupar_por"] = {"estado": "uf", "situacao": "status"}.get(g[1], g[1])
    if re.search(r"geojson|mapa", t): d["formato"] = "geojson"
    elif re.search(r"parquet", t): d["formato"] = "parquet"
    elif re.search(r"csv|planilha|lista|liste|listar|quais", t): d["formato"] = "csv"
    elif re.search(r"quantos|quantidade|contagem|conte\b|numero de|total de", t) or "agrupar_por" in d: d["formato"] = "contagem"
    if "agrupar_por" in d: d["formato"] = "contagem"
    return d


# ---------------------------------------------------------------- parser LLM
MODELO = "claude-haiku-4-5-20251001"

def _prompt_sistema(hoje):
    return (f"Você traduz perguntas em português para uma DSL JSON de filtros sobre cadastros CAR (SICAR) de ES e AC. Hoje é {hoje}.\n"
            "Responda SOMENTE um objeto JSON, sem texto, sem markdown. Campos permitidos (omita os não usados):\n"
            f'uf: lista de {sorted(UFS)}; municipio: nome (texto ou lista); status: lista de {sorted(STATUS)} (AT ativo, PE pendente, SU suspenso, CA cancelado); '
            f"condicao: lista com valores EXATOS de {json.dumps(CONDICOES, ensure_ascii=False)}; tipo: lista de {sorted(TIPOS)}; "
            "mod_fiscal_min, mod_fiscal_max (número; pequeno produtor = mod_fiscal_max 4); area_min_ha, area_max_ha; "
            "atualizado_desde, criado_desde (AAAA-MM-DD); sobreposicao_min_pct (0-100, sobreposição com outros CARs); "
            f"sobrepoe: lista de {sorted(SOBREPOE)} (embargo IBAMA, terra indígena, unidade de conservação, desmatamento PRODES pós-2008); "
            "bbox: [xmin,ymin,xmax,ymax] graus; agrupar_por: municipio|uf|status|condicao|tipo (exige formato contagem); formato: csv|geojson|parquet|contagem; limite: inteiro.\n"
            'Se o pedido não puder ser expresso com esses campos, responda {"nao_sei": true}.')

def interpretar_llm(texto, hoje):
    key, base = os.environ.get("ANTHROPIC_API_KEY"), os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com").rstrip("/")
    if not key: raise RuntimeError("ANTHROPIC_API_KEY ausente")
    req = urllib.request.Request(f"{base}/v1/messages", method="POST", data=json.dumps({
        "model": MODELO, "max_tokens": 500, "system": _prompt_sistema(hoje), "messages": [{"role": "user", "content": texto}]}).encode(),
        headers={"content-type": "application/json", "x-api-key": key, "Authorization": f"Bearer {key}", "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req, timeout=60) as r:
        txt = "".join(b.get("text", "") for b in json.load(r)["content"])
    txt = re.sub(r"^```(?:json)?|```$", "", txt.strip()).strip()
    try: d = json.loads(txt)
    except json.JSONDecodeError: raise NaoSei("o LLM não devolveu JSON válido; descartado")
    if isinstance(d, dict) and d.get("nao_sei"): raise NaoSei(MSG_NAO_SEI)
    return d


def interpretar(texto, usar_llm=False, hoje=None):
    """Texto em português -> DSL validada. Levanta NaoSei se não der."""
    hoje = hoje or date.today()
    if not isinstance(texto, str) or not texto.strip(): raise NaoSei(MSG_NAO_SEI)
    return validar(interpretar_llm(texto, hoje) if usar_llm else _regras(texto, hoje))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--llm"]
    if not args: sys.exit(__doc__)
    try:
        dsl = interpretar(" ".join(args), usar_llm="--llm" in sys.argv)
        r = executar(dsl)
    except NaoSei as e:
        sys.exit(f"Desculpe, {e}")
    print("DSL:", json.dumps(r["dsl"], ensure_ascii=False)); print("SQL:", r["sql"]); print("PARAMS:", r["params"])
    print("RESULTADO:", r["n"], "linhas" if r["dsl"]["formato"] != "contagem" or "agrupar_por" in r["dsl"] else "imóveis")
    for l in r["linhas"][:15]: print("  ", l[:6] if len(l) > 6 else l)
    if "arquivo" in r: print("arquivo:", r["arquivo"])
