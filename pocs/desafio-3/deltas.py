#!/usr/bin/env python3
"""
Motor CAR Delta (inspirado no LINZ Changeset API da Nova Zelandia).
Compara duas versoes datadas e comparaveis da mesma serie do CAR (GeoParquet) e
retorna apenas registros adicionados, ausentes ou com alteracao geometrica/atributiva,
com area acrescida/removida em hectares e proveniencia das duas versoes.
"""
import math
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import mapping


def _approx_area_ha(geom) -> float:
    if geom is None or geom.is_empty:
        return 0.0
    lat_rad = math.radians(geom.centroid.y)
    m_per_deg_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad)
    m_per_deg_lon = 111412.84 * math.cos(lat_rad)
    return (geom.area * m_per_deg_lat * m_per_deg_lon) / 10000.0


def _load_version(path: Path, municipio: str | None = None) -> dict[str, dict[str, Any]]:
    tbl = pq.read_table(path)
    out: dict[str, dict[str, Any]] = {}
    for row in tbl.to_pylist():
        if municipio and (row.get("municipio") or "").lower() != municipio.lower():
            continue
        out[row["cod_imovel"]] = row
    return out


def compute_deltas(
    v1_path: Path,
    v2_path: Path,
    v1_label: str,
    v2_label: str,
    municipio: str | None = None,
    area_tolerance_ha: float = 0.01,
    include_geometry: bool = True,
) -> dict[str, Any]:
    """
    Regras de rigor metodologico:
    - "ausente_em_v2" NAO significa cancelamento juridico (apenas ausencia nesta publicacao).
    - Mudanca no perimetro declarado NAO comprova desmatamento ou alteracao de titularidade.
    - Geometria identica com vertices reordenados NAO gera falso positivo (usa diferenca simetrica).
    """
    d1 = _load_version(v1_path, municipio=municipio)
    d2 = _load_version(v2_path, municipio=municipio)

    keys1 = set(d1.keys())
    keys2 = set(d2.keys())

    changes = []

    # 1. Novos na v2
    for k in sorted(keys2 - keys1):
        r2 = d2[k]
        g2 = wkb.loads(r2["geometry_wkb"])
        item = {
            "cod_imovel": k,
            "municipio": r2["municipio"],
            "tipo_mudanca": "novo_na_versao",
            "status_v1": None,
            "status_v2": r2["ind_status"],
            "condicao_v1": None,
            "condicao_v2": r2["des_condic"],
            "area_acrescida_ha": round(_approx_area_ha(g2), 4),
            "area_removida_ha": 0.0,
            "proveniencia": {"v1": v1_label, "v2": v2_label},
        }
        if include_geometry:
            item["geometria_v2"] = mapping(g2)
        changes.append(item)

    # 2. Ausentes na v2
    for k in sorted(keys1 - keys2):
        r1 = d1[k]
        g1 = wkb.loads(r1["geometry_wkb"])
        item = {
            "cod_imovel": k,
            "municipio": r1["municipio"],
            "tipo_mudanca": "ausente_na_versao",
            "status_v1": r1["ind_status"],
            "status_v2": None,
            "condicao_v1": r1["des_condic"],
            "condicao_v2": None,
            "area_acrescida_ha": 0.0,
            "area_removida_ha": round(_approx_area_ha(g1), 4),
            "proveniencia": {"v1": v1_label, "v2": v2_label},
        }
        if include_geometry:
            item["geometria_v1"] = mapping(g1)
        changes.append(item)

    # 3. Presentes nas duas versoes — checar geometria (imune a ordem de vertices) e atributos
    for k in sorted(keys1 & keys2):
        r1, r2 = d1[k], d2[k]
        attr_changed = (r1["ind_status"] != r2["ind_status"]) or (r1["des_condic"] != r2["des_condic"])

        geom_changed = False
        added_ha = 0.0
        removed_ha = 0.0
        g1 = g2 = None

        if r1["geometry_wkb"] != r2["geometry_wkb"]:
            g1 = wkb.loads(r1["geometry_wkb"])
            g2 = wkb.loads(r2["geometry_wkb"])
            if not g1.is_valid:
                g1 = g1.buffer(0)
            if not g2.is_valid:
                g2 = g2.buffer(0)
            added = g2.difference(g1)
            removed = g1.difference(g2)
            added_ha = _approx_area_ha(added)
            removed_ha = _approx_area_ha(removed)
            if (added_ha + removed_ha) >= area_tolerance_ha:
                geom_changed = True

        if geom_changed or attr_changed:
            tipo = (
                "geometria_e_atributo_alterados"
                if (geom_changed and attr_changed)
                else ("geometria_alterada" if geom_changed else "atributo_alterado")
            )
            item = {
                "cod_imovel": k,
                "municipio": r2["municipio"],
                "tipo_mudanca": tipo,
                "status_v1": r1["ind_status"],
                "status_v2": r2["ind_status"],
                "condicao_v1": r1["des_condic"],
                "condicao_v2": r2["des_condic"],
                "area_acrescida_ha": round(added_ha, 4),
                "area_removida_ha": round(removed_ha, 4),
                "proveniencia": {"v1": v1_label, "v2": v2_label},
            }
            if include_geometry and geom_changed:
                item["geometria_v1"] = mapping(g1)
                item["geometria_v2"] = mapping(g2)
            changes.append(item)

    return {
        "versao_origem": v1_label,
        "versao_destino": v2_label,
        "municipio_filtro": municipio,
        "total_imoveis_v1": len(d1),
        "total_imoveis_v2": len(d2),
        "total_alterados": len(changes),
        "aviso_metodologico": (
            "Diferencas refletem alteracoes declaratorias entre duas publicacoes comparaveis; "
            "nao comprovam cancelamento juridico, titularidade ou infracao ambiental."
        ),
        "changes": changes,
    }
