"""Camada de QUALIDADE / socioambiental pre-computada por imovel (indicios de sobreposicao para analise,
NAO decisao juridica).  Uso:  python qualidade.py ES AC     |   python qualidade.py --check [ES AC]
Saida: data/lake/snapshot=<dia>/qualidade/uf=<UF>/part.parquet + qualidade_fontes.json + resumo.json
Deps: shapely>=2, pyarrow, numpy (sem pyproj: Albers de area igual implementado aqui)."""
import json, ssl, sys, time, random, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, shapely
from shapely import wkb
from shapely.strtree import STRtree
import duckdb
from criterios import sobrepoe_sql, TEXTO as CRITERIO_TXT

BASE = Path(__file__).resolve().parent / "data"
LAKE, EXT = BASE / "lake", BASE / "raw" / "externo"
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
CTX.set_ciphers("DEFAULT:@SECLEVEL=0"); CTX.options |= 0x4
UA = {"User-Agent": "Mozilla/5.0 (OpenCAR-Qualidade/1.0)"}  # FUNAI devolve 403 sem UA de navegador
TB = "https://terrabrasilis.dpi.inpe.br/geoserver"
EMB = "https://pamgia.ibama.gov.br/server/rest/services/01_Publicacoes_Bases/adm_embargos_ibama_a/MapServer/0/query"
FUNAI = "https://geoserver.funai.gov.br/geoserver/Funai/ows"
PRODES_WS = {"AC": "prodes-legal-amz", "ES": "prodes-mata-atlantica-nb"}  # bioma/Amazonia Legal por UF
UC_WS = {"AC": ("prodes-legal-amz", "conservation_units_legal_amazon"),
         "ES": ("prodes-mata-atlantica-nb", "conservation_units_mata_atlantica_biome")}
# PRODES ano N = ago/(N-1)..jul/N; ano>=2009 comeca apos 22/07/2008 -> sem ambiguidade (ano 2008 excluido: conservador)
PRODES_MIN_YEAR = 2009
OUTCOLS = ["geom_valida", "geom_corrigivel", "n_vertices", "sobreposicao_car_pct", "n_vizinhos_sobrepostos",
           "sobrepoe_ti_ha", "sobrepoe_uc_ha", "sobrepoe_embargo_ibama_ha", "sobrepoe_prodes_pos2008_ha"]


# ---------- projecao Albers equal-area (GRS80; SIRGAS2000), paralelos -2/-22, origem -12/-54 ----------
def albers(xy):
    a, e2 = 6378137.0, 0.00669438002290; e = e2 ** .5
    def m(p): s = np.sin(p); return np.cos(p) / np.sqrt(1 - e2 * s * s)
    def q(p):
        s = np.sin(p); return (1 - e2) * (s / (1 - e2 * s * s) - np.log((1 - e * s) / (1 + e * s)) / (2 * e))
    p1, p2, p0 = np.radians([-2., -22., -12.])
    n = (m(p1) ** 2 - m(p2) ** 2) / (q(p2) - q(p1)); C = m(p1) ** 2 + n * q(p1)
    rho0 = a * np.sqrt(C - n * q(p0)) / n
    lon, lat = np.radians(xy[:, 0]), np.radians(xy[:, 1])
    rho = a * np.sqrt(C - n * q(lat)) / n; th = n * (lon - np.radians(-54.))
    return np.column_stack([rho * np.sin(th), rho0 - rho * np.cos(th)])


def proj(g): return shapely.transform(g, albers)


def fix(a):
    """make_valid vetorizado; so poligonos sobrevivem (linhas/pontos colapsados nao tem area). Fallback buffer(0) se o GEOS falhar."""
    try: out = shapely.make_valid(a)
    except shapely.errors.GEOSException:
        out = np.array([shapely.make_valid(g) if shapely.is_valid(g) is False and False else g for g in a], dtype=object)
        for i, g in enumerate(out):
            try: out[i] = shapely.make_valid(g)
            except shapely.errors.GEOSException: out[i] = shapely.buffer(g, 0)
    gc = np.where(shapely.get_type_id(out) == 7)[0]  # GeometryCollection -> so a parte poligonal
    for i in gc:
        ps = [g for g in shapely.get_parts(out[i]) if shapely.get_type_id(g) in (3, 6)]
        out[i] = shapely.union_all(ps) if ps else shapely.Polygon()
    return out


# ---------- download ----------
def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180, context=CTX) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(2 ** (i + 1))


def fetch_layer(name, uf, bbox, pages):
    """pages(offset)->url|None. Salva FeatureCollection em EXT; devolve (path, info). Nunca inventa: erro -> info['erro']."""
    EXT.mkdir(parents=True, exist_ok=True)
    path, info = EXT / f"{name}_{uf}.geojson", {"data_coleta": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    if path.exists():
        fc = json.loads(path.read_text()); info.update(json.loads(path.with_suffix(".info.json").read_text())); return fc, info
    feats, off = [], 0
    try:
        while True:
            u = pages(off)
            fc = json.loads(get(u)); f = fc.get("features", [])
            feats += f; info["url_exemplo"] = u
            if not f or not pages.more(fc, len(f)): break
            off += len(f)
    except Exception as e:
        return None, {**info, "erro": repr(e)}
    fc = {"type": "FeatureCollection", "features": feats}; info["n_feicoes"] = len(feats)
    path.write_text(json.dumps(fc)); path.with_suffix(".info.json").write_text(json.dumps(info))
    return fc, info


class Pages:
    def __init__(self, f, more): self.f, self.more = f, more
    def __call__(self, off): return self.f(off)


def wfs_pages(base, layer, bbox, cql_extra="", ver="2.0.0", count=5000, geom="geom", sort="fid"):
    bb = f"BBOX({geom},{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]},'EPSG:4326')"
    def f(off):
        q = {"service": "WFS", "version": ver, "request": "GetFeature", "typeNames": layer, "outputFormat": "application/json",
             "srsName": "EPSG:4326", "count": count, "startIndex": off, "sortBy": sort,
             "cql_filter": bb + cql_extra}
        if ver == "1.0.0": q.pop("sortBy"); q.pop("typeNames"); q.pop("startIndex"); q["typeName"] = layer; q.pop("count"); q["maxFeatures"] = count
        return base + "?" + urllib.parse.urlencode(q)
    return Pages(f, lambda fc, n: n >= count)


def embargo_pages(bbox, n=2000):
    def f(off):
        return EMB + "?" + urllib.parse.urlencode({
            "where": "1=1", "geometry": ",".join(map(str, bbox)), "geometryType": "esriGeometryEnvelope", "inSR": "4326",
            "spatialRel": "esriSpatialRelIntersects", "outFields": "objectid,uf,dat_embargo",  # LGPD: sem nomes/CPF
            "returnGeometry": "true", "outSR": "4326", "resultOffset": off, "resultRecordCount": n, "f": "geojson"})
    return Pages(f, lambda fc, k: fc.get("exceededTransferLimit") or k >= n)


def load_layers(uf, bbox):
    ws = PRODES_WS[uf]; uws, ul = UC_WS[uf]
    spec = {
        "ti": ("FUNAI tis_poligonais (WFS geoserver.funai.gov.br)", "Funai:tis_poligonais",
               wfs_pages(FUNAI, "Funai:tis_poligonais", bbox, ver="1.0.0", geom="the_geom")),
        "uc": (f"TerraBrasilis/INPE camada de UCs (base MMA/CNUC) {uws}:{ul}", f"{uws}:{ul}",
               wfs_pages(f"{TB}/{uws}/ows", f"{uws}:{ul}", bbox, sort="id")),
        "embargo": ("IBAMA PAMGIA adm_embargos_ibama_a (ArcGIS REST; sem nomes/CPF)", "adm_embargos_ibama_a", embargo_pages(bbox)),
        "prodes": (f"INPE PRODES yearly_deforestation {ws}, ano>={PRODES_MIN_YEAR} (pos 22/07/2008)", f"{ws}:yearly_deforestation",
                   wfs_pages(f"{TB}/{ws}/ows", f"{ws}:yearly_deforestation", bbox, cql_extra=f" AND year>={PRODES_MIN_YEAR}")),
    }
    out, fontes = {}, {}
    for k, (desc, lyr, pg) in spec.items():
        t = time.perf_counter(); fc, info = fetch_layer(k, uf, bbox, pg)
        geoms = None
        if fc is not None:
            gs = [shapely.from_geojson(json.dumps(f["geometry"])) for f in fc["features"] if f.get("geometry")
                  and (k != "prodes" or f["properties"].get("main_class", "DESMATAMENTO") == "DESMATAMENTO")]  # exclui RESERVATORIO/hidrografia
            geoms = fix(proj(np.array(gs, dtype=object))) if gs else np.array([], dtype=object)
        out[k] = geoms
        fontes[k] = {"fonte": desc, "camada": lyr, "bbox_uf": bbox, **info, "n_geometrias": None if geoms is None else len(geoms)}
        print(f"  [{uf}] {k}: {'ERRO ' + info['erro'] if geoms is None else str(len(geoms)) + ' feicoes'} ({time.perf_counter()-t:.1f}s)", flush=True)
    return out, fontes


# ---------- calculo ----------
def union_area_by_left(left_idx, right_idx, G, other, n):
    """area (m2) da uniao das intersecoes G[left] x other[right], por left. Retorna (area[n], cont[n])."""
    area, cnt = np.zeros(n), np.zeros(n, dtype=int)
    if len(left_idx) == 0: return area, cnt
    inter = shapely.intersection(G[left_idx], other[right_idx])
    a = shapely.area(inter); k = a > 0
    left_idx, inter = left_idx[k], inter[k]
    if len(left_idx) == 0: return area, cnt
    o = np.argsort(left_idx, kind="stable"); left_idx, inter = left_idx[o], inter[o]
    u, st = np.unique(left_idx, return_index=True)
    for i, (s, e) in enumerate(zip(st, list(st[1:]) + [len(left_idx)])):
        area[u[i]] = shapely.area(shapely.union_all(inter[s:e])) if e - s > 1 else shapely.area(inter[s]); cnt[u[i]] = e - s
    return area, cnt


def compute(uf, snap):
    t0 = time.perf_counter()
    t = pq.read_table(snap / f"uf={uf}" / "part.parquet", columns=["cod_imovel", "tipo", "xmin", "ymin", "xmax", "ymax", "geometry"])
    n = t.num_rows; raw = shapely.from_wkb(np.array(t["geometry"].to_pylist(), dtype=object))
    bbox = [float(min(t["xmin"].to_numpy())) - .01, float(min(t["ymin"].to_numpy())) - .01,
            float(max(t["xmax"].to_numpy())) + .01, float(max(t["ymax"].to_numpy())) + .01]
    valid = shapely.is_valid(raw); fixed = fix(raw)
    corrig = np.where(valid, True, shapely.is_valid(fixed) & ~shapely.is_empty(fixed))
    nv = shapely.get_num_coordinates(raw)
    G = fix(proj(fixed))
    area = shapely.area(G)
    print(f"[{uf}] {n} imoveis, geometrias prontas ({time.perf_counter()-t0:.1f}s)", flush=True)

    # sobreposicao com OUTROS imoveis IRU da mesma UF
    iru = np.where(np.array(t["tipo"].to_pylist()) == "IRU")[0]
    tree = STRtree(G[iru]); l, r = tree.query(G, predicate="intersects"); r = iru[r]; k = l != r; l, r = l[k], r[k]
    ov, nviz = union_area_by_left(l, r, G, G, n)
    pct = np.where(area > 0, np.clip(100 * ov / np.where(area > 0, area, 1), 0, 100), 0.0)
    print(f"[{uf}] sobreposicao CAR: {len(l)} pares ({time.perf_counter()-t0:.1f}s)", flush=True)

    layers, fontes = load_layers(uf, bbox)
    cols = {"ti": "sobrepoe_ti_ha", "uc": "sobrepoe_uc_ha", "embargo": "sobrepoe_embargo_ibama_ha", "prodes": "sobrepoe_prodes_pos2008_ha"}
    res = {}
    for k, col in cols.items():
        L = layers[k]
        if L is None: res[col] = pa.nulls(n, pa.float64()); continue
        h = np.zeros(n)
        if len(L):
            lt = STRtree(L); a, b = lt.query(G, predicate="intersects")
            h = union_area_by_left(a, b, G, L, n)[0] / 1e4
        res[col] = pa.array(h)
        print(f"[{uf}] {col}: {int((h > 0).sum())} imoveis com sobreposicao > 0 ha ({time.perf_counter()-t0:.1f}s)", flush=True)
    tab = pa.table({"cod_imovel": t["cod_imovel"], "geom_valida": pa.array(valid), "geom_corrigivel": pa.array(corrig),
                    "n_vertices": pa.array(nv.astype("int32")), "sobreposicao_car_pct": pa.array(pct),
                    "n_vizinhos_sobrepostos": pa.array(nviz.astype("int32")), **res})
    out = snap / "qualidade" / f"uf={uf}"; out.mkdir(parents=True, exist_ok=True)
    pq.write_table(tab, out / "part.parquet", compression="zstd")
    secs = round(time.perf_counter() - t0, 1)
    print(f"[{uf}] TEMPO {secs}s ({secs/n*1000:.2f} ms/imovel)", flush=True)
    return tab, fontes, secs


def resumo_uf(uf, snap):
    """Contagens lidas dos parquets (qualidade x attrs.area_ha); criterio unico em criterios.py."""
    q, a = snap / "qualidade" / f"uf={uf}" / "part.parquet", snap / f"uf={uf}" / "attrs.parquet"
    cnt = lambda c: f"count(*) FILTER (WHERE {sobrepoe_sql('q.'+c, 'a.area_ha')})"
    r = duckdb.connect().execute(f"""SELECT count(*), count(*) FILTER (WHERE sobreposicao_car_pct>=5), count(*) FILTER (WHERE sobreposicao_car_pct>=20),
      {cnt('sobrepoe_ti_ha')}, {cnt('sobrepoe_uc_ha')}, {cnt('sobrepoe_embargo_ibama_ha')}, {cnt('sobrepoe_prodes_pos2008_ha')},
      count(*) FILTER (WHERE NOT geom_valida), count(*) FILTER (WHERE NOT geom_corrigivel)
      FROM '{q}' q JOIN '{a}' a USING (cod_imovel)""").fetchone()
    k = ["n_imoveis", "sobreposicao_car_ge_5pct", "sobreposicao_car_ge_20pct", "ti_indicio", "uc_indicio", "embargo_ibama_indicio",
         "prodes_pos2008_indicio", "geometrias_invalidas", "invalidas_nao_corrigiveis"]
    return dict(zip(k, r))


def check(snap, ufs):
    for uf in ufs:
        q = pq.read_table(snap / "qualidade" / f"uf={uf}" / "part.parquet")
        s = pq.read_table(snap / f"uf={uf}" / "part.parquet", columns=["cod_imovel", "tipo", "geometry"])
        assert q.num_rows == s.num_rows and q["cod_imovel"].to_pylist() == s["cod_imovel"].to_pylist(), "linhas/ordem divergem"
        p = q["sobreposicao_car_pct"].to_numpy(); assert ((p >= 0) & (p <= 100)).all(), "pct fora de [0,100]"
        raw = shapely.from_wkb(np.array(s["geometry"].to_pylist(), dtype=object)); tipos = np.array(s["tipo"].to_pylist())
        G = fix(proj(fix(raw))); iru = np.where(tipos == "IRU")[0]
        # amostra: 2 com sobreposicao>0 + 1 aleatoria (forca caso nao trivial)
        pos = np.where(p > 0)[0]; rng = random.Random(7)
        pick = rng.sample(list(pos), min(2, len(pos))) + [rng.randrange(q.num_rows)]
        for i in pick:
            tot = shapely.union_all([shapely.intersection(G[i], G[j]) for j in iru if j != i and G[i].intersects(G[j])] or [shapely.Polygon()])
            bf = 100 * tot.area / G[i].area
            assert abs(bf - p[i]) < 1e-6, f"{q['cod_imovel'][i]}: brute {bf} vs {p[i]}"
            print(f"  check {uf} {q['cod_imovel'][i]}: forca-bruta {bf:.4f}% == {p[i]:.4f}%")
        print(f"CHECK OK {uf}: {q.num_rows} linhas == snapshot, pct em [0,100], 3 imoveis conferidos")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    snap = sorted(LAKE.glob("snapshot=*"))[-1]
    if "--check" in sys.argv:
        check(snap, args or ["ES", "AC"]); sys.exit()
    if "--resumo" in sys.argv:  # so recalcula resumo.json a partir dos parquets (mantem tempo_s)
        rp = snap / "qualidade" / "resumo.json"; R = json.loads(rp.read_text())
        for uf in args: R["ufs"][uf] = {**resumo_uf(uf, snap), "tempo_s": R["ufs"][uf].get("tempo_s")}
        R["criterio_sobreposicao"] = CRITERIO_TXT; rp.write_text(json.dumps(R, indent=1, ensure_ascii=False)); print(json.dumps(R["ufs"], indent=1)); sys.exit()
    fontes_all, resumo, tempos = {}, {}, {}
    for uf in args:
        tab, fontes, tempos[uf] = compute(uf, snap); fontes_all[uf] = fontes; resumo[uf] = resumo_uf(uf, snap)
    meta = {"snapshot": snap.name, "gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "aviso": "Indicios de sobreposicao para analise; nao constitui decisao juridica. Colunas nulas = fonte indisponivel.",
            "criterio_sobreposicao": CRITERIO_TXT, "crs_calculo": "Albers equal-area SIRGAS2000 (paralelos -2/-22, origem -12/-54)"}
    qd = snap / "qualidade"
    old = json.loads((qd / "qualidade_fontes.json").read_text()).get("ufs", {}) if (qd / "qualidade_fontes.json").exists() else {}
    old.update(fontes_all); (qd / "qualidade_fontes.json").write_text(json.dumps({**meta, "ufs": old}, indent=1, ensure_ascii=False))
    oldr = json.loads((qd / "resumo.json").read_text()).get("ufs", {}) if (qd / "resumo.json").exists() else {}
    oldr.update({u: {**resumo[u], "tempo_s": tempos[u]} for u in resumo})
    (qd / "resumo.json").write_text(json.dumps({**meta, "ufs": oldr}, indent=1, ensure_ascii=False))
    print(json.dumps(oldr, indent=1))
