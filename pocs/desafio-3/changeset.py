"""Changeset estilo LINZ entre dois snapshots do CAR de uma UF.

  python changeset.py --uf ES --de 2026-12-15 --para 2026-12-16
  python changeset.py --uf ES --uf AC --desde 2026-11-15     # modo rapido APROXIMADO (1 snapshot)
Saidas: lake/changesets/uf=UF/de=D1_para=D2.parquet (+ .json), lake/eventos/uf=UF/eventos.parquet
"""
import argparse, hashlib, json
from collections import Counter
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import shapely
from shapely import wkb

LAKE = Path(__file__).resolve().parent / "data" / "lake"
GEOM_COLS = {"geometry", "xmin", "ymin", "xmax", "ymax"}  # bbox e derivada da geometria
TOL = 1e-9  # graus (~0,1 mm): ruido de ponto flutuante nao conta como mudanca


def load(lake: Path, uf: str, day: str) -> dict:
    """cod_imovel -> (hash, linha). Hash unico (atributos + WKB normalizado) calculado uma vez."""
    t = pq.read_table(lake / f"snapshot={day}" / f"uf={uf}" / "part.parquet")
    cols = [c for c in t.column_names if c not in GEOM_COLS]
    nw = np.empty(t.num_rows, dtype=object)
    g = shapely.from_wkb(t["geometry"].to_numpy(zero_copy_only=False))
    ok = ~shapely.is_missing(g)
    nw[ok] = shapely.to_wkb(shapely.normalize(g[ok]))  # normalize: ordem de vertices, inicio do anel, orientacao
    data = {c: t[c].to_pylist() for c in cols}
    out = {}
    for i in range(t.num_rows):
        row = {c: data[c][i] for c in cols}
        h = hashlib.blake2b(repr([row[c] for c in cols]).encode(), digest_size=16)
        h.update(nw[i] or b"")
        out[row["cod_imovel"]] = (h.digest(), row, nw[i])
    return out


def geom_changed(w1, w2) -> bool:
    if w1 == w2:
        return False
    if w1 is None or w2 is None:
        return True
    return not shapely.equals_exact(wkb.loads(w1), wkb.loads(w2), tolerance=TOL)


def build(lake: Path, uf: str, d1: str, d2: str) -> dict:
    a, b = load(lake, uf, d1), load(lake, uf, d2)
    recs = []
    for k in b.keys() - a.keys():
        recs.append((k, "I", None, b[k]))
    for k in a.keys() - b.keys():
        recs.append((k, "D", a[k], None))
    for k in a.keys() & b.keys():
        if a[k][0] == b[k][0]:
            continue  # so compara hashes
        (_, r1, w1), (_, r2, w2) = a[k], b[k]
        campos = [c for c in r1 if r1[c] != r2.get(c)]
        if campos or geom_changed(w1, w2):
            recs.append((k, "U", a[k], b[k]))
    recs.sort(key=lambda r: r[0])
    rows = []
    for k, op, x, y in recs:
        r1, r2 = (x[1] if x else {}), (y[1] if y else {})
        campos = [c for c in r1 if r1[c] != r2.get(c)] if op == "U" else []
        ga = geom_changed(x[2], y[2]) if op == "U" else op != "U"
        a1, a2 = r1.get("area_ha"), r2.get("area_ha")
        rows.append({"cod_imovel": k, "op": op, "campos_alterados": campos, "geom_alterada": ga,
                     "area_ha_antes": a1, "area_ha_depois": a2,
                     "delta_area_ha": (a2 or 0) - (a1 or 0),
                     "condicao_antes": r1.get("condicao"), "condicao_depois": r2.get("condicao"),
                     "geometry": y[2] if y else None})
    schema = pa.schema([("cod_imovel", pa.string()), ("op", pa.string()), ("campos_alterados", pa.list_(pa.string())),
                        ("geom_alterada", pa.bool_()), ("area_ha_antes", pa.float64()), ("area_ha_depois", pa.float64()),
                        ("delta_area_ha", pa.float64()), ("condicao_antes", pa.string()),
                        ("condicao_depois", pa.string()), ("geometry", pa.binary())])
    tbl = pa.Table.from_pylist(rows, schema)
    out = lake / "changesets" / f"uf={uf}" / f"de={d1}_para={d2}.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(tbl, out, compression="zstd")
    trans = Counter(f"{r['condicao_antes']} -> {r['condicao_depois']}" for r in rows
                    if r["op"] == "U" and r["condicao_antes"] != r["condicao_depois"])
    summ = {"uf": uf, "de": d1, "para": d2, "linhas_de": len(a), "linhas_para": len(b),
            "ops": dict(Counter(r["op"] for r in rows)), "geom_alterada": sum(r["geom_alterada"] for r in rows if r["op"] == "U"),
            "transicoes_condicao": dict(trans.most_common()),
            "bytes_changeset": out.stat().st_size,
            "bytes_snapshot_completo": (lake / f"snapshot={d2}" / f"uf={uf}" / "part.parquet").stat().st_size}
    out.with_suffix(".json").write_text(json.dumps(summ, ensure_ascii=False, indent=1))
    append_eventos(lake, uf, d2, rows)
    return summ


def append_eventos(lake: Path, uf: str, day: str, rows: list) -> None:
    ev = [{"cod_imovel": r["cod_imovel"], "data_evento": day, "de_condicao": r["condicao_antes"],
           "para_condicao": r["condicao_depois"], "op": r["op"]}
          for r in rows if r["op"] != "U" or r["condicao_antes"] != r["condicao_depois"]]
    schema = pa.schema([(c, pa.string()) for c in ("cod_imovel", "data_evento", "de_condicao", "para_condicao", "op")])
    new = pa.Table.from_pylist(ev, schema)
    f = lake / "eventos" / f"uf={uf}" / "eventos.parquet"
    f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists():  # idempotente: regerar o mesmo dia substitui seus eventos
        old = pq.read_table(f, schema=schema)
        new = pa.concat_tables([old.filter(pc.not_equal(old["data_evento"], day)), new])
    pq.write_table(new, f, compression="zstd")


def desde(lake: Path, uf: str, day: str, since: str) -> int:
    """APROXIMADO: so enxerga o que tem data_atualizacao recente; NAO captura deletes nem edicoes sem data."""
    t = pq.read_table(lake / f"snapshot={day}" / f"uf={uf}" / "part.parquet", columns=["cod_imovel", "data_atualizacao"])
    return int(pc.sum(pc.greater_equal(t["data_atualizacao"], since).cast("int64")).as_py() or 0)  # ISO-8601 ordena como texto


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--uf", action="append", required=True)
    p.add_argument("--de"); p.add_argument("--para")
    p.add_argument("--desde", help="AAAA-MM-DD: modo rapido aproximado, usa o snapshot mais recente")
    p.add_argument("--lake", type=Path, default=LAKE)
    a = p.parse_args()
    for uf in map(str.upper, a.uf):
        if a.desde:
            day = max(d.name.split("=")[1] for d in a.lake.glob(f"snapshot=*") if (d / f"uf={uf}").exists())
            n = desde(a.lake, uf, day, a.desde)
            print(f"[APROXIMADO] {uf}: {n} imoveis com data_atualizacao >= {a.desde} (snapshot {day}; nao captura deletes)")
        else:
            print(json.dumps(build(a.lake, uf, a.de, a.para), ensure_ascii=False, indent=1))
