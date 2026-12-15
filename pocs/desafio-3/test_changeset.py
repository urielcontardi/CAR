"""Rodar: python test_changeset.py"""
import tempfile
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import shapely
from shapely.geometry import Polygon

import changeset as cs

SQ = [(0, 0), (0, 1), (1, 1), (1, 0)]
def poly(pts, holes=()): return shapely.to_wkb(Polygon(pts, holes))
def row(cod, g, cond="Aguardando análise", mun="X", area=10.0):
    return {"cod_imovel": cod, "uf": "ES", "municipio": mun, "area_ha": area, "condicao": cond, "geometry": g}

def snap(lake, day, rows):
    for r in rows:
        r["xmin"] = r["ymin"] = r["xmax"] = r["ymax"] = 0.0
    p = lake / f"snapshot={day}" / "uf=ES" / "part.parquet"
    p.parent.mkdir(parents=True)
    pq.write_table(pa.Table.from_pylist(rows), p)

lake = Path(tempfile.mkdtemp())
hole = [(0.2, 0.2), (0.2, 0.4), (0.4, 0.4), (0.4, 0.2)]
snap(lake, "2026-12-15", [
    row("DEL", poly(SQ)), row("ATTR", poly(SQ)), row("GEOM", poly(SQ)), row("SAME", poly(SQ)),
    row("REORD", poly(SQ)), row("FLIP", poly(SQ, [hole])), row("CONDGEOM", poly(SQ))])
snap(lake, "2026-12-16", [
    row("NEW", poly(SQ)),
    row("ATTR", poly(SQ), cond="Em análise", mun="Y"),
    row("GEOM", poly([(0, 0), (0, 2), (2, 2), (2, 0)]), area=40.0),
    row("SAME", poly(SQ)),
    row("REORD", poly(SQ[2:] + SQ[:2])),                       # inicio do anel diferente
    row("FLIP", poly(SQ[::-1], [hole[::-1]])),                  # orientacao invertida
    row("CONDGEOM", poly(SQ), cond="Ativo")])
s = cs.build(lake, "ES", "2026-12-15", "2026-12-16")
t = pq.read_table(lake / "changesets/uf=ES/de=2026-12-15_para=2026-12-16.parquet").to_pylist()
by = {r["cod_imovel"]: r for r in t}
assert set(by) == {"NEW", "DEL", "ATTR", "GEOM", "CONDGEOM"}, set(by)  # REORD, FLIP, SAME fora
assert by["NEW"]["op"] == "I" and by["NEW"]["geometry"] and by["NEW"]["condicao_antes"] is None
assert by["DEL"]["op"] == "D" and by["DEL"]["geometry"] is None and by["DEL"]["condicao_depois"] is None
a = by["ATTR"]
assert a["op"] == "U" and sorted(a["campos_alterados"]) == ["condicao", "municipio"] and not a["geom_alterada"]
assert (a["condicao_antes"], a["condicao_depois"]) == ("Aguardando análise", "Em análise")
g = by["GEOM"]
assert g["op"] == "U" and g["geom_alterada"] and g["campos_alterados"] == ["area_ha"] and g["delta_area_ha"] == 30.0
assert s["ops"] == {"I": 1, "D": 1, "U": 3}, s["ops"]
assert s["transicoes_condicao"] == {"Aguardando análise -> Em análise": 1, "Aguardando análise -> Ativo": 1}
assert (lake / "changesets/uf=ES/de=2026-12-15_para=2026-12-16.json").exists()
ev = pq.read_table(lake / "eventos/uf=ES/eventos.parquet").to_pylist()
assert len(ev) == 4 and {e["op"] for e in ev} == {"I", "D", "U"}  # GEOM so muda area: sem evento de condicao
cs.build(lake, "ES", "2026-12-15", "2026-12-16")  # idempotente
assert len(pq.read_table(lake / "eventos/uf=ES/eventos.parquet")) == 4
lk2 = Path(tempfile.mkdtemp())
snap(lk2, "2026-12-16", [dict(row(c, poly(SQ)), data_atualizacao=d) for c, d in
                         [("A", "2026-12-01T00:00:00.000Z"), ("B", "2020-01-01T00:00:00.000Z"), ("C", None)]])
assert cs.desde(lk2, "ES", "2026-12-16", "2026-11-15") == 1
print("OK: todos os testes passaram", s["ops"])
