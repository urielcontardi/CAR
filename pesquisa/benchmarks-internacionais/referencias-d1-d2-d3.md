# Benchmarks Internacionais Aplicáveis ao InovaCAR (Desafios 1, 2 e 3)

> **Data:** 13/12/2026  
> **Objetivo:** Mapear padrões internacionais maduros de Infraestrutura Pública Digital (DPI), sensoriamento remoto aberto e dados geoespaciais *cloud-native* que possam ser trazidos para a realidade do CAR/SICAR no Brasil — respeitando integralmente o marco legal brasileiro (Lei nº 12.651/2012, caráter declaratório do CAR, LGPD e e-PING).

---

## 1. Desafio 1 — Pequeno Produtor, UX Rural, Offline-First & Conciliação

| Referência Internacional | O que faz na prática | O que importar para o Brasil (CAR/MIR) | O que NÃO importar |
| :--- | :--- | :--- | :--- |
| **AgriStack (Índia — Digital Public Infrastructure)** | Infraestrutura pública federada com registros abertos (Farmer ID + mapas georreferenciados + consent manager) e apps de campo *offline-first* operados por agentes locais (*Krishi Sakhis*) sincronizados via gateway modular aberto. | Arquitetura modular/plugável (sem app proprietário fechado), coleta/validação **offline-first** para produtor + técnico de sindicato/EMATER e fluxo explícito de consentimento. | Regras de posse/título indiano; criar cadastro paralelo ao Gov.br/MIR. |
| **Rural Land Changes — RLE1 (Reino Unido — RPA)** | Serviço digital dedicado a pedidos de alteração de limites/parcelas rurais com histórico explícito de solicitações e separação clara entre solicitação, publicação e elegibilidade a pagamentos. | Separar visualmente **proposta de ajuste / conciliação**, **protocolo no órgão oficial** e **regularidade ambiental**, reduzindo medo de erro do pequeno produtor. | Regras de subsídio agrícola europeu. |
| **QField / ODK / CoMapeo (Open-Source Field GIS)** | Coleta e revisão espacial 100% offline com sincronização diferencial quando há sinal, amplamente testada em comunidades rurais e territórios remotos. | Pacote de cache local leve (**PMTiles / IndexedDB**) + validação geométrica instantânea no dispositivo sem depender de 4G. | Interface complexa de GIS profissional para o produtor final. |

---

## 2. Desafio 2 — Bases Cartográficas de Referência, EO & IA Aberta

| Referência Internacional / Nacional | O que faz na prática | O que importar para o Brasil (SICAR/Estados) | O que NÃO importar |
| :--- | :--- | :--- | :--- |
| **INPE Brazil Data Cube (STAC) + CBERS-4A WPM (2m)** *(Verificado ao vivo: 80 coleções)* | Cubos de dados Analysis-Ready (ARD) gratuitos e soberanos do Brasil: mosaicos sem nuvem Sentinel-2 (10m) e **CBERS-4A WPM (2m pan-sharpened)** acessíveis via STAC em ~1,1s. | Base soberana 100% gratuita para atualizar vegetação nativa, hidrografia/APP e uso consolidado sem *vendor lock-in* ou licença comercial. | Processamento manual cena a cena sem automação STAC. |
| **Microsoft Planetary Computer & AWS Earth Search (STAC)** *(Verificado ao vivo: ~0,6s)* | Catálogos STAC globais com Sentinel-2 L2A (banda SCL de máscara de nuvem) em formato **COG (Cloud-Optimized GeoTIFF)** — leitura apenas dos pixels do recorte desejado via HTTP Range. | Composição automatizada livre de nuvens (mediana temporal / Least Cloud First) sob demanda por município/bacia, reduzindo custo computacional em ordens de grandeza. | Dependência exclusiva de nuvem proprietária (usar padrão STAC agnóstico). |
| **Foundation Models Geo-AI Abertos (Prithvi-EO NASA/IBM, Clay, TorchGeo)** | Modelos pré-treinados abertos para segmentação de uso/cobertura do solo, detecção de mudanças e super-resolução com poucos dados rotulados. | Atualizar seletivamente (*change-first*) apenas áreas com alteração detectada ou alertas (PRODES/DETER/MapBiomas), acoplado a auditoria formal de acurácia (**PEC-PCD / ET-CQDG**). | Caixas-pretas sem relatório transparente de acurácia posicional e temática. |
| **NICFI Satellite Data Program (PlanetScope 4,7m)** | Mosaicos tropicais de alta resolução financiados pelo próprio Governo da Noruega (mesmo doador do InovaCAR!). | Suporte opcional plugável para áreas críticas/Amazônia quando disponível ao MMA/SFB, mantendo operação 100% funcional apenas com Sentinel-2 + CBERS-4A gratuitos. | Assumir acesso comercial irrestrito pago. |

---

## 3. Desafio 3 — Dados Abertos Geoespaciais de Alta Performance & Interoperabilidade

| Referência Internacional | O que faz na prática | O que importar para o Brasil (CAR/SICAR) | O que NÃO importar |
| :--- | :--- | :--- | :--- |
| **LINZ Changeset API (Nova Zelândia)** | Entrega incrementalmente apenas parcelas adicionadas, alteradas ou removidas entre revisões ($t_1 \to t_2$), evitando re-download da base nacional inteira. | Módulo **CAR Delta** para pesquisadores, bancos e órgãos acompanharem apenas imóveis que mudaram entre duas publicações comparáveis, com proveniência auditável. | Semântica de titularidade fundiária (CAR brasileiro é declaratório). |
| **PDOK / Kadaster (Holanda) + Portolan NL** | Transição de WFS/WMS legado para **OGC API - Features** (REST/GeoJSON nativo no QGIS) combinado a **GeoParquet + PMTiles** para escala massiva sem derrubar servidores. | Substituir o consumo síncrono pesado do GeoServer por **GeoParquet particionado + DuckDB Spatial + OGC API Features + PMTiles**, cortando banda e carga do servidor em >85–95%. | Regras cadastrais holandesas. |
| **SIGPAC / FEGA (Espanha) & LPIS Europeu** | API padronizada OGC de parcelas agrícolas com dicionário claro e interoperabilidade para auditoria de crédito/pagamentos e conformidade (incl. EUDR). | Dicionário de dados auto-documentado (OpenAPI + metadados claros) e consultas prontas para verificação socioambiental de crédito rural (Resoluções CMN/MCR) sem expor dados pessoais (LGPD). | Critérios regulatórios da PAC europeia. |
| **Overture Maps / Source Cooperative (Cloud-Native Geospatial)** | Distribuição de dezenas de milhões de polígonos globais em **GeoParquet** diretamente em *object storage* com leitura seletiva (*predicate pushdown* por bbox e coluna). | Provar que o acervo do CAR (8,4M imóveis / TBs) pode ser consultado de forma granular, barata e instantânea sem servidor monolítico sobrecarregado. | Exigir infraestrutura pesada de cluster Spark para consultas simples. |
