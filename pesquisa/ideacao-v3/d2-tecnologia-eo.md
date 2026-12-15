# Desafio 2: tecnologia de Observação da Terra (EO) + IA, estado da arte em dez/2026

Lente: o que existe de aberto e gratuito hoje, com número. Pesquisa feita só a partir do brief neutro e de fontes web. O que não pude confirmar está marcado como **[não verificado]**.

## 0. Fatos que mudam o jogo (leia primeiro)

1. **NICFI/Planet gratuito acabou.** Acesso livre encerrou em jan-abr/2025. A Noruega cancelou a licitação da fase seguinte em 09/09/2025. Planet vende o "Tropical Forest Observatory" (cerca de US$ 1.800/ano/usuário no início de 2025). Restou um piloto limitado no Global Nature Watch, só Amazônia, só perto de alertas, até 25/05/2027. Quem propuser "mosaico NICFI" depende de algo que não existe mais. Fontes: [nicfi.no](https://www.nicfi.no/2025/09/09/norway-cancels-procurement-for-tropical-forest-satellite-data-program/), [GNW](https://www.globalnaturewatch.org/blog/data-and-tools/planet-imagery-changes-gfw/), [Planet TFO](https://www.planet.com/pulse/tropical-forest-observatory-for-reducing-and-reversing-tropical-deforestation/).
2. **O SFB já tem um método vigente.** A Nota Técnica do SFB (2026) manda os estados construírem as bases com **PlanetScope Brasil MAIS 4,77 m** (gratuito só para órgãos públicos, via PF/MJSP), escala 1:25.000, área mínima 1,56 ha, hidrografia por MDE (ALOS PALSAR) corrigida por interpretação visual (FIP-CAR), hierarquia de sobreposição Servidão > Hidrografia > APP hídrica > Relevo > Cobertura. Sentinel-2 entra só como apoio. Ou seja, o gargalo é humano e de insumo comercial. [Nota Técnica SFB](https://www.gov.br/florestal/pt-br/centrais-de-conteudo/publicacoes/documentos/4_nota_tecnica_sfb.pdf/@@display-file/file). Não consegui abrir o PDF (HTTP 401), então usei o resumo da busca. Antes de citar na submissão, confira o texto.
3. **Google lançou em abr/2026 o Brazil Forest Imagery Dataset 2008** (SPOT 2/4/5, 5 m visual e 10 m analítico, linha de base de 22/07/2008), feito com MGI e MMA. Cobertura média 68% do Brasil e 93% nos 5 estados do Arco do Desmatamento, com lacunas no Sul e Leste. Acesso por formulário no Earth Engine. A licença permite uso e derivados mas **não permite redistribuir o conjunto isolado**. Isso é exatamente o risco de lock-in do edital. Quem propuser usá-lo precisa tratá-lo como insumo opcional e ter plano B em Landsat 5. [catálogo EE](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_BRAZIL_FOREST_2008_V1_ANALYTIC), [blog Google](https://blog.google/intl/pt-br/produtos/apresentando-um-novo-mapa-com-imagens-de-satelite-para-ajudar-a-proteger-florestas-brasileiras/).
4. **CBERS-4A**: operacional (estendido), fim de vida previsto dez/2026 segundo o CEOS. WPM tem 2 m pan e 8 m multiespectral, faixa de 92 km, revisita de 31 dias. O INPE distribui de graça, com produto fusionado 2 m RGB em COG atualizado diariamente (STAC `CB4A-WPM-PCA-FUSED-1`). CBERS-6, com SAR banda X, só em 2028. Não dá para basear um sistema contínuo no CBERS-4A, mas ele serve como imagem de verdade-terreno e de validação. [INPE CBERS-4A](https://data.inpe.br/dados/cbers-4a/), [eoPortal](https://www.eoportal.org/satellite-missions/cbers-4a), [STAC INPE](https://data.inpe.br/stac/browser/).

## 1. Tecnologias com números

### 1.1 Embeddings anuais pré-computados (o maior ganho de custo)

| Produto | Fato | Número | Fonte |
|---|---|---|---|
| AlphaEarth Foundations (AEF), `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL` | 64 dim, 10 m, 2017-2024, CC-BY 4.0, no Earth Engine | Erro 23,9% menor que o 2º melhor com treino completo. 10,4% com 10 amostras/classe. 4,2% com 1 amostra. Mudança de cobertura (LCMAP): 78,4% de acurácia balanceada vs 72,0%. Ganho com poucos rótulos é **estatisticamente claro só em 5 a 8 de 15 testes** | [arXiv 2507.22291](https://arxiv.org/abs/2507.22291), [catálogo](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL) |
| AEF, avaliação independente (Yogyakarta) | 5 classificadores | 94% de acurácia global vs 82,5% (S2) e 83,1% (Landsat 9) | [Geoid 2026](https://journal.its.ac.id/index.php/geoid/article/download/8151/7749) |
| TESSERA (Cambridge, CVPR 2026) | 128 dim, 10 m, S1+S2, **pesos CC0, embeddings CC0, código MIT**, 2017-2025, GeoTessera | Espécies arbóreas F1 77,96 (AEF 76,90). Altura de dossel Bornéu RMSE 12,2 m vs 16,1 m. Perde de AEF em PASTIS-R com todos os rótulos | [arXiv 2506.20380](https://arxiv.org/html/2506.20380v7), [GitHub](https://github.com/ucam-eo/tessera) |
| OlmoEarth v1.3 (Ai2, 22/10/2026) | 64 e 128 dim, 10 m, 2023-2025 global (2017-2022 só alguns países), pesos e dados abertos (licença própria "OlmoEarth Artifact License") | Ai2 afirma melhor em 20 de 27 avaliações vs AEF e Tessera v2. **Auto-reportado, sem verificação independente**. Mudança (change detection) ainda "em breve" | [Ai2](https://allenai.org/blog/olmoearth-v1-3), [GitHub](http://github.com/allenai/olmoearth_pretrain) |

Leitura crítica para pitch: embeddings dão um classificador de uso e cobertura com poucas centenas de rótulos por estado, rodando em CPU, e a série anual comparável permite detectar mudança por distância no espaço de embeddings. **Limite**: série só desde 2017, então não serve para 2008. AEF depende do Earth Engine para acesso fácil, e isso é lock-in de infraestrutura. TESSERA (CC0) e OlmoEarth são os alternativos soberanos. Uma proposta forte usa o embedding como **intercambiável** e mostra isso.

### 1.2 Modelos de fundação "imagem" (Prithvi, Clay, Galileo, Copernicus-FM)

- Prithvi-EO-2.0 600M: até 8% acima da v1 no GEO-Bench, [arXiv 2412.02732](https://arxiv.org/abs/2412.02732). Galileo-Base lidera ranking médio em tarefas de pixel-série, mas o próprio Prithvi aparece mal em ranking de imagem. Copernicus-FM ([ICCV 2025](https://doi.org/10.1109/iccv51701.2025.00922)) cobre S1/S2/S3/S5P.
- Opinião: para este desafio, ajuste fino de ViT custa GPU e dá ganho marginal sobre embeddings pixel a pixel + classificador raso. Os embeddings são a escolha de menor risco. Fine-tuning só se justifica para segmentação de feições finas (hidrografia, infraestrutura).

### 1.3 Mapas de cobertura prontos e acurácia (baselines para bater ou herdar)

- **MapBiomas Coleção 10** (Landsat 30 m, 1985-2024): acurácia global nível 1 de 93,3-93,4%, nível 2 de 90,2%; floresta 96,6/95,1 (produtor/usuário), água 95,7/91,7, vegetação herbácea e arbustiva 80,2/75,9. Validação com 85.152 pontos/ano, 3 intérpretes, estratificação por cartas IBGE e declividade. [Apêndice de acurácia](https://brasil.mapbiomas.org/wp-content/uploads/sites/4/2025/08/Accuracy-assessment-Appendix-ATBD-Collection-10-v1-1.pdf). Observação: a Coleção 11 já aparece com apêndice de 2026, mas não li os números.
- **Dynamic World** (S2, 10 m, quase tempo real): 73,8% global (autor), 74,1% (validação independente), América do Sul 79,1%; grama e vegetação alagada são fracas. **ESA WorldCover 2021**: 76,7% global, América do Sul 77,9%, arbustivo 46% de acurácia do produtor. [Xu et al. 2024](https://doi.org/10.1016/j.rse.2024.114316), [PVR WorldCover](https://esa-worldcover.s3.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf). Conclusão: nenhum mapa global chega ao padrão exigido pelo CAR. O MapBiomas é o único de qualidade nacional, mas é 30 m e legenda própria, longe de "uso consolidado em 2008 por imóvel".
- **TerraClass 2008** (Landsat 5, Amazônia Legal): 76,6% (Kappa 0,67). É o patamar histórico que a proposta precisa superar com folga documentada. [INPE](https://www.gov.br/inpe/pt-br/area-conhecimento/unidade-amazonia/projetos-e-pesquisas/terraclass/projeto-terraclass-2008).

### 1.4 Super-resolução e fusão com radar

- **SEN2SR** (Aybar et al., RSE 2026): S2 para 2,5 m, código CC0, `pip install sen2sr`, pesos no Hugging Face. Camada final de restrição de baixa frequência (preserva a radiometria original). PSNR 37,01 dB (RGB+NIR x4, modelo Mamba), menor taxa de alucinação do comparativo. Em detecção de água por MNDWI, recall 0,788 vs 0,779 do S2 bruto: **ganho temático quase nulo**. [GitHub](https://github.com/ESAOpenSR/SEN2SR), [RSE](https://doi.org/10.1016/j.rse.2025.115222). Posição honesta: SR serve para **fotointerpretação humana** (a Luana edita em 1:10.000 e hoje usa Planet) e não para aumentar acurácia de classificação. Rotular como "imagem sintética, não medida" e nunca usar como evidência jurídica.
- **Fusão S1+S2** na Amazônia: Ferrari et al. (Swin-Unet) F1 0,92 em desmatamento sob nuvem; fusão sob nuvem se iguala ao óptico sem nuvem, e auditar só os 3% de pixels mais incertos sobe o F1 em 0,03 a 0,23. deFOREST: OA 0,942 (óptico+radar) vs 0,936 (óptico) e 0,872 (radar). [ISPRS 2023](https://isprs-annals.copernicus.org/articles/X-1-W1-2023/999/2023/isprs-annals-X-1-W1-2023-999-2023.pdf), [SBSR 2025](https://proceedings.science/proceedings/100540/_papers/197458/download/abstract_file1/galoa-proceedings-sbsr-2025-enhancing-deforestation-detection-leveraging-sar-and-optical-ima.pdf), [deFOREST](https://doi.org/10.1109/tgrs.2026.3689741). Ideia reaproveitável: **auditoria por incerteza** (humano revisa os 3% mais incertos).
- Remoção de nuvem por geração (difusão) é desnecessária. Com série anual de embeddings ou compósitos S1+S2 a nuvem some estatisticamente, sem inventar pixel.

### 1.5 Hidrografia a partir de MDE

| MDE | Viés (m) | RMSE (m) | Nota |
|---|---|---|---|
| Copernicus GLO-30 | 9,56 | 12,40 | viés de dossel (14,3 m em floresta) |
| FABDEM | 1,76 | 6,81 | estudo no Brasil mostrou que pode piorar o fluxo em área florestal com desmate pós-2015 |
| ANADEM (Brasil/América do Sul, GLO-30 corrigido por ML com GEDI) | 1,50 | 6,99 | em floresta viés de 0,40 m, mas subcorrige (erros negativos) |

[ANADEM, Remote Sensing 2024](https://www.mdpi.com/2072-4292/16/13/2321), [Brochado & Rennó 2024](https://www.mdpi.com/2072-4292/16/22/4332). A validação de drenagem do ANADEM foi em uma única sub-bacia do Tocantins-Araguaia com limiar de 5 km², e comparou só com o GLO-30. **Ninguém mostrou ainda cabeceiras de 1ª ordem com MDE global.** Evidência de LiDAR (Suécia): U-Net em MDE de 0,5 m acha 71% dos riachos naturais, mas com precisão de ~15% (muitos falsos positivos), F1 0,81 só em MDE muito fino na Finlândia. [Busarello 2025](https://doi.org/10.1016/j.cageo.2025.105875), [Koski 2023](https://doi.org/10.3390/rs15112776). Tradução: **MDE de 30 m não resolve riacho de 1-2 m de largura.** A Nota Técnica exige 1:25.000 e inclui só curso perene e intermitente. Máscara de água por S1/S2 série temporal detecta o que tem água. O resto é inferência com incerteza, a ser quantificada com predição conforme (a conformal de Westphal 2025 deu MCC 0,82 cobrindo só 24% dos pixels de rio, o que mostra o custo de ser honesto).

### 1.6 2008 (linha de base legal)

- Landsat 5 TM Collection 2 cobre 1984-2012, disponível no Earth Engine e no USGS. PRODES e TerraClass 2008 usaram cenas Landsat-5 de jul-set/2008. [EE Landsat 5](https://developers.google.com/earth-engine/datasets/catalog/landsat-5).
- Mapas de 2008 hoje são **estimativa de interpretação**, e a literatura (ICV, Mato Grosso) já avaliou acurácia do mapa de áreas consolidadas 2008 com implicações de regularização [ICV](https://www.icv.org.br/publicacao/the-2008-map-of-consolidated-rural-areas-in-the-brazilian-legal-amazon-state-of-mato-grosso-accuracy-assessment-and-implications-for-the-environmental-regularization-of-rural-properties/) **[não li os números]**.
- Embeddings não existem antes de 2017, mas existe o argumento temporal inverso: um fragmento que é floresta madura em 2017-2024 **sem distúrbio detectado em série Landsat (LandTrendr/CCDC) desde 2008** tem alta probabilidade de ser vegetação nativa em 2008. Vale para floresta; é fraco para regeneração de pasto e pousio.

### 1.7 Avaliação de acurácia e mudança contínua

- **Olofsson et al. 2014**: amostragem estratificada, 50-100 unidades por estrato de mudança, área estimada por amostra (não por contagem de pixel), matriz em proporção de área, IC 95%, evitar Kappa. No exemplo: mapa 18.000 ha de desmate, estimativa corrigida 21.158 ± 6.158 ha. **Olofsson 2020** recomenda estrato de buffer em volta das mudanças para capturar omissão. [RSE 2014](https://nottingham-repository.worktribe.com/OutputFile/728232), [RSE 2020](https://doi.org/10.1016/j.rse.2019.111492). Isto casa com o pedido de "acurácia explícita" do edital.
- CCDC/BFAST: detecção contínua em série Landsat/S2, maduros e abertos. Servem para o 2008 e para alerta, mas custam em área grande e tendem a tropeçar no ciclo agrícola.
- **UE, Area Monitoring System (CAP)**: sistema de "checks by monitoring" com Sentinel; produz sinal verde/amarelo/vermelho por parcela, e só amarelo/vermelho vai para humano. A auditoria do TCE europeu (Special Report 16/2022) é a referência de crítica. Não extraí números de redução de custo **[não verificado]**. Precedente conceitual forte: o semáforo por polígono. [JRC](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC128276/JRC128276_01.pdf), [TCE UE](https://www.eca.europa.eu/lists/ecadocuments/sr22_16/sr_big_data_in_cap_en.pdf).
- Outros precedentes (USDA CDL, AAFC Canadá, Indonésia, GFW): citei por conhecimento geral, **não pesquisei nesta sessão**. Antes de citar na submissão, verificar.

---

## 2. Cinco ideias, ordenadas por probabilidade de vitória

Critérios: Aderência (peso 2), Capacidade (peso 2), Criatividade, Escala, Viabilidade financeira (peso 1 cada). Notas esperadas entre 1 e 5.

### Ideia 1 (melhor): "Base viva por delta" — atualizar só o que mudou, e provar a acurácia por amostra

**Tese.** Não refazer a cartografia de referência a cada 2 anos. Tratar a base estadual homologada como **versão congelada** e rodar uma camada contínua que compara o estado atual com o estado de referência por distância de embeddings (TESSERA/OlmoEarth/AEF) + S1, e só emite **polígonos de mudança** com semáforo (verde/amarelo/vermelho, estilo AMS europeu). Verde herda a base antiga sem tocar. Amarelo e vermelho viram fila para a Luana, já pré-classificados com sugestão e incerteza. A cada ciclo, uma amostra estratificada de Olofsson gera o relatório de acurácia por estado com IC 95%. Saída em OGC (WMS/WFS/WCS e OGC API Features), com versionamento por data e `bbox`.

**Por que convence especialistas, não os deixa céticos.**
- Ataca diretamente o "O que NÃO queremos": zero sobreposição porque **não substitui a base do estado**, só propõe deltas que o analista aceita ou rejeita (o aceite vira rótulo de treino). Preserva a malha fundiária consolidada.
- FBDS e SFB reconhecem o problema real: a atualização total custa 2 anos e milhões porque é feita do zero. Delta = custo proporcional à mudança real, que no CAR é pequena por ciclo.
- Usa o vocabulário deles: PEC-PCD, amostragem estratificada, matriz de erro em área.
- Não promete 99% de acurácia global. Promete **recall alto de mudança com revisão humana dos incertos** (ideia do SBSR 2025: auditar 3% dos pixels mais incertos).

**Demo de 3 min.** (a) Mapa de um município com a base antiga em cinza; (b) botão "atualizar": surgem polígonos de mudança coloridos; (c) a Luana clica um amarelo, vê série temporal, imagem S2 e a imagem SR 2,5 m marcada "sintética", aceita; (d) painel mostra "92% da área herdada sem tocar, 8% em revisão"; (e) relatório de Olofsson com IC; (f) camada servida em QGIS por WMS/WFS e comando `curl` para OGC API.

**Viabilidade em 5 semanas, equipe pequena, compute grátis.** Alta. Semana 1: ingestão de embeddings de 1 município-piloto de 2 estados (TESSERA via GeoTessera, CC0, é o caminho sem Earth Engine). Semana 2: distância e limiar por classe, semáforo. Semana 3: servidor OGC (GeoServer ou pygeoapi, ambos livres) + fila. Semana 4: amostra de Olofsson com interpretação visual de ~300-600 pontos por teste. Semana 5: vídeos. Base de referência para o piloto: MapBiomas (aberta) ou a base pública do SICAR de um estado.

**Plano honesto de acurácia.** Rotulagem independente de pontos estratificados em 3 estratos (mudança mapeada, buffer, estável), interpretados em Landsat/S2 e, onde houver, CBERS-4A 2 m. Reportar acurácia do produtor e do usuário da **classe "mudança"**, e a área de mudança estimada com IC, não a acurácia global (que será inflada pela classe estável). Se a omissão for alta em floresta secundária, dizer.

**Riscos vs "O que NÃO queremos".** Sobreposição: mitigado por design (propõe, não grava). Lock-in: embeddings trocáveis (TESSERA CC0 ou OlmoEarth), sem dependência de Earth Engine. Risco real: embeddings anuais captam mudança sazonal e de safra como falsa mudança, o que exige limiares por classe e por bioma, e o requisito de uso consolidado 2008 **não** é resolvido por esta ideia (ver Ideia 3). Risco de juiz cético: "anual demais para alerta". Resposta: o contínuo vem de S1 (12 dias) e S2 (5 dias) como gatilho.

**Nota esperada.** Aderência 5, Capacidade 4, Criatividade 4, Escala 5, Viabilidade 5. Probabilidade de vitória relativa: **mais alta**.

### Ideia 2: "Hidrografia com incerteza declarada" — rios que a água prova, riachos que o relevo sugere

**Tese.** Hidrografia é a base que mais gera retrabalho e a que mais depende de pagar interpretação visual. Combinar três camadas: (1) **máscara de água permanente e sazonal** por frequência de água em S2 e S1 (10 m, objetiva, auditável); (2) **drenagem do ANADEM** (GLO-30 corrigido) com acumulação e limiar calibrado por bioma contra a base ANA/BHO existente; (3) **modelo de correção** (U-Net pequena ou gradient boosting) treinado em onde as bases estaduais já foram editadas por humanos. Cada trecho recebe **classe de confiança** (confirmado por água, provável por relevo, incerto). Só o incerto vai para revisão. Rios abaixo de 10 m em linha com buffer, como a Nota Técnica pede.

**Por que impressiona.** Ninguém publicou desempenho de MDE global em cabeceiras de 1ª ordem no Brasil, e especialistas sabem disso. Admitir o limite (30 m não vê riacho de 1-2 m; falso positivo de 85% no estado da arte de LiDAR para riachos naturais) e transformar em **semáforo de revisão** é mais crível que prometer a rede completa. Reduz o retrabalho porque o humano passa a revisar o incerto.

**Demo de 3 min.** Mapa de bacia de cabeceira; três cores de confiança; slider de limiar; a Luana corrige um trecho e o modelo reaprende; exporta APP hídrica com faixas por largura (classes 1-8 da Nota Técnica) já em polígono e topologia válida (até 500 vértices, SIRGAS 2000).

**Viabilidade em 5 semanas.** Média-alta. ANADEM e GLO-30 são livres; TerraHidro/WhiteboxTools para fluxo; frequência de água S2 em semanas. Treino da U-Net em CPU é pesado, então usar gradient boosting sobre HAND, acumulação e frequência de água. Validação contra a base ANA ou a hidrografia de um estado, com métrica de distância de linha (como Brochado & Rennó) e precisão/recall em buffer.

**Acurácia.** Reportar completude e precisão em buffer de 10 m e 25 m, por ordem de rio e por bioma, contra **referência independente** (hidrografia estadual 1:25.000 editada, ou LiDAR onde existir). Dizer claramente se em cabeceira o recall é baixo.

**Riscos.** Se o recall em cabeceira for <50%, o juiz FBDS (que faz esse mapeamento) vai notar. Mitigação: apresentar como "triagem que reduz a edição manual em X%" medida em tempo de edição de uma amostra, não como substituto. Risco de falso positivo de drenagem em área plana e em floresta (viés de dossel).

**Nota esperada.** Aderência 5, Capacidade 3, Criatividade 4, Escala 4, Viabilidade 5. Probabilidade: **alta**, é a ideia mais alinhada ao "retrabalho manual" do enunciado.

### Ideia 3: "Retrovisor 2008" — probabilidade de vegetação nativa e uso antrópico em 22/07/2008, por inferência temporal

**Tese.** O uso consolidado em 2008 é o item juridicamente mais sensível e o menos resolvido (limites em Landsat 30 m; a Google lançou SPOT 2008 de 5-10 m, com cobertura parcial e licença que impede redistribuição). Propor um modelo que combina três evidências: (a) **Landsat 5 de 2007-2009** (métricas espectrais e fenológicas), (b) **inferência retroativa**: o que é floresta madura em 2017-2024 sem distúrbio na série Landsat (LandTrendr/CCDC) desde 1985 só pode ter sido vegetação em 2008, e o que tinha distúrbio e abertura antes de 2008 é antropizado, (c) **SPOT 2008 do Google como validação opcional** onde existir. Saída: **probabilidade por polígono**, não classe dura, com faixa "indeterminado" explicitada para o analista decidir.

**Por que impressiona.** Foge do "mapa mais bonito": propõe **tratamento probabilístico de um dado que nunca será perfeito**, e o conecta ao uso real (Luana só precisa saber onde decidir). Cita TerraClass 2008 (76,6%) como piso a superar. Evita depender do SPOT do Google ao usá-lo só como camada de validação.

**Demo.** Município do Cerrado ou Mata Atlântica; seletor de ano com série Landsat; polígono "provável vegetação em 2008: 0,91, evidência: sem distúrbio 1985-2024"; polígono "indeterminado 0,48: pousio/regeneração, revisar" com imagens 2007-2009 ao lado.

**Viabilidade em 5 semanas.** Média. Landsat 5 e o pipeline de CCDC são conhecidos, mas **calibrar e validar o 2008** exige interpretação humana de pontos antigos, e isso é lento. Reduzir escopo: 1 bioma, 1 região, poucas classes (vegetação nativa, pastagem, agricultura, silvicultura, indeterminado).

**Acurácia.** Olofsson com estratos por probabilidade; **reportar a área da classe "indeterminado" como resultado, não escondê-la**. Validação com amostras interpretadas por 2 intérpretes em Landsat 5 + SPOT 2008 + CBERS-2B CCD onde houver. Não há "verdade" para 2008: a referência é consenso de interpretação, e isso deve ser dito.

**Riscos.** Juridicamente sensível (decisão administrativa sobre APP consolidada). Risco de o comitê achar que é "mais um mapa de uso". Pastagem degradada versus campo nativo no Cerrado é a confusão clássica (MapBiomas herbáceo/arbustivo 80% de acurácia). Não vender como definitivo.

**Nota esperada.** Aderência 5, Capacidade 3, Criatividade 5, Escala 4, Viabilidade 4. Probabilidade: **média-alta**, alto retorno se entregue com honestidade; é o mais difícil de fazer em 5 semanas.

### Ideia 4: "Classificador por analista, em minutos" — Luana treina o modelo do próprio estado com 200 cliques

**Tese.** O gargalo é cada estado ter vegetação, cobertura, bioma e legenda diferentes. Em vez de um mapa nacional único, entregar uma **ferramenta** em que o analista clica ~100-300 pontos (aprendizado ativo: o sistema pede o próximo ponto mais informativo), treina um classificador raso sobre embeddings, vê a matriz de erro com validação cruzada espacial, e exporta a camada em 1:25.000. Função de aprendizado ativo por incerteza e diversidade. Ai2 já mostrou o conceito (Embeddings Explorer: classificador de poucos pontos exportado em GeoTIFF), então **a novidade tem de estar na integração**: saída em legenda e hierarquia do SICAR, validação Olofsson integrada, controle de cadeia (quem rotulou o quê), e o aceite do analista alimenta a Ideia 1.

**Por que impressiona.** Transferência de tecnologia total: o estado sai com **capacidade** em vez de um mapa. Casa com "transferência total" do edital e com o time de órgãos estaduais (IEF-MG, Ibram-DF, INEA-RJ) no comitê.

**Demo.** Navegador, mapa do DF; clica 30 pontos de "pasto", "soja", "mata de galeria"; botão "treinar"; mapa aparece em segundos; painel mostra acurácia por validação espacial; botão "pedir próximos 10 pontos"; exporta para o SICAR.

**Viabilidade.** Alta, é o mais fácil de construir (scikit-learn/LightGBM sobre vetores de 64-128 dimensões, front em MapLibre). Risco de clone: Ai2 Studio e Earth Engine já fazem algo parecido, e o juiz pode dizer "isso já existe". Defesa: o diferencial é a **conformidade SICAR + estatística de acurácia + código aberto instalável no servidor do estado**, não a classificação em si.

**Acurácia.** Validação espacial em blocos (não aleatória, para não inflar), e Olofsson com amostra separada independente. Avisar quando a acurácia por classe estiver abaixo de limite.

**Riscos.** Parecer ferramenta genérica ("o que NÃO queremos" proíbe gerar ecossistema paralelo, e aqui isso se resolve entregando como módulo que lê e grava no formato do SICAR). Dependência de rotulagem humana; viés do analista.

**Nota esperada.** Aderência 4, Capacidade 5, Criatividade 3, Escala 5, Viabilidade 5. Probabilidade: **média**. Melhor como **componente** da Ideia 1 do que como proposta isolada.

### Ideia 5: "Mosaico aberto soberano" — substituir Planet com S2 + SR + CBERS-4A, com selo de confiabilidade

**Tese.** O NICFI acabou e o Brasil MAIS (PlanetScope) é gratuito só para órgãos públicos por termo com a PF. Para os estados e para a sociedade verem e auditarem a base, propor um **mosaico mensal e anual de S2** (compósito mediano de S1+S2 livre de nuvem sem gerar pixel), super-resolvido para 2,5 m com SEN2SR (marcado "sintético", com mapa de alucinação por Local Attention Maps), fundido com o **CBERS-4A WPM 2 m** onde existir (já distribuído pelo INPE). Servido por WMTS/COG/STAC. Mapa de proveniência de cada pixel (medido/sintético).

**Por que impressiona.** Responde a um problema de dependência real e atual (fim do NICFI), cita números honestos (ganho temático da SR é quase nulo no estudo do próprio SEN2SR). Entrega um bem público.

**Por que é arriscado.** SR não adiciona informação mensurável, e juízes do INPE conhecem isso. O CBERS-4A está no fim de vida (dez/2026), revisita de 31 dias e cobertura irregular. É a ideia com maior risco de ser vista como "efeito visual", e o enunciado lista SR como esperado, mas **não** como suficiente.

**Demo.** Slider antes/depois S2 10 m vs 2,5 m sobre uma sede de fazenda; camada de proveniência; comparação lado a lado com um recorte do CBERS-4A 2 m real, mostrando onde a SR acerta e onde alucina.

**Viabilidade.** Média: SEN2SR completo exige GPU com CUDA 12+ (Colab/Kaggle grátis servem para um piloto, não para um estado). A versão Lite roda em CPU. Escala nacional exige planejamento de compute.

**Acurácia.** PSNR/consistência radiométrica e erro de borda contra CBERS-4A real (referência independente de 2 m); não reportar "acurácia de uso do solo" para a imagem SR.

**Riscos.** O principal "não queremos" aqui é lock-in: usar Earth Engine para tudo. Mitigar com STAC do Copernicus Data Space e INPE. Risco de parecer cosmético.

**Nota esperada.** Aderência 3, Capacidade 3, Criatividade 3, Escala 4, Viabilidade 3. Probabilidade: **baixa-média** como proposta única; vale como **módulo visual** dentro da Ideia 1, que cobre o "IA para super-resolução" do edital sem apostar nele.

---

## 3. Recomendação de composição

O vencedor provável é **Ideia 1 como espinha dorsal** (delta + semáforo + Olofsson + OGC), com **Ideia 2 (hidrografia com incerteza)** como segundo módulo de maior impacto no retrabalho, **Ideia 4** como interface de aprendizado ativo que alimenta o delta, **Ideia 5** reduzida a visualização SR rotulada, e **Ideia 3** como módulo de pesquisa se a equipe tiver intérpretes para validar o 2008. Em 5 semanas, evitar prometer as cinco: entregar Ideia 1 + Ideia 2 em 2 estados reais, com acurácia Olofsson publicada, é mais convincente que cinco protótipos.

Pontos a evitar na narrativa: dizer "acurácia de X%" sem estrato e IC; prometer substituir a análise do analista; depender de Earth Engine ou Planet sem plano B; vender SR como se criasse informação.

## 4. Lacunas desta pesquisa (verificar antes de citar)

- Texto integral da Nota Técnica SFB 2026 (HTTP 401): usei só resumo de busca.
- Números do ICV sobre acurácia do mapa de áreas consolidadas 2008 em Mato Grosso.
- Números de redução de custo do AMS europeu; USDA CDL, AAFC, Indonésia, GFW (não pesquisados nesta sessão).
- Desempenho de TESSERA/AEF/OlmoEarth em **biomas brasileiros** e em mudança no Cerrado: não encontrei benchmark independente. Fazer um teste próprio rápido antes do pitch.
- Valor atual do Brasil MAIS para o público e disponibilidade para a equipe participante (depende de ofício do órgão).
- Coleção 11 do MapBiomas (apêndice de 2026) pode ter números novos.
