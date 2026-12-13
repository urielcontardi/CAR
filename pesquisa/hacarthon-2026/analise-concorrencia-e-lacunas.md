# Análise Competitiva — haCARthon (Jun/2026) & Ecossistema Open-Source do CAR

> **Data:** 13/12/2026  
> **Fontes verificadas:** Catálogo oficial das 40 finalistas e 190 notas do haCARthon (Enap), inspeção direta dos repositórios GitHub (`Felipesilva1978/CARVMP`, `EdemarSantos/haCARthon2026`, `Gui-Rondon/geohub-brasil-geo`, `Zeugh-eth/CarFramework`, `farmanalytica/meucadastrorural`, `MarcusFernando/guias-dados-publicos-br`).

---

## 1. O que a Banca Premiou no haCARthon (Padrão de Notas 9,00–9,63)

| Pos. | Nota | Trilha (2026) | Projeto | Núcleo da Solução | Lição para o InovaCAR (Ciclo 1) |
| :-: | :-: | :-: | :--- | :--- | :--- |
| **1º** | 9,63 | 1 | **MeuCAR** | Prevenção de erro no preenchimento/geometria, assistente com RAG/linguagem adaptada, alerta de sobreposição, apoio humano, offline. | Impedir erro verificável **antes** de protocolar vale muito; o campo de "assistente + checklist" já está saturado. |
| **2º** | 9,13 | 1 | **CAR Vivo** (`CARVMP`) | Camada de comunicação ativa (WhatsApp/e-mail/Telegram), tradução de juridiquês com IA, recondução ao SICAR. MIT open-source. | **Sobreposição quase total com o *CAR Claro* original.** Arquitetura assumia mock na integração SICAR. Não repetir essa tese. |
| **3º** | 9,07 | 2 | **CARClick** | Plugin QGIS que cruza Planet atual + SPOT 2008 para uso/cobertura por imóvel. | Melhor referência de demo objetiva (1 entrada → 1 operação → 1 saída), mas opera imóvel a imóvel manualmente; espaço aberto para **escala em lote + auditoria PEC-PCD**. |
| **4º** | 9,04 | 1 | **Carlos** | Tradução contextual de termos técnicos/jurídicos durante o cadastro oficial. | Reforça valor de atuar **embutido no fluxo oficial** (não em app paralelo). |
| **5º** | 9,00 | 3 | **CARtrilha** | Educação ambiental por imóvel com dados públicos, áudio e trilhas. | Trilha 3 antiga era educação; o **Desafio 3 atual (Acesso a Dados/Performance)** é inédito e subexplorado. |

---

## 2. Distribuição Histórica e Onde Está a Assimetria de Concorrência

- **Trilha 1 (Simplificar/Produtor):** 78/190 propostas (**41,1%**), 20 no Top 40, 8 no Top 10. Altíssima saturação de ideias de WhatsApp, áudio, linguagem simples e checklist (MeuCAR, CAR Vivo, ConectaCAR 6º, DescompliCAR 7º, CARVOX 10º, CAR Reverso 17º, CAR Fácil 30º).
- **Trilha 2 (Geodados/Bases de Referência):** 65/190 propostas (**34,2%**), 13 no Top 40, **apenas 1 no Top 10 (CARClick)**. Alta barreira técnica faz a maioria das propostas ficar rasa — oportunidade enorme no InovaCAR, que garante **mínimo 2 selecionadas por desafio**.
- **Desafio 3 atual (Acesso aos Dados do CAR):** **não existia com esse escopo no haCARthon** (a antiga Trilha 3 era educação/legislação). Concorrência com código real de engenharia de dados geoespaciais tende a ser muito mais técnica e focada em performance real.

---

## 3. Projetos Abertos Inspecionados no GitHub (O que Já Existe em Código)

1. **`Felipesilva1978/CARVMP` (CAR Vivo — 2º lugar haCARthon):** README e arquitetura verificados. Foco em comunicação ativa multicanal + tradução de juridiquês. Evidencia que a análise dinamizada processa 20–30 mil cadastros/dia, mas a fila trava na resposta do produtor (~6/dia manual). *Conclusão:* não competir fazendo outro notificador genérico.
2. **`farmanalytica/meucadastrorural` (★13, TypeScript):** consulta pública 100% estática no GitHub Pages consumindo GeoJSON em chunks num bucket S3 + WFS `geoserver.car.gov.br` + download KML/APP. *Conclusão:* um simples visualizador estático de mapa com download KML **já existe aberto**. Para o Desafio 3, precisamos entregar salto real de **engenharia de dados (GeoParquet + DuckDB + OGC API Features + PMTiles + filtros pré-download + qualificação/clusterização + deltas/gargalos)**.
3. **`Gui-Rondon/geohub-brasil-geo` (GeoHub Brasil — 65º haCARthon):** plataforma que cruza a geometria do imóvel contra bases públicas (MapBiomas, TIs, UCs, embargos, SIGEF). *Conclusão:* cruzamento simples por imóvel já é conhecido; diferencial no D2/D3 exige escala, automação e métricas formais (PEC-PCD ou redução mensurável de banda/latência).
4. **`EdemarSantos/haCARthon2026` (Ibicatu — 11º haCARthon):** pré-preenchimento com fontes públicas para revisão no MIR.

---

## 4. Espaços em Branco de Alto Valor (Onde Podemos Ganhar)

- **No Desafio 1:** **Conciliação Territorial de Sobreposições entre Vizinhos + Validador Determinístico Offline (≤4 MF)** como **Web Component plugável ao MIR** (Design System Gov.br + WCAG 2.2 AA). Quase ninguém resolveu de forma estruturada o conflito de divisa entre pequenos produtores sem internet.
- **No Desafio 2:** **Pipeline Automático *Change-First* em Lote** usando **INPE Brazil Data Cube (CBERS-4A 2m + mosaicos Sentinel-2 gratuitos)** + detecção de mudança/desmatamento + **auditoria automática de acurácia PEC-PCD** + saída OGC/SICAR-ready. Vai muito além de plugin manual imóvel a imóvel.
- **No Desafio 3:** **Infraestrutura Cloud-Native Geospatial do CAR** (**GeoParquet + DuckDB Spatial + OGC API Features + PMTiles**) unindo: (a) API granular com filtros pré-download que reduz >85% de banda/latência frente a WFS/GeoJSON bruto, (b) motor automático de qualificação/clusterização e detecção de anomalias/sobreposições, (c) módulo **CAR Delta** (changesets entre versões) e (d) **dashboard gerencial de linha do tempo de gargalos** (MGI/SFB).
