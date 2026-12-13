# 04 — Matriz de Oportunidades e Especificação das 3 PoCs (D1, D2 e D3)

> **Data:** 13/12/2026  
> **Base:** Edital nº 299/2026 + Briefing Oficial + Auditoria ao vivo (IAT-PR, GeoServer SICAR, INPE BDC STAC, Planetary Computer, IDAF-ES) + Análise competitiva do haCARthon + Benchmarks internacionais.  
> **Estratégia (Cláusula 4.4):** projetar e testar **1 PoC forte em cada desafio**, com corte objetivo de qualidade em **08/01/2027** para submeter apenas as soluções com evidência irrefutável.

---

## 1. Comparativo Estratégico das 3 Apostas

| Dimensão | **Desafio 3 (Prioridade #1)** — *OpenCAR Engine* | **Desafio 2 (Prioridade #2)** — *RefCAR-EO* | **Desafio 1 (Prioridade #3)** — *MIR-Concilia* |
| :--- | :--- | :--- | :--- |
| **Persona Oficial** | *Fernando* (pesquisador, fiscal, analista de crédito/ESG) + gestores MGI/SFB | *Luana* (analista ambiental de órgão estadual do CAR) | *Seu Raimundo* (pequeno produtor ≤4 MF) + técnicos de sindicato/EMATER |
| **Dor Real Verificada** | `geoserver.car.gov.br` recusa conexão (40ms); consultas sem índice dão timeout (25s); baixar município inteiro gera MBs redundantes; demanda massiva do CMN/MCR | Bases estaduais levam +2 anos e milhões para atualizar, causando falsos positivos na Análise Dinamizada e fila manual nas OEMAs | 82,2% dos imóveis (amostra real IAT-PR) são ≤4 MF; sobreposições de divisa, divergência CAR/SIGEF e falta de internet no campo travam a retificação |
| **Núcleo Técnico (100% Open-Source)** | **GeoParquet + DuckDB Spatial + OGC API Features + PMTiles** + Qualificação/Sobreposição Automática + Módulo **CAR Delta** + Dashboard de Gargalos | Pipeline **STAC Change-First** com **INPE BDC (CBERS-4A 2m + mosaicos Sentinel-2 gratuitos)** + detecção de mudança/desmatamento + **Auditoria PEC-PCD** + saída OGC/SICAR | **Web Component PWA Offline-First (Design System Gov.br / WCAG 2.2 AA / Linguagem Simples)** embutível no MIR: validador determinístico ≤4 MF + **Conciliação Territorial de Divisas** |
| **Conformidade "O que NÃO Queremos"** | 100% — backend real otimizado + benchmark mensurável (zero redesign superficial) | 100% — zero *vendor lock-in*, 100% imagens gratuitas, zero retrabalho/sobreposição | 100% — **não** é chatbot genérico, **não** é app paralelo, **não** é gamificação |
| **Diferenciação vs haCARthon & GitHub** | Vai muito além de `meucadastrorural` (mapa estático) e de WFS legado; trilha inédita no haCARthon | Vai muito além do `CARClick` (plugin QGIS manual 1 a 1): roda em lote automatizado com acurácia PEC-PCD explícita | Foge totalmente do clichê *CAR Vivo / MeuCAR* (chatbot WhatsApp); foca no gargalo inexplorado de **Conciliação de Divisas Offline no MIR** |
| **Dependência de Dados Privados** | **Zero** (100% dados públicos reais já coletados) | **Zero** (INPE BDC STAC + Planetary Computer + CAR público já testados ao vivo) | **Zero para a PoC** (usa polígonos/arquivos `.car` e malha pública local em cache) |
| **Risco Técnico no Prazo (até 08/01)** | **Baixo** | **Médio** | **Médio** |

---

## 2. Especificação Enxuta de Cada PoC (O que Vamos Construir e Medir)

### PoC 1 (Prioridade #1) — Desafio 3: *OpenCAR Engine (Cloud-Native + Qualificação + Delta + Gargalos)*
- **Dados públicos reais na PoC:** base real completa de municípios do **IAT-PR** (começando pelos 971 imóveis já coletados de Cornélio Procópio + 2–3 municípios vizinhos) e camadas CAR do **IDAF-ES** (`AREA_IMOVEL_1`, `APPS_1`, `RESERVA_LEGAL_1`).
- **Componentes funcionais (código aberto):**
  1. **Pipeline ETL Cloud-Native:** converte recortes CAR em **GeoParquet ordenado espacialmente** (Hilbert/bbox) + **PMTiles** (mapa vetorial serverless).
  2. **API Interoperável (`FastAPI` + `DuckDB Spatial`) compatível com OGC API - Features + e-PING + LGPD:**
     - Filtros granulares pré-download: município, bbox/polígono, `ind_status`, `des_condic`, `mod_fiscal <= 4`, apenas imóveis com anomalia/sobreposição detectada.
     - Exportação sob demanda: GeoJSON, GeoParquet, CSV (zero dado pessoal).
  3. **Motor Automático de Qualificação & Clusterização:** calcula índice de qualidade topológica, detecta sobreposições reais entre vizinhos e classifica imóveis por prioridade/risco (pronto para crédito rural / fiscalização).
  4. **Módulo *CAR Delta* (Changesets estilo LINZ):** endpoint `/deltas` que compara duas versões da mesma série e retorna apenas geometrias/atributos alterados com área acrescentada/removida e proveniência (buscaremos 2 snapshots reais; enquanto isso validamos o algoritmo com testes unitários determinísticos e rastreabilidade explícita).
  5. **Dashboard Gerencial de Gargalos (MGI/SFB):** visualiza a linha do tempo/funil real do município (ex.: 50,6% aguardando análise vs 7,8% aguardando notificação em Cornélio Procópio) com mapa MapLibre consumindo PMTiles.
- **Benchmark justo obrigatório a medir:**
  - **Baseline:** consulta WFS/REST tradicional + download GeoJSON bruto do município completo (já medimos: 1,49 MB / 0,8s com índice ou timeout 25s sem índice; GeoServer federal falhou).
  - **Métricas da PoC:** tamanho em disco/rede (**GeoParquet vs GeoJSON**), redução de bytes em consulta filtrada (ex.: só os 76 imóveis em notificação ou recorte bbox), latência P50/P95 da API (ms) e taxa de paridade 100% com o dado oficial.

---

### PoC 2 (Prioridade #2) — Desafio 2: *RefCAR-EO (Atualização Change-First + INPE BDC + Auditoria PEC-PCD)*
- **Dados públicos reais na PoC:** imagens gratuitas reais via STAC do **INPE Brazil Data Cube** (`CB4A-WPM-L4-DN-1` 2m / mosaicos Sentinel-2) e **Planetary Computer / AWS Earth Search** (`sentinel-2-l2a` 10m) cruzadas com polígonos reais do CAR (IAT-PR ou IDAF-ES) e base de referência pública (MapBiomas / FBDS).
- **Componentes funcionais (código aberto):**
  1. **Coletor STAC Automático + Compositor Livre de Nuvens:** seleciona automaticamente cenas recentes com baixa cobertura de nuvens, aplica máscara de nuvens (`SCL`) e gera mosaico limpo em formato **COG** sob demanda para uma bacia/município.
  2. **Detecção Seletiva (*Change-First*) + Fusão/Classificação Aberta:** identifica onde houve alteração espectral (NDVI/NBR/delta temporal ou alerta PRODES/MapBiomas) e reclassifica seletivamente vegetação nativa / uso consolidado / APP apenas onde há mudança real, integrando **CBERS-4A WPM (2m)** para refino espacial gratuito.
  3. **Auditoria Automática de Qualidade (PEC-PCD + Matriz de Confusão):** gera automaticamente relatório transparente com IoU, F1, Acurácia Global, Kappa e verificação de enquadramento cartográfico **PEC-PCD**, indicando explicitamente o grau de confiança para a analista *Luana*.
  4. **Exportador SICAR/OGC-Ready:** entrega camadas vetoriais limpas (GeoPackage/GeoJSON + STAC item + metadados) prontas para ingestão no QGIS/SICAR sem sobrepor nem corromper a malha fundiária consolidada.
- **Benchmark justo obrigatório a medir:**
  - Tempo de processamento por município/grade vs ciclo manual tradicional (+2 anos);
  - Percentual de área poupada pelo reprocessamento seletivo (*change-first*);
  - Acurácia medida (IoU / F1 / Kappa) frente à referência oficial e custo computacional em nuvem/local (~R$ 0 de licença).

---

### PoC 3 (Prioridade #3) — Desafio 1: *MIR-Concilia (Web Component Offline-First de Conciliação & Pré-Retificação ≤4 MF)*
- **Dados públicos reais na PoC:** polígonos reais do CAR (IAT-PR — amostra real de pequenos imóveis ≤4 MF com sobreposição de divisa) + regras legais literais da **Lei nº 12.651/2012 (Art. 61-A e Art. 67)** em motor determinístico Python/JS.
- **Componentes funcionais (código aberto):**
  1. **Web Component Embeddable (Design System Gov.br):** empacotado como componente padrão `<mir-concilia-widget>` projetado para acoplar direto no **Meu Imóvel Rural (MIR)** — *zero app paralelo proprietário*.
  2. **100% Offline-First + Acessibilidade Auditada:** PWA com Service Worker + IndexedDB + MapLibre + PMTiles local, texto validado sob **Guia de Linguagem Simples**, **áudio natural narrado** para cada cartão e pontuação alvo **100/100 em Acessibilidade (Lighthouse / WCAG 2.2 AA / eMAG)**.
  3. **Validador Determinístico ≤4 MF + Conciliação de Divisas:** carrega arquivo `.car`/GeoJSON/recibo offline, aponta exatamente a faixa de sobreposição com o vizinho e a regra aplicável ao tamanho do imóvel (sem alucinação de LLM), e gera um **Link/QR de Conciliação de Divisa** (compartilhável via WhatsApp com o vizinho ou sindicato) + **Pacote de Retificação Validado** pronto para upload no MIR/Central.
- **Benchmark justo obrigatório a medir:**
  - Score automatizado de acessibilidade (**WCAG 2.2 AA / eMAG** via Lighthouse/axe-core);
  - Teste funcional em modo **100% offline** (DevTools offline → validação geométrica + cálculo ≤4 MF + geração de pacote sem erro);
  - Índice de legibilidade em Linguagem Simples (antes: notificação técnica oficial vs depois: cartão traduzido).

---

## 3. Ordem de Execução Imediata (Sprints até 08/01/2027)

1. **Agora (14/12 a 21/12) — Fechar ponta solta da Fase 1 + Subir PoC #1 (Desafio 3 — *OpenCAR Engine*):**
   - Criar ambiente `.venv` em `CAR/` com `duckdb`, `pyarrow`, `shapely`, `geopandas`, `fastapi`, `uvicorn`, `pystac-client`, `rasterio`.
   - Coletar base real multi-município (IAT-PR + IDAF-ES) e checar acesso gratuito a 2 versões datadas para o módulo *CAR Delta*.
   - Rodar o primeiro **benchmark real** (GeoJSON/WFS vs GeoParquet + DuckDB + OGC API Features) e construir a PoC #1 funcional ponta a ponta.
2. **22/12 a 30/12 — Construir PoC #2 (Desafio 2 — *RefCAR-EO*):**
   - Pipeline real baixando Sentinel-2 L2A + CBERS-4A WPM (INPE BDC STAC) para a mesma região real, gerando mosaico limpo + classificação *change-first* + relatório automático de acurácia/PEC-PCD.
3. **31/12 a 06/01 — Construir PoC #3 (Desafio 1 — *MIR-Concilia*):**
   - Web Component Gov.br + PWA offline-first + motor determinístico ≤4 MF + fluxo de conciliação de sobreposição sobre um caso real identificado no IAT-PR + auditoria Lighthouse WCAG 2.2 AA.
4. **07/01 a 08/01 — Gate de Qualidade & Decisão Final de Submissão (1, 2 ou 3 propostas).**
5. **09/01 a 20/01 — Gravação dos vídeos `.mp4` (≤2m50s cada), respostas calibradas e envio oficial.**
