# 03 — Plano de Ataque para Ganhar o InovaCAR (Ciclo 1)

> **Horizonte:** 13/12/2026 → **20/01/2027** *(prazo oficial: 22/01/2027 — 2 dias de folga para revisão e contingência)*  
> **Estratégia central:** primeiro construir uma base de conhecimento impecável (uso real dos sistemas + scraping/pesquisa do haCARthon e benchmarks internacionais nos 3 desafios), depois prototipar e medir PoCs reais nos 3 desafios para submeter as soluções de maior pontuação comprovada (Cláusula 4.4 permite até 1 por desafio).

---

## Fase 1 — Pesquisa Profunda, Scraping & Auditoria Real dos Sistemas (14/12 a 18/12)

### 1.1 Coleta Oficial & Live da Enap
- Acompanhar/extrair aprendizados da **live oficial de lançamento/tira-dúvidas (14/12/2026)** e eventuais FAQs publicados na Plataforma Desafios.
- Mapear todas as perguntas exatas e limites do formulário de inscrição (`https://forms.gle/xDTEGron1peBGHxT6`).

### 1.2 Uso Direto e Auditoria Técnica dos Sistemas Atuais (SICAR / CAR / Estaduais)
Testar de verdade, com scripts reproduzíveis e métricas registradas em `pesquisa/auditoria-sistemas/`:
- **SICAR Federal:** `consulta.car.gov.br`, `geoserver.car.gov.br` (WMS/WFS, limites, erros 503/TLS, tempos de resposta), estrutura dos arquivos `.car`, recibos, demonstrativos e dicionários de dados.
- **Portais/APIs Estaduais:** IAT-PR (ArcGIS), SICAR-SP / DataGEO, SIMLAM/MT, SEMAS/PA, CEFIR/BA, IDAF/ES, etc. — mapear diferenças federativas, paginação, taxas de falha e disponibilidade de metadados/datas.
- **Snapshots Históricos Públicos:** verificar acesso real e gratuito à `basedosdados.br_sfb_sicar` (BigQuery free tier / arquivos abertos), dados abertos `dados.gov.br`, boletins SFB e bases auxiliares (INCRA SIGEF, PRODES/DETER INPE, MapBiomas, IBAMA Embargos).
- **Documentação MIR / Dataprev / Conecta:** mapear exatamente o que já existe em produção (*Tô em Dia?*, *Fique em Dia*, *Tô no Mapa*, *Retificação Dinamizada*, APIs Dataprev/Conecta) para não reinventar a roda nem prometer integração inexistente.

### 1.3 Web Scraping & Análise Competitiva — haCARthon (Jun/2026)
Registrar em `pesquisa/hacarthon-2026/`:
- Aprofundar nos **Top 10 + projetos técnicos relevantes** (MeuCAR, CAR Vivo, CARClick, Carlos, CARtrilha, ConectaCAR, DescompliCAR, CAR Atlas, Argos, Tupã, Gabarito, GeoHub Brasil) lendo repositórios públicos no GitHub, sites, posts públicos e padrões do que a banca premiou (notas 9,00–9,63).
- Identificar **espaços em branco** que ninguém resolveu bem no haCARthon e que apareceram de forma explícita no Briefing do InovaCAR Ciclo 1.

### 1.4 Benchmarks Internacionais Aplicáveis ao Brasil (por Desafio)
Registrar em `pesquisa/benchmarks-internacionais/`:
- **Desafio 1 (Produtor / UX Rural / Conciliação):** India *AgriStack* / *Digital Public Infrastructure (DPI)*, Estônia *e-PRIA*, Reino Unido *Rural Land Changes (RLE1)*, *OpenStreetMap / Field Papers / CoMapeo / ODK* (coleta e conciliação offline-first em campo).
- **Desafio 2 (Geotecnologia / Bases de Referência):** *ESA WorldCover*, *Google Dynamic World*, *Microsoft Planetary Computer* + **STAC**, *Sentinel-2 / CBERS-4A / NICFI PlanetScope*, modelos open-source de segmentação/super-resolução (*Prithvi-EO*, *Clay Foundation Model*, *SATLAS*, *TorchGeo*) + auditoria cartográfica **PEC-PCD / ET-CQDG**.
- **Desafio 3 (Dados Abertos / Alta Performance / Interoperabilidade):** Nova Zelândia *LINZ Changeset API*, Holanda *PDOK / Kadaster OGC API Features*, Espanha *SIGPAC*, *Overture Maps / Source Cooperative*, stack **Cloud-Native Geospatial** (**GeoParquet + DuckDB Spatial + PMTiles + H3/S2 + OGC API Features**) e requisitos reais do mercado financeiro (Resoluções CMN/MCR e EUDR).

---

## Fase 2 — Síntese & Decisão de Portfólio nos 3 Desafios (19/12 a 21/12)

Para cada desafio (D1, D2, D3), produzir uma ficha padronizada avaliando:
1. **Filtro Eliminatório:** passa 100% no Edital e evita todas as proibições ("O que NÃO Queremos")?
2. **Aderência (Peso 2):** resolve diretamente a dor da persona oficial (Seu Raimundo / Luana / Fernando) com métricas verificáveis?
3. **Capacidade & Prova (Peso 2):** conseguimos demonstrar funcionando com **dados públicos reais** até 08/01?
4. **Diferenciação vs haCARthon & Mercado:** por que a banca vê salto qualitativo real?
5. **Escala & Viabilidade Financeira (Pesos 1+1):** código aberto, custo público enxuto, sem *vendor lock-in*.

**Saída da Fase 2:** 1 tese escolhida por desafio (D1, D2 e D3) com especificação enxuta de PoC + benchmark justo a ser medido.

---

## Fase 3 — Sprint de PoCs com Dados Reais e Benchmarks (22/12 a 08/01)

- **Semana 1 (22/12 a 28/12):** PoC do **Desafio 3** (dados públicos já acessíveis, maior rapidez de prova + medição real de redução de bytes/latência/qualidade) + pipeline de dados do **Desafio 2** (amostra real Sentinel-2/NICFI + validação PEC-PCD/acurácia).
- **Semana 2 (29/12 a 04/01):** Finalização das PoCs do **Desafio 2** e **Desafio 1** (componente open-source offline-first + WCAG 2.2 AA + Linguagem Simples focado no gargalo específico descoberto na Fase 1).
- **Gate de Qualidade (05/01 a 08/01):**
  - Rodar benchmarks reproduzíveis e auditorias (ex.: Lighthouse acessibilidade para D1, matriz de confusão/PEC-PCD para D2, bytes/latência/paridade para D3).
  - **Regra de corte:** só avançam para submissão as soluções que entregarem **evidência irrefutável funcionando**. Melhor 2 propostas nota 5/5 do que 3 medianas — e se todas as 3 estiverem impecáveis, submetemos as 3 (Cláusula 4.4).

---

## Fase 4 — Empacotamento, Vídeos e Submissão (09/01 a 20/01)

- **09/01 a 13/01:** limpeza dos repositórios open-source (licença aberta, `README`, `docker-compose` / reprodução em 1 comando, zero dados pessoais/segredos — Cláusula 13.4) e redação calibrada das respostas do formulário.
- **14/01 a 18/01:** roteiro, gravação e edição dos 2 vídeos `.mp4` por solução submetida:
  - **Vídeo Protótipo (≤2m50s):** entrada real → operação real ao vivo → saída/exportação → benchmark medido e arquitetura aberta.
  - **Vídeo Pitch (≤2m50s):** dor em números oficiais → solução e diferenciação → prova técnica → escala e custo público → plano para Fase 2.
- **19/01 a 20/01:** checklist jurídico/edital completo e submissão na Plataforma Desafios com **48h de folga** antes de 22/01/2027.
