#!/usr/bin/env python3
"""
Gera prova visual REAL lado a lado (PNG) para a tela do Desafio 2 (RefCAR-EO):
1) Sentinel-2 L2A (10m) Seca 2024 (antes)
2) Sentinel-2 L2A (10m) Seca 2025 (depois — mudanca detectada)
3) INPE Brazil Data Cube CBERS-4A WPM (2m pancromatico / 8m RGB — gratuito e soberano, PEC-PCD Classe A 1:10k)

Exatamente sobre o imovel aprovado da SEDAM-RO onde o RefCAR-EO detectou defasagem da base oficial.
"""
import json
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw
from pystac_client import Client
from rasterio.warp import Resampling, transform_bounds
from shapely.geometry import shape

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STAC_EARTH_SEARCH = "https://earth-search.aws.element84.com/v1"
STAC_INPE_BDC = "https://data.inpe.br/bdc/stac/v1"


def normalize_rgb(r, g, b) -> np.ndarray:
    arr = np.stack([r, g, b], axis=-1).astype("float32")
    out = np.zeros_like(arr, dtype="uint8")
    for ch in range(3):
        band = arr[:, :, ch]
        valid = band[band > 0]
        if valid.size == 0:
            continue
        p2, p98 = np.percentile(valid, [2, 98])
        scaled = np.clip((band - p2) / max(p98 - p2, 1e-5), 0.0, 1.0)
        out[:, :, ch] = (scaled * 255).astype("uint8")
    return out


def read_window_array(href: str, bbox_wgs84, out_hw=None):
    env_opts = {
        "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
        "GDAL_HTTP_MERGE_CONSECUTIVE_RANGES": "YES",
        "CPL_VSIL_CURL_CHUNK_SIZE": "10485760",
        "GDAL_HTTP_TIMEOUT": "45",
    }
    with rasterio.Env(**env_opts):
        with rasterio.open(href) as src:
            bb = transform_bounds("EPSG:4326", src.crs, *bbox_wgs84)
            win = rasterio.windows.from_bounds(*bb, transform=src.transform).round_offsets().round_lengths()
            if out_hw:
                return src.read(1, window=win, out_shape=out_hw, resampling=Resampling.bilinear, boundless=True, fill_value=0)
            return src.read(1, window=win, boundless=True, fill_value=0)


def run():
    fila = json.loads((DATA_DIR / "fila_analista_luana_ro.json").read_text(encoding="utf-8"))
    imoveis = json.loads((DATA_DIR / "imoveis_aprovados_ro.geojson").read_text(encoding="utf-8"))["features"]
    alertas = json.loads((DATA_DIR / "alertas_change_first_ro.geojson").read_text(encoding="utf-8"))["features"]

    # Pegar o imovel onde o RefCAR-EO detectou supressao nova S2 (ou o top 1 defasado)
    target = next((x for x in fila["fila_priorizada"] if x["mudanca_refcar_s2_ha"] > 0), fila["fila_priorizada"][0])
    feat = next(f for f in imoveis if f["properties"]["cod_imovel"] == target["cod_imovel"])
    geom = shape(feat["geometry"])
    # Centralizar na supressao nova detectada dentro do imovel (zoom 1.4km x 1.4km -> 5x diferenca nitida 10m vs 2m!)
    alerta_geoms = [shape(a["geometry"]) for a in alertas if shape(a["geometry"]).intersects(geom)]
    focus = alerta_geoms[0] if alerta_geoms else geom
    cx, cy = focus.centroid.x, focus.centroid.y
    half = 0.0065  # ~1.44 km x 1.44 km (~144px no Sentinel-2 10m vs ~720px no CBERS-4A 2m!)
    bbox = (cx - half, cy - half, cx + half, cy + half)
    print(f"Alvo prova visual 2m: {target['cod_imovel']} | bbox={[round(v, 4) for v in bbox]} | alertas_no_imovel={len(alerta_geoms)}")

    # 1. Sentinel-2 2024 e 2025 RGB (10m)
    es = Client.open(STAC_EARTH_SEARCH)
    it24 = list(es.search(collections=["sentinel-2-l2a"], bbox=list(bbox), datetime="2024-07-01/2024-08-31", query={"eo:cloud_cover": {"lt": 10}}, max_items=1).items())[0]
    it25 = list(es.search(collections=["sentinel-2-l2a"], bbox=list(bbox), datetime="2025-07-01/2025-08-31", query={"eo:cloud_cover": {"lt": 10}}, max_items=1).items())[0]

    def fetch_s2_rgb(it):
        r = read_window_array(it.assets["red"].href, bbox)
        hw = r.shape
        g = read_window_array(it.assets["green"].href, bbox, out_hw=hw)
        b = read_window_array(it.assets["blue"].href, bbox, out_hw=hw)
        return normalize_rgb(r, g, b), str(it.datetime.date()), hw

    rgb24, d24, hw24 = fetch_s2_rgb(it24)
    rgb25, d25, hw25 = fetch_s2_rgb(it25)
    print(f"  [Sentinel-2 10m] 2024={d24} shape={hw24} | 2025={d25} shape={hw25}")

    # 2. INPE Brazil Data Cube CBERS-4A WPM PCA-FUSED (2m RGB COG nativo — 512x512 tiled, gratuito e soberano!)
    bdc = Client.open(STAC_INPE_BDC)
    cbers_items = list(bdc.search(method="GET", collections=["CB4A-WPM-PCA-FUSED-1"], bbox=list(bbox), limit=5, max_items=5).items())
    it_cb, rgb_cb = None, None
    env_opts = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "GDAL_HTTP_TIMEOUT": "20"}
    for cand in cbers_items:
        if "tci" not in cand.assets:
            continue
        with rasterio.Env(**env_opts):
            with rasterio.open(cand.assets["tci"].href) as src:
                bb = transform_bounds("EPSG:4326", src.crs, *bbox)
                win = rasterio.windows.from_bounds(*bb, transform=src.transform).round_offsets().round_lengths()
                arr3 = src.read(window=win, boundless=True, fill_value=0)
                valid_pct = float((arr3.sum(axis=0) > 0).mean())
                print(f"  [Candidato CBERS-4A 2m COG] {cand.id} ({str(cand.datetime.date())}) shape={arr3.shape} valid={valid_pct*100:.1f}%", flush=True)
                if valid_pct >= 0.85:
                    it_cb = cand
                    rgb_cb = normalize_rgb(arr3[0], arr3[1], arr3[2])
                    break
    if it_cb is None or rgb_cb is None:
        raise RuntimeError("Nenhuma cena CBERS-4A 2m COG valida encontrada para o bbox.")
    cb_label = f"INPE CBERS-4A 2m COG ({str(it_cb.datetime.date())})"
    print(f"  [CBERS-4A 2m COG OK] {it_cb.id} | shape={rgb_cb.shape[:2]} (vs Sentinel-2 10m {hw25} -> {rgb_cb.shape[0]/max(1,hw25[0]):.1f}x mais resolucao!)")

    # 3. Montar painel comparativo 3 colunas (380x380 cada) com contorno do imovel CAR desenhado em ciano!
    panel_size = 380
    header_h = 46
    gap = 12
    canvas = Image.new("RGB", (panel_size * 3 + gap * 4, panel_size + header_h + gap * 2), (15, 23, 42))
    draw = ImageDraw.Draw(canvas)

    def poly_to_px(g_shp, ox, oy):
        pts = []
        ring = g_shp.exterior if g_shp.geom_type == "Polygon" else g_shp.geoms[0].exterior
        for x, y in ring.coords:
            px = ox + (x - bbox[0]) / (bbox[2] - bbox[0]) * panel_size
            py = oy + (1.0 - (y - bbox[1]) / (bbox[3] - bbox[1])) * panel_size
            pts.append((px, py))
        return pts

    panels = [
        (rgb24, f"1. Sentinel-2 10m (Antes: {d24})"),
        (rgb25, f"2. Sentinel-2 10m (Depois: {d25})"),
        (rgb_cb, f"3. {cb_label} (5x detalhe)"),
    ]
    for idx, (arr, title) in enumerate(panels):
        im = Image.fromarray(arr).resize((panel_size, panel_size), Image.Resampling.NEAREST if idx < 2 else Image.Resampling.LANCZOS)
        ox = gap + idx * (panel_size + gap)
        oy = header_h + gap
        canvas.paste(im, (ox, oy))
        pts = poly_to_px(geom, ox, oy)
        if len(pts) >= 3:
            draw.line(pts + [pts[0]], fill=(56, 189, 248), width=3)
        for ag in alerta_geoms:
            apts = poly_to_px(ag, ox, oy)
            if len(apts) >= 3:
                draw.line(apts + [apts[0]], fill=(249, 115, 22), width=3)
        draw.text((ox + 6, 14), title, fill=(248, 250, 252))

    out_png = DATA_DIR / "comparacao_satelite_ro_2m.png"
    canvas.save(out_png, optimize=True)
    meta_out = {
        "cod_imovel": target["cod_imovel"],
        "sentinel2_2024_date": d24,
        "sentinel2_2024_shape": list(hw24),
        "sentinel2_2025_date": d25,
        "sentinel2_2025_shape": list(hw25),
        "cbers4a_2m_id": it_cb.id,
        "cbers4a_2m_date": str(it_cb.datetime.date()),
        "cbers4a_2m_shape": list(rgb_cb.shape[:2]),
        "ganho_resolucao_linear": round(rgb_cb.shape[0] / max(1, hw25[0]), 1),
        "custo_imagens_reais": 0.0,
        "arquivo_png": "comparacao_satelite_ro_2m.png",
    }
    (DATA_DIR / "prova_visual_2m_meta.json").write_text(json.dumps(meta_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"=== PROVA VISUAL REAL 2m SALVA: {out_png} ({out_png.stat().st_size/1024:.1f} KB) ===")


if __name__ == "__main__":
    run()
