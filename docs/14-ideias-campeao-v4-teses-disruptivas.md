> **Nota externa parcial · material de trabalho, não validado.** Texto de outro agente, datado de 16/12/2026. Previsões de vitória, números, interpretações jurídicas e integrações são alegações do autor, não resultados do projeto. Não usar na submissão. O trecho recebido termina na última seta; foi acrescentado apenas o fechamento do bloco Mermaid. Veja o [plano crítico e as decisões de escopo](15-plano-produto-e-prova-inovacar.md).

# 14 — Teses Campeãs (V4): 3 Ideias de 1º Lugar para o InovaCAR

> **Data:** 16/12/2026 · **Prazo oficial:** 22/01/2027 *(meta interna: 20/01/2027)*  
> **Propósito:** ir além do refinamento incremental da V3 e apresentar as **3 ideias mais fortes e diferenciadas** para vencer tanto a seleção Top 15 quanto o **Top 3 geral do Demoday (R$ 100k / R$ 80k / R$ 60k)**, maximizando os critérios de peso 2 (*Aderência* e *Capacidade*) e o desempate (*Criatividade*).

---

## Por que dar um salto além da V3?

A V3 ([`12-estrategia-para-vencer.md`](12-estrategia-para-vencer.md)) acertou o alicerce: **acoplar na stack aberta oficial `Rural-Environmental-Registry` (`dsp-*`, `rer-*`, `SeaweedFS`, `rer-calc_engine`, GPL-3.0)** e adotar **honestidade radical nas métricas**.

Mas para ganhar o **1º lugar geral no Demoday**, não basta ser "tecnicamente correto" — é preciso resolver uma dor estrutural que **nenhum concorrente está atacando** e gerar um momento inconfundível nos **3 minutos de vídeo**:

| Desafio | Tese V3 | **Salto V4 (Ideia Campeã)** | O "Aha!" que vence a banca |
|---|---|---|---|
| **D3** *(Carro-chefe)* | OpenCAR Dados (GeoParquet + diffs + gargalos + busca PT) | **CAR Trust Layer** (Motor DSP + **Recibo Verificável CMN/EUDR** + **Radar de Evasão/Fatiamento** + **Perfis de Deduplicação**) | Transforma "API rápida" em **Infraestrutura Pública de Confiança** para crédito rural (04/01/2027), EUDR e antifraude. |
| **D1** *(Segunda aposta)* | Concordo, sabendo o que muda + Mediador + Divisa | **CAR Justo** (Concordo em 1 toque + **Defesa Automática Pré-2008** no "Não concordo" + Modo Balcão anti-golpe + Trava ADPF 743) | Democratiza de graça, em 5 s no celular, a **prova de satélite pré-2008** que hoje custa R$ 3–5 mil ao pequeno produtor. |
| **D2** *(Condicional / Terceira)* | Base Viva (TESSERA + S1/S2 + Olofsson) | **CAR-RefSync** (Manutenção **Guiada por Conflito 1→N** + **Bancada de Conformidade Nota Técnica SFB** + prova no `rer-calc_engine`) | Para de tentar vencer FBDS/UFMG em classificação EO e entrega a ferramenta de **QA e correção cirúrgica 1→N** que os estados precisam agora. |

---

## 1. Desafio 3 — *CAR Trust Layer* (Camada Pública de Histórico, Deduplicação e Confiança)

### A falha oculta das abordagens convencionais
Todo concorrente de D3 vai entregar "um portal mais bonito + API FastAPI + filtro por município". Até a V3, embora tecnicamente excelente, corre o risco de soar como "infraestrutura de download mais rápida".  
Enquanto isso, três dores críticas continuam **100% sem resposta oficial**:
1. **Bancos e exportadores (CMN 5.193 em 04/01/2027 + EUDR):** se um banco aprova crédito hoje e o imóvel altera o perímetro em março — ou se o produtor encolheu o polígono ontem para esconder um embargo — o banco **não tem prova auditável imutável** de qual era o estado do CAR na data da operação, porque o SICAR sobrescreve sem histórico.
2. **Fraude por alteração de perímetro e fatiamento:** a Repórter Brasil/CCCA achou **14.223 imóveis** que alteraram o perímetro para apagar embargos, e o Diretor do CAR (Henrique Dolabella) apontou publicamente o fatiamento como risco crítico.
3. **Dupla contagem massiva ("CAR Sujo"):** no Acre (dados reais já auditados no lake), **79,9% dos imóveis** têm sobreposição ≥5% com outro CAR e **66,5%** têm ≥20%. Cada universidade, banco e ministério escreve sua própria regra de limpeza e chega a totais diferentes.

### Tese em uma frase
> **O DSP da Dataprev publica a foto atual do CAR por município; o *CAR Trust Layer* (`dsp-job-static-publication`) publica o *filme imutável, deduplicável e verificável* direto no SeaweedFS que a Dataprev já opera — com carga zero no banco transacional do SICAR.**

### Os 4 pilares técnicos (reaproveitando 100% do motor D3 já construído)
1. **Motor Estático + Changesets Imutáveis no DSP (`dsp-job-static-publication`):**
   - Job irmão do `dsp-job-geo-file-generation` gravando no mesmo SeaweedFS (`static/v1/...`), servido via `nginx` com HTTP `Range`: `attrs.parquet`, `part.parquet` (GeoParquet Hilbert), `changesets/de=D1_para=D2.parquet` (estilo LINZ) e `manifest.json` com SHA-256.
2. **Recibo Criptográfico de Conformidade em Lote (CMN 04/01/2027 + EUDR):**
   - Endpoint `POST /api/lote` + página web: analista sobe CSV com centenas/milhares de `cod_imovel` e recebe em `< 1 s` os indícios socioambientais (IBAMA, PRODES pós-2008/2019, TI, UC), histórico de alterações recentes e um **Atestado Reproduzível (JSON + hash SHA-256 do snapshot + versão/data exata de cada base cruzada)**.
   - Sempre rotulado explicitamente como **"indício técnico auditável para triagem, não decisão jurídica ou de crédito"**.
3. **Radar Automático de Integridade (Evasão & Fatiamento):**
   - Gerado determinísticamente sobre **30 dias de snapshots diários reais** (16/12 → 15/01):
     - **Sinal de Evasão:** `geom_alterada == True` **E** queda brusca de sobreposição com embargo IBAMA, PRODES ou TI.
     - **Sinal de Fatiamento:** imóvel removido ou drasticamente reduzido **E** novos imóveis inseridos cuja união espacial coincide com a pegada anterior.
4. **Perfis Abertos de Qualificação & Deduplicação ("CAR Limpo Sob Demanda"):**
   - Sem apagar nem julgar nenhum registro oficial, expõe filtros/perfis versionados e auditáveis (atendendo literalmente *"algoritmos de classificação/qualificação/clusterização automática"* do Briefing):
     - `bruto` (base integral);
     - `sem_dupla_contagem` (hierarquia explícita e configurável: validado > analisado > SIGEF > mais antigo, evitando dupla contagem em pesquisas e políticas públicas);
     - `triagem_cmn` (recorte de indícios relevantes conforme critério único `criterios.py`);
     - `integridade` (alertas de evasão/fatiamento).
   - **Bônus sobre a mesma base:** Raio-X do Gargalo (funil/coortes/transições), Dicionário Vivo + Busca em Português com SQL visível e Servidor MCP.

### Roteiro matador do vídeo de protótipo (2m45s)
- **0:00–0:20 (Dor real):** tela do SICAR hoje — reCAPTCHA no portal novo, WFS paginando 14 vezes (~49 s) para um agregado estadual, sem histórico nem prova de versão.
- **0:20–1:00 (Cena 1 — Crédito Rural em Lote):** analista sobe uma carteira de 500 imóveis reais de MT/ES/AC; em `< 1 s` sai o cruzamento IBAMA/PRODES/TI/UC + **Recibo Verificável com SHA-256 do snapshot** (e 3 linhas de Python/DuckDB reproduzindo direto do Parquet estático).
- **1:00–1:45 (Cena 2 — Radar de Integridade com diffs reais):** abre os **30 dias de snapshots reais** coletados entre dez/2026 e jan/2027; mostra mudanças reais de perímetro/condição e o detector de **Evasão de Sobreposição / Fatiamento** em ação.
- **1:45–2:15 (Cena 3 — Deduplicação + Raio-X do Gargalo):** alterna entre perfil `bruto` e `sem_dupla_contagem` no AC (mostrando a eliminação da dupla contagem de 79,9% de sobreposição) + funil real por coorte (2014–2026) para o MGI/SFB.
- **2:15–2:45 (Arquitetura Dataprev + Benchmark honesto):** mostra o container `dsp-job-static-publication` plugando no SeaweedFS/nginx do `dsp-core` (GPL-3.0), admitindo onde o WFS ganha (consulta pontual em bytes) e onde o estático esmaga (lote, agregação, concorrência, histórico e carga zero no banco), com custo mensal na casa de dezenas/centenas de reais.

### Por que cada jurado dá 5/5
- **Dataprev:** pluga direto no `dsp-core` sem mexer no banco transacional.
- **MGI / Diretor do CAR (Dolabella / Sturm):** entrega histórico + antifraude (fatiamento/evasão) + "versão de referência".
- **Noruega / NICFI:** destrava rastreabilidade auditável para crédito sustentável (CMN) e mercados (EUDR).
- **Pesquisadores / SFB:** resolve o pesadelo da dupla contagem e dos 5 nomes por campo.

---

## 2. Desafio 1 — *CAR Justo* (Decisão em 1 Toque + Defesa Automática Pré-2008)

### A falha oculta da V3 e de 100% dos concorrentes
No haCARthon, 7 dos 10 melhores foram chatbots ou tradutores de notificação. Mesmo a V3 (*"Concordo, sabendo o que muda"*) só resolve metade do problema:
- Resolve bem os ~500 mil casos em que o produtor só precisa clicar **"Concordo"**.
- Mas **falha quando o produtor tem razão e clica "Não concordo"**: hoje, se a base de referência errou e mandou o pequeno produtor (≤4 MF) recompor uma área que ele já cultivava em 2005, **uma foto tirada no celular em 2026 não prova uso consolidado antes de 22/07/2008** (Art. 61-A, Art. 67 e Art. 68 do Código Florestal). O pequeno produtor ou paga **R$ 3.000–5.000** por um consultor + ART + imagem histórica de 2008, ou aceita perder terra produtiva sem dever, ou manda uma contestação sem prova que trava a analista estadual por anos.

### Tese em uma frase
> **Um módulo aberto dentro do Meu Imóvel Rural (MIR) que transforma a notificação em decisão segura: se a correção do governo está certa, o produtor entende o impacto e confirma em 1 toque (ou no balcão do Senar/Emater); se a base errou, o sistema gera de graça em 5 segundos o *Dossiê de Prova Pré-2008* com imagens históricas de satélite para contestar sem pagar consultor.**

### Os 4 componentes coesos (1 único módulo PWA offline em DS gov.br)
1. **Tela de Consequência Determinística (Antes × Depois):**
   - Executa as regras exatas do **`rer-calc_engine`** (`evolution_3/5.sql`) antes e depois da retificação proposta.
   - Traduz em **3 cartões de Linguagem Simples + áudio offline `pt-BR`** (validados com axe-core + Lighthouse WCAG 2.2 AA / eMAG):
     1. *O que muda na sua área, RL e APP* (mapa visual antes/depois);
     2. *Efeito no crédito* (`Tô em Dia` / MCR 2-9 + elegibilidade ao desconto de 0,5 p.p. da Central de Oportunidades, sem prometer concessão);
     3. *Direitos da Lei 12.651* (Art. 67, Art. 61-A, Art. 68).
2. **Gerador Automático de Prova Pré-2008 (o grande diferencial inédito):**
   - Ao tocar **"Não concordo — já era roça/pasto antes de 2008"**, o backend/cache consulta automaticamente dados abertos históricos sobre o polígono contestado (**Landsat 5 TM 2005–2009 via STAC/COG + série histórica MapBiomas 1985–2008**, com suporte opcional ao *Brazil Forest Imagery 2008* do Google/MGI onde disponível).
   - Exibe em linguagem simples a linha do tempo visual (*2006 → 2007 → jul/2008 → hoje*) e a série espectral (NDVI/classe histórica).
   - Empacota automaticamente um **Dossiê de Contestação Padronizado** (GeoJSON + recortes datados + memória de cálculo + áudio/foto do produtor) — entregando para a analista estadual uma contestação auditável que ela despacha em 30 segundos, sem o produtor pagar R$ 3.000 a terceiros.
3. **Modo Balcão Anti-Golpe (Acordo MGI–CNA/Senar de 07/12/2026):**
   - Interface de fila municipal offline para técnicos do Senar, Emater, sindicatos e prefeituras (priorizada por prazo de notificação + janela do Plano Safra/Pronaf).
   - **Trava jurídica contra fraude e cobrança indevida:** o técnico simula e explica ao lado do agricultor, mas o envio só é assinado com **confirmação explícita do titular** (login gov.br / QR presencial), registrando na trilha de auditoria *quem orientou × quem declarou*.
4. **Acordo de Divisa com Trava ADPF 743:**
   - Para sobreposição CAR×CAR entre imóveis privados (pares reais do lake ES/AC, sem expor dados pessoais do vizinho — LGPD), propõe linha de ajuste e registra confirmação bilateral.
   - **Trava automática de integridade:** se a faixa tocar **TI, UC, quilombo ou embargo**, bloqueia o acordo direto e envia o dossiê ao órgão estadual.

### Roteiro matador do vídeo de protótipo (2m45s)
- **0:00–0:20 (Dor):** 640 mil imóveis parados em retificação dinamizada; produtor não entende o impacto e, quando discorda, não tem R$ 3 mil para provar que a roça existia antes de 2008.
- **0:20–0:55 (Caso 1 — "Concordo" em 1 toque):** Seu Raimundo abre o MIR no celular (`360 px`, áudio ligado); vê antes × depois calculado com a lógica oficial do `rer-calc_engine` ("zero área a recompor, crédito mantido") e confirma com comprovante.
- **0:55–1:45 (Caso 2 — A Cena Inesquecível: "Não concordo" + Prova Pré-2008):** segundo caso onde a base exigiu recompor 3 ha de lavoura consolidada; ele toca "Já plantava antes de 2008" → em segundos aparecem os recortes históricos de satélite 2006/2007/jul-2008 + série MapBiomas + **Dossiê Técnico Pronto** gerado sem custo.
- **1:45–2:20 (Modo Balcão Senar/Emater + Trava ADPF 743):** técnico resolve fila municipal offline com confirmação do titular no gov.br; mostra sobreposição privada virando acordo de divisa e sobreposição com TI sendo bloqueada automaticamente.
- **2:20–2:45 (Visão da analista + Acessibilidade real):** analista recebe respostas estruturadas em vez de PDFs rasos; fecha com selo **axe-core/Lighthouse WCAG 2.2 AA**, 0 chatbots, 100% módulo aberto do MIR (GPL-3.0).

### Viabilidade e cuidado jurídico
- **Dados 100% viáveis em 1–2 semanas:** Landsat 5 Collection 2 (STAC/Planetary Computer ou AWS Open Data) + MapBiomas série histórica 1985–2008 + geometrias reais do lake D3 (ES/AC).
- **Blindagem jurídica obrigatória:** deixar explícito na tela e no PDF que o Dossiê Pré-2008 é **"evidência técnica auxiliar automatizada para subsidiar a decisão do órgão ambiental — não substitui homologação oficial nem garante deferimento"**. Isso transforma um possível risco jurídico em ponto forte de responsabilidade institucional.

---

## 3. Desafio 2 — *CAR-RefSync* (Atualização Guiada por Conflito 1→N + Bancada SFB)

### A falha oculta da V3 e dos concorrentes de EO
Todos os concorrentes de D2 vão propor *"modelo de IA com Sentinel-2 / super-resolução para remapear uso do solo do estado inteiro"*.  
O problema: a **FBDS** (que executa o edital e está na banca) já mapeou +5.000 municípios em 1:25.000 com edição manual 1:10.000, e a **CIT/UFMG** já tem contrato no ACT 140/2026 até 2028 para IA de classificação (`Dinamica EGO`). Tentar "ganhar da FBDS em classificação de satélite" num protótipo de 1 semana é lutar no terreno mais desfavorável possível.

### Tese em uma frase
> **Não remapear o estado do zero nem competir com FBDS/UFMG: usar o próprio estoque do CAR + sensores abertos para localizar os 1–3% do território onde a base antiga gera falsos positivos em massa, corrigir *uma vez na base para destravar N imóveis* e homologar cada patch automaticamente contra a Nota Técnica do SFB 2026.**

### Os 4 elos que ninguém entrega juntos
1. **Triangulação 3-Vias Guiada por Conflito (Base Oficial × CAR × Sensores Abertos):**
   - Cruza a base homologada congelada (`.gpkg` oficial de `dados.florestal.gov.br` / FBDS) com os imóveis reais do CAR no município e com camadas abertas contínuas (Sentinel-2 série temporal, PRODES/DETER, MapBiomas Alerta, frequência de água S1/S2 e CBERS-4A 2m onde houver).
   - Classifica cada feição da base em semáforo:
     - 🟢 **Consistente** (congelada — 0 trabalho);
     - 🔴 **Base Defasada Comprovada** (supressão pós-safra da base detectada por PRODES/Alerta/S2 → gera patch candidato);
     - 🟡 **Ponto Quente de Falso Positivo (Conflito 1→N)** (ex.: 15 imóveis divergindo da mesma borda/cabeceira onde a base diverge do S2/MDE → priorizado no topo da fila da Luana).
2. **Fila de Correção 1→N da Luana:**
   - Em vez de analisar 15 processos de CAR separados, a Luana abre **1 cartão de feição** com evidência multi-sensor (Base antiga × S2 atual × CBERS-4A 2m × série 2008), aprova ou ajusta o patch uma única vez e vê imediatamente **quais e quantos CARs foram destravados**.
3. **Bancada de Conformidade Automática (Nota Técnica SFB 2026):**
   - Validador determinístico aberto (CLI + API) que audita automaticamente qualquer `.gpkg` ou patch antes da publicação: `EPSG:4674`, hierarquia de prevalência (`Servidão > Hidrografia > APP > Relevo > Cobertura`), topologia sem auto-interseção/buracos, área mínima `1,56 ha`, subdivisão `≤500` vértices, geração automática do plano amostral estratificado **Olofsson (IC 95%, LQA 4%)** e publicação OGC versionada (`v2024.1 → v2026.2`).
4. **A Métrica Inédita de Impacto Real (`rer-calc_engine`):**
   - Executa a análise sobre todos os CARs reais de **1 município completo** com a base antiga vs a base atualizada pelos patches aprovados e mede exatamente: **"Atualizar X% da área (Y polígonos) eliminou Z pendências falsas e evitou W horas de revisão manual."**

### Por que é muito mais vencível que a V3
- **Apoia a FBDS e os estados em vez de competir com eles:** reduz o custo do próximo ciclo de edição manual 1:10.000 da própria FBDS e entrega o validador aberto do manual SFB que hoje não existe.
- **Apoia-se em engenharia determinística + EO pragmático** (muito menos frágil do que calibrar embeddings TESSERA em 6 dias sem especialista de sensoriamento remoto).
- **Requer 1 único spike de 2h** para confirmar `GO/NO-GO`: baixar o `.gpkg` oficial de 1 município com base mais antiga (ex.: 2015–2019) e cruzar com os imóveis do lake + PRODES/MapBiomas Alerta/Sentinel-2.

---

## 4. A Visão de Ecossistema ("Uma Arquitetura, Três Portas")

Embora cada desafio seja submetido de forma independente (Cláusula 4.4), as 3 soluções compartilham o mesmo alicerce aberto (GPL-3.0, `Rural-Environmental-Registry`):

```mermaid
flowchart LR
    D3["D3 · CAR Trust Layer<br/>Lake GeoParquet + Changesets + Qualidade<br/>(extensão do dsp-core / SeaweedFS)"]
    D1["D1 · CAR Justo<br/>Decisão 1-toque + Prova Pré-2008<br/>(módulo MIR + rer-calc_engine)"]
    D2["D2 · CAR-RefSync<br/>Triangulação 1→N + Bancada SFB<br/>(manutenção de bases OGC)"]

    D3 -->|"Fornece imóveis reais, vizinhos<br/>e trava ADPF 743 (TI/UC/embargo)"| D1
    D3 -->|"Fornece malha CAR + histórico<br/>de divergências por município"| D2
    D2 -->|"Publica base atualizada<br/>que reduz falsos positivos"| D1
```
