# 09 — Respostas Prontas para o Formulário Oficial (Fase 1 · Edital nº 299/2026)

> **Formulário oficial:** `https://forms.gle/xDTEGron1peBGHxT6`  
> **Prazo oficial:** **22/01/2027** *(meta interna de envio: 20/01/2027)*  
> **Cláusula 4.4:** Submissão de **1 solução por desafio** (3 envios independentes: D3, D2 e D1).  
> **Blindagem LGPD & Cláusula 13.4:** Textos 100% livres de dados pessoais (CPF/nomes de produtores ou embargados) e livres de segredos comerciais, prontos para eventual publicação no repositório da Enap.

---

# SUBMISSÃO 1 — DESAFIO 3: *OpenCAR Engine*
**Tagline:** *Acesso granular (OGC API - Features + GeoParquet) ao CAR nas 5 regiões do Brasil com cruzamento instantâneo de conformidade para Crédito Rural (CMN/MCR), Deltas incrementais e Painel de Gargalos MGI/SFB.*  
**Protótipo ao vivo:** `https://car-d3.contardi.dev` · **Swagger / OGC API:** `https://car-d3.contardi.dev/docs`

### 1. Aderência da solução ao desafio *(Peso 2 · 1º critério de desempate)*
**Dor comprovada em auditoria primária:** Ao testar a infraestrutura atual ao vivo, constatamos que o `geoserver.car.gov.br` recusa conexões em 40 ms (`RemoteDisconnected`) e que 7 de 12 portais estaduais sondados apresentaram falhas, rotas quebradas ou esquemas incompatíveis (ex.: `mod_fiscal` ausente no WFS de MT; `nom_municipio` em RO). Hoje, bancos (para cumprir resoluções do CMN/Banco Central no crédito rural), fiscais e pesquisadores precisam consultar 5 órgãos separados (SICAR/estados, IBAMA, INPE PRODES e FUNAI), baixar dezenas ou centenas de megabytes e cruzar polígonos manualmente por horas — sobrecarregando o SICAR e travando decisões.

**Resposta direta a 100% dos requisitos do Briefing D3 (sem incorrer em "O que NÃO Queremos"):**
- **Reestruturação real de backend (não é redesign superficial):** armazena a malha harmonizada em **GeoParquet colunar (ZSTD)** indexado por bounding box e consultado em memória via **DuckDB**, expondo API aberta **OGC API - Features** (padrão e-PING/INDE, plugável direto no QGIS e em sistemas bancários).
- **Eliminação de downloads completos com filtros granulares pré-download:** filtra antes do tráfego por UF, bioma, município, módulos fiscais, etapa de notificação, sobreposição crítica (≥5%) e semáforo de conformidade CMN (`IMPEDIMENTO_CMN`, `ATENCAO_PENDENCIA_DIVISA`, `APTO_SEM_IMPEDIMENTO`), exportando GeoJSON, CSV ou GeoParquet.
- **Qualificação e cruzamento socioambiental em 1 clique:** cruza automaticamente o CAR contra **Embargos IBAMA**, **Desmatamento PRODES/INPE** e **Terras Indígenas FUNAI**, gerando *Quality Score* (0–100) e laudo objetivo de impedimento sem expor nenhum dado pessoal (**100% LGPD** — nomes de embargados são descartados na ingestão).
- **Painel Gerencial MGI/SFB (`/v1/gargalos`) + Motor *CAR Delta*:** evidencia exatamente em qual estado/etapa há represamento de sobreposições ou notificações e entrega apenas imóveis inseridos/alterados/removidos entre versões (padrão LINZ da Nova Zelândia).

### 2. Capacidade para o desenvolvimento da solução *(Peso 2 · 2º critério de desempate)*
Não apresentamos slides conceituais: o **OpenCAR Engine já está desenvolvido, implantado em HTTPS público (`https://car-d3.contardi.dev`) e auditado sobre dados públicos reais das 5 regiões do Brasil**:
- **Cobertura nacional real já ingerida e harmonizada:** **16.457 imóveis reais** em **9 UFs (`AC, ES, MA, MG, MT, PA, PI, PR, RO`)**, cobrindo **5/5 Regiões** (Norte, Nordeste, Centro-Oeste, Sudeste e Sul) e **4 Biomas** (Amazônia, Cerrado, Mata Atlântica e Caatinga), compactados em apenas **6,65 MB** de GeoParquet ZSTD.
- **Cruzamento federal real executado:** 16.457 imóveis × **3.500 Embargos IBAMA** × **3.012 polígonos PRODES/INPE** (Amazônia + Cerrado) × **107 Terras Indígenas FUNAI**, identificando ao vivo **355 imóveis com `IMPEDIMENTO_CMN`** (**275 Embargos IBAMA**, **80 PRODES/INPE**, **20 Terras Indígenas FUNAI**), **5.289 em `ATENCAO`** e **10.813 `APTOS`**.
- **Benchmarks reproduzíveis com 100% de paridade:** economia de **78,7% a 99,98% de banda** em recortes granulares (37–65 ms); sob **50 usuários simultâneos** (simulando pico de Plano Safra), **100% de sucesso (0 erros)** em **1,05s (47,6 req/s)**, P50 = **279,2 ms**, derrubando o tráfego de **218,37 MB → 8,57 MB (-96,1%)**.
- **Motor *CAR Delta* testado:** 4/4 testes determinísticos aprovados (incluindo invariância geométrica com vértices reordenados) + coletor contínuo de *uptime* e *snapshots* SHA-256.

### 3. Criatividade e inovação da solução *(Peso 1 · 3º critério de desempate)*
Enquanto portais tradicionais (e o próprio Consulta CAR) limitam-se a visualizar ou baixar shapefiles brutos de um único órgão, o OpenCAR Engine traz ao Brasil duas referências internacionais validadas — **PDOK/OGC API (Holanda)** e **Changeets/Deltas da LINZ (Nova Zelândia)** — somadas a um **diferencial único para a dor brasileira**: o **Semáforo Instantâneo de Crédito Rural (CMN/MCR)** integrado no próprio barramento aberto. Em vez de o analista de crédito ou fiscal perder horas baixando e cruzando 4 órgãos federais/estaduais, uma única chamada padronizada OGC devolve o recorte pronto, auditado e compatível com QGIS em milissegundos.

### 4. Potencial de escala *(Peso 1)*
A arquitetura foi desenhada desde o primeiro dia para escalar dos 16.457 imóveis da PoC para os **+8 milhões de imóveis das 27 UFs** sem gargalo de servidor:
- **Leitura colunar + particionamento espacial (`H3`/UF/bbox):** arquivos GeoParquet estáticos podem ser servidos diretamente de *Object Storage* (S3/MinIO/GovCloud) com **HTTP Range Requests** e **CDN**, permitindo escalar para milhares de requisições simultâneas sem sobrecarregar o banco transacional do SICAR.
- **Padrão aberto OGC API - Features + PMTiles:** qualquer banco, cooperativa, órgão estadual, universidade ou analista no QGIS consome o serviço sem adaptadores proprietários.
- **Plano de Fase 2 (Aceleração):** acoplar ingestão incremental das 27 UFs junto a MGI/SFB/Dataprev, publicar catálogo STAC/OGC completo e disponibilizar deltas mensais/semanais com trilha SHA-256.

### 5. Viabilidade financeira *(Peso 1)*
- **Custo de licença = R$ 0,00:** stack 100% código aberto (`DuckDB`, `GeoParquet`, `FastAPI`, `Shapely`, `MapLibre GL`) sem *vendor lock-in* nem licenças por usuário/núcleo.
- **Redução drástica de infraestrutura pública:** ao compactar o acervo em ~70% e cortar **96,1% do tráfego de egress** sob carga simultânea, o OpenCAR reduz drasticamente a conta de banda e servidores do SICAR. Toda a malha nacional (~8M imóveis) cabe em poucos gigabytes de GeoParquet particionado em *Object Storage* padrão, operável por uma fração do custo de clusters GIS legados.

---

# SUBMISSÃO 2 — DESAFIO 2: *RefCAR-EO*
**Tagline:** *Pipeline 100% aberto e gratuito (*Change-First*) que atualiza bases cartográficas de referência do SICAR com Sentinel-2 (10m) + INPE CBERS-4A (2m) + PRODES, priorizando a fila da analista estadual com padrão PEC-PCD.*  
**Protótipo ao vivo:** `https://car-d2.contardi.dev` · **API Benchmark:** `https://car-d2.contardi.dev/v1/benchmark`

### 1. Aderência da solução ao desafio *(Peso 2 · 1º critério de desempate)*
**Dor comprovada:** As bases cartográficas de referência usadas na Análise Dinamizada do SICAR levam mais de 2 anos e custam milhões de reais para serem atualizadas. Quando o mapa base está defasado, o sistema gera falsos positivos e joga **100% dos imóveis para revisão manual** da analista estadual ("Luana"). Até soluções anteriores do ecossistema (como o *CARClick* no haCARthon) exigiam inspeção manual de 1 imóvel por vez no QGIS.

**Resposta direta ao Briefing D2 (zero itens de "O que NÃO Queremos"):**
- **Abordagem *Change-First* sem sobrepor a malha consolidada:** em vez de reprocessar o estado inteiro do zero e gerar conflitos com análises já homologadas, o *RefCAR-EO* detecta automaticamente **apenas os polígonos onde houve mudança real** no uso e cobertura do solo e gera camadas incrementais OGC (GeoJSON/GeoPackage) prontas para o SICAR.
- **100% fontes gratuitas e soberanas:** combina **Sentinel-2 L2A (10m)** com remoção automática de nuvens (máscara SCL) + **INPE Brazil Data Cube CBERS-4A WPM (2m pancromático + 8m RGB com *pan-sharpening* real)** + integração direta via WFS ao **PRODES/INPE (TerraBrasilis)** — cumprindo integralmente o requisito de incorporação contínua de bases oficiais de desmatamento.
- **Enquadramento cartográfico explícito (PEC-PCD):** Sentinel-2 (10m) provê triagem semanal/sazonal (*Classe A 1:50k / B 1:25k*), enquanto o refino cirúrgico com **CBERS-4A 2m gratuito** entrega **5x mais detalhe linear**, compatível com **PEC-PCD Classe A nas escalas 1:10.000 e 1:25.000** exigidas pela Análise Dinamizada.

### 2. Capacidade para o desenvolvimento da solução *(Peso 2 · 2º critério de desempate)*
O *RefCAR-EO* já rodou ao vivo sobre dados oficiais públicos em **3 biomas do Brasil** e está acessível em `https://car-d2.contardi.dev`:
- **Benchmark multi-bioma (27.183,6 ha validados · R$ 0,00 de licença):**
  - **Amazônia Legal (RO):** 12.132,3 ha processados em 75,5s · **100% livre de nuvens** · **96,05% poupado** de remapeamento (11 alertas OGC ≥0,5 ha) · **5 cenas CBERS-4A 2m (INPE 2026)** confirmadas.
  - **Cerrado (MT):** 7.760,8 ha em 117,4s · **100% livre de nuvens** · **97,77% poupado** · **5 cenas CBERS-4A 2m** confirmadas.
  - **Mata Atlântica (PR):** 7.290,5 ha em 69,3s · **100% livre de nuvens** · **95,86% poupado** (75 alertas) · **5 cenas CBERS-4A 2m** confirmadas.
  - **Média nacional medida:** **96,56% do território poupado de remapeamento desnecessário.**
- **Auditoria em nível de imóvel (Fila da Analista Luana — SEDAM-RO):** cruzamos 29 imóveis aprovados reais da SEDAM-RO contra a base antiga de vegetação nativa + PRODES/INPE + Sentinel-2 (2024→2025). **23 de 29 imóveis (79,3%) foram poupados da fila manual** e **6 foram priorizados como Base Defasada** — incluindo um imóvel (`RO-1100023-E511E236...`) com **0,95 ha de supressão nova ainda não mapeada no PRODES** e outro com **48,62 ha** em PRODES.
- **Validação científica rigorosa (holdout espacial estrito vs SEDAM-RO oficial):** **97,17% de acurácia global**, Precisão 72,1%, F1-Score 65,6% e Kappa 0,641 — além de prova visual real lado a lado **Sentinel-2 10m (2024 vs 2025) × INPE CBERS-4A 2m *pan-sharpened***.

### 3. Criatividade e inovação da solução *(Peso 1 · 3º critério de desempate)*
A inovação central é substituir o modelo lento e milionário de "remapeamento completo a cada 2 anos" por uma **arquitetura *Change-First* em duas camadas 100% gratuitas**: monitoramento amplo em nuvem via **STAC/COG HTTP Range** (Sentinel-2 10m — lê apenas os pixels da área de interesse sem baixar cenas inteiras de gigabytes) acoplado a **refino soberano de 2 metros com o satélite sino-brasileiro CBERS-4A do INPE** e cruzamento imediato com **PRODES/INPE**, entregando para a analista estadual uma fila priorizada de imóveis realmente afetados.

### 4. Potencial de escala *(Peso 1)*
- **Independente de estado e bioma:** já provado nos 3 maiores biomas do CAR (Amazônia, Cerrado e Mata Atlântica), consumindo apenas catálogos STAC abertos (Earth Search + INPE Brazil Data Cube) e WFS oficiais (TerraBrasilis/SEDAM).
- **Escalável por município ou bacia:** como 96,56% da área é filtrada na etapa leve de mudança, o processamento de alta resolução (2m) incide apenas sobre ~3,4% do território, viabilizando atualização sazonal ou anual de **todos os 27 estados** em infraestrutura pública elástica.
- **Plano de Fase 2:** escalar o piloto para municípios inteiros (~100 mil ha+) com FBDS, MGI e órgãos estaduais, adicionando classificação multiclasse (vegetação nativa, hidrografia/APP, uso consolidado pré-2008) e homologação PEC-PCD formal.

### 5. Viabilidade financeira *(Peso 1)*
- **Zero custo de licenciamento ou imagens (R$ 0,00):** utiliza exclusivamente software livre (`Python`, `rasterio`, `pystac-client`, `scikit-learn`, `GDAL`, `MapLibre`) e acervos públicos gratuitos (Sentinel-2 + INPE CBERS-4A 2m + TerraBrasilis).
- **Economia superior a 95% no esforço computacional e humano:** ao poupar **96,56% do território** do remapeamento completo e **79,3% dos imóveis** da revisão manual da analista estadual, reduz drasticamente o custo de contratação de cartografia periódica e elimina *vendor lock-in* com total transferência tecnológica para o Estado.

---

# SUBMISSÃO 3 — DESAFIO 1: *MIR-Concilia*
**Tagline:** *Módulo aberto (Web Component Gov.br) 100% offline-first plugável ao Meu Imóvel Rural (MIR), que traduz notificações com motor determinístico da Lei 12.651 (+59,1 pts Flesch, 100% WCAG 2.2 AA) e resolve sobreposições físicas de divisa entre vizinhos.*  
**Protótipo ao vivo:** `https://car1.contardi.dev`

### 1. Aderência da solução ao desafio *(Peso 2 · 1º critério de desempate)*
**Dor comprovada em dados reais:** Mais de 80% do CAR pertence a pequenos produtores familiares (≤4 módulos fiscais) — na nossa auditoria real, **89,1% no PR** e **97,7% no AC** — e cerca de **600 mil cadastros analisados** aguardam resposta às notificações. Descobrimos o principal motivo real da trava: **54,4% dos imóveis no PR** e **81,8% no AC** possuem **sobreposição crítica ≥5% com vizinhos**. Quando o produtor ("Seu Raimundo") recebe a notificação, esbarra em texto de nível universitário (Flesch 16,3), medo de perder a terra/crédito rural, falta de internet no campo e ausência de ferramenta simples para conciliar a divisa com o vizinho.

**Conformidade absoluta com o Briefing D1 (zero violações de "O que NÃO Queremos"):**
- **Plugável ao ecossistema oficial (zero app paralelo):** construído como **Web Component no Design System Gov.br** projetado para rodar nativamente dentro da plataforma **Meu Imóvel Rural (MIR)** — não cria aplicativo proprietário paralelo.
- **Zero chatbot genérico e zero alucinação jurídica:** substitui LLMs imprevisíveis por um **motor jurídico determinístico auditável da Lei nº 12.651/2012**, explicando exatamente os direitos do pequeno produtor (**Art. 67**: dispensa de recomposição de Reserva Legal consolidada pré-2008; **Art. 61-A**: escadinha reduzida de APP de 5m/8m/15m; **Art. 53**: apoio técnico gratuito).
- **Obrigatórios validados matematicamente:** **Linguagem Simples (Guia Federal)** + **WCAG 2.2 Nível AA e eMAG** + **100% offline-first** (Service Worker + voz `pt-BR` offline + leitura local de `.geojson` no navegador sem enviar dados a terceiros).
- **Sem gamificação superficial:** respeita a seriedade jurídica do cadastro e ataca a raiz operacional: a **conciliação territorial de divisa** entre vizinhos com convite direto pelo WhatsApp e exportação de pacote estruturado para protocolo no MIR.

### 2. Capacidade para o desenvolvimento da solução *(Peso 2 · 2º critério de desempate)*
O protótipo funcional está no ar em `https://car1.contardi.dev` (funciona inclusive ativando o Modo Avião após o primeiro carregamento) com métricas reais auditadas em código reproduzível:
- **Casos reais de sobreposição de pequenos produtores (2 biomas):** *Bandeirantes/PR* (0,45 MF · 8,16 ha · **20,0% de conflito real**) e *Acrelândia/AC* (0,52 MF · 52,34 ha · **20,3% de conflito real**), além de download e validação client-side 100% offline de arquivo `.geojson` real anonimizado.
- **Salto medido em Linguagem Simples (Índice Flesch pt-BR — NILC/USP):** de **16,3 pontos** (27,5 palavras/frase — *Muito Difícil / Universitário*) na notificação técnica típica do SICAR para **75,4 pontos** (10,5 palavras/frase — *Muito Fácil / Ensino Fundamental I*) no *MIR-Concilia* → **+59,1 pontos Flesch e -61,8% palavras por frase**.
- **Auditoria automatizada WCAG 2.2 AA + eMAG:** **100,0% de aprovação** (**10/10** critérios estruturais + **8/8** pares de contraste W3C ≥ 4,5:1, barra de Alto Contraste, aumento de fonte `A+`/`A-` e narração offline em voz alta `pt-BR`).
- **Simulador interativo de conciliação de divisa:** reduz visualmente o conflito real de 20% até 0%, prepara o convite de conciliação no WhatsApp do vizinho, salva rascunho offline em `localStorage` e exporta o pacote validado para o MIR.

### 3. Criatividade e inovação da solução *(Peso 1 · 3º critério de desempate)*
Enquanto soluções anteriores (como *MeuCAR* e *CAR Vivo* no haCARthon) focaram em traduzir telas ou disparar alertas por WhatsApp, **nenhuma atacou o nó físico que trava 54% a 82% dos pequenos produtores**: a sobreposição de divisa com o vizinho em áreas sem internet. O *MIR-Concilia* inova ao combinar **conciliação colaborativa de divisa offline** + **motor determinístico da Lei 12.651 (risco zero de alucinação)** + **integração nativa ao MIR** como módulo leve de código aberto.

### 4. Potencial de escala *(Peso 1)*
- **Leveza extrema para 6+ milhões de pequenos produtores:** o módulo inteiro pesa poucos kilobytes (HTML/JS/SVG puro sem bibliotecas pesadas), roda em celulares Android de entrada com rede 2G/3G ou totalmente offline e pode ser embarcado tanto no **Meu Imóvel Rural (MIR)** quanto nos balcões de **EMATER, sindicatos rurais e prefeituras**.
- **Escalável para todo o país:** o motor determinístico já cobre todas as faixas de módulos fiscais da Lei 12.651/2012 (≤1 MF, 1–2 MF, 2–4 MF, >4 MF) e todos os biomas brasileiros.
- **Plano de Fase 2:** integrar parser completo de pacotes `.car` (ZIP oficial) offline, testar em campo com produtores, EMATER e sindicatos rurais medindo taxa de conclusão de retificação, e disponibilizar o Web Component aberto para a equipe do MIR/MGI.

### 5. Viabilidade financeira *(Peso 1)*
- **Custo marginal próximo de zero (R$ 0,00 por atendimento):** ao rodar 100% no dispositivo do cidadão (PWA/Web Component estático com motor determinístico e TTS nativo), **não consome APIs pagas de LLM por mensagem nem servidores caros** — eliminando o custo recorrente que inviabiliza chatbots de IA em escala para milhões de produtores.
- **Retorno público e social imediato:** destrava o acesso ao Pronaf e ao crédito rural para agricultores familiares, reduz a dependência de intermediários caros e desafoga os órgãos estaduais de notificações reenviadas com erro.
