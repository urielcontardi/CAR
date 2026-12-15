# CAR — InovaCAR (Ciclo 1 · Edital nº 299/2026)

Repositório central de pesquisa primária, auditorias ao vivo, PoCs funcionais, benchmarks e materiais de submissão para o edital **[InovaCAR: Soluções para o Futuro do Cadastro Ambiental Rural — Ciclo 1](https://desafios.enap.gov.br/desafios/inova-car/)** (MGI, FBDS, Enap, Impact Hub Brasil · Recursos: Governo da Noruega / NICFI).

> **Prazo final da Fase 1:** **22/01/2027** *(meta interna: 20/01/2027)*  
> **Cláusula 4.4:** até **1 solução por desafio** (D1, D2 e D3) · **Premiação total:** R$ 990 mil (até R$ 150 mil/equipe · 0% equity)

---

## Painel Rápido de Resultados Medidos & Demos ao Vivo (V2 — 13/12/2026)

| Desafio | Solução & Demo HTTPS | Escala Real Auditada | Principal Ganho Medido |
| :---: | :--- | :--- | :--- |
| **Hub** | [**Central & Relatório Visual**](https://car.contardi.dev) | Relatório executivo interativo (`/relatorio`) | Consolidação de provas, comparativo haCARthon e links diretos |
| **D3** | [**OpenCAR Engine**](https://car-d3.contardi.dev) ([doc](pocs/desafio-3/README.md)) | **16.457 imóveis reais** (**9 UFs · 5/5 regiões · 4 biomas**: `AC, ES, MA, MG, MT, PA, PI, PR, RO`) × **3.500 Embargos IBAMA** × **3.012 PRODES** × **107 TIs FUNAI** | **355 impedimentos CMN reais** (275 IBAMA · 80 PRODES · 20 TIs) em **6,65 MB GeoParquet** · **50 usuários simultâneos em 1,05s (-96,1% banda)** · 100% OGC & LGPD |
| **D2** | [**RefCAR-EO**](https://car-d2.contardi.dev) ([doc](pocs/desafio-2/README.md)) | **27.183,6 ha reais** em **3 biomas** (RO, MT, PR) + **29 imóveis aprovados SEDAM-RO** | **79,3% dos imóveis poupados da fila manual da Luana** · **96,56% do território poupado** · **97,17% acurácia** · **INPE CBERS-4A 2m gratuito (R$ 0,00)** |
| **D1** | [**MIR-Concilia**](https://car1.contardi.dev) ([doc](pocs/desafio-1/README.md)) | Casos reais de sobreposição **PR (20,0%)** e **AC (20,3%)** + upload GeoJSON 100% offline | **+59,1 pts Flesch pt-BR** (16,3 → 75,4) · **-61,8% palavras/frase** · **100% WCAG 2.2 AA / eMAG** · conciliação de divisa 20% → 0% |

---

## Índice Completo de Documentos

### Relatórios, Pitches & Estratégia (`docs/`)
- [**Relatório Executivo Visual (HTML / Exportável PDF)**](docs/relatorio-executivo-inovacar.html)
- [01 — Regras do Edital nº 299/2026, Pesos e Proibições](docs/01-regras-do-edital.md)
- [02 — Avaliação Crítica dos Dossiês Anteriores (*CAR Claro* vs *CAR Delta*)](docs/02-avaliacao-dossies.md)
- [03 — Plano de Ataque Geral (até 20/01/2027)](docs/03-plano-de-ataque.md)
- [04 — Matriz de Oportunidades e Especificação das 3 PoCs](docs/04-matriz-oportunidades-e-pocs.md)
- [05 — Plano de Scripts Contínuos (14–21 dias)](docs/05-scripts-longa-duracao-pitch.md)
- [06 — Painel Consolidado de Provas & Benchmarks para o Pitch](docs/06-provas-e-benchmarks-pitch.md)
- [07 — Roteiros dos Vídeos (≤ 2m50s cada)](docs/07-roteiros-videos-3min.md)
- [**08 — Pitches Prontos para Falar (< 3 min) & Plano de Escala Profunda**](docs/08-pitch-pronto-e-plano-escala.md)
- [**09 — Respostas Prontas para o Formulário Oficial (5 Critérios × 3 Desafios)**](docs/09-respostas-formulario-oficial.md)

### V3 — Estratégia atual (15/12/2026)
- [**12 — Estratégia para vencer (ideias refinadas, princípios, o que remover do V2)**](docs/12-estrategia-para-vencer.md)
- [**11 — Plano completo de execução até 20/01/2027**](docs/11-plano-execucao.md)
- [10 — Diagnóstico honesto das PoCs V2](docs/10-plano-reboot-pocs.md)
- [Ideação V3: 7 pesquisas independentes + síntese](pesquisa/ideacao-v3/README.md)

### Pesquisa Primária (`pesquisa/`)
- [Auditoria ao Vivo de Sistemas CAR/SICAR](pesquisa/auditoria-sistemas/01-sondagem-inicial.md)
- [Análise Competitiva do haCARthon (Jun/2026) e Repositórios GitHub](pesquisa/hacarthon-2026/analise-concorrencia-e-lacunas.md)
- [Benchmarks Internacionais Aplicáveis (Holanda, Nova Zelândia, Espanha, Índia, UK)](pesquisa/benchmarks-internacionais/referencias-d1-d2-d3.md)

### PoCs Funcionais (`pocs/`)
- `pocs/desafio-1/` — **MIR-Concilia** (Web Component Gov.br Offline-First + Motor Lei 12.651 + Auditoria WCAG/Flesch)
- `pocs/desafio-2/` — **RefCAR-EO** (Pipeline STAC Sentinel-2 + INPE CBERS-4A 2m + Visualizador 3 Biomas)
- `pocs/desafio-3/` — **OpenCAR Engine** (OGC API - Features + GeoParquet + DuckDB + CAR Delta + Gargalos MGI/SFB + Monitor Contínuo)
