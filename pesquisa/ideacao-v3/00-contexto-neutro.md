### Desafio 1 — Retificação do CAR pelo Pequeno Produtor ("Seu Raimundo")
- **Problema:** +8M imóveis, >80% até 4 módulos fiscais, ~600 mil cadastros analisados aguardando atendimento às notificações.
- **Obrigatórios / Esperados:** Código aberto, **Linguagem Simples (Guia Federal)** (obrigatório), acessibilidade **eMAG e WCAG 2.2 Nível AA** (obrigatório), foco mobile/offline-first, integração/expansão alinhada ao **Meu Imóvel Rural (MIR)**, comunicação em momentos críticos (Pronaf, seguro rural).
- **PROIBIDO ("O que NÃO Queremos"):**
  - Chatbots genéricos ou desacoplados sem integração efetiva com SICAR/MIR.
  - Aplicativos móveis proprietários que criem ecossistemas paralelos fora da arquitetura oficial do Governo Federal.
  - Gamificação superficial que ignore a gravidade jurídica do cadastro.

### Desafio 2 — Atualização das Bases de Referência Geoespaciais ("Luana", Analista Estadual)
- **Problema:** +5,4M imóveis dependem de cartografia de referência; bases levam +2 anos e milhões de reais para atualizar, gerando retrabalho manual nos estados (APP, vegetação nativa, hidrografia, uso consolidado 2008, infraestrutura).
- **Esperados:** Código aberto, fontes prioritariamente gratuitas (Sentinel, CBERS, NICFI/PlanetScope), metodologia transparente com acurácia explícita (**PEC-PCD**, **OGC** WMS/WFS/WCS), IA para super-resolução, remoção de nuvens e mosaicos, incorporação contínua de desmatamento, integração aos módulos de análise do SICAR.
- **PROIBIDO ("O que NÃO Queremos"):**
  - Sobreposição ou retrabalho nas análises estaduais / inconsistências na malha fundiária consolidada.
  - *Vendor lock-in* que impeça transferência total de tecnologia ou evolução pelo Governo.
  - Software proprietário fechado com licenciamento recorrente incompatível com a gestão pública.

### Desafio 3 — Ampliação do Acesso aos Dados do CAR ("Fernando", Pesquisador / Fiscal / Mercado)
- **Problema:** centenas de milhares de requisições mensais, base de vários terabytes, downloads completos sobrecarregando o SICAR, instabilidade, burocracia e dicionários de dados insatisfatórios.
- **Esperados:** Código aberto, APIs granulares eliminando download completo, filtros avançados pré-download (ex.: analisados no último mês, imóveis com área a recompor), algoritmos de classificação/qualificação/clusterização automática, dashboard gerencial em linha do tempo de gargalos (MGI/SFB), NLP/Central de Conhecimento, conformidade **LGPD** e **e-PING**.
- **PROIBIDO ("O que NÃO Queremos"):**
  - Propostas puramente normativas, conceituais ou *nudges* sem componente tecnológico funcional e testável.
  - Redesign visual superficial de front-end desacompanhado de reestruturação técnica, otimização de banco de dados e ganho real de performance no backend.

## Critérios de avaliação (nota 1–5)
1. Aderência ao desafio — peso 2 (1º desempate)
2. Capacidade para desenvolver a solução — peso 2 (2º desempate)
3. Criatividade e inovação — peso 1
4. Potencial de escala — peso 1
5. Viabilidade financeira (orçamento público, sem custo recorrente abusivo) — peso 1

## Formato
Fase 1 (até 22/01/2027): formulário + vídeo de protótipo (≤3 min) + vídeo de pitch (≤3 min). Comitê técnico com MGI, Dataprev, FBDS, SFB, órgãos estaduais (IEF-MG, Ibram-DF, INEA-RJ). Até 15 selecionadas (mín. 2 por desafio) para aceleração. Código aberto obrigatório (CAR como Bem Público Digital, projeto CAR DPG financiado pela Noruega/NICFI). Ciclo anterior: haCARthon (jun/2026), onde ideias de chatbot/WhatsApp/linguagem simples/assistente de preenchimento ficaram muito saturadas no tema produtor.
