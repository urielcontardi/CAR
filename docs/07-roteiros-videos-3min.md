# 07 — Roteiros Calibrados dos Vídeos (≤ 2m50s cada — Limite Edital: 3m00s)

> **Regra do Edital (Cláusula 6.2–6.3):** 1 vídeo `.mp4` do **Protótipo** (até 3 min) + 1 vídeo `.mp4` do **Pitch** (até 3 min) por desafio submetido. Vídeos acima de 3 min são cortados na avaliação.  
> **Foco absoluto nos pesos (Cláusula 7.10):** **Aderência (Peso 2)** + **Capacidade de Desenvolvimento (Peso 2)** = 4 de 7 pontos e dois primeiros critérios de desempate.

---

## DESAFIO 3 — *OpenCAR Engine* (Prioridade #1)

### Vídeo Protótipo (2m45s — 100% tela real funcionando, zero slide estático)
- **0:00–0:20 (A Dor ao Vivo):** mostra `geoserver.car.gov.br` recusando conexão em 40ms + fragmentação de 5 estados em 4 regiões (PR, ES, AC, MT, RO) onde o usuário precisaria baixar arquivos gigantes de 5–10 MB só para filtrar dezenas de imóveis.
- **0:20–1:05 (Consulta Granular + Economia Real na Tela):** abre `http://127.0.0.1:8000` (OpenCAR Engine), filtra **AC / Amazônia Legal** com **sobreposição crítica ≥5%**, depois **PR / Cornélio Procópio ≤4 MF aguardando notificação**, mostrando ao vivo nos 4 cards: **98,4% menos banda** (1.586 KB → 24,9 KB) e **~50 ms de latência**, exportando GeoParquet e CSV em 1 clique.
- **1:05–1:40 (Interoperabilidade OGC + Dashboard de Gargalos MGI/SFB):** abre `/docs` (OpenAPI) e `/ogc/collections` (OGC API - Features padrão aberto compatível com QGIS/bancos — zero dado pessoal/LGPD) + mostra a tabela gerencial harmonizada das 5 UFs (AC 81,8% sobreposição crítica; PR 54,4%; ES 20,2%; RO 17,8%).
- **1:40–2:15 (Stress Test & Motor CAR Delta):** roda no terminal `benchmark_concorrencia.py` ao vivo mostrando **50 usuários simultâneos em 0,82s (100% sucesso, 218 MB → 6,02 MB = -97,24% banda)** + resultado 4/4 do motor **CAR Delta** (estilo LINZ, zero falso positivo em vértices reordenados).
- **2:15–2:45 (Código Aberto & Reprodutibilidade):** mostra estrutura do repositório open-source, 0 custo de licença proprietária e encerramento direto.

### Vídeo Pitch (2m45s)
- **0:00–0:35 (Dor Provada em Números):** 8,4 milhões de imóveis no CAR, exigências de crédito rural do CMN/Banco Central e nossa auditoria real em **5 estados / 8.463 imóveis**: GeoServer federal fora do ar em 40ms, 7 de 12 portais estaduais quebrados/incompatíveis e até **81,8% de sobreposição crítica** na Amazônia.
- **0:35–1:15 (Solução):** *OpenCAR Engine* — inspirado na Holanda (**PDOK / OGC API Features + GeoParquet**) e na Nova Zelândia (**LINZ Changeset API**). Em vez de baixar o oceano inteiro, bancos, fiscais e pesquisadores filtram no backend antes de baixar; gestores do MGI/SFB ganham raio-X nacional de gargalos.
- **1:15–1:55 (Evidência & Capacidade — Peso 2):** já está rodando hoje sobre **8.463 imóveis reais em 5 estados e 3 biomas** com **100% de paridade**: **-97,2% de banda sob 50 usuários simultâneos**, **37–65 ms** de latência e **-70% em armazenamento**.
- **1:55–2:25 (Escala & Viabilidade Financeira):** 100% código aberto (DuckDB + GeoParquet + FastAPI), roda em object storage barato sem licença comercial, zero *vendor lock-in*, conformidade total LGPD e e-PING.
- **2:25–2:45 (Plano Fase 2):** escalar para todas as 27 UFs + série histórica contínua de deltas com MGI/SFB/Dataprev.

---

## DESAFIO 2 — *RefCAR-EO* (Prioridade #2)

### Vídeo Protótipo (2m45s)
- **0:00–0:25 (Dor Real):** mapas de referência levam +2 anos e milhões para atualizar, causando falsos positivos na Análise Dinamizada e fila manual para a analista estadual (*Luana*).
- **0:25–1:15 (Pipeline ao Vivo + Visualizador 3 Biomas):** mostra o terminal rodando `refcar_eo_pipeline.py` sobre a **Amazônia Legal (RO — 12.132 ha em 75,5s)** e abre `pocs/desafio-2/web/index.html` alternando entre **Amazônia (RO)**, **Cerrado (MT)** e **Mata Atlântica (PR)** — todos com **100% de cobertura livre de nuvens** e **5 cenas gratuitas brasileiras do CBERS-4A 2m (INPE BDC)** confirmadas até out/2026!
- **1:15–1:55 (Ganho *Change-First* + Alertas OGC no Satélite):** mostra no mapa de satélite os **11 polígonos de alerta OGC (≥0,5 ha)** gerados automaticamente em Rondônia — destacando que **>96% do território foi poupado de remapeamento**.
- **1:55–2:30 (Auditoria Transparente & PEC-PCD):** mostra o relatório `relatorio_refcar_eo.json` validado com **holdout espacial estrito** contra a camada oficial aprovada da SEDAM-RO (**97,17% de acurácia global, Kappa 0,641**) + enquadramento **PEC-PCD Classe A 1:10.000/1:25.000** via fusão CBERS-4A 2m.
- **2:30–2:45 (Zero Lock-In):** R$ 0,00 de licença, código aberto, exportação OGC pronta para QGIS/SICAR.

### Vídeo Pitch (2m45s)
- Mesma espinha dorsal: **Dor (+2 anos e milhões / falsos positivos na Análise Dinamizada)** → **Solução (*Change-First* com satélites 100% gratuitos Sentinel-2 + INPE CBERS-4A 2m)** → **Provas reais em 3 biomas (Amazônia, Cerrado, Mata Atlântica: >96% poupado, 97,17% acurácia vs SEDAM-RO, R$ 0,00 de licença)** → **Escala nacional + Plano Fase 2 com OEMAs/SFB/FBDS**.

---

## DESAFIO 1 — *MIR-Concilia* (Prioridade #3)

### Vídeo Protótipo (2m45s)
- **0:00–0:25 (Dor Real):** 89% a 98% dos imóveis auditados são pequenos produtores (≤4 MF) e 54% (PR) a 82% (AC) têm sobreposição crítica de divisa — travados por juridiquês e falta de internet na roça.
- **0:25–1:10 (Módulo Gov.br Offline-First + Acessibilidade):** abre `pocs/desafio-1/web/index.html`, ativa **Modo Offline no DevTools**, mostra os **2 casos reais** (Bandeirantes/PR 0,45 MF com 20,0% de conflito e Acrelândia/AC 0,52 MF com 20,3% de conflito), alterna **Alto Contraste / A+ / Ouvir em Voz Alta offline**.
- **1:10–1:55 (Motor Determinístico Lei 12.651 + Conciliação de Divisas):** destaca os chips legais **Art. 67 (dispensa RL pré-2008)** e **Art. 61-A (faixa APP 5m)** calculados sem alucinação de IA, mostra o mapa vetorial real da faixa vermelha de conflito, clica no **Convite de Conciliação pelo WhatsApp** e baixa o **Pacote Validado para o Meu Imóvel Rural (MIR)**.
- **1:55–2:35 (Prova Numérica Flesch + WCAG):** mostra o resultado de `auditoria_wcag_e_legibilidade.py` (**+59,1 pontos Flesch pt-BR**: de 16,3 universitário para 75,4 Ensino Fundamental I; **100% WCAG 2.2 AA / eMAG**).
- **2:35–2:45 (Conformidade Total):** Web Component aberto plugável ao MIR (zero app paralelo, zero chatbot genérico).
