# Auditoria Inicial ao Vivo — Endpoints Públicos do CAR/SICAR e Ecossistema GitHub

> **Data/Hora da coleta:** 13/12/2026 (~18:05 BRT)  
> **Método:** requisições HTTP GET somente-leitura, sem login, sem bypass de CAPTCHA/WAF, timeout 12s.

---

## 1. Teste de Endpoints Públicos Oficiais (Verificado ao Vivo)

| Serviço | URL Testada | Resultado | Latência | Observações Técnicas |
| :--- | :--- | :--- | :---: | :--- |
| Consulta Pública Federal | `https://consulta.car.gov.br/` | **HTTP 200** | 0,10s | HTML SPA leve (770 B); depende de chamadas JS/API e controles de portal para download. |
| Portal SICAR | `https://www.car.gov.br/` | **HTTP 200** | 0,10s | HTML institucional (5 KB). |
| GeoServer SICAR (WFS) | `https://geoserver.car.gov.br/geoserver/sicar/ows?...` | **FALHA (`RemoteDisconnected`)** | 0,04s | Conexão encerrada abruptamente pelo servidor sem resposta HTTP — confirma instabilidade/restrição operacional para consumo direto via OGC WFS. |
| GeoServer SICAR (Web) | `https://geoserver.car.gov.br/geoserver/web/` | **FALHA (`RemoteDisconnected`)** | 0,04s | Mesmo comportamento de encerramento imediato. |
| IAT-PR ArcGIS REST (CAR) | `https://geopr.iat.pr.gov.br/.../imoveis_car/MapServer/0?f=json` | **HTTP 200** | 0,08s | Metadados públicos completos. `maxRecordCount = 2000`. Campos: `objectid`, `cod_tema`, `nom_tema`, `cod_imovel`, `mod_fiscal`, `num_area`, `ind_status`, `ind_tipo`, `des_condic`, `municipio`, `cod_estado`, `shape`, `st_area(shape)`, `st_perimeter(shape)`. |
| DataGEO SP (WFS) | `https://datageo.ambiente.sp.gov.br/geoserver/datageo/ows?...` | **HTTP 200** | 0,06s | XML WFS ativo e rápido (payload truncado em 200 KB no teste). |

---

## 2. Repositórios Públicos Encontrados no GitHub (haCARthon & SICAR)

### Ecossistema haCARthon (22 resultados públicos)
- `EdemarSantos/haCARthon2026` — **Ibicatu - Terra Boa** (11º lugar no haCARthon; pré-preenchimento com fontes públicas para revisão no MIR)
- `Felipesilva1978/CARVMP` — **CAR Vivo** (2º lugar no haCARthon; citado no Dossiê 2)
- `Gui-Rondon/geohub-brasil-geo` — **GeoHub Brasil** (65º lugar; relato detalhado de arquitetura)
- `Zeugh-eth/CarFramework` — Framework de produto CAR (Trilha 1)
- `arielkaleb/Projeto-FOLH.IA` — TypeScript (haCARthon)
- `VictorChagasS/hacarthon` (Python) e `thalesz/front-hacarthon` (JS)

### Ferramentas Abertas de SICAR/CAR
- `farmanalytica/meucadastrorural` (★13, TypeScript) — Consulta pública do CAR (limites, KML, dados oficiais)
- `MarcusFernando/guias-dados-publicos-br` — Guias em português para consultar dados públicos do CAR/SICAR

---

## 3. Implicações Imediatas para os 3 Desafios

1. **Desafio 3 (Acesso a Dados):** a queda/recusa imediata do `geoserver.car.gov.br` e o aperto do crédito rural (CMN/MCR 2025–2026) reforçam que depender de consultas síncronas em GeoServer legado é um gargalo real. Arquitetura **Cloud-Native Geospatial (GeoParquet + DuckDB Spatial + OGC API Features + PMTiles)** — opcionalmente combinada com *changesets* (CAR Delta) e classificação/qualificação de imóveis (usando `ind_status`, `des_condic`, `mod_fiscal`) — tem evidência técnica muito forte.
2. **Desafio 2 (Bases de Referência):** a principal dor da Análise Dinamizada nos estados é exatamente a falta de bases cartográficas atualizadas em escala compatível (1:25.000 ou melhor), gerando falsos positivos de sobreposição e sobrecarga de revisões manuais. Combinar **Sentinel-2 / CBERS-4A / NICFI + STAC + modelos abertos + auditoria PEC-PCD** ataca o coração da dor da persona *Luana*.
3. **Desafio 1 (Retificação / Produtor):** o app *Meu Imóvel Rural (MIR)* já entrega consulta unificada (CAR + SIGEF + SNCR), mas trava na conectividade rural e na divergência geométrica/cadastral entre bases legadas (CAR vs SIGEF/SNCR). Qualquer solução no D1 precisa atacar essa ponta específica de forma plugável, offline-first e acessível — nunca como chatbot genérico.

---

## 4. Próximas Sondagens Programadas (Fase 1)
- [ ] Inspecionar camadas CAR no DataGEO SP e testar outros portais estaduais (SIMLAM/MT, SEMAS/PA, CEFIR/BA, IDAF/ES, IMA/SC).
- [ ] Testar coleta paginada completa de 1 município real no IAT-PR (respeitando `maxRecordCount=2000` e geometria simplificada/completa) e medir tamanho/tempo.
- [ ] Investigar acesso gratuito a snapshots históricos do CAR (Base dos Dados via BigQuery sandbox / `dados.gov.br` / MapBiomas / SFB).
- [ ] Ler os repositórios públicos do haCARthon (`CARVMP`, `haCARthon2026`, `meucadastrorural`, `geohub-brasil-geo`) para mapear o que já foi feito em código.
- [ ] Acompanhar a live oficial da Enap em **14/12/2026** e consolidar perguntas do formulário oficial.
