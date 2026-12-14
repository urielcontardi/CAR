# 08 — Pitches Prontos para Gravar (< 3 min) & Plano de Escala Profunda

> **Regra de tempo (Cláusula 6.3):** máximo rigoroso de **3m00s**. Cada script falado abaixo tem **~360–380 palavras** (~2m40s a 2m48s em fala natural firme — deixando 12–20 segundos de margem de segurança).

---

## PARTE 1 — PITCHES PRONTOS PARA FALAR (PALAVRA POR PALAVRA)

### Pitch A — Desafio 3: *OpenCAR Engine* (~2m45s · 375 palavras)

> **[0:00–0:25 · A DOR PROVADA]**  
> "O Cadastro Ambiental Rural é uma das maiores bases ambientais do mundo — mais de 8 milhões de imóveis. E com o aperto das resoluções do Banco Central para o crédito rural, bancos, cooperativas, fiscais e pesquisadores precisam consultar o CAR todos os dias.  
> Mas olha o que descobrimos testando os sistemas oficiais ao vivo: o GeoServer federal do SICAR derrubou nossa conexão em 40 milissegundos. De 12 portais estaduais que sondamos nas 5 regiões, 7 falharam ou exigem protocolos incompatíveis — e quem precisa filtrar 50 fazendas acaba obrigado a baixar arquivos gigantes do estado inteiro, sobrecarregando o sistema público."
>
> **[0:25–1:00 · A SOLUÇÃO — SEM JARGÃO]**  
> "É por isso que criamos o **OpenCAR Engine**, um barramento 100% em código aberto no padrão que já funciona na Holanda e na Nova Zelândia — com um diferencial único para o Brasil: o **Semáforo Instantâneo de Crédito Rural (CMN)**.  
> Em vez de baixar centenas de megabytes de 5 órgãos separados e cruzar na mão, o banco, fiscal ou pesquisador faz **uma única consulta padronizada OGC** e recebe em milissegundos os imóveis já cruzados contra **Embargos do IBAMA**, **Desmatamento PRODES do INPE** e **Terras Indígenas da FUNAI** — sem expor nenhum dado pessoal, 100% LGPD, com módulo **CAR Delta** e painel de gargalos para o MGI e o SFB."
>
> **[1:00–1:50 · PROVAS REAIS MEDIDAS HOJE]**  
> "Isso não é slide — já está no ar em `car-d3.contardi.dev` rodando sobre **16.457 imóveis reais em 9 estados, cobrindo todas as 5 regiões e 4 biomas do Brasil**, compactados em apenas **6,65 megabytes**.  
> Cruzamos esses 16.457 imóveis contra **3.500 Embargos do IBAMA, 3.012 polígonos do PRODES e 107 Terras Indígenas da FUNAI** e encontramos ao vivo **355 imóveis com impedimento real de crédito** — 275 embargos, 80 desmatamentos PRODES e 20 em Terras Indígenas.  
> E nos benchmarks reproduzíveis com 100% de paridade:  
> - Economizamos de **78,7% a 99,98% de banda** com respostas em milissegundos;  
> - Sob **50 usuários simultâneos**, mantivemos **100% de sucesso (zero erros) em 1,05 segundo**, cortando o tráfego de **218 para 8,6 megabytes** — **96,1% menos carga**."
>
> **[1:50–2:25 · ESCALA & VIABILIDADE PÚBLICA]**  
> "Como o núcleo é 100% código aberto, interoperável com QGIS e sistemas bancários via padrão OGC, e armazena dados em formato colunar compactado que reduz em 70% o tamanho em disco, o custo de operação para o setor público é mínimo — sem nenhuma licença proprietária e sem *vendor lock-in*."
>
> **[2:25–2:45 · FECHAMENTO & FASE 2]**  
> "Na Fase 2 de aceleração, queremos expandir o barramento para as 27 UFs junto ao MGI, SFB e Dataprev, acoplar checagem automática de crédito rural e consolidar o CAR como um verdadeiro Bem Público Digital de alta performance. Muito obrigado."

---

### Pitch B — Desafio 2: *RefCAR-EO* (~2m45s · 365 palavras)

> **[0:00–0:25 · A DOR REAL DA ANALISTA ESTADUAL]**  
> "A Análise Dinamizada do SICAR já consegue cruzar milhares de imóveis por dia. Então por que milhões de cadastros continuam travados nos estados?  
> Porque as bases cartográficas de referência — vegetação nativa, hidrografia e uso consolidado — levam mais de 2 anos e custam milhões de reais para atualizar. Quando o mapa está velho, o robô gera falsos positivos e joga uma montanha de revisões manuais no colo da analista estadual."
>
> **[0:25–1:05 · A SOLUÇÃO — *CHANGE-FIRST* + SOBERANIA BRASILEIRA]**  
> "O **RefCAR-EO** quebra esse ciclo de dois anos com uma virada simples: em vez de remapear um estado inteiro do zero toda vez, nosso pipeline 100% aberto e gratuito detecta automaticamente **apenas onde o território realmente mudou** e concentra o processamento só nessas áreas.  
> Ele combina imagens gratuitas do Sentinel-2 com remoção automática de nuvens e as cenas brasileiras de **2 metros de resolução do CBERS-4A no Brazil Data Cube do INPE** — atingindo o padrão cartográfico **PEC-PCD Classe A** na escala da Análise Dinamizada, com **zero reais de licença** e zero dependência de software proprietário."
>
> **[1:05–1:55 · PROVAS REAIS EM 3 BIOMAS + FILA DA ANALISTA LUANA]**  
> "Já executamos o RefCAR-EO ao vivo em `car-d2.contardi.dev` sobre **27.183 hectares reais em 3 biomas** — Amazônia (RO), Cerrado (MT) e Mata Atlântica (PR).  
> Em todos os 3 biomas:  
> - Geramos mosaicos **100% livres de nuvens** e confirmamos **5 cenas gratuitas de 2 metros do CBERS-4A do INPE** em cada região;  
> - Provamos que **96,56% do território não precisa ser remapeado** — e ao auditar **29 imóveis aprovados reais da SEDAM em Rondônia** contra base antiga, PRODES e Sentinel-2, **poupamos 79,3% dos imóveis da fila manual da analista**, priorizando apenas 6 com base defasada — inclusive um imóvel com **0,95 hectare de supressão nova ainda fora do PRODES**.  
> Na validação científica rigorosa com holdout espacial, alcançamos **97,17% de acurácia global**."
>
> **[1:55–2:45 · ESCALA, CUSTO ZERO & FASE 2]**  
> "Sem licença comercial, 100% auditável e pronto para integrar PRODES e DETER, o RefCAR-EO devolve velocidade e segurança jurídica aos órgãos estaduais. Na Fase 2, queremos escalar para municípios inteiros com a FBDS, o MGI e as equipes estaduais. Obrigado."

---

### Pitch C — Desafio 1: *MIR-Concilia* (~2m40s · 350 palavras)

> **[0:00–0:25 · A DOR REAL DO PEQUENO PRODUTOR]**  
> "Mais de 80% do CAR pertence a pequenos agricultores familiares de até 4 módulos fiscais — e cerca de 600 mil cadastros já analisados estão parados sem resposta.  
> Na nossa auditoria real de **16.457 imóveis em 9 estados nas 5 regiões**, descobrimos o tamanho exato dessa trava: **54% dos imóveis no Paraná e 82% no Acre têm sobreposição crítica de divisa com vizinhos**. E quando a notificação chega, ela vem em juridiquês de nível universitário, sem funcionar offline na roça."
>
> **[0:25–1:05 · A SOLUÇÃO DENTRO DO MIR — SEM APP PARALELO E SEM CHATBOT GENÉRICO]**  
> "Por isso não criamos mais um chatbot solto nem um aplicativo paralelo. Criamos o **MIR-Concilia** (ao vivo em `car1.contardi.dev`): um módulo aberto, no Design System Gov.br, feito para plugar direto no **Meu Imóvel Rural** e funcionar **100% sem internet** — inclusive validando arquivos `.geojson` direto no celular.  
> Ele roda um motor jurídico determinístico da Lei 12.651 — zero IA inventando lei — que traduz na hora os direitos do pequeno produtor no Artigo 67 e no Artigo 61-A, lê em voz alta offline e oferece um simulador simples de **conciliação de divisa com o vizinho** (de 20% até 0% de conflito) com convite pelo WhatsApp antes do protocolo no MIR."
>
> **[1:05–1:55 · PROVAS REAIS MEDIDAS]**  
> "Validamos o protótipo com casos reais do Paraná e do Acre e medimos dois saltos concretos:  
> - Em **Linguagem Simples**, medido pelo Índice Flesch em português da USP, saltamos de **16,3 pontos** — texto de nível universitário — para **75,4 pontos**, nível de Ensino Fundamental I, com **61,8% menos palavras por frase**;  
> - Em **acessibilidade**, batemos **100% no checklist WCAG 2.2 AA e eMAG**, com contraste verificado matematicamente, alto contraste, aumento de fonte e modo 100% offline."
>
> **[1:55–2:40 · IMPACTO & FASE 2]**  
> "Menos medo, menos atravessador caro e crédito rural destravado para quem alimenta o país. Na Fase 2, queremos validar em campo com sindicatos, EMATER e o time do Meu Imóvel Rural para escalar em todo o Brasil. Obrigado."

---

## PARTE 2 — PLANO DE ESCALA PROFUNDA (SCRAPING PESADO + UPGRADE NÍVEL 1º LUGAR)

> **Diagnóstico honesto (13/12):** até hoje fizemos a **V1 (prova rápida de conceito)**. Para ganhar o **1º lugar (R$ 150 mil)** e destruir qualquer dúvida da banca em **Aderência (2)** e **Capacidade (2)**, precisamos executar 4 sprints pesados entre **14/12 e 08/01**.

### Sprint A — Scraping & Inteligência Pesada (Dias 14/12 a 18/12)
1. **Auditoria de 100% das 40 finalistas do haCARthon + Live Oficial (14/12):**
   - Scraper automatizado para coletar conteúdo real de todas as URLs públicas do Apêndice A (`meucar.netlify.app`, `car-validado-na-origem.vercel.app`, `projetotupa.dznchristian.workers.dev`, `cartilha-viva`, `simplificar.wondervelop.com`, repositórios GitHub e transcrições públicas do YouTube).
   - Extrair matriz exata de **"o que todo mundo fez"** vs **"o que ninguém conseguiu provar de verdade"**.
2. **Scraping de Relatórios Institucionais & Dores Reais de Campo:**
   - Coletar números oficiais citáveis (com página e link!) de: **Boletim Informativo SFB 2025/2026**, **Acórdãos do TCU sobre o CAR**, **CPI/PUC-Rio (Onde Estamos na Implementação do Código Florestal)**, **Observatório do Código Florestal**, **MapBiomas Alerta** e **Resoluções CMN/BCB (MCR)** — formando um **Banco de Citações Irrefutáveis** para os formulários e pitches.
3. **Descoberta de Endpoints no Nordeste + Mais Estados (Fechar 5 de 5 Regiões!):**
   - Varredura profunda de serviços geoespaciais abertos em **BA (INEMA/SEIA)**, **PE (CPRH)**, **CE (SEMACE)**, **MA**, **MG (IDE-SISEMA — URL atualizada)**, **PA (SEMAS)** e **GO (SIEG)** + checagem de acesso gratuito à **Base dos Dados / dados.gov.br / TerraBrasilis (PRODES/DETER) / IBAMA Embargos WFS**.

### Sprint B — Escala Pesada da PoC Desafio 3 (*OpenCAR Engine* → V2 Nível Produção) (19/12 a 24/12)
1. **Salto de Volume (de 8.463 → 50.000 a 100.000+ imóveis reais em 7+ UFs cobrindo as 5 Regiões):**
   - Coletor paginado em lote rodando em background para gerar GeoParquet multi-estado em escala real (dezenas de milhares de polígonos) e medir a curva de latência (`1k` vs `10k` vs `50k` vs `100k` imóveis).
2. **Camada Killer de Crédito Rural (CAR × PRODES/INPE × Embargos IBAMA em 1 endpoint!):**
   - Ingerir as camadas públicas oficiais de **Embargos do IBAMA (WFS/GeoJSON)** e **PRODES/DETER (TerraBrasilis INPE WFS)** em GeoParquet e criar o endpoint `/v1/credito/elegibilidade/{cod_imovel}` que responde em **<50 ms** se o imóvel tem sobreposição com embargo IBAMA ou desmatamento PRODES — resolvendo a dor bilionária do Banco Central/CMN ao vivo!
3. **PMTiles Vetorial Real + Teste Real no QGIS:**
   - Gerar arquivo `.pmtiles` real para renderizar **50.000+ polígonos sem travar o navegador** (zero servidor de mapa!) e gravar 15 segundos abrindo nossa **OGC API - Features** direto no **QGIS** (prova de interoperabilidade real!).
4. **Série Real de *Uptime* + Delta Real entre 2 Datas Oficiais:**
   - Rodar `monitor_e_snapshots.py` continuamente para capturar mudança real entre duas publicações oficiais e gerar gráfico real de disponibilidade do SICAR.

### Sprint C — Escala Pesada da PoC Desafio 2 (*RefCAR-EO* → V2 Nível Produção) (25/12 a 31/12)
1. **Fusão Visual e Numérica REAL do CBERS-4A WPM (2m do INPE) vs Sentinel-2 (10m):**
   - Baixar ao vivo uma cena **CBERS-4A WPM (2m)** real do **INPE Brazil Data Cube** exatamente sobre os alertas de desmatamento de Rondônia, gerando um comparador visual **Antes/Depois + 10m vs 2m** (prova visual devastadora para os jurados!).
2. **Integração Automática com PRODES / DETER (TerraBrasilis INPE WFS):**
   - Cruzar automaticamente os alertas detectados pelo *RefCAR-EO* com os polígonos oficiais do **PRODES/DETER** — cumprindo literalmente o bullet *"incorporação contínua de bases de dados de desmatamento legal e ilegal"* do Briefing D2!
3. **Escala de Município Inteiro (~100.000 ha) + Classificação Multiclasse + Relatório Formal PEC-PCD:**
   - Processar um município inteiro em lote + classificar **4 classes** (Vegetação Nativa, Hidrografia/Água, Uso Consolidado/Pastagem, Solo Exposto) + validação formal PEC-PCD com matriz de confusão completa por classe.

### Sprint D — Escala Pesada da PoC Desafio 1 (*MIR-Concilia* → V2 Nível Produção) (01/01 a 07/01)
1. **Parser Real de Arquivo `.car` (ZIP oficial do SICAR) + GeoJSON + Recibo PDF 100% Offline no Navegador:**
   - O produtor ou técnico arrasta um arquivo `.car` real ou `.geojson` direto na tela (mesmo sem internet!) → o módulo lê os polígonos, cruza contra a malha vizinha local em cache, detecta erros topológicos e sobreposições na hora!
2. **Editor Interativo Simples de Ajuste de Divisa + Fluxo de Concordância do Vizinho:**
   - Permitir ao usuário marcar/aceitar a proposta de ajuste da divisa e gerar o **GeoJSON/Shapefile retificado + Termo de Conciliação** pronto para protocolo no MIR/Central.
3. **Auditoria Real em Navegador Headless (Playwright + axe-core / Lighthouse) + Áudio Neural pt-BR:**
   - Gerar relatório oficial exportado do **axe-core / Lighthouse (100/100 Acessibilidade)** + áudios neurais `pt-BR` pré-gerados em `.mp3` para demonstração impecável no vídeo.
4. **Validação com 3–5 Usuários Reais (produtor/técnico agrícola/engenheiro ambiental):**
   - Medir tempo de compreensão e taxa de acerto antes vs depois e colocar o depoimento/métrica real no Pitch!
