# 12 — Estratégia para vencer o InovaCAR (ideias refinadas + tudo que aprendemos)

> 15/12/2026. Consolida a ideação independente (`pesquisa/ideacao-v3/`), o estudo do código oficial e os resultados reais já medidos no D3. O plano dia a dia está em [`11-plano-execucao.md`](11-plano-execucao.md).

---

## 1. Como a nota é dada (e o que isso exige)

| Critério | Peso | O que o Manual diz literalmente | O que fazemos para tirar 5 |
|---|---|---|---|
| Aderência | **2** (1º desempate) | "alinhamento com desafios e capacidade de gerar valor real para o sistema e os usuários" | Atacar exatamente a persona e o fluxo do Briefing; encaixar na stack oficial |
| Capacidade | **2** (2º desempate) | "maturidade dos componentes **já desenvolvidos** e capacidade demonstrada para executar" | Protótipo funcionando sobre a base real completa, testes, repositório público, equipe nomeada |
| Criatividade | 1 (3º desempate) | "novidade frente às abordagens convencionais" | 1 ideia que ninguém trouxe por desafio (ver §3) |
| Escala | 1 | "mantendo a eficiência **sob alta volumetria de dados**" | Rodar o Brasil inteiro (27 UFs), não amostra |
| Viabilidade financeira | 1 | "sem custos recorrentes abusivos, compatível com orçamento público" | Custo mensal de operação em R$, zero licença, roda no Docker da Dataprev |

Banca provável (base: haCARthon): Dataprev (geotecnologias, produtos ambientais), MGI/DICAR, SFB (SICAR), FBDS, Enap, Impact Hub, estados (IEF-MG, Ibram-DF, INEA-RJ cocriaram os desafios). Público técnico, que reconhece número inflado.

---

## 2. Cinco princípios que valem para os 3 desafios

1. **Módulo da stack oficial, não produto paralelo.** O governo publica o novo SICAR aberto (GitHub `Rural-Environmental-Registry`, GPL-3.0, commits semanais) e tem a meta de integrar **≥4 soluções do InovaCAR até jun/2027**, com a Dataprev decidindo. Cada solução deve sair com "o PR que faríamos amanhã", na mesma licença.
2. **Dado real e completo.** Já temos ES (131.346) e AC (63.370) completos, com contagem idêntica à do SICAR. A meta é chegar às 27 UFs.
3. **Honestidade de métrica como arma.** O benchmark mostrou que o WFS ganha em bytes nas consultas pontuais. Dizer isso desarma o jurado técnico e dá credibilidade aos números em que ganhamos. Toda métrica vem com script, data e fonte.
4. **Integridade é tema do dono do sistema.** O diretor do CAR (Dolabella) falou publicamente de fraude por fatiamento de imóveis. A Repórter Brasil/CCCA achou **14.223 imóveis que mudaram o perímetro para apagar embargos**. Todas as soluções precisam ter trilha de auditoria, e o D3 transforma isso em funcionalidade (§3).
5. **Uma plataforma, três portas.** O mesmo motor de dados (lake + qualidade + diffs) alimenta o D1 (casos e vizinhos reais), o D2 (onde a base velha gera pendência falsa) e o D3 (acesso). Isso pesa a favor de Capacidade nos três formulários.

---

## 3. As três soluções, melhoradas

### D3 — OpenCAR Dados (carro-chefe)
**Tese:** o SICAR publica a foto atual, uma por vez, e o OpenCAR publica **o filme** (histórico, diffs e qualidade) como arquivos estáticos, sem carga no banco do governo.

**Componentes (✅ pronto · 🟡 parcial · ⬜ a fazer):**
- ✅ **Lake completo por UF:** atributos e geometria separados, ordenação espacial, conferência contra o `numberMatched` do SICAR.
- ✅ **Diffs no estilo LINZ:** insert/update/delete, ignorando vértice reordenado, com matriz de transição de etapas.
- ✅ **Qualidade pré-calculada:** sobreposição entre CARs, TI, UC, embargo IBAMA e PRODES pós-2008, chamada de "indício para análise".
- ✅ **Raio-X do Gargalo:** funil, coortes por ano de cadastro, idade na etapa (proxy) e ranking de municípios.
- ✅ **Dicionário vivo + busca em português:** a pergunta vira um filtro restrito e validado; o SQL fica visível, roda offline e o Haiku é opcional.
- 🟡 **Portal gov.br:** 7 páginas, interrompido no meio.
- ⬜ **27 UFs** e **snapshots diários.**

**Melhorias novas (o que nos diferencia):**
1. **Alerta de Integridade:** usa os diffs para sinalizar imóveis cuja geometria mudou **e** cuja sobreposição com embargo, PRODES ou TI caiu, além de padrões de fatiamento (um imóvel some e surgem vários cuja união coincide com ele). Responde à preocupação pública do diretor do CAR e ao caso dos 14.223. Sempre "indício para análise".
2. **Consulta em lote para bancos:** o analista sobe uma lista de `cod_imovel` e recebe os indicadores de cada um, calculados sobre arquivos estáticos. O Briefing cita a consulta em massa do sistema bancário, e a Res. CMN 5.193 passa a exigir checagem de desmatamento no crédito rural a partir de **04/01/2027** (conferir as datas da Res. 5.303/2026). O timing é perfeito para o pitch.
3. **Servidor MCP:** a mesma API exposta para agentes de IA, como "Central de Conhecimento" do Briefing, sem chatbot próprio.
4. **"Área a recompor" como filtro** (pedido literal do Briefing): investigar se a API Conecta "Demonstrativo" ou o `rer-calc_engine` fornecem o déficit de RL e APP. Se não fornecerem, declarar como Fase 2.
5. **Encaixe no DSP:** um job `dsp-job-static-publication`, irmão do `dsp-job-geo-file-generation` (Java 21/Spring Batch), gravando no SeaweedFS que já existe, com rota Range no nginx. Levar o rascunho do PR.

**Posicionamento honesto do benchmark** (dados de `pocs/desafio-3/data/benchmark_v3.md`):
- O WFS continua sendo o melhor caminho para consulta pontual e deve seguir existindo.
- O OpenCAR ganha em agregação estadual (WFS: ~14 páginas e ~49 s; estático: 0,02 s e 0,36 MB) e em extração em lote (CSV de 51 mil imóveis: WFS ~16 s; estático ~0,1 s).
- Ganha também em concorrência (50 clientes, 0 erros, só servidor estático) e em **histórico**, que o WFS não tem.
- O argumento do pitch é "complementa e tira a carga pesada do SICAR", não "−96% de banda".

**Achados reais para contar no vídeo** (snapshot de 15/12; o limiar de risco unificado ainda precisa ser rerodado):
- AC: **76% dos 63 mil cadastros aguardam análise**; só 0,4% estão em conformidade.
- AC: cada leva de cadastros fica mais travada (coorte 2014–15: 56% aguardando; 2022: 88%; 2025–26: 90%).
- Pequenos (≤4 MF) são 97% da fila no AC e 94% no ES.
- No último mês foram atualizados **10.726 imóveis no ES e 8.730 no AC**, e hoje não há como baixar só isso.
- O servidor do SICAR só aceitou conexão com TLS em modo legado (nível de segurança 0). O portal antigo de download nem resolve DNS, e o novo exige reCAPTCHA.

### D1 — "Concordo, sabendo o que muda"
**Tese:** o gargalo saiu do órgão e foi para o produtor. São ~640 mil cadastros em retificação dinamizada; 845 mil foram avisados pelo app gov.br em jul/2026 e ~500 mil só precisavam concordar. O produtor trava porque **não sabe a consequência**, e a retificação por etapas não tem volta. O MIR 2.0 mostra a inconsistência, mas não retifica.

**Componentes:**
1. **Tela de consequência** por notificação: mapa antes × depois, Δ Reserva Legal / APP / área consolidada e efeito no crédito ("Tô em Dia"), calculados com **a mesma conta do analista**: o `rer-calc_engine` oficial, chamado duas vezes, ou as regras SQL oficiais (`evolution_3/5.sql`) replicadas. Semáforo offline. Botões **Concordo** e **Não concordo**, este com motivo estruturado, foto ou áudio.
2. **Painel do Mediador**: técnico do Senar/Emater/sindicato. Usa o acordo MGI-CNA/Senar de 07/12/2026, mais Contag e Asbraer. Fila do município ordenada por prazo e risco de crédito; consentimento do titular pelo compartilhamento do MIR; modo offline de visita. O titular confirma na tela dele, porque a declaração é dele.
3. **Acordo de Divisa**: o sistema propõe a linha e os dois vizinhos confirmam com login gov.br; as duas retificações saem juntas. Precedente: Ruanda, 0,1% de parcelas travadas em disputa com o vizinho presente.
4. **Métrica que o MGI não tem:** funil aviso → abertura → decisão → reenvio, por canal.

**Melhorias novas:**
- **Usar o lake do D3** para casos reais: no AC, 67% dos imóveis têm ≥20% de sobreposição com outro CAR. Pares reais de vizinhos alimentam o Acordo de Divisa na demo, sem dado pessoal.
- **Trilha de auditoria e assinatura gov.br** em cada decisão, para responder à "gravidade jurídica" do Briefing e ao risco de fraude.
- **Acessibilidade provada:** relatório axe-core + Lighthouse publicado, e Linguagem Simples sobre um modelo real de notificação (não texto escrito por nós).
- **Evitar:** chatbot e WhatsApp como núcleo (7 dos 10 primeiros do haCARthon) e app próprio. É módulo do MIR com componente oficial de mapa (Vue/Leaflet).

### D2 — Base Viva
**Tese:** não remapear o que a FBDS já faz bem. A base estadual homologada fica congelada e **só recebe deltas revisáveis**. A Luana aprova as mudanças em lote, e cada versão sai com acurácia medida.

**Componentes:**
1. **Detecção de mudança** com embeddings abertos (TESSERA, pesos CC0) + Sentinel-1/2; semáforo verde/amarelo/vermelho no padrão AMS/IACS da UE (na Eslovênia, −76% de parcelas inconclusivas).
2. **Fila de revisão em lote** da Luana; a decisão dela retreina o modelo (aprendizado ativo).
3. **Acurácia pelo método Olofsson** (amostra estratificada, IC 95%), sem destacar "acurácia global".
4. **Publicação OGC versionada** + saída no formato que o pipeline UFMG/Dataprev consome.

**Melhorias novas:**
- **Métrica que ninguém tem:** rodar a análise (calc_engine) com a base velha e com a atualizada num município e contar **quantas pendências falsas somem**. Não existe métrica pública de falso positivo da análise automática hoje.
- **Fontes realistas:** o NICFI/Planet gratuito acabou em 2025 (o edital está desatualizado). Usar Sentinel/Landsat/CBERS e deixar plug opcional para o PlanetScope Brasil MAIS (gratuito para órgão público).
- **Escopo vencível:** 1 município × 1 classe (vegetação nativa), muito bem medido. Hidrografia com incerteza declarada fica como módulo 2.
- **Não fazer:** super-resolução para classificar (inventa feição, risco jurídico em 1:25.000), "PEC-PCD Classe A" sem pontos de controle, competir com o sistema UFMG.

---

## 4. Viabilidade financeira (rascunho para o formulário)
- **D3:**
  - Armazenamento: lake nacional estimado em 5–8 GB por snapshot.
  - Diffs diários: estimados em MB.
  - Serviço por CDN ou SeaweedFS da própria Dataprev: ordem de dezenas a centenas de reais por mês. A referência pública é o Protomaps, com ~US$ 11/mês para 10 milhões de tiles.
  - Job noturno: uma VM pequena.
  - Licença: zero.
- **D1:** módulo web dentro do MIR, sem infraestrutura nova relevante; custo marginal de notificação via canais gov.br já existentes.
- **D2:** processamento sazonal em CPU/GPU modesta, com dados gratuitos.
- Tudo a ser medido antes de entrar no formulário (o número entra só com cálculo).

---

## 5. O que remover do material antigo (V2)
- "−96% de banda" (espantalho de base inteira)
- "97,17% de acurácia" (classes desbalanceadas; F1 de 65,6%)
- "PEC-PCD Classe A" (sem pontos de controle)
- "100% WCAG" (checklist próprio)
- "+59 pts Flesch" (texto "antes" escrito por nós)
- "355 impedimentos CMN" (interseção não é regra do MCR)
- KPIs de pitch dentro das telas do produto

---

## 6. Lições da execução até agora
- Agentes de pesquisa sem acesso às ideias anteriores convergiram nas mesmas teses: sinal forte de que são as certas.
- Toda entrega de agente precisa de revisão. Exemplo: o PRODES contava **reservatório de água** como desmatamento (corrigido), e os limiares de "sobrepõe" divergiam entre módulos (0,1 ha × 1 ha + 1%).
- O servidor do SICAR exige TLS legado, mas responde bem a requisições sequenciais educadas (ES completo em 2,4 min).
- `data_atualizacao` do ES tem um artefato: ~64 mil imóveis em 22–23/07/2025, provavelmente reprocessamento em lote. Não usar "idade" do ES no pitch.
- O WebFetch do ambiente não funciona com o proxy (modelo `haiku` inválido); usar `curl`.

---

## 7. Perguntas em aberto (verificar antes de citar)
- Datas exatas da Res. CMN 5.303/2026.
- Nota Técnica do SFB sobre PlanetScope Brasil MAIS (PDF 401).
- Edital nº 299/2026, cláusula 4 (PDF escaneado, não lido por OCR).
- Payload real da retificação dinamizada; se o `rer-calc_engine` roda local sem autenticação.
- Existência de snapshots históricos públicos de ES/AC (busca interrompida).
- Itens marcados [snippet] / [verificar] nos relatórios de `pesquisa/ideacao-v3/`.
