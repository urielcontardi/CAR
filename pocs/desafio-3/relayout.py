"""Layout V3.1 do lake (estatico, sem servidor). Por UF, dois arquivos:
  part.parquet   completo (atributos+geometria+bbox), ordem Hilbert, row groups de 1000 linhas -> bbox/espaco poda por estatisticas
  attrs.parquet  so atributos (sem geometria), ordem (cod_municipio_ibge, cod_imovel), row groups de 4000, page index + bloom em
                 cod_imovel -> filtros por municipio, lookup por id e agregados leem poucos kB/MB
Uso: python relayout.py ES AC   (reescreve in-place os snapshots existentes e atualiza o manifest)."""
import hashlib, json, sys
from pathlib import Path
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

RG_GEO, RG_ATTR = 1000, 4000
GEO_COLS = ["xmin", "ymin", "xmax", "ymax", "geometry"]


def _write(tbl, out, rg, bloom=False):
    pq.write_table(tbl, out, compression="zstd", row_group_size=rg, write_statistics=True, write_page_index=True,
                   bloom_filter_options={"cod_imovel": {"ndv": rg, "fpp": 0.01}} if bloom else None)


def write_layout(tbl: pa.Table, out: Path) -> Path:
    """tbl (qualquer ordem, com metadado geo) -> out (part.parquet) + out.parent/attrs.parquet. Retorna attrs path."""
    from_hilbert = tbl  # ponytail: assume tbl ja em ordem Hilbert (consolidate/lake atual); part.parquet mantem essa ordem
    out.parent.mkdir(parents=True, exist_ok=True)
    _write(from_hilbert, out, RG_GEO)
    at = tbl.drop(GEO_COLS).replace_schema_metadata(None)
    at = at.take(pc.sort_indices(at, sort_keys=[("cod_municipio_ibge", "ascending"), ("cod_imovel", "ascending")]))
    _write(at, out.with_name("attrs.parquet"), RG_ATTR, bloom=True)
    return out.with_name("attrs.parquet")


if __name__ == "__main__":
    snap = sorted((Path(__file__).resolve().parent / "data" / "lake").glob("snapshot=*"))[-1]
    man = json.loads((snap / "manifest.json").read_text())
    for uf in map(str.upper, sys.argv[1:] or sys.exit(__doc__)):
        f = snap / f"uf={uf}" / "part.parquet"
        t = pq.read_table(f)
        a = write_layout(t, f)
        man["ufs"][uf].update(bytes=f.stat().st_size, sha256=hashlib.sha256(f.read_bytes()).hexdigest(), attrs_bytes=a.stat().st_size,
                              layout=f"v3.1: part rg={RG_GEO} hilbert; attrs rg={RG_ATTR} (municipio,cod_imovel) bloom")
        print(uf, t.num_rows, round(f.stat().st_size / 1e6, 2), "+", round(a.stat().st_size / 1e6, 2), "MB")
    (snap / "manifest.json").write_text(json.dumps(man, indent=2, ensure_ascii=False))
