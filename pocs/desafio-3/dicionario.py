"""Gera dicionario.md a partir de dicionario.json e confere contra os parquets.
Uso: ../../.venv/bin/python dicionario.py   (sai com erro se houver divergência)"""
import json, sys, glob, duckdb
from pathlib import Path
AQUI = Path(__file__).parent
D = json.load(open(AQUI / "dicionario.json", encoding="utf-8"))
LAKE = AQUI / "data/lake" / f"snapshot={D['snapshot']}"
PADROES = {"attrs": "uf=*/attrs.parquet", "part": "uf=*/part.parquet", "qualidade": "qualidade/uf=*/part.parquet"}

def colunas_reais():
    con = duckdb.connect()
    return {t: {r[0]: r[1] for r in con.sql(f"describe select * from read_parquet('{LAKE}/{p}')").fetchall()} for t, p in PADROES.items()}

def verificar():
    erros, reais, con = [], colunas_reais(), duckdb.connect()
    doc = {c["nome"]: c for c in D["campos"]}
    for t, cols in reais.items():
        for c in cols:
            if t not in doc.get(c, {}).get("tabelas", []): erros.append(f"coluna {t}.{c} existe no parquet e não está documentada")
    for n, c in doc.items():
        for t in c["tabelas"]:
            if n not in reais[t]: erros.append(f"campo documentado {t}.{n} não existe no parquet")
        if "valores_permitidos" in c:
            reais_v = {r[0] for r in con.sql(f"select distinct {n} from read_parquet('{LAKE}/{PADROES['attrs']}') where {n} is not null").fetchall()}
            doc_v = set(c.get("valores_permitidos", {}))
            if reais_v - doc_v: erros.append(f"{n}: valores reais sem documentação: {sorted(reais_v - doc_v)}")
            if doc_v - reais_v: print(f"aviso: {n}: documentados mas ausentes nesta base: {sorted(doc_v - reais_v)}")
    return erros

def md():
    o = [f"# Dicionário de dados — CAR (versão {D['versao']}, snapshot {D['snapshot']})", "",
         "_Gerado de `dicionario.json` por `dicionario.py`. Não edite este arquivo à mão._", "",
         "## Onde estão os dados", ""] + [f"- **{k}**: `{v}`" for k, v in D["tabelas"].items()]
    o += ["", "## Base legal", ""] + [f"- {b}" for b in D["base_legal"]]
    o += ["", "## O que NÃO é publicado (LGPD)", "", D["lgpd"], "", "## Atenção", ""] + [f"- {r}" for r in D["ressalvas_gerais"]]
    o += ["", "## Campos", ""]
    for c in D["campos"]:
        n = c["nomes_originais"]
        o += [f"### `{c['nome']}`", "", c["descricao"], "",
              f"- **Tipo:** {c['tipo']}" + (f" — **Unidade:** {c['unidade']}" if c["unidade"] else ""),
              f"- **Tabelas:** {', '.join(c['tabelas'])}",
              f"- **Nome original:** WFS SICAR `{n['wfs_sicar']}`; shapefile da Consulta Pública `{n['shapefile_consulta_publica']}`; API Conecta `{n['api_conecta_sicar_imovel'] or '—'}`"]
        if c.get("base_legal"): o.append("- **Base legal:** " + "; ".join(c["base_legal"]))
        if c.get("valores_permitidos"):
            o += ["- **Valores permitidos:**"] + [f"  - `{k}`: {v}" for k, v in c["valores_permitidos"].items()]
        if c.get("ressalvas"): o += ["- **Cuidados:**"] + [f"  - {r}" for r in c["ressalvas"]]
        o.append("")
    o += ["## Fontes", ""] + [f"- {s}" for s in D["fontes_documentacao"]] + [f"- {k}: {v}" for k, v in D["fontes_dados"].items()]
    return "\n".join(o) + "\n"

if __name__ == "__main__":
    erros = verificar()
    (AQUI / "dicionario.md").write_text(md(), encoding="utf-8")
    for e in erros: print("ERRO:", e)
    print("dicionario.md gerado;", "OK: todas as colunas documentadas" if not erros else f"{len(erros)} divergência(s)")
    sys.exit(bool(erros))
