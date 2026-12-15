"""Raio-X do Gargalo: funil, idade na etapa (proxy), coortes, ranking e transicoes do CAR por UF.

  python gargalos.py ES AC [--check] [--snapshot 2026-12-15]
Funcoes puras (retornam list[dict]) para a API importar. Saida: snapshot=<d>/gargalos/{resumo_<UF>.json,<vista>_<UF>.parquet}
Limite honesto: com 1 snapshot so ha vista transversal; idade = dias desde data_atualizacao (proxy), nao tempo exato no estado.
"""
import argparse, json
from pathlib import Path
import duckdb
from criterios import sobrepoe_sql, TEXTO as CRITERIO_TXT

LAKE = Path(__file__).resolve().parent / "data" / "lake"
SNAP = sorted(p.name.split("=")[1] for p in LAKE.glob("snapshot=*"))[-1]
ETAPAS = [  # (rotulo, prefixo da condicao no CAR), na ordem do pipeline
    ("1 Aguardando analise", "Aguardando análise"),
    ("2 Em analise", "Em análise"),
    ("3 Analisado, aguardando notificacao", "Analisado, aguardando atendimento"),
    ("4 Analisado, aguardando regularizacao", "Analisado, aguardando regulariza"),
    ("5 Em regularizacao", "Analisado, em regulariza"),
    ("6 Conforme / sem pendencias", "Analisado, em conformidade"),
    ("6 Conforme / sem pendencias", "Analisado sem pendências"),
    ("9 Cancelado", "Cancelado"),
    ("9 Suspenso", "Suspenso"),
]
BACKLOG = ("1 Aguardando analise", "2 Em analise", "3 Analisado, aguardando notificacao")
ROTULO_IDADE = "dias desde a ultima atualizacao do cadastro (PROXY; nao e o tempo exato no estado)"
SCORE_TXT = ("score_municipio = soma, sobre imoveis do backlog (etapas 1-3), de (1 + idade_anos) x (1 + n_riscos); "
             "idade_anos = anos desde data_atualizacao; n_riscos = #{sobreposicao_car>=20%, embargo IBAMA, TI, UC, PRODES pos-2008}, "
             "cada sobreposicao so conta se >= 1 ha E >= 1% da area do imovel.")


def _case():
    w = " ".join(f"WHEN condicao LIKE '{p}%' THEN '{r}'" for r, p in ETAPAS)
    return f"CASE {w} ELSE '8 Outra' END"


def _base(uf, snap=SNAP):
    """CTE com atributos + etapa + idades + riscos (ha>=1 e >=1% da area)."""
    a = LAKE / f"snapshot={snap}" / f"uf={uf}" / "attrs.parquet"
    q = LAKE / f"snapshot={snap}" / "qualidade" / f"uf={uf}" / "part.parquet"
    risco = lambda c: f"coalesce({sobrepoe_sql('q.'+c, 'a.area_ha')}, false)"
    return f"""WITH b AS (SELECT a.cod_imovel, a.municipio, a.mod_fiscal, a.area_ha, {_case().replace('condicao','a.condicao')} etapa,
      date_diff('day', substr(a.data_atualizacao,1,10)::DATE, DATE '{snap}') d_atual,
      date_diff('day', substr(a.data_criacao,1,10)::DATE, DATE '{snap}') d_cria,
      year(substr(a.data_criacao,1,10)::DATE) ano,
      coalesce(a.mod_fiscal <= 4, false) pequeno,
      coalesce(q.sobreposicao_car_pct >= 20, false) r_car, {risco('sobrepoe_embargo_ibama_ha')} r_emb,
      {risco('sobrepoe_ti_ha')} r_ti, {risco('sobrepoe_uc_ha')} r_uc, {risco('sobrepoe_prodes_pos2008_ha')} r_prodes
      FROM '{a}' a LEFT JOIN '{q}' q USING (cod_imovel))"""


def _run(sql, uf, snap=SNAP):
    cur = duckdb.connect().execute(_base(uf, snap) + sql)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def funil(uf, municipio=None, snap=SNAP):
    """Contagem e % por etapa (por municipio se municipio=None -> linhas por municipio; senao so o municipio)."""
    w = "WHERE municipio = ?" if municipio else ""
    sql = f"""SELECT municipio, etapa, count(*) n, round(100.0*count(*)/sum(count(*)) OVER (PARTITION BY municipio),2) pct
      FROM b {w} GROUP BY municipio, etapa ORDER BY 1,2""".replace("?", f"'{(municipio or '').replace(chr(39), chr(39)*2)}'")
    uf_rows = _run("SELECT etapa, count(*) n, round(100.0*count(*)/sum(count(*)) OVER (),2) pct FROM b "
                   + w.replace("?", f"'{(municipio or '').replace(chr(39), chr(39)*2)}'") + " GROUP BY etapa ORDER BY etapa", uf, snap)
    return {"uf": uf_rows, "municipios": _run(sql, uf, snap)}


def idade_etapa(uf, snap=SNAP):
    return _run(f"""SELECT etapa, count(*) n, '{ROTULO_IDADE}' unidade,
      median(d_atual) mediana_dias, quantile_cont(d_atual,0.75) p75_dias, quantile_cont(d_atual,0.9) p90_dias,
      round(100.0*avg((d_atual>365)::INT),2) pct_parado_mais_1ano, round(100.0*avg((d_atual>1095)::INT),2) pct_parado_mais_3anos,
      median(d_cria) mediana_dias_desde_criacao, quantile_cont(d_cria,0.9) p90_dias_desde_criacao
      FROM b GROUP BY etapa ORDER BY etapa""", uf, snap)


def coortes(uf, snap=SNAP):
    """Por ano de criacao: % hoje em cada etapa (timeline real a partir de 1 snapshot)."""
    return _run("""SELECT ano, etapa, count(*) n, round(100.0*count(*)/sum(count(*)) OVER (PARTITION BY ano),2) pct
      FROM b GROUP BY ano, etapa ORDER BY 1,2""", uf, snap)


def ranking(uf, top=20, snap=SNAP):
    bl = ",".join(f"'{e}'" for e in BACKLOG)
    return _run(f"""SELECT municipio, count(*) n_backlog, round(median(d_atual)/365.25,2) idade_mediana_anos,
      round(100.0*avg(r_car::INT),2) pct_sobrep_car20, round(100.0*avg(r_emb::INT),2) pct_embargo,
      round(100.0*avg(r_ti::INT),2) pct_ti, round(100.0*avg(r_uc::INT),2) pct_uc, round(100.0*avg(r_prodes::INT),2) pct_prodes,
      round(sum((1+d_atual/365.25)*(1+r_car::INT+r_emb::INT+r_ti::INT+r_uc::INT+r_prodes::INT)),0) score
      FROM b WHERE etapa IN ({bl}) GROUP BY municipio ORDER BY score DESC LIMIT {int(top)}""", uf, snap)


def pequenos(uf, snap=SNAP):
    """mod_fiscal <= 4 vs > 4: funil por grupo + idade + riscos."""
    return _run("""SELECT CASE WHEN pequeno THEN 'pequeno (mod_fiscal<=4)' ELSE 'medio/grande (>4 ou s/ dado)' END grupo, etapa,
      count(*) n, round(100.0*count(*)/sum(count(*)) OVER (PARTITION BY pequeno),2) pct_no_grupo,
      median(d_atual) mediana_dias_desde_atualizacao,
      round(100.0*avg((r_car OR r_emb OR r_ti OR r_uc OR r_prodes)::INT),2) pct_com_algum_risco
      FROM b GROUP BY pequeno, etapa ORDER BY 1,2""", uf, snap)


def transicoes(uf, lake=LAKE):
    """Taxas reais de transicao e tempo medio entre transicoes, a partir de eventos/uf=UF/eventos.parquet (precisa >=2 snapshots)."""
    f = lake / "eventos" / f"uf={uf}" / "eventos.parquet"
    if not f.exists():
        return {"status": "dados insuficientes", "motivo": "sem log de eventos: requer >= 2 snapshots (changeset.py)"}
    con = duckdb.connect()
    dias = con.execute(f"select count(distinct data_evento) from '{f}'").fetchone()[0]
    if dias < 1:
        return {"status": "dados insuficientes", "motivo": "log de eventos vazio"}
    tr = con.execute(f"""select de_condicao, para_condicao, count(*) n from '{f}' where op='U' group by all order by n desc""").fetchall()
    base = dict(con.execute(f"select de_condicao, count(*) from '{f}' where op='U' group by 1").fetchall())
    # tempo medio entre transicoes consecutivas do mesmo imovel (so imoveis com >=2 eventos U)
    gap = con.execute(f"""select avg(date_diff('day', prev::DATE, data_evento::DATE)) from (
        select data_evento, lag(data_evento) over (partition by cod_imovel order by data_evento) prev from '{f}' where op='U') where prev is not null""").fetchone()[0]
    return {"status": "ok", "dias_com_eventos": dias, "tempo_medio_entre_transicoes_dias": gap,
            "transicoes": [{"de": d, "para": p, "n": n, "pct_das_saidas_de_origem": round(100 * n / base[d], 2)} for d, p, n in tr]}


def check(uf, snap=SNAP):
    tot = duckdb.connect().execute(f"select count(*) from '{LAKE}/snapshot={snap}/uf={uf}/attrs.parquet'").fetchone()[0]
    f = funil(uf, snap=snap)
    assert sum(r["n"] for r in f["uf"]) == tot, "funil UF nao soma total"
    assert sum(r["n"] for r in f["municipios"]) == tot, "funil municipios nao soma total"
    assert abs(sum(r["pct"] for r in f["uf"]) - 100) < 0.1, "pct UF != 100"
    assert sum(r["n"] for r in coortes(uf, snap)) == tot, "coortes nao somam total"
    assert sum(r["n"] for r in pequenos(uf, snap)) == tot, "pequenos nao soma total"
    for m in {r["municipio"] for r in f["municipios"]}:
        s = sum(r["pct"] for r in f["municipios"] if r["municipio"] == m)
        assert abs(s - 100) < 0.1, f"pct {m} = {s}"
    return tot


def gerar(uf, snap=SNAP):
    import pyarrow as pa, pyarrow.parquet as pq
    out = LAKE / f"snapshot={snap}" / "gargalos"
    out.mkdir(parents=True, exist_ok=True)
    f = funil(uf, snap=snap)
    vistas = {"funil_uf": f["uf"], "funil_municipio": f["municipios"], "idade_etapa": idade_etapa(uf, snap),
              "coortes": coortes(uf, snap), "ranking": ranking(uf, 10**6, snap), "pequenos": pequenos(uf, snap)}
    for k, v in vistas.items():
        pq.write_table(pa.Table.from_pylist(v), out / f"{k}_{uf}.parquet", compression="zstd")
    res = {"uf": uf, "snapshot": snap, "unidade_idade": ROTULO_IDADE, "formula_score": SCORE_TXT,
           "aviso": "1 snapshot: vistas transversais; tempo-na-etapa e proxy.", "funil": f["uf"],
           "idade_etapa": vistas["idade_etapa"], "ranking_top20": vistas["ranking"][:20],
           "coortes": vistas["coortes"], "pequenos": vistas["pequenos"], "transicoes": transicoes(uf)}
    (out / f"resumo_{uf}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    return res


def relatorio(r):
    print(f"\n=== {r['uf']} (snapshot {r['snapshot']}) ===\nFunil:")
    for x in r["funil"]: print(f"  {x['etapa']:<40}{x['n']:>8}  {x['pct']:>6}%")
    print(f"Idade na etapa [{ROTULO_IDADE}]:")
    for x in r["idade_etapa"]:
        print(f"  {x['etapa']:<40} med {x['mediana_dias']:>6.0f}d p75 {x['p75_dias']:>6.0f} p90 {x['p90_dias']:>6.0f} | >1a {x['pct_parado_mais_1ano']}% >3a {x['pct_parado_mais_3anos']}%")
    print("Pequenos (mod_fiscal<=4) x demais, etapas de backlog:")
    for x in r["pequenos"]:
        if x["etapa"] in BACKLOG: print(f"  {x['grupo']:<30}{x['etapa']:<40}{x['n']:>7} {x['pct_no_grupo']:>6}% risco {x['pct_com_algum_risco']}%")
    print(f"Top 10 gargalos. {SCORE_TXT}")
    for x in r["ranking_top20"][:10]:
        print(f"  {x['municipio']:<28}backlog {x['n_backlog']:>6} idade_med {x['idade_mediana_anos']}a score {x['score']:>9.0f} car20 {x['pct_sobrep_car20']}% emb {x['pct_embargo']}% TI {x['pct_ti']}% UC {x['pct_uc']}% PRODES {x['pct_prodes']}%")
    print("Transicoes:", r["transicoes"].get("status"), "-", r["transicoes"].get("motivo", ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ufs", nargs="+"); ap.add_argument("--check", action="store_true"); ap.add_argument("--snapshot", default=SNAP)
    a = ap.parse_args()
    for uf in a.ufs:
        if a.check: print(f"check {uf}: OK ({check(uf, a.snapshot)} linhas)")
        relatorio(gerar(uf, a.snapshot))
