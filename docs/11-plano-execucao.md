# 11 — Plano completo de execução (15/12/2026 → 20/01/2027)

> Substitui o cronograma do `docs/10`. Base: ideação independente em `pesquisa/ideacao-v3/` (7 pesquisas + síntese `99-sintese.md`) e estudo da stack oficial (`stack-oficial-rer-dsp.md`).
> Envio: **20/01/2027** (prazo oficial 22/01). Formulário: https://forms.gle/xDTEGron1peBGHxT6 — por desafio: respostas aos 5 critérios + vídeo de protótipo (≤3 min) + vídeo de pitch (≤3 min).

## 0. Regra de ouro
Cada solução é um **módulo para a stack aberta oficial** (GitHub `Rural-Environmental-Registry`: RER + DSP, GPL-3.0), não um produto paralelo. Meta do governo: ≥4 soluções do InovaCAR integradas até jun/2027. Isso pontua Aderência (peso 2), Capacidade (peso 2) e Viabilidade.
Nenhum número entra em tela, vídeo ou formulário sem script reproduzível e fonte com data.

## 1. Teses

| Desafio | Solução | Persona | Núcleo | Encaixe oficial |
|---|---|---|---|---|
| **D3** (prioridade 1) | **OpenCAR Dados** | Fernando (pesquisador, banco, jornalista, gestor) | Publicação estática (GeoParquet) + diffs diários + qualidade pré-calculada + Raio-X do Gargalo + busca em português com SQL visível | Novo job irmão do `dsp-job-geo-file-generation`, gravando no SeaweedFS do DSP |
| **D1** (prioridade 2) | **Concordo, sabendo o que muda** | Seu Raimundo + técnico do Senar/Emater | Tela de consequência por notificação (antes × depois, Δ RL/APP, efeito no crédito, offline) + Painel do Mediador + Acordo de Divisa | `rer-map_component` + `rer-calc_engine` (chamado 2×: antes e depois) |
| **D2** (prioridade 3) | **Base Viva** | Luana (analista estadual) | Base homologada congelada + só deltas de mudança com semáforo + revisão em lote + acurácia Olofsson + métrica de pendências falsas evitadas | Alimenta o pipeline UFMG/Dataprev (não concorre) |

## 2. Estado atual (15/12)

**D3 — núcleo de dados pronto e verificado** (`pocs/desafio-3/`, ainda sem commit):
- `ingestao_uf_completa.py`: ES 131.346 e AC 63.370 imóveis, contagem = SICAR (100%).
- `relayout.py`: arquivos separados para atributos e geometria.
- `changeset.py` + testes: diff I/U/D que ignora vértice reordenado.
- `qualidade.py`: sobreposição CAR×CAR, TI, UC, embargo IBAMA e PRODES pós-2008 (já corrigido para excluir reservatórios).
- `gargalos.py`: funil, coortes, idade (proxy) e ranking.
- `dicionario.py` / `busca_pt.py` + testes: 27 campos; parser offline + Haiku opcional; injeção bloqueada.
- `benchmark_v3.py`: o WFS ganha em bytes nas consultas pontuais; o estático ganha em agregação, lote, concorrência e independência.
- `criterios.py`, `portal.py`, `web_v3/`: **parciais, interrompidos** (o agente parou no meio).

**Pendências do D3:** 1 snapshot só (sem diff real); 2 UFs; limiar de "sobrepõe" ainda divergente entre módulos (0,1 ha × 1 ha+1%); portal incompleto; nada no ar.

**D1/D2:** só pesquisa. As PoCs V2 no ar (car1/car-d2) são descartáveis.

## 3. Cronograma

### Semana 1 — 16 a 22/12: D3 completo
| Dia | Entrega | Critério de pronto |
|---|---|---|
| 16 | Unificar o limiar em `criterios.py` (≥1 ha e ≥1% da área); rerodar qualidade, gargalos e testes | Os 3 módulos dão o mesmo número; testes verdes |
| 16 | Snapshot nº 2 de ES/AC → primeiro diff real | `changeset.py` com I/U/D reais + eventos de transição |
| 16–17 | Ingestão nacional das 27 UFs (consolidação em partes, 1 s entre páginas) | Contagem = `numberMatched` por UF; manifest nacional |
| 17–19 | Portal OpenCAR Dados: Consulta, Imóvel, Mudanças, Gargalos, Dados (HTTP Range), Dicionário, Evidências | `test_portal.py` verde; screenshots desktop e 360 px revisadas |
| 18 | Qualidade e gargalos nacionais (rodam de madrugada) | `resumo.json` por UF |
| 19 | Snapshots diários retomados (até 20/01) | Série diária para o Raio-X medir tempo real |
| 20 | Rascunho do job Java `dsp-job-static-publication` no padrão do DSP (ou spec + Python de referência, se o Java não couber) | README com o PR proposto ao `dsp-core` |
| 21 | Deploy em `car-d3.contardi.dev` (substitui o V2) | URL pública no ar |
| 22 | **Checkpoint Uriel:** teste dos 10 s + revisão das telas | Ok para gravar |

### Semana 2 — 23 a 29/12: D1
| Dia | Entrega |
|---|---|
| 23 | Ler o payload/fluxo da retificação dinamizada em fonte pública; definir o adaptador e os dados sintéticos realistas (geometrias reais de ES/AC já no lake) |
| 23–24 | Motor de consequência: calc_engine oficial (local) ou réplica das regras SQL oficiais (`evolution_3/5.sql`) em Shapely; Δ RL, APP, área consolidada |
| 24–26 | App mobile-first (PWA offline, DS gov.br, Linguagem Simples, áudio opcional): notificação → pendências → antes × depois → Concordo/Não concordo com motivo → comprovante |
| 26–27 | Painel do Mediador (fila por prazo/risco, consentimento) + Acordo de Divisa (proposta de linha, confirmação dos 2 vizinhos) + tela da analista |
| 28 | axe-core + Lighthouse reais (relatório publicado); teste em 360 px e offline |
| 29 | **Checkpoint Uriel** + deploy em `car1.contardi.dev` |

### Semana 3 — 30/12 a 05/01: D2 (go/no-go em 30/12)
| Dia | Entrega |
|---|---|
| 30 | Go/no-go: base estadual oficial disponível para 1 município (vegetação nativa) + imagens Sentinel-2/1 acessíveis + embeddings TESSERA ou equivalente aberto |
| 30–02 | Pipeline de delta: base congelada × mudança (embeddings + S1/S2) → polígonos com semáforo |
| 02–03 | Fila de revisão da Luana (aceitar/rejeitar em lote) + publicação OGC versionada |
| 03–04 | Acurácia Olofsson (amostra estratificada, IC 95%) + métrica de pendências falsas evitadas no município |
| 05 | Checkpoint. Se no-go: semana usada para polir D3/D1 e testes com usuários |

### Semana 4 — 06 a 12/01: validação e formulário
- 3–5 conversas/testes com usuários reais (técnico Senar/Emater, analista estadual, pesquisador ou analista de crédito). Contatos com o Uriel.
- Reescrever `docs/09` (formulário) do zero com os números novos; remover as métricas infladas do V2 (−96% de banda, 97% de acurácia, "impedimento CMN", 100% WCAG por checklist).
- Roteiros finais dos 6 vídeos (protótipo + pitch × 3), começando pelo roteiro e não pela tela.
- Gravação de tela automatizada (Playwright) para o Uriel só narrar.
- Revisão por um agente verificador independente: cada número do formulário contra o script de origem.

### Semana 5 — 13 a 20/01: gravação e envio
- 13–15: gravação e edição (≤2m50s cada, com margem).
- 16–17: revisão contra o edital: "O que NÃO queremos", LGPD, Cláusula 13.4 (publicação), zero dado pessoal.
- 18: commit final, tag `v3-submissao`, repositórios públicos com licença GPL-3.0.
- 19: ensaio do envio (preencher o formulário em rascunho).
- **20/01: envio** dos 2–3 formulários.

## 4. Roteiros dos vídeos de protótipo (esqueleto)
- **D3 (2m40s):** dor do Fernando no caminho atual (WFS paginando, captcha, sem histórico) → pergunta em português vira filtro + SQL → download só do recorte / Python de 3 linhas → ficha do imóvel com indícios → "o que mudou ontem" → Raio-X do gargalo do AC → arquitetura: 1 job a mais no DSP, zero carga no banco.
- **D1 (2m40s):** celular recebe o aviso gov.br → "se concordar, isto muda" no mapa → aceita 2, contesta 1 com áudio → comprovante → técnico do Senar resolve 10 produtores numa visita → analista recebe respostas estruturadas.
- **D2 (2m40s):** município com base de 2019 → mudanças detectadas com semáforo → Luana valida 20 polígonos em 1 min → acurácia com IC → X pendências falsas a menos na análise.

## 5. Decisões que só o Uriel toma (bloqueiam a semana 4)
1. **Proponente:** PF ou CNPJ, e quem está no time, com os perfis (Capacidade = peso 2).
2. **Contatos** para 3–5 testes com usuários.
3. **Uma notificação real do SICAR**, anonimizada (melhora muito o D1).
4. **Quantos desafios submeter:** recomendado D3 + D1, com D2 condicionado ao go de 30/12.
5. **Snapshots diários:** rodar no Mac (precisa ficar ligado) ou num servidor (o mesmo do Docker/Cloudflare do deploy).

## 6. Riscos e mitigação
| Risco | Mitigação |
|---|---|
| WFS do SICAR cai ou bloqueia a coleta | Retry/backoff já implementado; coletar em horário de baixa; o snapshot existente garante a demo |
| Benchmark não favorece o estático em bytes | Pitch centrado no que é verdade: lote, agregação, histórico, qualidade, concorrência, carga zero no SICAR |
| D1 sem payload real da retificação dinamizada | Adaptador + dados sintéticos sobre geometrias reais, declarado no pitch |
| D2 tecnicamente arriscado para júri especialista (FBDS) | Escopo de 1 município × 1 classe; métricas Olofsson; go/no-go em 30/12 |
| Colisão com o roadmap oficial (DSP, UFMG) | Posicionar sempre como módulo/extensão, com PR proposto |
| Prazo | D3 primeiro e completo; D2 é opcional por desenho |

## 7. Modo de execução
Orquestrador (Opus) planeja, revisa e verifica; a execução fica com subagentes Sonnet, uma tarefa por vez por arquivo. Cada entrega passa por teste ou autoteste reexecutado pelo orquestrador antes de ser aceita. Commit ao fim de cada checkpoint.
