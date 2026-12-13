# PoC Desafio 3 — OpenCAR Engine (Barramento Nacional Harmonizado: 5 UFs · 4 Regiões · 3 Biomas)

> **Alinhamento ao Edital nº 299/2026 (Desafio 3):** código aberto, sem *vendor lock-in*, backend otimizado (**GeoParquet + DuckDB**), padrão **OGC API - Features**, conformidade **LGPD** (zero dado pessoal) e **e-PING**, filtros granulares pré-download, qualificação/clusterização automática, módulo **CAR Delta (LINZ-style)** e **Dashboard Gerencial de Gargalos (MGI/SFB)**.

---

## 1. Provas Concretas das Dores em Escala Nacional (8.463 Imóveis Reais · 5 UFs)

### A. Dor da Instabilidade e Fragmentação Federativa (Testado ao Vivo)
- `geoserver.car.gov.br` (WFS/Web) encerrou conexão em **40 ms (`RemoteDisconnected`)**.
- Dos 12 serviços estaduais sondados nas 5 regiões, **7 falharam ou usam TLS/rotas quebradas**, e os ativos usam **protocolos e nomes de colunas incompatíveis** (ArcGIS REST no PR vs WFS no ES/RO/AC/MT; `mod_fiscal` vs `num_modulo_fiscal`; MT sequer expõe `mod_fiscal` na camada WFS).

### B. Dor da Sobreposição Crítica em Múltiplos Biomas (Auditoria Real)

| UF | Região / Bioma | Amostra Real | Pequenos ≤4 MF | Sobreposição Crítica (≥5%) | Sobreposição Severa (≥20%) | Área Média |
| :-: | :--- | :-: | :-: | :-: | :-: | :-: |
| **AC** | Norte / **Amazônia** | 1.000 | **97,7%** | **81,8%** | **76,1%** | 282,7 ha |
| **PR** | Sul / **Mata Atlântica** | 4.463 | **89,1%** | **54,4%** | **25,7%** | 44,2 ha |
| **ES** | Sudeste / **Mata Atlântica** | 1.000 | **96,5%** | **20,2%** | **14,9%** | 20,0 ha |
| **RO** | Norte / **Amazônia** | 1.000 | **91,5%** | **17,8%** | **13,9%** | 179,0 ha |
| **MT** | Centro-Oeste / **Cerrado+Amazônia** | 1.000 | *(omitido no WFS)* | **1,3%** | **1,1%** | 342,7 ha |

---

## 2. Benchmark Justo Multi-Estado (100% de Paridade Verificada)

| Cenário Real | Baseline Tradicional | OpenCAR Engine | Economia de Banda | Latência P50 |
| :--- | :---: | :---: | :---: | :---: |
| **T1 (PR / Sul):** Pequenos aguardando notificação (Cornélio Procópio) | 1.586,0 KB | **24,9 KB** | **98,4%** | **55,7 ms** |
| **T2 (AC / Amazônia):** Sobreposição crítica ≥5% em GeoParquet | 737,7 KB | **157,1 KB** | **78,7%** | **61,1 ms** |
| **T3 (ES / Sudeste):** Auditoria crédito CSV sem geometria (≤4 MF) | 1.234,0 KB | **215,4 KB** | **82,5%** | **58,3 ms** |
| **T4 (Nacional / Amazônia):** Recorte bioma Amazônia (RO+AC+MT) | 9.670,0 KB | **200,8 KB** | **97,9%** | **65,3 ms** |
| **T5 (MGI / SFB Nacional):** Painel gerencial de gargalos das 5 UFs | 9.670,0 KB | **1,3 KB** | **99,98%** | **37,0 ms** |
| **Armazenamento (5 UFs / 8.463 imóveis):** GeoParquet ZSTD vs GeoJSON | 9,44 MB | **2,83 MB** | **70,0%** | — |
| **Motor *CAR Delta* (estilo LINZ — Nova Zelândia):** 4/4 testes | — | **PASSOU** | Zero falso positivo em vértices reordenados | — |

---

## 3. Como Reproduzir

```bash
cd CAR
.venv/bin/python pocs/desafio-3/coleta_multi_estado.py
.venv/bin/python pocs/desafio-3/etl.py
.venv/bin/python pocs/desafio-3/benchmark.py
.venv/bin/uvicorn api:app --app-dir pocs/desafio-3 --reload
```
