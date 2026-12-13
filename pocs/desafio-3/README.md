# PoC Desafio 3 — OpenCAR Engine (Acesso Granular, Qualificação, Deltas e Gargalos)

> **Alinhamento ao Edital nº 299/2026 (Desafio 3):** código aberto, sem *vendor lock-in*, backend real otimizado (GeoParquet + DuckDB), padrão **OGC API - Features**, conformidade **LGPD** (zero dado pessoal) e **e-PING**, filtros pré-download, qualificação/clusterização e dashboard de gargalos MGI/SFB.

---

## 1. Provas Concretas da Dor (Medidos em 4.463 Imóveis Reais — 5 Municípios do PR / IAT-PR)

| Evidência Medida | Resultado Real Verificado | Uso no Pitch |
| :--- | :---: | :--- |
| GeoServer federal (`geoserver.car.gov.br` WFS/Web) | **Recusou conexão em 40ms (`RemoteDisconnected`)** | Prova indisponibilidade operacional do acesso legado |
| Consulta sem índice (`LIKE`) no IAT-PR (200 imóveis) | **Timeout em 25s** | Prova gargalo de busca tradicional |
| Amostra real auditada (5 municípios vizinhos — PR) | **4.463 imóveis** (5,20 MB GeoJSON · 88.351 vértices) | Base real reproduzível (zero mock) |
| Pequenos produtores (≤ 4 módulos fiscais) | **89,1%** (3.975 imóveis) | Confirma escala da agricultura familiar |
| **Sobreposição crítica (≥ 5% da área do imóvel)** | **54,4%** (2.426 imóveis · 1.832 pares) | Prova que qualidade/filtro pré-download é essencial |
| **Sobreposição severa (≥ 20% da área do imóvel)** | **25,7%** (1.146 imóveis — 1 em cada 4!) | Argumento de alto impacto para banca |
| Sobreposição absoluta ≥ 1 hectare | **41,0%** (1.830 imóveis) | Descarta argumento de "mero ruído de borda" |
| Funil real de gargalos (`des_condic`) | **54,3%** aguardando análise · **6,8%** aguardando notificação (305) | Justifica o Dashboard Gerencial MGI/SFB |

---

## 2. Benchmark Justo Medido (100% de Paridade Verificada)

| Tarefa Real | Baseline Tradicional | OpenCAR Engine | Economia de Banda | Latência P50 | Paridade |
| :--- | :---: | :---: | :---: | :---: | :-: |
| **T1:** Pequenos aguardando notificação (Cornélio Procópio) | 1.586,0 KB | **22,8 KB** | **98,6%** | **45,9 ms** | 100% |
| **T2:** Exportação GeoParquet pré-filtrada (5 municípios) | 5.322,8 KB | **36,0 KB** | **99,3%** | **53,3 ms** | 100% |
| **T3:** Auditoria de crédito CSV sem geometria (Bandeirantes) | 1.455,5 KB | **319,1 KB** | **78,1%** | **58,5 ms** | 100% |
| **T4:** Dashboard gerencial de gargalos (MGI/SFB) | 5.322,8 KB | **1,3 KB** | **99,98%** | **37,4 ms** | 100% |
| **Armazenamento Cloud-Native** (GeoParquet ZSTD vs GeoJSON) | 5,20 MB | **1,44 MB** | **72,2%** | — | 100% |
| **Motor *CAR Delta* (estilo LINZ — Nova Zelândia)** | 4/4 cenários | **PASSOU** | Zero falso positivo em vértices reordenados | — | 100% |

---

## 3. Como Reproduzir do Zero

```bash
cd CAR
python3 -m venv .venv
.venv/bin/pip install duckdb pyarrow shapely fastapi uvicorn httpx

# 1. Coletar dados públicos reais (IAT-PR) e gerar auditoria de dores
.venv/bin/python pocs/desafio-3/coleta_e_auditoria.py

# 2. Gerar GeoParquet otimizado + clusters + gargalos
.venv/bin/python pocs/desafio-3/etl.py

# 3. Rodar benchmark justo e testes determinísticos (CAR Delta + severidade)
.venv/bin/python pocs/desafio-3/benchmark.py

# 4. Subir API OGC + Interface Interativa (http://127.0.0.1:8000)
.venv/bin/uvicorn api:app --app-dir pocs/desafio-3 --reload
```
