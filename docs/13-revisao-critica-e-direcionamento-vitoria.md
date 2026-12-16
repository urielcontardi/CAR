> **Nota externa recebida · material de trabalho, não validado.** Texto de outro agente, datado de 16/12/2026. Previsões de vitória, números, interpretações jurídicas e integrações são alegações do autor, não resultados do projeto. Não usar na submissão. Veja o [plano crítico e as decisões de escopo](15-plano-produto-e-prova-inovacar.md).

# 13 — Revisão Crítica, Direcionamento e Plano para Vencer o InovaCAR

> **Data:** 16/12/2026 · **Prazo oficial da Fase 1:** 22/01/2027 *(meta interna: 20/01/2027 — faltam 35 dias)*  
> **Objetivo:** responder sem rodeios se as ideias atuais são as melhores, o que ainda falta para vencer (Top 15 + Top 3 Demoday) e quais ajustes estratégicos elevam ao máximo a chance de vitória.

---

## 1. Diagnóstico honesto: o que ganha e o que perde hoje

Antes de olhar para o código, vale separar duas realidades que hoje coexistem no repositório:

| Versão | Onde está | Veredito | Por quê |
|---|---|---|---|
| **V2** | No ar (`car.contardi.dev`, `car-d3`, `car-d2`, `car1`), `README.md`, `docs/09` | **Não ganha** | Métricas facilmente contestadas por banca técnica (Dataprev, SFB, MGI, FBDS): acurácia global de `97,17%` com F1 `65,6%`, `PEC-PCD Classe A` sem pontos de controle, `355 impedimentos CMN` como se interseção fosse regra do MCR, `-96%` contra espantalho de base inteira, Flesch em texto inventado, telas com cara de slide de pitch. |
| **V3** | `docs/12`, `pesquisa/ideacao-v3/`, núcleo de dados em `pocs/desafio-3/` | **Nível campeão no papel** | A leitura do código real da org oficial `Rural-Environmental-Registry` (`dsp-*`, `rer-*`, `SeaweedFS`, `rer-calc_engine`) dá uma vantagem assimétrica rara. Posicionar cada solução como **módulo plugável na stack oficial** responde direto à meta do governo (ACT 140/2026: integrar ≥4 soluções do InovaCAR até jun/2027). |

### Como a nota realmente funciona (Cláusula 7.10–7.12 + Manual v3)
- **Aderência (Peso 2 · 1º desempate)** + **Capacidade (Peso 2 · 2º desempate)** = **57,1% da nota** e os **dois primeiros desempates**.
- **Criatividade (Peso 1 · 3º desempate)**, **Escala sob alta volumetria (Peso 1)** e **Viabilidade financeira (Peso 1)** completam o resto.
- O Comitê Técnico avalia centenas de propostas em **10 dias** (25/01 a 03/02). Na prática, **os dois vídeos de 3 minutos (Protótipo + Pitch) decidem se você passa para os 45 finalistas** e formam a primeira impressão da Comissão Julgadora.
- **Premiação:** até 15 selecionadas (mín. 2 por desafio) ganham até **R$ 50 mil** na aceleração + **Top 3 geral no Demoday** (+R$ 100k / +R$ 80k / +R$ 60k). Ou seja: **excelência concentrada bate amplitude mediana**.

---

## 2. Avaliação crítica das ideias atuais — e como torná-las melhores

### Desafio 3 — *OpenCAR Dados* → **Melhor aposta (Chance MUITO ALTA de vencer e brigar pelo 1º geral)**

**Por que já é muito forte:**
- No haCARthon (jun/2026), 7 dos 10 primeiros foram D1 (chatbots/UX). Pouquíssimas equipes conseguem fazer engenharia geoespacial pesada, ler `dsp-job-geo-file-generation` e entregar uma extensão arquitetural real para o `SeaweedFS` + `nginx` do DSP.
- O núcleo de dados V3 já roda com **100% de paridade** contra o `numberMatched` do WFS em 2 UFs completas (`ES`: 131.346; `AC`: 63.370) e com benchmark honesto ([`benchmark_v3.md`](../pocs/desafio-3/data/benchmark_v3.md)).
- O timing regulatório é perfeito: a **Res. CMN 5.193 / 5.303** aperta a checagem de desmatamento no crédito rural a partir de **04/01/2027** (18 dias antes do envio).

**Como deixar a ideia ainda melhor (a virada de "infraestrutura" para "produto indispensável"):**
Hoje o D3 V3 lista ~9 funcionalidades (Lake, Diffs, Alerta de Integridade, Qualidade, Lote Bancos, Gargalos, Dicionário, Busca PT, MCP, Job DSP). Em 3 minutos, 9 módulos soam como canivete suíço. **A versão vencedora unifica tudo sob uma única tese memorável: o "Git do CAR" sobre o DSP oficial.**

> **Tese refinada:** *"O DSP da Dataprev publica a **foto** do CAR por município (CSV/GPKG). Nosso módulo (`dsp-job-static-publication`) publica o **filme imutável e qualificado** (GeoParquet + Changesets diários + Qualidade pré-calculada) direto no SeaweedFS que a Dataprev já opera — zero carga por consulta no SICAR."*

E o vídeo prova isso em **3 cenas de alto impacto (e nada além disso)**:
1. **Cena 1 — Crédito Rural em Lote (04/01/2027):** Analista de banco/pesquisador sobe uma lista de 500 `cod_imovel` (ou roda 3 linhas de DuckDB/Python) e recebe em `< 1 s` os **indícios socioambientais (IBAMA/PRODES/TI/UC)** + **histórico recente de alterações** — algo que nenhuma consulta à "foto" atual do SICAR revela.
2. **Cena 2 — Radar de Integridade (a dor pública do Diretor do CAR):** A partir de **30 dias de snapshots diários reais** (16/12 → 15/01), o sistema aponta automaticamente dois padrões objetivos (sempre rotulados como *indício para análise*):
   - **Evasão de sobreposição:** geometria alterada + redução súbita de sobreposição com embargo IBAMA, PRODES ou TI (ataque direto ao caso dos 14.223 imóveis da Repórter Brasil/CCCA).
   - **Padrão de fatiamento:** imóvel excluído/reduzido + novos imóveis menores surgindo na mesma pegada espacial (ataque direto à preocupação pública de Henrique Dolabella).
3. **Cena 3 — Raio-X do Gargalo + Encaixe real no DSP:** Funil/coortes reais do AC e ES + prova técnica do container compatível com `dsp-core` (`SeaweedFS` + rota `Range` no nginx + zero hits no PostGIS transacional). Busca em português, dicionário vivo e servidor MCP entram em 15 segundos como interfaces sobre a mesma base estática.

**Ajustes técnicos obrigatórios no D3:**
- **Iniciar snapshots diários HOJE (16/12):** cada dia perdido é um dia a menos de diff real para provar o "filme".
- **Não travar tentando 27/27 UFs via WFS:** priorize **4–5 UFs completas e estratégicas** (`ES` e `AC` já prontas + `MT` ou `PA` pela fronteira de crédito/desmatamento + `BA` ou `MG` pela alta volumetria onde shapefile estoura). Se mais UFs rodarem em background sem atrasar o portal e o módulo DSP, ótimo; nunca deixe isso virar bloqueador.
- **Medir benchmark em rede real (HTTPS):** `benchmark_v3.md` mediu o caminho novo em loopback (`0 ms` RTT) contra o WFS remoto (`134 ms` RTT). Rodar o mesmo benchmark batendo no servidor HTTPS público (`car-d3.contardi.dev`) elimina a única vulnerabilidade metodológica da comparação.

---

### Desafio 1 — *"Concordo, sabendo o que muda"* → **Excelente tese (Chance ALTA, mas concorrência brutal)**

**Por que a tese V3 é superior ao mercado:**
- Foge completamente da vala comum dos chatbots/WhatsApp (7 dos 10 melhores do haCARthon) que hoje beiram as proibições do Briefing.
- Fecha a lacuna exata do **MIR 2.0** (lançado em 10/12/2026: mostra inconsistências e emite credenciais para bancos, mas **ainda não retifica**).
- Conecta-se diretamente ao acordo de 5 anos **MGI–CNA/Senar** (assinado em 07/12/2026) ao equipar o **intermediário de campo** (técnico do sindicato/Emater/Senar).

**Onde o plano V3 atual corre risco de errar:**
- Tentar construir **4 interfaces completas em 7 dias** (PWA do Seu Raimundo + Painel do Mediador + Fluxo bilateral de Acordo de Divisa + Tela da Analista) e alternar entre 4 personas num vídeo de 2m40s. Isso gera telas rasas e narrativa confusa.

**Como deixar a ideia ainda melhor ("MIR Decisão Segura + Modo Balcão Anti-Golpe"):**
Em vez de 4 produtos, construir **1 módulo coeso com 2 modos de uso** sobre a base real do lake D3 (pares reais de imóveis de ES/AC, sem dados pessoais):
1. **Núcleo — Tela de Consequência + Recibo de Decisão Informada:**
   - Roda o motor determinístico baseado nas regras SQL oficiais do **`rer-calc_engine`** (`evolution_3.sql` / `evolution_5.sql`) **antes e depois** da proposta.
   - Mostra em **3 cartões de Linguagem Simples + áudio offline (`pt-BR`)**:
     1. *O que muda na sua área, Reserva Legal e APP* (mapa antes × depois);
     2. *O que muda no seu crédito* (`Tô em Dia` / MCR 2-9 + elegibilidade ao desconto de 0,5 p.p. da Central de Oportunidades — sempre sem "prometer" crédito);
     3. *Seus direitos na Lei 12.651* (Art. 67, Art. 61-A, Art. 68 com lista objetiva de documentos caso conteste).
   - Botões claros: **Concordo** ou **Não concordo** (com motivo estruturado + foto/áudio offline).
2. **Diferencial de escala e segurança jurídica — Modo Balcão (Senar/Emater/Sindicato):**
   - Fila do município ordenada por **prazo de vencimento + janela do Plano Safra/Pronaf**, funcionando **100% offline** em visita a campo.
   - **Trava anti-golpe / responsabilidade jurídica:** o técnico prepara e explica a simulação ao lado do produtor, mas **o ato de concordar só é concluído com confirmação explícita do titular (gov.br / QR presencial)**, registrando na trilha de auditoria *quem assistiu × quem assinou*. Ataca simultaneamente a escala dos ~500 mil "só concordar", os alertas de golpes de falsos técnicos e a exigência de gravidade jurídica do Briefing.
3. **Diferencial de criatividade — Acordo de Divisa com Trava ADPF 743:**
   - Para sobreposição entre dois imóveis privados (67% dos imóveis no AC têm ≥20% de sobreposição CAR×CAR!), propõe linha de ajuste sem expor CPF/dados do vizinho (LGPD) e coleta aceite bilateral.
   - **Trava automática de integridade:** se a faixa sobreposta tocar **TI, UC, quilombo ou embargo**, o sistema **bloqueia o acordo direto** e encaminha o dossiê estruturado ao órgão estadual. Mostrar essa trava no vídeo demonstra maturidade jurídica incomum.

**O que faz D1 pular de "muito bom" para "vencedor":**
- Conseguir **1 notificação real do SICAR (anonimizada)** para provar o salto real de Linguagem Simples (em vez de texto inventado).
- Relatório publicado de **axe-core + Lighthouse** (acessibilidade WCAG 2.2 AA / eMAG real, obrigatória).
- **2–3 conversas/testes reais** com técnico da Emater/Senar/sindicato rural (citar ajustes feitos após o feedback).

---

### Desafio 2 — *Base Viva* → **Tese mais inteligente possível, mas execução de ALTO RISCO (Decisão condicional antecipada)**

**Por que a tese V3 é a única que sobrevive à banca:**
- A **FBDS** executa o programa e provavelmente está na banca; a **CIT/UFMG** já tem contrato no ACT 140/2026 até 2028 para IA de bases de referência (`Dinamica EGO`). Qualquer proposta que tente "mapear melhor que a FBDS" ou "concorrer com a UFMG" ou usar NICFI/Planet gratuito (que acabou em 2025) ou super-resolução para classificar (risco jurídico de alucinação) será rejeitada.
- A tese **"Base Viva"** (congelar a base estadual homologada + gerar **só deltas revisáveis** + fila da Luana + validação estratificada **Olofsson com IC 95%** + medir **quantas pendências falsas somem no `calc_engine`**) é brilhante porque **reduz o custo do próximo ciclo da própria FBDS e alimenta o pipeline oficial**.

**O risco real:**
- Executar bem TESSERA + S1/S2 + conformidade estrita com a **Nota Técnica do SFB 2026** (`EPSG:4674`, hierarquia de classes, área mín. `1,56 ha`, `≤500` vértices, `.gpkg` + OGC) + interpretação real de ~300–600 pontos estratificados (Olofsson) + benchmark no `calc_engine` em **6 dias no meio do Réveillon** (30/12–05/01) sem especialista de sensoriamento remoto no time é muito arriscado. Um D2 fraco queima tempo precioso que faria D3 e D1 tirarem nota máxima.

**A "ideia melhor" para D2 (se for *go*):**
Não tente competir em "modelo de IA novo". Posicione o D2 como **Linha de Manutenção Auditável de Base de Referência** em **1 município real × 1 classe (vegetação nativa)** fechando 4 elos que ninguém fechou juntos:
1. **Entrada oficial:** base homologada real (`.gpkg` baixado de `dados.florestal.gov.br` / FBDS) congelada.
2. **Delta aberto + semáforo:** mudança S2/TESSERA + ingestão de PRODES/MapBiomas Alerta gerando apenas polígonos candidatos (verde/amarelo/vermelho) para a Luana revisar em lote.
3. **Bancada de Conformidade SFB automática (novo elo de alto valor):** validador determinístico embutido que garante que o patch exportado cumpre o Manual do SFB (`EPSG:4674`, topologia limpa, `≤500` vértices, `≥1,56 ha`, relatório Olofsson com matriz em proporção de área e IC 95%).
4. **A métrica que ninguém tem no Brasil:** rodar a lógica do `rer-calc_engine` sobre os CARs reais desse município usando a base antiga × a base atualizada e mostrar exatamente **quantas notificações/pendências falsas desaparecem**.

**Regra de decisão (antecipar o *go/no-go* de 30/12 para esta semana!):**
Faça um **spike técnico de 2 horas agora (16–17/12)**:
- Baixar o `.gpkg` oficial de 1 município de ES ou AC (ou MG/RO) em `dados.florestal.gov.br` / `geo.fbds.org.br`;
- Verificar se os embeddings TESSERA (ou compósito Sentinel-2/STAC) cobrem esse município de forma limpa e rápida sem depender de Earth Engine pago.
- **Se passar limpo no spike → `GO`** (executar com escopo cirúrgico de 1 município). **Se travar → `NO-GO` imediato**, economizando 1 semana inteira para fazer D3 e D1 impecáveis.

---

## 3. O que falta hoje (Checklist cirúrgico)

### A. Bloqueios estratégicos e de governança (mais importantes que código)
- [ ] **Ler o Edital nº 299/2026 via OCR** (especialmente **Cláusula 4** e regras de premiação/aceleração): confirmar se há alguma regra eliminatória oculta, exigência de licença/cessão e se o mesmo CPF/CNPJ pode acumular prêmios de aceleração em mais de um desafio (e se dá conta de ≥60% de presença + 100% das entregas em paralelo na Fase 2).
- [ ] **Definir proponente (PF vs PJ) e compor equipe para Capacidade (Peso 2):** o Manual avalia explicitamente *"qualificação técnica e operacional da equipe"*. Trazer **1–2 pessoas de domínio** (ex.: engenheiro florestal/agrônomo, analista GIS/CAR, técnico de campo ou especialista ambiental/B2G) eleva drasticamente a nota em Capacidade (peso 2 = 28,5% da nota).
- [ ] **Validar fontes marcadas `[verificar]` / `[snippet]` antes de citar:** datas exatas da **Res. CMN 5.303/2026**, texto da **Nota Técnica SFB 2026**, números de Cava et al. (2022) e CPI/PUC-Rio (2025).
- [ ] **Conseguir validação real de usuários (3–5 conversas de 20 min):** pelo menos 1 analista de crédito rural/pesquisador (D3) e 1–2 técnicos de Emater/Senar/sindicato rural (D1), mais **1 notificação real do SICAR anonimizada**.
- [ ] **Limpar a vitrine pública da V2 antes do envio:** hoje `README.md`, `docs/09` e os subdomínios `*.contardi.dev` ainda exibem as métricas frágeis da V2. Se um jurado abrir o GitHub ou o link público, precisa ver 100% V3 limpa e auditável.

### B. O que falta no código do D3 (`pocs/desafio-3/`)
- [ ] **Reconciliar o critério único de sobreposição (`criterios.py`):** o arquivo `criterios.py` (`≥1 ha E ≥1%`) já existe e `qualidade/resumo.json` já usa esse critério, mas conferir e rerodar `gargalos.py`, `busca_pt.py` e testes garantindo zero divergência numérica entre módulos.
- [ ] **Snapshot nº 2 + automação de snapshots diários (começar HOJE):** hoje só existe `snapshot=2026-12-15` (e os `.parquet` não estão versionados no git, o que está correto, mas precisam rodar num servidor/cron contínuo até 20/01).
- [ ] **Implementar o "Radar de Integridade" sobre os changesets reais:** adicionar detector determinístico em `changeset.py` (ou módulo dedicado `integridade.py`) para (a) redução de sobreposição com IBAMA/PRODES/TI após mudança de geometria e (b) padrão de fatiamento (delete/shrink + inserts sobrepostos na mesma pegada).
- [ ] **Implementar "Consulta em Lote para Bancos" (`POST /api/lote` + UI simples):** upload de CSV/lista de `cod_imovel` retornando tabela + CSV/JSON de indícios e histórico recente em `< 1 s`.
- [ ] **Expandir de 2 para 4–5 UFs completas prioritárias** (`ES`, `AC` + `MT`, `PA` e `MG` ou `BA`) e só tentar 27/27 em background sem bloquear cronograma.
- [ ] **Concluir o portal `web_v3/` e `portal.py`:** terminar as 7 páginas em DS gov.br (`@govbr-ds/core`), rodar testes automatizados (`test_portal.py`), revisar screenshots em desktop e `360 px` e publicar em `car-d3.contardi.dev`.
- [ ] **Entregar o encaixe real no DSP (`dsp-job-static-publication`):** container Docker + `docker-compose.override.yml` + snippet do `nginx` com HTTP `Range` compatível com o `dsp-core` (mesmas env vars `DSP_OBJECT_STORAGE_*` e `SPRING_DATASOURCE_*`), acompanhado de README com o PR proposto ao `Rural-Environmental-Registry/dsp-core`.
- [ ] **Repetir `benchmark_v3.py` contra HTTPS público real** (não apenas loopback) e documentar o custo mensal real estimado em R$ (infraestrutura pública / SeaweedFS).
- [ ] **Opcional (se sobrar 4h após o núcleo fechado):** servidor **MCP** mínimo expondo `buscar_dicionario`, `consultar_dsl`, `ficha_imovel` e `consultar_lote` sobre a mesma API/Parquet.

### C. O que falta no D1 (`pocs/desafio-1/`)
- [ ] **Fechar o roteiro do vídeo de 2m40s ANTES de escrever a primeira linha de código V3.**
- [ ] **Motor de consequência determinístico:** validar se o `rer-calc_engine` roda local ou replicar fielmente `evolution_3.sql`/`evolution_5.sql` em Python/Shapely/WASM com testes de regressão documentados.
- [ ] **Extrair casos reais do lake D3 (ES/AC):** 1 caso de "só concordar" (sem perda), 1 caso de contestação com art. 68/APP e 2 pares reais de sobreposição CAR×CAR (sendo 1 limpo para Acordo de Divisa e 1 tocando TI/UC/embargo para demonstrar a **trava ADPF 743**).
- [ ] **Construir a PWA V3 do zero em DS gov.br (`@govbr-ds/core`), 360 px e 100% offline:** Tela de Consequência + Recibo de Decisão Informada + Modo Balcão (Senar/Emater com fila e confirmação do titular) + visão compacta do pacote entregue ao analista estadual.
- [ ] **Provar obrigatoriedades do edital:** relatório real de **axe-core + Lighthouse** (WCAG 2.2 AA / eMAG) e teste de Linguagem Simples sobre notificação real anonimizada (ou modelo oficial publicado com fonte citada).

### D. O que falta nos entregáveis finais (o que o jurado de fato consome)
- [ ] **Roteiros cena-a-cena dos vídeos (Protótipo ≤ 2m45s + Pitch ≤ 2m45s)** escritos *antes* da UI final — e não na Semana 4.
- [ ] **Reescrever `docs/09-respostas-formulario-oficial.md` do zero** com 100% de métricas V3 auditadas por script + custo operacional mensal realista + licença GPL-3.0 + trilha LGPD/Cláusula 13.4.
- [ ] **Auditoria cruzada independente:** cada número citado nos formulários e nos vídeos verificado contra o script e log de origem no repositório.

---

## 4. Como eu direcionaria o cronograma (16/12/2026 → 20/01/2027)

Corrigindo os dois erros do cronograma anterior ([`11-plano-execucao.md`](11-plano-execucao.md)): **(1) travar o roteiro do vídeo ANTES de codar cada UI** e **(2) antecipar o OCR do edital, os snapshots diários e o spike do D2 para esta semana.**

| Período | Foco principal | Entregas obrigatórias (critério de pronto) |
|---|---|---|
| **16–17/12** *(Destravamento)* | Governança + D3 dados + Spike D2 | 1. OCR no Edital 299/2026 (confirmar Cláusula 4 e limites).<br>2. **Cron diário de snapshots do D3 no ar** (ES + AC hoje; já gera o 1º diff real em 17/12).<br>3. Unificar `criterios.py` e fechar **roteiro cena-a-cena do vídeo D3**.<br>4. **Spike de 2h do D2** (`.gpkg` oficial + TESSERA em 1 município) → decisão `GO/NO-GO` antecipada. |
| **18–22/12** *(D3 completo)* | **D3 — OpenCAR Dados (Carro-chefe)** | 1. Expandir para 4–5 UFs estratégicas (`ES, AC, MT, PA` + `BA/MG`).<br>2. Implementar **Lote Bancos** + **Radar de Integridade** (sobre diffs reais).<br>3. Fechar portal `web_v3/` em DS gov.br + deploy em `car-d3.contardi.dev`.<br>4. Entregar container `dsp-job-static-publication` (compatível `dsp-core`) + benchmark em HTTPS real.<br>5. **Checkpoint 22/12:** teste dos 10 s + screenshots desktop/mobile. |
| **23–29/12** *(D1 completo)* | **D1 — MIR Decisão Segura** | 1. Dia 23: fechar **roteiro cena-a-cena do vídeo D1** + motor de consequência (`rer-calc_engine` / SQL oficial).<br>2. Dias 24–27: PWA offline-first em DS gov.br (`360 px`) com Tela de Consequência + Modo Balcão (Senar/Emater) + Acordo de Divisa com trava ADPF 743.<br>3. Dia 28: **axe-core + Lighthouse reais** + teste em modo avião.<br>4. Dia 29: deploy em `car1.contardi.dev` + checkpoint visual. |
| **30/12–05/01** *(Condicional)* | **Se D2 = GO:** piloto cirúrgico.<br>**Se D2 = NO-GO:** blindagem D3 + D1 | **Se GO:** 1 município real × vegetação nativa (base SFB congelada → delta + fila Luana + validador Nota Técnica SFB + Olofsson real + métrica de pendências falsas no `calc_engine`) + deploy em `car-d2.contardi.dev`.<br>**Se NO-GO:** polir D3 (MCP + mais UFs + 20 dias de diffs reais) e D1 (testes de usabilidade e gravação de tela impecável). |
| **06–12/01** *(Validação & Texto)* | Campo + Formulário + Rascunho vídeos | 1. 3–5 testes/conversas com usuários reais (banco/pesquisador + técnico Emater/Senar) e incorporar 2 melhorias reais citáveis.<br>2. Consolidar **30 dias de snapshots/diffs reais** do D3 (achados concretos!).<br>3. Reescrever `docs/09` do zero + auditoria de cada número contra script.<br>4. Gravação automatizada das telas (Playwright) sincronizada com os roteiros. |
| **13–20/01** *(Acabamento & Envio)* | Vídeos finais + Revisão + Submissão | 1. Gravação final com narração nítida (cada vídeo entre **2m30s e 2m50s**, margem de segurança abaixo dos 3m00s).<br>2. Checklist final contra "O que NÃO queremos", LGPD, Cláusula 13.4 e limpeza do `README.md` / repo público (licença GPL-3.0).<br>3. Tag `v3-submissao` em 18/01; ensaio em 19/01; **envio oficial em 20/01/2027**. |

---

## 5. Resumo executivo: o que separa um finalista do 1º lugar

Se tivesse que resumir a estratégia vencedora em **5 regras inegociáveis**:

1. **Concentrar para ganhar (D3 = 10/10, D1 = 9,5/10, D2 só se o spike de 2h provar rigor):** melhor colocar 2 projetos impecáveis no Top 15 — com o D3 brigando pelo **1º lugar geral (R$ 150k)** — do que 3 projetos apressados.
2. **Provar história real, não amostra estática:** colocar os snapshots diários do D3 rodando **hoje** garante ~30 dias de histórico real do SICAR até o envio — uma prova empírica que nenhum concorrente que começar em janeiro conseguirá fabricar.
3. **Vender integração oficial (Dataprev/MGI/SFB), não startup paralela:** cada vídeo precisa terminar deixando óbvio *"como a Dataprev liga isso amanhã no `dsp-core` / `MIR` com licença GPL-3.0 e custo mensal baixo"*.
4. **Resolver "Capacidade (Peso 2)" fora do código:** definir a equipe (com pelo menos 1 perfil complementar de domínio geo/ambiental/campo) e validar as telas com 3–5 usuários reais.
5. **Honestidade radical nas métricas como diferencial competitivo:** admitir onde o WFS ganha, rotular tudo como *indício para análise*, publicar scripts e relatórios reais (axe/Lighthouse, Olofsson, HTTP real) gera confiança imediata numa banca técnica que sabe farejar número inflado.

---

## 6. Próximos passos imediatos (para decidir agora)

1. **Proponente & equipe:** quem entra com você na submissão (PF ou PJ, e há alguém de geo/florestal/agro para compor Capacidade)?
2. **D2:** prefere rodar o **spike técnico de 2h** esta semana ou já focar 100% em **D3 + D1**?
3. **Execução imediata hoje:** podemos começar agora por **(a)** OCR do Edital nº 299/2026 + verificação das fontes `[verificar]`, **(b)** unificação de `criterios.py` + criação do módulo de **Radar de Integridade** + **Lote Bancos** no D3, e **(c)** roteiro cena-a-cena do vídeo de 2m40s do D3.
