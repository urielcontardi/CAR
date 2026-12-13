# 02 — Avaliação Crítica dos Dois Dossiês Anteriores

> **Data:** 13/12/2026  
> **Escopo:** Auditoria objetiva de `dossie_completo_startup_2027.md` (*CAR Claro*) e `InovaCAR-dossie-completo-2026-12-13.md` (*CAR Delta*) contra o Edital nº 299/2026, o Briefing e o histórico do haCARthon (jun/2026).

---

## 1. Dossiê 1 — *CAR Claro* (`dossie_completo_startup_2027.md`) — Desafio 1

### Resumo da Tese
Monitoramento recorrente de CAR + tradução de notificações em Linguagem Simples + WhatsApp (texto/áudio) + PWA offline-first plugável ao MIR + pacote de retificação, monetizado por assinatura SaaS/MRR.

### Pontos Fortes
- Boa consciência das premissas obrigatórias do D1 (**Linguagem Simples**, **WCAG 2.2 AA / eMAG**, **offline-first**, **código aberto no núcleo**).
- Boa narrativa de negócio sustentável (relevante na Fase 2 / Aceleração).
- Disciplina clara de tempo de vídeo e entregas.

### Riscos Críticos e Fragilidades
1. **Altíssima saturação frente ao haCARthon (jun/2026):** a antiga Trilha 1 teve 78 das 190 propostas (41,1%) e os projetos premiados (**MeuCAR 1º**, **CAR Vivo 2º**, **ConectaCAR 6º**, **DescompliCAR 7º**) já exploraram assistente no WhatsApp, áudio, mapa de sobreposição, checklist e linguagem simples. Reapresentar o mesmo desenho sem um corte técnico inédito corre risco de soar repetitivo para a banca.
2. **Zona de perigo com "O que NÃO Queremos" (Briefing, p. 6):** o edital veta explicitamente *chatbots desacoplados* e *apps paralelos fora do MIR*. Hoje **não há API pública aberta** para ler a caixa de notificações privada na Central do Proprietário ou protocolar retificação automaticamente via terceiros — logo, a demonstração dependeria de upload manual ou mock exatamente na parte central da promessa.
3. **Exageros sem comprovação:** o briefing fala em ~600 mil cadastros analisados aguardando atendimento a notificações, mas isso **não prova** que todos estejam com crédito rural bloqueado nem que sejam demanda pagante imediata. Projeções de MRR e preços não foram testados em campo.

### Veredito sobre o *CAR Claro*
**Não seguir como está.** Só faz sentido competir no Desafio 1 se, após a Fase 1 de pesquisa, encontrarmos um gargalo **específico, verificável e ainda pouco resolvido** (ex.: módulo embeddable/Web Component real de conciliação de sobreposição de divisa offline ou validação determinística de inconsistências do arquivo `.car`/GeoJSON + pré-conferência documental estritamente alinhada ao fluxo real do MIR/Retificação Dinamizada).

---

## 2. Dossiê 2 — *CAR Delta* (`InovaCAR-dossie-completo-2026-12-13.md`) — Desafio 3

### Resumo da Tese
API aberta (inspirada no *LINZ Changeset API* da Nova Zelândia) que entrega apenas os perímetros declarados do CAR que mudaram entre duas publicações comparáveis, com antes/depois, área alterada e proveniência verificável.

### Pontos Fortes
- **Rigor investigativo exemplar:** leitura das 40 finalistas e 190 notas do haCARthon, consulta real aos sistemas (Consulta Pública federal e ArcGIS do IAT-PR), separação rigorosa entre **Verificado**, **Relato**, **Hipótese** e **Pendente**.
- **Escolha estratégica inteligente do Desafio 3:** opera **100% sobre dados públicos**, sem depender de login gov.br ou credenciais privadas de retificação.
- **Benchmark internacional legítimo:** LINZ (NZ), PDOK/Kadaster (NL), Rural Land Changes (UK) e SIGPAC (ES).

### Lacunas Críticas a Resolver
1. **Risco existencial não provado:** até agora **não existem duas versões reais comparáveis da mesma série temporal** obtidas e comparadas. A diferença observada (972 no portal federal vs 971 no IAT-PR) vem de fontes distintas e **não serve como evidência**. Sem duas versões reais da mesma série + ao menos uma mudança auditável + benchmark medido, a PoC perde força em **Capacidade (peso 2)**.
2. **Escopo possivelmente estreito demais frente ao Briefing do D3:** o Briefing do Desafio 3 destaca múltiplas dores de alto valor:
   - APIs granulares eliminando download completo;
   - Filtros avançados pré-download (ex.: analisados no último mês, imóveis com área a recompor);
   - Algoritmos de **classificação, qualificação e clusterização** automática de imóveis;
   - **Dashboard gerencial de linha do tempo** para monitoramento de gargalos (MGI/SFB);
   - Redução drástica de largura de banda e carga no SICAR.
   Precisamos investigar se um **motor Cloud-Native Geospatial completo** (ex.: GeoParquet particionado + DuckDB Spatial + OGC API Features + PMTiles + Changesets/Diffs + Qualificação/Clusterização) é muito mais forte e resiliente do que depender só de um diff histórico.
3. **Desafio 2 ignorado:** não houve investigação aprofundada do Desafio 2 (bases de referência geoespaciais), que possui alta barreira técnica e garantia mínima de **2 vagas na Fase 2**.

### Veredito sobre o *CAR Delta*
**Base sólida de pesquisa, mas ainda não é a tese final fechada.** A primeira missão prática no D3 é testar se conseguimos **snapshots reais versionados** (Base dos Dados via free tier/BigQuery, arquivos históricos públicos ou múltiplas extrações estaduais/federais) e comparar o valor do *CAR Delta* contra uma arquitetura mais abrangente de acesso granular + qualificação + redução de carga no SICAR.

---

## 3. Conclusão Estratégica da Auditoria

| Dimensão | Dossiê 1 (*CAR Claro* — D1) | Dossiê 2 (*CAR Delta* — D3) | Lacuna Comum |
| :--- | :--- | :--- | :--- |
| Alinhamento ao Edital | Médio (risco com proibições do D1) | Alto (D3, dados públicos) | Desafio 2 não foi explorado |
| Prova Técnica Atual | Nenhuma (conceitual) | Parcial (1 geometria IAT-PR) | Nenhum benchmark medido ainda |
| Diferenciação vs haCARthon | Baixa (muito sobreposto) | Alta (nicho técnico claro) | Faltam testes práticos nos portais estaduais/federais e benchmarks globais de D2 |
| Decisão Agora | **Pausar / redesenhar após pesquisa** | **Validar viabilidade de snapshots + ampliar análise do D3** | **Executar Fase 1 completa nos 3 desafios antes de fechar PoCs** |
