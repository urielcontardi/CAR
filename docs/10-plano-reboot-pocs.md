# 10 — Diagnóstico honesto das PoCs e plano de reconstrução (V3)

> **Data:** 13/12/2026 · **Prazo oficial:** 22/01/2027 (meta interna: 20/01/2027)
> **Status:** proposta aguardando 3 decisões do Uriel (seção 7).

---

## 1. Por que nenhuma PoC ficou boa

| # | Problema | Onde aparece | Por que derruba a nota |
|---|---|---|---|
| 1 | **São slides de pitch disfarçados de produto.** A tela abre com blocos "COMO É HOJE / COM O X" e cards de KPI (79,3%, 97,17%, +59,1 pts, R$ 0,00). | D1, D2, D3 | O jurado vê propaganda, não um sistema que a Luana, o Seu Raimundo ou o Fernando usariam. Métrica de pitch vai para o vídeo e para o formulário, não para a interface. |
| 2 | **Nenhuma jornada.** Cada tela tenta mostrar tudo ao mesmo tempo: filtros, mapa, tabela, presets, provas. | D2, D3 | Num vídeo de 3 min o jurado precisa ver **uma pessoa resolvendo um problema do começo ao fim**. Hoje não existe esse fio. |
| 3 | **O resultado principal não aparece na tela.** | D3: os 355 imóveis somem num mapa do Brasil inteiro. D2: imóveis marcados "BASE DEFASADA" mostram "Novo S2: 0 ha". | Se o jurado não enxerga o resultado em 5 segundos, ele não existe. |
| 4 | **Métricas autoavaliadas e infladas.** | Ver seção 4. | O Comitê Técnico tem especialistas (e a **FBDS**, que executa o programa, é referência nacional em mapeamento de uso do solo e hidrografia). Um número fraco contamina todos os outros. |
| 5 | **Perdemos o núcleo do Briefing.** | D1: o Briefing diz que o produtor precisa **concordar ou contestar a retificação automática proposta pelo sistema** e responder notificações por canais integrados. A PoC não tem esse fluxo. D2: o Briefing pede atualizar **bases de referência** (hidrografia, APP, vegetação nativa, uso consolidado). Fizemos só detecção binária de mudança por NDVI. | Aderência tem **peso 2** e é o 1º critério de desempate. |
| 6 | **Visual de painel de desenvolvedor.** Tema escuro, emojis, HTML único com CSS inline, sem o **Padrão Digital de Governo (Design System gov.br)**. | D2, D3 (D1 melhorou, mas ainda mistura KPI com produto) | Para um júri do MGI, usar o DS gov.br já comunica "isso pluga no governo amanhã". |
| 7 | **Amplitude demais, profundidade de menos.** 3 desafios em paralelo, cada um em poucas horas. | Todos | Três PoCs medianas perdem para uma excelente. A Cláusula 4.4 permite 3 envios, não obriga. |
| 8 | **Erro de processo meu.** Otimizei para gerar números de pitch e declarei "nível 1º lugar" sem uma revisão visual crítica nem um teste com usuário. | — | Daqui pra frente: revisão por screenshot a cada marco e critérios de aceite objetivos (seção 6). |

---

## 2. Princípios da V3

1. **O vídeo vem primeiro.** Para cada PoC, escrevemos o roteiro do vídeo de protótipo (≤ 2m40s) **antes** de codar. A interface só tem o que aparece no roteiro.
2. **Uma pessoa, um problema, um resultado visível.** Seu Raimundo (D1), Luana (D2) e Fernando (D3), exatamente como no Briefing.
3. **O produto não mostra KPI de pitch.** As evidências ficam numa página separada, "Evidências e Metodologia", com fonte, data e script reproduzível para cada número.
4. **DS gov.br de verdade** (`@govbr-ds/core`), tema claro, responsivo. D1 funciona em celular de 360 px e offline.
5. **Número sem metodologia não entra** no vídeo, no formulário nem na tela.
6. **Profundidade antes de amplitude.** Primeiro uma PoC excelente, depois a segunda. A terceira só entra se houver tempo.

---

## 3. Decisão estratégica recomendada: onde focar

| Desafio | Chance real | Por quê | Recomendação |
|---|---|---|---|
| **D3 — Acesso aos dados** | **Alta** | Backend é nosso ponto forte (Capacidade, peso 2). Menos concorrentes conseguem entregar ganho real de backend, que é exatamente o que o Briefing exige. Demo nítida: "hoje leva dias, com a API leva 1 linha". | **Carro-chefe.** |
| **D1 — Retificação pelo produtor** | Média-alta | É a dor mais emocional e a que mais rende em vídeo. Também é o desafio mais disputado (os vencedores do haCARthon atacaram isso). Só ganha se cobrir o fluxo do Briefing (aceitar/contestar + notificação + conciliação) melhor que todos. | **Segunda PoC**, reconstruída do zero. |
| **D2 — Bases de referência** | Baixa hoje | O júri inclui especialistas (FBDS). Uma detecção NDVI binária com "97% de acurácia" puxada pelo desbalanceamento das classes não se sustenta. | **Condicional:** só seguimos se der para reposicionar em cima das bases FBDS existentes (a validar) e com métricas honestas. Go/no-go em 27/12. |

---

## 4. Higiene de evidências (o que muda nos números)

| Número atual | Problema | Como substituir |
|---|---|---|
| D2 "97,17% de acurácia" | A acurácia global fica inflada porque quase tudo é "sem mudança". F1 = 65,6%. | Reportar **F1, IoU e matriz de confusão por classe**. Nunca destacar só a acurácia. |
| D2 "PEC-PCD Classe A com CBERS-4A 2m" | Não foi validado com pontos de controle. | Remover. Dizer "resolução de 2 m compatível com a escala X, a validar com pontos de controle na Fase 2". |
| D1 "100% WCAG 2.2 AA" | É um checklist próprio que procura strings no HTML. | Rodar **axe-core e Lighthouse** de verdade e publicar o relatório. |
| D1 "+59,1 pts Flesch" | O texto do "antes" fomos nós que escrevemos. | Usar **uma notificação real** (anonimizada) ou um modelo público de órgão estadual, com a fonte citada. |
| D3 "-96% de banda" | Compara com baixar a base inteira, um espantalho. | Comparar com o **caminho real de hoje** (download municipal/estadual no SICAR ou portal estadual): tempo e tamanho medidos, com data. |
| D3 "355 impedimentos CMN" | Interseção geométrica ≥ 0,05 ha **não é** a regra do MCR. Apresentar isso como decisão de crédito é risco jurídico e de credibilidade. | Renomear para **"355 imóveis com sobreposição a embargo, desmatamento PRODES ou TI: indício para análise, não decisão"**, com a referência ao MCR em nota. |
| D3 amostra de 16.457 imóveis (0,2% do CAR) | Amostras de 1–2 mil por estado. | Ingerir **2–3 estados completos** (ex.: ES e AC) e medir latência na base cheia. |
| "7 de 12 portais falharam" | Sem log público. | Script + log com data/hora no repositório. Monitor diário até janeiro (dá a série de disponibilidade). |

---

## 5. O que cada PoC vira (escopo V3)

### D3 — OpenCAR API (carro-chefe)
**Pessoa:** Fernando (pesquisador / fiscal / analista de banco).
**Produto:** um **portal de dados para desenvolvedor** (estilo PDOK / dados abertos), não um dashboard.
- Landing simples com DS gov.br: "Consulte imóveis do CAR por filtro, sem baixar o estado inteiro".
- **3 formas de consumo, todas reais e demonstráveis:**
  1. **QGIS conectado direto** na OGC API - Features (gravação de tela: adicionar camada → recorte aparece).
  2. **Notebook Python de 3 linhas** (pandas/geopandas) que responde uma pergunta de pesquisa real.
  3. **Consulta de um imóvel** (`/imoveis/{cod}`) com relatório estruturado: sobreposições, fontes e datas de cada base.
- **CAR Delta:** "o que mudou desde a última versão", com dois snapshots reais (o monitor já está capturando).
- **Página Evidências:** benchmark honesto contra o caminho atual, base completa de 2–3 UFs, metodologia.

**Roteiro do vídeo de protótipo (2m30s):** dor do Fernando (0:00–0:25, tela real do caminho atual) → QGIS conectado (0:25–1:05) → notebook responde a pergunta (1:05–1:40) → consulta de imóvel + delta (1:40–2:15) → arquitetura aberta em 1 tela (2:15–2:30).

### D1 — MIR Pendências (reconstruído do zero)
**Pessoa:** Seu Raimundo (≤ 4 MF, pouca conectividade).
**Produto:** módulo **mobile-first** dentro do MIR, focado no que o Briefing descreve:
1. **A notificação chega** por canal integrado (SMS/WhatsApp/e-mail com link para o MIR, sem chatbot solto) → abre no celular.
2. **Lista de pendências em Linguagem Simples**, cada uma com mapa pequeno e áudio.
3. **Para cada pendência: "Concordo com a correção" ou "Não concordo"**, com explicação guiada e foto/documento. Esse é o núcleo do Briefing que faltava.
4. **Sobreposição com vizinho:** proposta de ajuste mostrada no mapa + convite para o vizinho confirmar.
5. **Comprovante e acompanhamento** ("sua resposta foi recebida pelo órgão estadual").
6. **Lado do órgão (tela pequena):** a analista recebe respostas estruturadas em vez de retificações erradas, o que fecha o ciclo e ataca os ~600 mil cadastros parados.

Funciona offline (fila local que sincroniza) e em tela de 360 px. Acessibilidade comprovada com axe/Lighthouse.

**Roteiro do vídeo (2m30s):** celular recebe o aviso → entende em 10 s → aceita 2 pendências, contesta 1 → resolve divisa com vizinho → comprovante → visão da analista.

### D2 — RefCAR (condicional, go/no-go em 27/12)
Só seguimos se der para:
- Partir das **bases de referência existentes** (FBDS / órgão estadual) e entregar **somente as atualizações incrementais por classe** (vegetação nativa, água/APP, uso consolidado), sem remapear do zero.
- Mostrar **o efeito na análise**: "com a base antiga, a análise dinamizada gera X pendências falsas neste município; com a base atualizada, Y".
- Publicar F1/IoU por classe e matriz de confusão, sem "PEC-PCD Classe A".

Se não fecharmos isso até 27/12, **não submetemos o D2** e o tempo vai para D3 e D1.

---

## 6. Critérios de aceite: o que é "apresentável"

Uma PoC só está pronta quando cumpre **todos** os itens:
1. **Teste dos 10 segundos:** alguém de fora do projeto entende para quem é e que problema resolve.
2. O fluxo do roteiro é gravável em **≤ 2m40s sem precisar explicar a interface**.
3. **Nenhum número na tela sem link** para fonte e metodologia.
4. DS gov.br, responsivo; D1 roda em 360 px e offline.
5. **Revisão de 1 pessoa externa** (indicada pelo Uriel) + checklist do Edital (proibições do "O que NÃO queremos", LGPD, Cláusula 13.4).
6. Zero dado pessoal e zero segredo comercial.

---

## 7. Cronograma (13/12 → 20/01)

| Período | Entrega | Quem |
|---|---|---|
| **14–15/12** | Decisões da seção 8 · live da Enap (14/12) · roteiros dos vídeos aprovados · setup do DS gov.br | Uriel decide / agente executa |
| **16–22/12** | **D3 V3**: ingestão de 2–3 UFs completas, portal, QGIS, notebook, consulta por imóvel, evidências honestas | Agente |
| **23/12** | Revisão D3 por screenshot + teste dos 10 s | Uriel |
| **23–29/12** | **D1 V3**: fluxo mobile completo + visão da analista + axe/Lighthouse | Agente |
| **27/12** | **Checkpoint:** revisão D1 + go/no-go do D2 | Uriel |
| **30/12–05/01** | D2 reposicionado (se "go") ou polimento D3/D1 · 3–5 conversas/testes com usuários reais | Agente + Uriel (contatos) |
| **06–12/01** | Formulário reescrito com evidências novas · rascunho dos vídeos (gravação de tela automatizada para o Uriel narrar) | Agente + Uriel |
| **13–19/01** | Gravação final, revisão contra o Edital, ajustes | Uriel + agente |
| **20/01** | **Envio** (margem de 2 dias antes do prazo) | Uriel |

---

## 8. Decisões pendentes (bloqueiam o início)

1. **Foco:** D3 carro-chefe + D1 segunda + D2 condicional. Concorda?
2. **Equipe:** quem submete (PF/PJ) e quem está no time, com perfis. "Capacidade" tem peso 2 e depende disso.
3. **Insumos reais que só você consegue:**
   - uma **notificação real do SICAR** (sua, de conhecido ou de órgão estadual), anonimizada;
   - **3–5 pessoas** para uma conversa de 20 min ou para testar a PoC: técnico de EMATER/sindicato, analista de órgão estadual, pesquisador ou analista de crédito rural.
