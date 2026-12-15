# Desafio 3 — Arquitetura de dados, precedentes internacionais e camadas de acesso com IA

Lente: arquitetura de dados + precedentes + IA. Fontes: apenas o brief neutro + web (consulta em dez/2026). Onde o número é estimativa minha, está marcado **[est.]**. Dois WebFetch falharam (erro de modelo no proxy), então os números de volume do PDOK e o texto da Agência Gov não foram lidos na íntegra; só os resumos da busca.

---

## 1. Precedentes e tecnologia (com números)

### 1.1 Formatos cloud-native: o servidor deixa de calcular
- **GeoParquet 1.1** (jun/2024): coluna `bbox` (struct xmin/ymin/xmax/ymax) vira estatística min/max de row group, permitindo pular dados sem índice espacial, desde que o arquivo seja ordenado espacialmente. Custo: 4 doubles por linha (no Overture, ~25 GB de bbox no dataset de edificações). GeoParquet 2.0 usa o tipo nativo `GEOMETRY` do Parquet com estatísticas embutidas. [spec](https://github.com/opengeospatial/geoparquet/blob/main/format-specs/distributing-geoparquet.md) · [CNG](https://cloudnativegeo.org/blog/2024/03/coming-soon-geoparquet-1.1/)
- **Overture Maps** (modelo de distribuição de referência): ~2,3 bi de edificações, ~512 arquivos / ~277 GB em GeoParquet 1.1, zstd, ordenado por geohash, row groups de ~150 mil linhas, índice STAC (`collections.parquet`). Medição para consulta de uma bbox pequena em Boston (891 linhas de 2,3 bi): DuckDB 0.9 sem pushdown 63,4 GB / 6.660 s; DuckDB 0.10 com filtro de row group 1,1 GB / 142,6 s; com particionamento espacial do Overture 88,9 MiB / 34,75 s (681x menos dados, 191x menos tempo). Usar o índice STAC para escolher arquivos derrubou um count de 62,5 s para 4,1 s. [TechnicalGIS](https://www.technicalgis.com/tutorials/geoparquet-duckdb-overture-maps/) · [DuckDB/Overture](https://docs.overturemaps.org/getting-data/duckdb/)
- **Cadastro em Parquet com poda de row group** (DuckDB PR #22076, 2,5 mi de parcelas de Massachusetts, 524 MB, 26 row groups): lookup por ponto lê 1 de 26 row groups, ~46 ms vs ~3.100 ms (67x). Ressalva: só funciona com arquivo ordenado (Hilbert) e foi benchmark nativo, não Wasm. [PR](https://github.com/duckdb/duckdb/pull/22076)
- **Armadilha medida** (cadastro suíço, GeoParquet 1.0 sem estatística de geometria): ponto-em-polígono em arquivo remoto de 64 MB baixou o arquivo inteiro (~7 s); com 18 row groups caiu a ~0,9 s; WFS GetFeatureInfo ~200 ms. Lição: layout (ordenação, row groups) é o produto. [blog.interlis.guru](https://blog.interlis.guru/2023/12/30/statuscode-206-duckdbundparquet/)
- **DuckDB-Wasm** (consulta no navegador por HTTP range): leitura serial com readahead crescente. Relato de arquivo de 500 MB onde a query puxou <30 MB mas levou >1 min por muitas range requests sequenciais ([issue #381](https://github.com/duckdb/duckdb-wasm/issues/381)). Em 85 mil setores censitários, 33 s sem particionar vs 5,4 s com partição híbrida UF+H3 ([UCSC](https://medium.com/center-for-coastal-climate-resilience-visualizatio/optimal-geoparquet-partitioning-strategy-33331874ef6c)). Conclusão: particionar por UF + H3 e manter um índice de atributos pequeno e separado dos polígonos.
- **PMTiles** (mapa sem servidor de tiles): planeta ~110–140 GB; calculadora Protomaps para 10 mi de tiles/mês, 1 TB de egress: ~US$11,45/mês (Cloudflare R2+Worker), ~US$107–120 (AWS CloudFront+S3), vs Mapbox ~US$2.175. Custo de armazenar o planeta no S3 ~US$2,5/mês; custo cresce com egress/requests, não com tamanho do arquivo. [Protomaps](https://docs.protomaps.com/deploy/cost/) · [Lat×Long](https://latlong.blog/2023/11/estimating-the-cost-of-hosting-a-global-pmtiles-dataset.html) · [NPR](https://blog.apps.npr.org/2024/11/26/slippy-maps.html)
- **Source Cooperative** (Radiant Earth): >5 PB, 330+ produtos, ~700 TB e ~500 mi requests/mês, acesso anônimo com range requests (HTTP 206), suporta COG/Zarr/GeoParquet/PMTiles/FlatGeobuf. Ainda beta, preço pós-beta não anunciado, portanto não depender dele; copiar o modelo ("direito de replicar", publicação como utilidade). [docs](https://docs.source.coop/what-is-source) · [proxy](https://docs.source.coop/data-proxy)
- **Iceberg v3** (tipos `geometry`/`geography`, limites de bbox no manifesto, deletion vectors; Iceberg 1.12 com leitura/escrita só em Spark 4.1, sem predicados espaciais ainda; exemplo Sedona: filtro espacial 4 s vs 45 s em GeoParquet). Útil para snapshots/time travel e MERGE incremental, ainda imaturo para servir o público; usar só como camada interna opcional. [Iceberg 1.12](https://iceberg.apache.org/blog/apache-iceberg-1.12.0-release/) · [Sedona](https://sedona.apache.org/latest/blog/2025/10/21/managing-spatial-tables-in-data-lakehouses-with-iceberg/)

### 1.2 Feeds de mudança e APIs de cadastros nacionais
- **LINZ (Nova Zelândia)**: Changeset API sobre WFS: `layer-XXXX-changeset` + `viewparams=from:..;to:..` devolve só INSERT/UPDATE/DELETE entre duas revisões (uma linha por feição, estado final); fluxo oficial = cópia completa inicial + changesets semanais; dá para combinar com `cql_filter`/bbox. Não informa qual atributo mudou. Este é o modelo exato para "fim do download completo". [LINZ](https://www.linz.govt.nz/guidance/data-service/linz-data-service-guide/changesets/changeset-api)
- **Finlândia (NLS)**: GeoPackage nacional (topográfico ~52 GB), mapa cadastral atualizado diariamente em GPKG/GeoJSON; **Atom feed** de "arquivos alterados desde X" (máx. 1.000 por resposta, com chave gratuita); OGC API Processes para recorte por bbox/polígono. Achado útil: baixar a camada cadastral inteira via OGC API Features é ruim (página padrão de 10, downloads incompletos); o próprio fórum recomenda o serviço de arquivos. Lição: OGC API Features serve consulta granular; carga em massa exige arquivo + delta. [NLS feed](https://www.maanmittauslaitos.fi/en/e-services/open-data-file-download-service/open-data-file-updating-service-interface) · [StackExchange](https://gis.stackexchange.com/questions/467561/how-to-download-complete-dataset-through-oapif-using-ogr2ogr)
- **PDOK / Kadaster (Países Baixos)**: BRK Kadastrale Kaart migrado para OGC API Features/Tiles, gratuito e sem chave; relatórios trimestrais de hits publicados (não consegui ler os números). [PDOK OGC API](https://www.pdok.nl/ogcapi) · [Kadastrale Kaart](https://api.pdok.nl/kadaster/brk-kadastrale-kaart/ogc/v1). Dinamarca (Dataforsyningen): sem fonte confirmada nesta busca.
- **Whisp (FAO/Open Foris, EUDR)**: API `POST /api/submit/geojson` (limites: 30 req/min, 2 análises concorrentes, 500 geometrias síncronas / 10.000 assíncronas, 10 MB, 100.000 ha/polígono; resultados apagados em ~10 min); usa Earth Engine a 10 m; v2.0 (jun/2026) em FastAPI+Celery+Redis+Postgres no GKE. Sem integração direta com o CAR encontrada. Lacuna: quem manda polígono do CAR ao Whisp hoje precisa antes obter o polígono do SICAR (o gargalo do Fernando). [Whisp](https://www.openforis.org/whisp/) · [repo app](https://github.com/forestdatapartnership/whisp-app/)

### 1.3 O estado real do SICAR (restrições para a arquitetura)
- Download em massa: `consulta.car.gov.br/geoservices` por região/UF/município/tema, GPKG/CSV/KML (segundo [Forest-GIS](https://forest-gis.com/baixe-dados-do-car-por-estado/); fluxo antigo com captcha ainda descrito em [ilovegis](https://ilovegis.com.br/guias/como-baixar-shapefile-do-car); conferir qual está no ar).
- **WFS do GeoServer do SFB**: 27 camadas `sicar:sicar_imoveis_<uf>`, só perímetros (sem APP/RL), anônimo, **218.105 feições só em MT** (teste ago/2026), TLS legado e instável. [camposcope](https://github.com/leandromet/camposcope/blob/main/doc/05-sicar-geoserver.md)
- **Conecta gov.br** tem 4 APIs SICAR (Imóvel, CPF/CNPJ, Demonstrativo, Tema), **todas por `codigoImovel`/CPF, uma por vez**, público-alvo órgãos públicos aderentes, OAuth2 via Serpro. Ou seja: não há listagem, filtro nem lote. É exatamente o espaço vazio que o desafio pede (filtros pré-download). [Catálogo](https://www.gov.br/conecta/catalogo/apis/sicar-imovel) · [Demonstrativo](https://www.gov.br/conecta/catalogo/apis/api-sicar-demonstrativo)
- **LGPD**: controvérsia jurídica aberta. Data Privacy Brasil e Observatório do Código Florestal defendem publicar nome/CPF com base no art. 29 da Lei 12.651 e LGPD art. 7º II/III/IX, com CPF mascarado no padrão CGU (oculta 3 primeiros e 2 últimos dígitos) como paliativo; IN MMA 3/2014 art. 4º trata como "sigilo fiscal", criticado; negativas de LAI confirmadas pela CGU em 2021; parecer PGE-SP 16/2019 aponta restrição. Implicação de design: **a arquitetura precisa ser agnóstica à decisão jurídica**, com camadas de política configuráveis. [DPBR](https://www.dataprivacybr.org/wp-content/uploads/2023/06/Relatorio-Politicas-ambientais-transparencia-publica-e-protecao-de-dados-Nova-Versao.pdf) · [Nota Técnica OCF](https://observatorioflorestal.org.br/wp-content/uploads/2023/10/NotaTecnica_MedidasAprimoramentoCAR.pdf) · [JusRural](https://jusrural.com.br/artigos/car-dado-pessoal-lgpd-transparencia-sicar-para-cpf-gta/)

### 1.4 Privacidade e mineração de processos
- Parcelas cadastrais florestais (Baden-Württemberg, 2.147 parcelas, DATA 2026): DP em grade H3 res. 8, ε=1 reduziu 51% do volume com RMSE de contagem 1,19 e foi o único método resistente a reidentificação por satélite/forma; k-anonimato por DBSCAN (k=5) deixou parcelas rurais isoladas expostas ("patchwork"); geomascaramento "donut" deslocou 5,2 km em média (até 18,3 km); ruído por vértice distorceu área em até 118%. Grade pública fixa não consome orçamento de privacidade (composição paralela); suprimir células em vez de sinalizar. [paper](https://www.scitepress.org/Papers/2026/152152/152152.pdf) · [spatial-privacy.org](https://www.spatial-privacy-engineering.org/differential-privacy-for-geospatial-data/differentially-private-spatial-aggregation/)
- Process mining em administração pública: precedentes de licenças ambientais/construção (BPI Challenge 2015, 5 municípios holandeses, gargalo no passo de objeções; município albanês com ~366 mil casos / 620 mil eventos em PM4Py, gargalos por tempo de espera). Nenhum caso encontrado em cadastro ambiental, então o ineditismo é real. [PM4Py Albânia](https://doi.org/10.37745/ejcsit.2013/vol13n51119137) · [BPIC 2015](https://ais.win.tue.nl/bpi/2015/bpic2015_paper_5.pdf)
- MCP/IA para dados abertos: já existem servidores MCP para dados públicos/DuckDB (ex.: [mcp-data-server](https://github.com/boettiger-lab/mcp-data-server/blob/main/README.md), [geo-mcp-servers](https://github.com/sparkgeo/geo-mcp-servers/blob/main/README.md), [publicdata.au/agents](https://publicdata.au/agents/), [Overture llms-full.txt](https://docs.overturemaps.org/llms-full.txt)). Não encontrei MCP oficial de um cadastro fundiário governamental com política LGPD embutida.

---

## 2. Cinco ideias, ranqueadas

Critérios: Aderência (x2), Capacidade (x2), Criatividade (x1), Escala (x1), Viabilidade financeira (x1). Notas 1–5 por mim; probabilidade de vitória relativa.

| # | Ideia | Ader. | Cap. | Criat. | Escala | Fin. | Ponderado (máx 35) |
|---|---|---|---|---|---|---|---|
| 1 | CAR Lakehouse Estático + CAR-Diff | 5 | 4 | 4 | 5 | 5 | 32 |
| 2 | Raio-X do Gargalo (process mining SICAR) | 5 | 4 | 5 | 4 | 5 | 32 |
| 3 | Central de Conhecimento MCP/NL-to-Filtro com dicionário semântico vivo | 4 | 4 | 4 | 4 | 4 | 28 |
| 4 | Cofre LGPD: política como código + camada pública com DP | 4 | 3 | 5 | 4 | 5 | 28 |
| 5 | CAR Node: kit de publicação federada por UF + selo de qualidade | 4 | 3 | 4 | 5 | 4 | 26 |

Recomendação de pacote: **1 como espinha dorsal, 2 e 3 como módulos visíveis, 4 como camada de política embutida** (uma proposta única e coerente vence mais do que cinco soltas). A 5 vira fase de escala no roadmap.

---

### Ideia 1 — CAR Lakehouse Estático + CAR-Diff ("o SICAR deixa de ser servidor de download")

**Tese.** O custo do SICAR hoje é computar a cada requisição. Inverter: um job noturno único materializa a base em GeoParquet 1.1 (ordenado por Hilbert/H3, particionado UF/município, bbox covering, zstd) + PMTiles + um **índice de atributos separado e pequeno** (um Parquet de poucos GB com 1 linha por imóvel: status, data de análise, UF/município, módulos fiscais, área a recompor/passivo, sobreposições, score de qualidade) + um **manifesto de revisões estilo LINZ** (`/changes?from=&to=` como arquivos estáticos por dia: IDs inseridos/alterados/excluídos + ponteiro para o row group). Tudo servido por objeto estático/CDN com range requests. Filtros avançados pré-download ("analisados no último mês", "com área a recompor", município X) rodam **no navegador do pesquisador** via DuckDB-Wasm sobre o índice, mostram contagem e tamanho estimado, e só então geram a lista de range requests/recorte. O servidor do SICAR faz zero trabalho por consulta; o custo marginal por requisição tende a "GET estático". Quem já baixou a base completa só baixa o delta diário. Camada OGC API Features/Tiles (pygeoapi/ldproxy sobre o mesmo Parquet) mantém conformidade e-PING/INDE para clientes SIG que não falam Parquet.

**Por que Dataprev/MGI amam.** Opera o SICAR: o ponto de dor deles é carga e instabilidade (o WFS atual tem TLS legado, 218 mil feições só em MT sem paginação segura). A proposta é pós-processamento a partir de uma réplica ou snapshot, **não toca o banco transacional**; roda como job batch em infraestrutura que já têm; hospedagem em S3-compatível (MinIO/Ceph) interno + CDN gov. Não exige reescrever o SICAR. Compatível com Conecta (as APIs por `codigoImovel` podem ser servidas do mesmo Parquet).

**Demo de 3 min.** (0:00) gráfico: hoje, baixar MT = N GB e várias horas; (0:40) no navegador, filtro "MT, analisados nos últimos 30 dias, com área a recompor > 0" devolve contagem e tamanho em <1 s sem backend; (1:30) "Baixar" gera GPKG só desse recorte com tráfego medido (poucos MB vs GB); (2:00) `car-diff sync` num terminal traz o delta de ontem em segundos e mostra "0 requisições ao SICAR"; (2:30) painel de carga: req/s no servidor transacional antes/depois (teste de carga k6 contra réplica). Usar dado sintético/ público (WFS anônimo em 1–2 UFs) e declarar isso.

**Viabilidade em 5 semanas.** Sem 1: pipeline WFS/GPKG -> GeoParquet com Hilbert + bbox (DuckDB/gpio) para 2–3 UFs reais. Sem 2: índice de atributos + STAC/manifesto de revisões + gerador de changesets (diff por hash de geometria/atributos). Sem 3: front DuckDB-Wasm com filtros + download por range. Sem 4: pygeoapi ou OGC API sobre o Parquet; PMTiles. Sem 5: benchmark (GB transferidos, ms, req/s), vídeos. Risco técnico real: DuckDB-Wasm é serial em range requests; mitigar com índice pequeno (poucos MB-GB), partição UF+H3 e fallback para consulta server-side stateless via DuckDB/`pg_parquet` atrás de cache.

**Custo [est.].** Armazenamento: 5–10 TB a ~US$0,023/GB-mês em nuvem pública = ~US$115–230/mês; on-prem equivalente já existente. Egress é o item que cresce (NPR: ~90% do custo era egress de CDN, ~US$1 por 100 mil tiles); mitigar com CDN gov/RNP ou hospedagem em parceiro de dados abertos, e limite de taxa. Equipe: 2–3 devs, 5 semanas; operação contínua = 1 job batch noturno em máquina única (DuckDB faz conversão sem cluster) **[est.]**.

**Riscos vs "O que NÃO queremos".** Não é normativo nem redesign visual: é reestruturação de formato, otimização de acesso e ganho medido de backend (exatamente o 2º proibido invertido). Risco: parecer "só um bucket". Defesa: mostrar o benchmark e o changeset. Risco: dados de proprietário; aplicar Ideia 4. Risco: consistência com a base viva (snapshot D-1); declarar defasagem e expor `revisao_timestamp`.

---

### Ideia 2 — Raio-X do Gargalo (process mining sobre os estados do SICAR)

**Tese.** O brief pede "dashboard gerencial em linha do tempo de gargalos (MGI/SFB)". Em vez de contadores, tratar cada imóvel como um **caso** e cada mudança de estado (inscrito -> em análise -> notificado -> aguardando atendimento -> retificado -> reanalisado -> regular) como **evento**; minerar com PM4Py/DuckDB: mapa de processo com tempo de espera por transição, filas por UF/analista/órgão, retrabalho (loops notificação-retificação), curvas de sobrevivência (probabilidade de sair de "aguardando atendimento" em N dias), previsão de tempo até análise por UF/tipo de imóvel e simulação "e se" (+X analistas em MG). Os ~600 mil cadastros analisados aguardando atendimento do brief são o alvo concreto. Saída publicada também como dados abertos (agregados por município/mês), alimentando a linha do tempo.

**Por que MGI/SFB amam.** É a única entrega que o gestor usa na segunda de manhã; transforma o gargalo "anedótico" em fila medida e priorizada, e cabe a eles decidir onde alocar esforço. Dataprev já guarda o log de mudanças de status (verificar), então o conector é uma query.

**Demo de 3 min.** Mapa de processo animado (Sankey de estados) com cor por tempo de espera; clique em "aguardando atendimento" mostra mediana/p90 por UF; barra deslizante no tempo mostra o gargalo migrando; botão de simulação mostra impacto de +N analistas; exportação para Parquet público. Dado: log **sintético calibrado** com os números públicos do brief (8 mi imóveis, ~600 mil aguardando), rotulado como sintético, e schema de log documentado para a Dataprev plugar o real.

**5 semanas.** Sem 1: modelo de eventos + gerador sintético + extrator SQL. Sem 2: métricas (tempos de espera, retrabalho, sobrevivência Kaplan-Meier). Sem 3: dashboard (DuckDB-Wasm + gráficos, WCAG). Sem 4: previsão/simulação simples. Sem 5: vídeo. Viável sem acesso a dado real porque o produto é o pipeline.

**Custo [est.].** Quase zero de infra (estático + job batch); equipe 2 pessoas.

**Riscos.** Principal: sem dado real, a banca pode achar "demo de brinquedo"; mitigar com dados reais públicos (datas de inscrição/situação do WFS/Conecta: `dataCriacaoRegistro`, `dataAtualizacaoRegistro`, `statusImovel`) como prova de conceito parcial. Evitar dashboard bonito sem backend: enfatizar o pipeline de eventos e o formato aberto. Não há precedente de PM em cadastro ambiental, o que ajuda em criatividade.

---

### Ideia 3 — Central de Conhecimento MCP: dicionário semântico vivo + NL-para-filtro seguro

**Tese.** "Dicionários insatisfatórios" é queixa explícita. (a) Gerar o **dicionário de dados como código** (YAML/Frictionless Data Package versionado) a partir do esquema, enriquecido com semântica, domínios de valores, unidades, origem legal (art. da lei/IN) e exemplos, e publicado junto de cada release do Parquet; (b) um **servidor MCP** que expõe ao Claude/ChatGPT/qualquer agente as ferramentas `buscar_dicionario`, `estimar_filtro`, `contar`, `gerar_download` sobre o Lakehouse da Ideia 1; (c) NL-para-filtro **não** NL-para-SQL livre: o LLM emite um filtro em DSL restrito validado contra o dicionário (evita injeção, consultas caras e vazamento), com estimativa de custo antes de executar; (d) RAG sobre Lei 12.651, IN/Portarias, manuais, citando a fonte (Central de Conhecimento). Integra ao SICAR/MIR: roda sobre o mesmo catálogo e respeita a política da Ideia 4. Não é o "chatbot genérico desacoplado" (esse proibido é do D1): aqui é interface fina sobre API real.

**Por que MGI/Dataprev amam.** Reduz chamados de suporte e erro de interpretação (ex.: o que é "área consolidada", "status AT/PE/CA/RE") e dá uma API legível por máquina, algo que o dicionário em PDF não dá. Zero lock-in: modelo plugável (local ou proxy do governo).

**Demo.** Fernando digita "imóveis de até 4 módulos em MT, analisados mês passado, com passivo de RL" -> o agente mostra o filtro compilado, a contagem, o tamanho e a definição de cada termo com citação legal -> baixa. Segunda cena: pergunta de política ("posso ver o CPF?") -> a resposta vem da camada de política com base legal citada.

**5 semanas.** Sem 1: dicionário em YAML + gerador. Sem 2: MCP server (Python) sobre DuckDB. Sem 3: DSL + validador + estimativa. Sem 4: RAG sobre ~20 documentos legais. Sem 5: avaliação com conjunto de 50 perguntas e acurácia medida, vídeo.

**Custo [est.].** Inferência por pergunta é centavos; dá para limitar com modelo pequeno + cache; opção on-prem com modelo aberto. Risco de custo recorrente: apresentar como opcional/desligável, com o dicionário em si sendo o valor permanente.

**Riscos.** Alucinação (mitigação: o LLM só escolhe entre filtros validados; respostas legais sempre com citação); parecer de "chatbot": posicionar como **camada de acesso por MCP/API**, medir acurácia; dependência de provedor (mitigar com modelo local).

---

### Ideia 4 — Cofre LGPD: política como código + camada pública com privacidade diferencial

**Tese.** Dado o impasse jurídico (nome/CPF: aberto vs sigilo), entregar uma **tecnologia que permite ao governo escolher e mudar a política sem reescrever o sistema**: camadas de acesso (público anônimo / pesquisador identificado gov.br nível prata / fiscal e órgão ouro) definidas em política como código (OPA/Rego ou tabela YAML), mascaramento padrão CGU do CPF, geração automática de **produto público agregado** em H3 res. 8 com DP (ε≈1) e supressão de células (resultado do paper de Baden-Württemberg), e **trilha de auditoria** de quem baixou o quê (finalidade declarada). Gera também campos derivados "seguros" (ex.: porte do imóvel, sem nome) que atendem o mercado e o EUDR sem expor pessoa.

**Por que amam.** Hoje o SICAR enfrenta LAI negadas e pareceres divergentes; um motor que torna a decisão jurídica um parâmetro é argumento forte para o DPO/ANPD e tira o risco de publicação. Dataprev ganha logs prontos.

**Demo.** Mesmo pedido em três perfis: anônimo recebe agregado H3 com ruído e CPF oculto; pesquisador recebe geometria sem identificação; órgão recebe CPF completo com log. Gráfico de utilidade vs privacidade (erro de contagem vs ε) e teste de reidentificação (tentativa de casar parcela por forma/área e falhar).

**5 semanas.** Sem 1: modelo de dados de campos sensíveis. Sem 2: OPA/policy engine + mascaramento. Sem 3: agregação DP/H3 em DuckDB. Sem 4: auditoria + integração gov.br login (sandbox). Sem 5: avaliação de reidentificação, vídeo. Risco: integração gov.br real pode não estar disponível no prazo; usar OIDC genérico com adaptador.

**Custo [est.].** Baixo; OPA é open source; compute do agregado é batch.

**Riscos.** Parecer "normativo": mitigar mostrando código funcional e testes de reidentificação. Rural esparso quebra k-anonimato simples (o paper mostra o efeito "patchwork"), por isso DP em grade fixa + supressão. Não é tema isolado, melhor como módulo.

---

### Ideia 5 — CAR Node: kit de publicação federada por UF + selo de qualidade

**Tese.** Cada estado (IEF-MG, Ibram-DF, INEA-RJ) já retifica e analisa e hoje depende do download central. Um **contêiner único** ("CAR Node") que cada órgão roda sobre seu próprio dado e publica GeoParquet + STAC + manifesto de revisões em seu bucket; um **catálogo STAC nacional** federa os nós (como o índice do Overture). Cada release inclui colunas de **qualidade computadas por regra**: sobreposição entre imóveis, área declarada vs calculada, geometria inválida, outliers de área/módulo fiscal e **clusters** (DBSCAN/HDBSCAN em atributos e H3) para detectar duplicidade e padrões suspeitos, rotulados como "indício", não julgamento.

**Por que amam.** Descentraliza a carga (cada UF serve seu dado) e atende a expectativa de classificação/qualificação/clusterização automática do brief. Os órgãos estaduais da banca veem ganho próprio.

**5 semanas / demo.** Rodar o Node em 2–3 UFs com dado público; catálogo federado listando-as; painel de qualidade. Risco: adesão dos estados fora do controle do proponente e qualidade de dado real; escopo grande para 5 semanas, por isso fica como roadmap/fase 2 da proposta principal.

**Custo [est.].** Baixo por UF (um job + bucket); custo recorrente fica com cada órgão, o que pode ser lido como ônus.

**Riscos.** Semântica de "qualidade" pode gerar atrito jurídico se parecer sanção; manter como indicador e documentar regras. Proibido "sobreposição/retrabalho" é do D2, mas vale cuidado para não duplicar análises estaduais.

---

## 3. Notas rápidas para a submissão
- Evidência quantitativa é o diferencial: repetir no protótipo as métricas do tipo "GB transferidos / ms / req/s no servidor" (os precedentes acima dão a régua: 681x menos dados, 67x menos tempo com poda de row group).
- Declarar explicitamente dado sintético vs público; o WFS anônimo do SFB (27 UFs, só perímetros) é fonte legítima para a prova de conceito.
- Alinhar vocabulário: e-PING (formatos abertos, OGC), INDE (OGC API), Conecta (manter as 4 APIs atuais e servir o lote/filtro por fora), CAR como Bem Público Digital (licença aberta, ex. Apache-2.0/MIT, documentação em português).
- Lacunas a verificar antes de afirmar em público: formato exato do download atual do SICAR, existência de log de transição de estados na Dataprev, números de volume do PDOK, política de preço da Source Cooperative.
