"""Criterio unico de 'sobreposicao relevante' (indicio para analise, nao decisao). Usado por busca_pt, gargalos e qualidade."""
SOBREPOE_MIN_HA = 1.0
SOBREPOE_MIN_PCT_AREA = 1.0
TEXTO = f"sobreposição relevante = pelo menos {SOBREPOE_MIN_HA:g} ha E pelo menos {SOBREPOE_MIN_PCT_AREA:g}% da área do imóvel"


def sobrepoe_sql(col, area):
    """Fragmento SQL: col (ha de sobreposicao) e area (ha do imovel) ja qualificados, ex. sobrepoe_sql('q.sobrepoe_ti_ha','a.area_ha')."""
    return f"({col} >= {SOBREPOE_MIN_HA} AND {col} >= {SOBREPOE_MIN_PCT_AREA / 100}*{area})"
