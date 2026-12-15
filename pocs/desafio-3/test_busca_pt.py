"""Testes da busca em português. Rodar: ../../.venv/bin/python test_busca_pt.py"""
import json, os
from datetime import date
import duckdb
from busca_pt import interpretar, validar, compilar, executar, NaoSei, LAKE, MSG_NAO_SEI

HOJE = date(2026, 12, 15)
def I(t, **kw): return interpretar(t, hoje=HOJE, **kw)
def sql1(q, p=()): return duckdb.connect().execute(q, list(p)).fetchone()[0]
ATTRS = f"read_parquet('{LAKE}/uf=*/attrs.parquet')"

# 1 pesquisador: pequenos em Linhares aguardando notificação
d = I("imóveis pequenos em Linhares aguardando notificação")
assert d["municipio"] == ["Linhares"] and d["uf"] == ["ES"] and d["mod_fiscal_max"] == 4
assert d["condicao"] == ["Analisado, aguardando atendimento a notificação"]
r = executar(d)
esperado = sql1(f"select count(*) from {ATTRS} where municipio='Linhares' and mod_fiscal<=4 and condicao like '%atendimento a notifica%'")
assert r["n"] == esperado, (r["n"], esperado)  # pode ser 0: Linhares não tem esse caso hoje

# 2 analista de banco: contagem por município no AC com sobreposição > 20%
d = I("quantos cadastros por município no Acre com sobreposição acima de 20%")
assert d == {"uf": ["AC"], "sobreposicao_min_pct": 20, "agrupar_por": "municipio", "formato": "contagem"}, d
r = executar(d)
assert sum(x[1] for x in r["linhas"]) == 42165 and len(r["linhas"]) == 22  # = resumo.json (qualidade)

# 3 jornalista: o que mudou no ES no último mês
d = I("o que mudou no ES no último mês")
assert d["uf"] == ["ES"] and d["atualizado_desde"] == "2026-11-15"
r = executar({**d, "formato": "contagem"})
assert r["n"] == sql1(f"select count(*) from {ATTRS} where uf='ES' and data_atualizacao>='2026-11-15'") == 10726

# 4 gestor estadual: terra indígena no AC
d = I("imóveis que encostam em terra indígena no AC")
assert d["uf"] == ["AC"] and d["sobrepoe"] == ["ti"]
assert executar(d)["n"] == 162  # SQL independente: ti>=1ha e >=1% da area (= resumo.json ti_indicio)

# 5 embargo + pequenos, sem acento no município
d = I("pequenos produtores com embargo do IBAMA em Cruzeiro do Sul")
assert d["municipio"] == ["Cruzeiro do Sul"] and d["sobrepoe"] == ["embargo"] and d["mod_fiscal_max"] == 4
assert executar({**d, "formato": "contagem"})["n"] >= 0

# 6 aproximado (erro de digitação) e sem acento
assert I("quantos imóveis em Atilio Vivacqua")["municipio"] == ["Atílio Vivácqua"]
assert I("quantos imóveis em Cachoeiro de Itapemirim")["municipio"] == ["Cachoeiro de Itapemirim"]
assert I("quantos imóveis em Rio Brnco")["municipio"] == ["Rio Branco"]

# 7 status + tipo
d = I("quantos cadastros cancelados de assentamento no Espírito Santo")
assert d["status"] == ["CA"] and d["tipo"] == ["AST"] and d["uf"] == ["ES"] and d["formato"] == "contagem"
assert executar(d)["n"] >= 0

# 8 módulos e data "desde março"
d = I("imóveis com até 2 módulos fiscais atualizados desde março no AC")
assert d["mod_fiscal_max"] == 2 and d["atualizado_desde"] == "2026-03-01"
r = executar({**d, "formato": "contagem"})
assert 0 < r["n"] < 63370

# 9 desmatamento + UC por município
d = I("quantos imóveis por município no ES sobrepõem unidade de conservação ou desmatamento")
assert set(d["sobrepoe"]) == {"uc", "prodes"} and d["agrupar_por"] == "municipio"
assert sum(x[1] for x in executar(d)["linhas"]) == 10696  # SQL independente (uc OR prodes, >=1 ha e >=1% da area)

# 10 formatos: geojson e parquet
d = I("mapa dos imóveis pendentes em Bujari", )
assert d["formato"] == "geojson" and d["status"] == ["PE"]
g = executar({**d, "limite": 3})
assert g["geojson"]["type"] == "FeatureCollection" and len(g["geojson"]["features"]) <= 3 and "SELECT" in g["sql"]
p = executar({"uf": "AC", "municipio": "Bujari", "formato": "parquet", "limite": 5}, saida="/tmp/busca_test.parquet")
assert os.path.exists(p["arquivo"]) and p["n"] == 5

# 11 bbox compila com parâmetros
sql, par = compilar({"uf": "AC", "bbox": [-68, -10.5, -67.5, -10]})
assert "a.xmax >= ?" in sql and "part.parquet" in sql and par[-4:] == [-68, -67.5, -10.5, -10]
assert executar({"uf": "AC", "bbox": [-68, -10.5, -67.5, -10], "formato": "contagem"})["n"] > 0

# 12 não sei filtrar
for q in ["quem é o dono do imóvel AC-1200013-ABC", "mostre o CPF dos proprietários em Rio Branco", "imóveis em Cuiabá", "bom dia"]:
    try: I(q); assert False, q
    except NaoSei as e: assert "não sei filtrar" in MSG_NAO_SEI and ("Sei filtrar" in str(e) or "não existe" in str(e)), (q, str(e))

# injeção: nada do texto chega ao SQL; valores só como parâmetros ou rejeitados
atk = "imóveis em Rio Branco'; DROP TABLE imoveis; --"
d = I(atk); sql, par = compilar(d)
assert "DROP" not in sql and "--" not in sql and ";" not in sql
for ruim in [{"municipio": "x'; DROP TABLE a;--"}, {"uf": "ES'; DROP"}, {"condicao": ["' OR 1=1 --"]}, {"agrupar_por": "uf; DROP TABLE x"},
             {"formato": "csv; DROP"}, {"sql": "select 1"}, {"limite": "1; DROP"}, {"atualizado_desde": "2026-01-01'; --"}, {"bbox": ["0", 0, 0, 0]}, {}]:
    try: validar(ruim); assert False, ruim
    except NaoSei: pass
# LLM malicioso: campo extra/SQL é barrado pelo mesmo validador
try: validar({"uf": "ES", "where": "1=1; DROP TABLE x"}); assert False
except NaoSei: pass
sql, par = compilar({"uf": "ES", "municipio": "Linhares"})
assert "Linhares" not in sql and "Linhares" in par

print("OK: testes de regras passaram")

# LLM (opcional): só roda se houver chave; a DSL passa pelo mesmo validador
if os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("RODAR_LLM") == "1":
    for q in ["imóveis pequenos em Linhares aguardando notificação", "quantos cadastros por município no Acre com sobreposição acima de 20%", "o que mudou no ES no último mês"]:
        try:
            d = interpretar(q, usar_llm=True, hoje=HOJE); r = executar(d)
            print("LLM:", q, "->", json.dumps(d, ensure_ascii=False), "| n =", r["n"])
        except Exception as e: print("LLM falhou:", q, repr(e)[:200])
