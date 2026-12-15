# 99 — Síntese da ideação V3 (15/12/2026)

7 pesquisadores independentes (só leram `00-contexto-neutro.md`): 2 por desafio (dor do usuário × tecnologia/precedentes) + 1 de júri/roadmap. Relatórios completos nesta pasta.

## Fato que muda tudo: o governo já tem stack aberta
Org GitHub `Rural-Environmental-Registry` (verificado 15/12/2026, GPL-3.0, commits nesta semana): `rer-backend`, `rer-frontend`, `rer-map_component`, `rer-calc_engine` e o **DSP (Data Sharing Platform)** = PostGIS + GeoServer WMS/WFS + CSV pré-gerado em SeaweedFS S3.
Meta 4.5 do Plano de Trabalho (ACT 140/2026): **≥4 soluções do InovaCAR integradas/pilotadas pelo governo até jun/2027**, com a Dataprev decidindo o que entra.

**Regra de ouro:** cada solução é um módulo/PR para essa stack, não um produto paralelo. Isso pontua Aderência (peso 2), Capacidade (peso 2) e viabilidade financeira de uma vez.

## Desafio 1 — "Concordo, sabendo o que muda"
Convergência dos 2 pesquisadores: retificação pré-calculada + intermediário como canal.
- **Dor verificada:** 640 mil cadastros na retificação dinamizada; 845 mil avisados via GOV.BR (jul/2026), ~500 mil só precisavam concordar, sem taxa de resposta divulgada; 37% dos cadastros do PR nunca acessaram a Central; a retificação por etapas é irreversível e o produtor não sabe as consequências. O MIR 2.0 mostra a inconsistência, mas não retifica.
- **Núcleo:** tela de consequência por notificação: mapa antes × depois, Δ Reserva Legal/APP, efeito no crédito, semáforo determinístico calculado offline (motor de regras igual ao do analista, padrão AMS/IACS da UE). Botões Concordo / Não concordo (com motivo estruturado).
- **Canal de escala:** Painel do Mediador para Senar/Emater/sindicato (acordo MGI-CNA/Senar de 07/12/2026), com fila por prazo e risco de crédito e consentimento do titular via compartilhamento do MIR. Gera a métrica de conversão que o MGI não tem.
- **Diferencial:** Acordo de Divisa: os vizinhos confirmam a linha proposta com login gov.br (precedente: Ruanda, 0,1% de disputas).
- **Construir sobre:** `rer-map_component` (Vue) + `rer-calc_engine`.
- **Risco:** o payload real da retificação dinamizada não é público; usar adaptador + dados sintéticos e declarar isso no pitch.

## Desafio 2 — "Base Viva": a base homologada só recebe deltas revisáveis
Convergência total dos 2 pesquisadores.
- **Dor verificada:** o manual do SFB de 2026 diz que as bases são o gargalo (rios <10 m e nascentes são o ponto fraco); as bases vão de 1:10k a 1:50k, datadas de 2015 a 2024, sem atualização contínua. O NICFI/Planet gratuito acabou em 2025 (o edital está desatualizado). Não existe métrica pública de falso positivo da análise automática.
- **Núcleo:** a base estadual fica congelada; a detecção de mudança (embeddings TESSERA CC0 + Sentinel-1/2) gera só polígonos de mudança com semáforo; a analista revisa amarelo e vermelho; cada versão sai com acurácia Olofsson (IC 95%) e é publicada via OGC.
- **Métrica que ninguém tem:** quantas pendências falsas da análise somem num município com a base atualizada.
- **Módulo 2 (opcional):** hidrografia com incerteza declarada por trecho.
- **Riscos:** colide com o sistema UFMG/Dinamica EGO (previsto para out/2028). Posicionar como **ciclo de manutenção** que alimenta esse pipeline, não como classificador concorrente. Não usar super-resolução para classificar.

## Desafio 3 — "DSP Cloud-Native": módulo de publicação estática + diffs para o DSP oficial
Convergência dos 2 pesquisadores; o pesquisador de júri e roadmap aponta que o DSP já cobre o "portal".
- **Dor verificada:** as 4 APIs Conecta do SICAR só consultam 1 imóvel/CPF por vez (sem listagem nem filtro); o WFS é legado e instável; o SICAR não publica histórico (Repórter Brasil/CCCA: 14.223 imóveis alteraram o perímetro para apagar embargos); há ~5 nomes para o mesmo campo; a Res. CMN 5.193 exige checagem de desmatamento a partir de 04/01/2027 (conferir as datas da 5.303/2026).
- **Núcleo:** `dsp-job-geoparquet` (novo job no padrão de `dsp-job-geo-file-generation`) que publica GeoParquet particionado + PMTiles + **changesets diários** (padrão LINZ) no SeaweedFS já existente. Filtros como "analisados no último mês" e "área a recompor" rodam via HTTP Range/DuckDB, com zero carga por requisição no banco.
- **Camada de qualidade pré-calculada:** sobreposição %, validade da geometria, contido em UC/TI/embargo/PRODES, como atributos filtráveis (o pedido de qualificação/classificação do Briefing).
- **Módulos visíveis:** Raio-X do Gargalo (process mining das transições de status, sem precedente encontrado) + dicionário vivo com busca em português compilada para o DSL de filtro (não é chatbot).
- **Benchmark da demo:** DSP/GeoServer atual × job estático, sob carga, na mesma base.
- **Reaproveita** o motor do D3 atual (GeoParquet/DuckDB/deltas).

## Prioridade
1. **D3:** maior chance; reaproveita código; vira PR direto no DSP.
2. **D1:** maior apelo em vídeo; o mediador o tira da vala comum do haCARthon.
3. **D2:** tese forte e consensual; executar em 1 município × 1 classe, bem medido.

## Verificar antes de citar
Datas da Res. CMN 5.303/2026 · Nota Técnica do SFB sobre PlanetScope Brasil MAIS · Edital (PDF escaneado, cláusula 4) · fontes marcadas [snippet]/[verificar] nos relatórios.
