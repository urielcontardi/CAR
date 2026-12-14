# 06 — Painel Consolidado de Provas & Benchmarks Reais para o Pitch (D1, D2 e D3)

> **Data:** 13/12/2026  
> **Garantia de Rigor:** 100% dos números abaixo foram **medidos diretamente em código reproduzível** sobre bases públicas oficiais do Brasil (**9 UFs: AC, ES, MA, MG, MT, PA, PI, PR, RO** · **5/5 Regiões** · **IBAMA** · **INPE PRODES** · **FUNAI** · **INPE BDC CBERS-4A 2m** · **Sentinel-2 L2A**). Zero dado inventado ou simulado sem aviso.

---

## 1. Desafio 3 — *OpenCAR Engine* (Acesso Granular, Qualificação, Deltas & Gargalos)

### Provas Reais da Dor
1. **Indisponibilidade do acesso legado:** `geoserver.car.gov.br` (WFS e Web) encerrou conexão em **40 ms (`RemoteDisconnected`)** em todas as sondagens de hoje.
2. **Fragmentação federativa:** de **12 portais estaduais** sondados nas 5 regiões, **7 falharam ou exigem TLS/rotas quebradas**; os ativos operam com protocolos distintos (ArcGIS REST vs WFS) e colunas incompatíveis (MT sequer expõe `mod_fiscal` no WFS).
3. **Qualidade crítica e impedimentos reais na base nacional (16.457 imóveis reais em 9 UFs / 5 regiões / 4 biomas):**
   - **Cruzamento automático CAR × 3.500 Embargos IBAMA × 3.012 PRODES/INPE × 107 Terras Indígenas FUNAI (100% LGPD):**
     - **355 imóveis com `IMPEDIMENTO_CMN` real:** **275 com Embargo IBAMA** (AC 192, MA 34, PI 20, MT 11, RO 10, PA 7, ES 1), **80 com Desmatamento PRODES/INPE** (AC 49, MA 13, RO 9, PA 7, PI 1, MG 1) e **20 sobrepostos a Terras Indígenas FUNAI** (RO 9, MT 7, PA 4).
     - **5.289 imóveis em `ATENCAO_PENDENCIA_DIVISA`** (sobreposição crítica ≥5% ou aguardando notificação) e **10.813 `APTO_SEM_IMPEDIMENTO`**.
   - **Sobreposição crítica ≥ 5% da área do imóvel:** **81,8% no AC (Amazônia)**, **54,4% no PR (Mata Atlântica)**, **30,3% no MA (Nordeste)**, **30,2% em MG (Sudeste)**, **25,6% no PI (Caatinga/Cerrado)**, **20,2% no ES** e **17,8% em RO**.

### Provas Reais do Ganho (100% de Paridade Verificada)
- **Economia de banda em consultas reais:** **78,7% a 99,98%** (latência P50 entre **37,0 ms e 65,3 ms**).
- **Estresse sob carga simultânea na base nacional de 16.457 imóveis (50 usuários concorrentes — pico Plano Safra):**
  - **100,0% de sucesso (0 erros/timeouts)** em **1,05s totais (47,6 req/s)**, P50 = **279,2 ms**, P95 = **490,0 ms**.
  - Tráfego total dos 50 usuários: **218,37 MB (tradicional) → 8,57 MB (OpenCAR) = -96,08% de banda**.
- **Armazenamento Cloud-Native (9 UFs / 5 regiões / 16.457 imóveis):** apenas **6,65 MB** em GeoParquet ZSTD.
- **Motor *CAR Delta* (estilo LINZ — Nova Zelândia):** **4/4 testes determinísticos aprovados**, incluindo zero falso positivo em geometrias com vértices reordenados.

---

## 2. Desafio 2 — *RefCAR-EO* (Atualização *Change-First* de Bases Cartográficas + PEC-PCD)

### Provas Reais em 3 Biomas do Brasil (27.183,6 ha validados ao vivo · R$ 0,00 de licença)

| Bioma / UF | Área Real (ha) | Tempo Total | Cobertura Livre de Nuvens | Território Poupado (*Change-First*) | Cenas CBERS-4A 2m (INPE 2026) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Amazônia Legal (RO)** | **12.132,3 ha** | 75,5 s | **100,0%** | **96,05%** *(11 alertas OGC ≥0,5ha)* | **5 cenas** (até out/2026) |
| **Cerrado (MT)** | **7.760,8 ha** | 117,4 s | **100,0%** | **97,77%** | **5 cenas** (até ago/2026) |
| **Mata Atlântica (PR)** | **7.290,5 ha** | 69,3 s | **100,0%** | **95,86%** *(75 polígonos mudança)* | **5 cenas** (até out/2026) |
| **TOTAL / MÉDIA NACIONAL** | **27.183,6 ha** | **~87 s/recorte** | **100,0%** | **96,56% poupado** | **100% gratuito / soberano** |

- **Auditoria em Nível de Imóvel (Fila da Analista Luana — 29 imóveis aprovados SEDAM-RO):**
  - **23 de 29 imóveis (79,3%) poupados da fila manual** por permanecerem estáveis.
  - **6 imóveis priorizados como Base Defasada**, incluindo **`RO-1100023-E511E236A3714...`** com **0,95 ha de supressão nova (2024→2025) ainda não mapeada no PRODES** e **`RO-1100023-A59E5E8F44384...`** com **48,62 ha** em PRODES oficial.
- **Auditoria Científica Honesta (Amazônia Legal — SEDAM-RO, holdout espacial estrito, zero vazamento):**
  - **Acurácia Global: 97,17%** · **Precisão: 72,1%** · **F1-Score: 65,6%** · **Kappa: 0,641**.
- **Conformidade Cartográfica PEC-PCD:** Sentinel-2 L2A (10m) para detecção contínua (*Classe A 1:50k / B 1:25k*) + **INPE CBERS-4A WPM (2m)** gratuito para refino dos polígonos alterados (*Classe A 1:10.000 e 1:25.000 — escala da Análise Dinamizada SICAR*).

---

## 3. Desafio 1 — *MIR-Concilia* (Módulo Gov.br Offline-First + Conciliação de Divisas)

### Provas Reais da Dor e do Alívio
- **Escala da agricultura familiar e conflitos na amostra real:** **89,1% (PR)** a **97,7% (AC)** são pequenos produtores (≤4 MF), com **54,4% (PR)** e **81,8% (AC)** afetados por sobreposição crítica ≥5%.
- **Casos reais plugados 100% offline na PoC:**
  - *Bandeirantes/PR (Mata Atlântica):* 0,45 MF (8,16 ha) com **1,63 ha (20,0%)** em conflito real (`Art. 61-A = 5m`, `Art. 67 = dispensa RL pré-2008`).
  - *Acrelândia/AC (Amazônia Legal):* 0,52 MF (52,34 ha) com **10,63 ha (20,3%)** em conflito real (`Art. 61-A = 5m`).
- **Benchmark Objetivo de Linguagem Simples (Índice Flesch pt-BR — NILC/USP):**
  - Notificação técnica típica do SICAR: **Flesch = 16,3** (27,5 palavras/frase — *Muito Difícil / Universitário*).
  - Cartão traduzido do *MIR-Concilia*: **Flesch = 75,4** (10,5 palavras/frase — *Muito Fácil / Ensino Fundamental I*).
  - **Ganho medido: +59,1 pontos Flesch e -61,8% palavras por frase.**
- **Auditoria Matemática WCAG 2.2 Nível AA + eMAG:** **100,0%** (**10/10** checkpoints estruturais + **8/8** pares de contraste W3C ≥ 4,5:1 + modo Alto Contraste + voz `pt-BR` offline + Service Worker).
