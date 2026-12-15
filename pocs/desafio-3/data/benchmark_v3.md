# Benchmark V3: SICAR WFS (hoje) vs parquet estatico particionado

Executado em 2026-12-15T21:12:15+00:00 UTC. Snapshot do lake: `snapshot=2026-12-15` (ingerido do proprio WFS no mesmo dia). Maquina: Apple M2, 8 cores, 24 GB, macOS-26.6.2-arm64-arm-64bit-Mach-O; Python 3.14.7, DuckDB 2.0.1, v2.11.9.

## Metodologia

- **Hoje (a)**: WFS 2.0 `geoserver.car.gov.br/geoserver/sicar/ows`, camada `sicar:sicar_imoveis_<uf>`, GeoJSON gzip, melhor filtro no servidor (`CQL_FILTER`, `BBOX`, `propertyName`, sem geometria quando a pergunta nao precisa). 5 chamadas sequenciais por pergunta, 2s entre elas (ninguem sofreu carga). Bytes = corpo HTTP na rede (gzip). RTT TCP ate o servidor: 134 ms.
- **Hoje (b)**: download publico GPKG; ver secao propria (so tamanhos).
- **Novo (layout V3.1)**: DuckDB (spatial + httpfs) lendo, por UF, `attrs.parquet` (so atributos, ordenado por municipio+cod_imovel, row groups de 4000, page index, bloom em cod_imovel; Q1, Q1b, Q2, Q4, Q5, Q6) e `part.parquet` (GeoParquet, Hilbert, row groups de 1000, colunas bbox; so Q3). Q4 usa o municipio embutido no id (`UF-<IBGE>-<hash>`) como filtro extra. Coluna 'v1 layout' = medicao anterior (um `part.parquet` de ~50k linhas/row group). Antes era: `part.parquet` (GeoParquet, Hilbert, colunas bbox) via HTTP Range de um Caddy local. Cada rodada = instancia DuckDB nova (sem cache do DuckDB). Bytes = soma do campo `size` do access log do Caddy (corpo de resposta, sem cabecalhos). Referencia: DuckDB lendo o arquivo local.
- Tempo: p50/p95 de 5 rodadas (com n=5, p95 ~ proximo do maximo). Q4 usa 5 `cod_imovel` distintos para nao medir cache.
- Parametros: Q1 ES/Linhares/condicao regularizacao ambiental; Q1b AC/Senador Guiomard/'Analisado, aguardando atendimento a notificação' (essa condicao so existe no AC no snapshot; 0 linhas no ES); Q2 AC `data_atualizacao >= 2026-11-15T00:00:00Z`; Q3 bbox [-40.748, -20.045, -40.652, -19.955] (~10x10 km, area mais densa do ES, com geometria); Q4 id aleatorio ES; Q5 ES agregado municipio x condicao.

## Resultados

| Q | Linhas (novo / WFS) | WFS p50 / p95 (s) | WFS bytes | Novo HTTP p50 / p95 (s) | Novo bytes V3.1 (reqs) | Novo bytes v1 layout (reqs) | Novo local p50 (s) | Paridade |
|---|---|---|---|---|---|---|---|---|
| Q1 | 804 / 804 | 0.533 / 0.684 | 69.9 kB | 0.043 / 0.061 | 0.46 MB (13) | 5.52 MB (9) | 0.007 | identico |
| Q1b | 588 / 588 | 0.556 / 0.64 | 50.6 kB | 0.04 / 0.041 | 0.26 MB (11) | 3.00 MB (8) | 0.006 | identico |
| Q2 | 8730 / 8730 | 1.963 / 2.864 | 0.43 MB | 0.065 / 0.068 | 3.09 MB (20) | 3.00 MB (6) | 0.016 | identico |
| Q3 | 1289 / 1289 | 0.587 / 0.619 | 0.23 MB | 0.063 / 0.108 | 3.17 MB (14) | 21.81 MB (13) | 0.012 | identico |
| Q4 | [1, 1, 1, 1, 1] / [1, 1, 1, 1, 1] | 0.245 / 0.443 | 0.5 kB | 0.031 / 0.033 | 0.27 MB (6) | 5.52 MB (5) | 0.006 | identico |
| Q5 | 388 / 50000 linhas brutas em 5 paginas medidas (de 14 necessarias) | 6.403 / 8.749 **por pagina**; ~89.64 total (extrap. 14 pag.) | ~6.68 MB (extrap.) | 0.088 / 0.094 | 0.36 MB (69) | 0.15 MB (8) | 0.006 | 50000 linhas checadas, 0 divergencias |
| Q6 | 51742 / 51742 esperadas, 6 paginas necessarias | 2.694 / 2.999 **por pagina**; ~16.16 total (extrap. 6 pag.) | ~3.04 MB (extrap.) | 0.118 / 0.139 | 5.87 MB (56) | n/a (pergunta nova) | 0.041 | linhas no CSV = 51742; contagem do lake = 51742; nao comparada linha a linha com o WFS |

## Concorrencia (so servidor estatico local; o governo NAO foi testado sob carga)

| Clientes | Consultas | Erros | Tempo total (s) | Bytes servidos | Req HTTP | Q1 p50/p95 | Q2 | Q3 | Q4 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 0 | 0.67 | 6.99 MB | 54 | 0.156/0.156 | 0.164/0.164 | 0.186/0.186 | 0.143/0.143 |
| 50 | 200 | 0 | 15.74 | 348.49 MB | 2686 | 4.569/8.793 | 4.198/9.031 | 1.035/4.874 | 3.702/7.264 |

clientes e servidor na MESMA maquina (loopback): CPU do cliente DuckDB x50 compete com o servidor; nao e capacidade de CDN. Servidor governamental NAO foi testado sob carga.

## Download publico SICAR (b)

- Portal antigo `consultapublica.car.gov.br`: NAO resolve no DNS (portal antigo fora do ar).
- Portal novo: https://consulta.car.gov.br/geoservices (SPA; front carrega google reCAPTCHA api.js; config/env.json traz siteKey).
- Captcha/e-mail: UI avisa 'recaptchaWarn' e exige reCAPTCHA antes do download; guias anteriores (2023-24) descrevem captcha + e-mail no portal antigo por municipio.
- Observacao tecnica: o endpoint GET consulta.car.gov.br/api/downloadBase/get-url-file-s3?fileName=<UF>[_<Municipio>]_AREA_IMOVEL.gpkg&typeFile=gpkg respondeu 200 com URL S3 pre-assinada (1h) SEM enviar token de captcha numa chamada direta; NAO usado para baixar, so Range 0-0 para ler o tamanho. Pode mudar a qualquer momento; o contrato oficial e a UI com captcha.
- Tamanhos (GPKG, so tema AREA_IMOVEL): ES_AREA_IMOVEL.gpkg (UF inteira) = 96.98 MB; ES_Linhares_AREA_IMOVEL.gpkg (1 municipio) = 2.81 MB; AC_AREA_IMOVEL.gpkg (UF inteira) = 25.96 MB.
- GPKG/CSV por tema (perimetros, APP, RL...); atualizacao mensal segundo a pagina 'Sobre'. NAO medido (exigiria baixar via fluxo com captcha); so tamanhos.

## Ressalvas

- **Rede**: o caminho novo roda em loopback (rede ~0 ms, banda ~infinita); o WFS vai pela internet ate o servidor do governo. Tempos de parede NAO sao comparaveis em latencia de rede; a comparacao justa e **bytes transferidos** e numero de requisicoes. Em rede real o tempo do caminho novo sobe com bytes/banda + RTT x requisicoes.
- **Cache**: WFS pode ter cache do servidor/GeoServer (mesma query repetida 5x; Q4 varia o id). Caminho novo: cache do DuckDB desligado por instancia nova, mas o cache de pagina do SO e quente (arquivos acabaram de ser lidos); `Novo local` e o piso.
- **Snapshot**: o lake foi ingerido do WFS minutos antes; diferencas de paridade (Q2 sobretudo) sao registros alterados depois do snapshot. Q1/Q3/Q4 comparam conjuntos de `cod_imovel`.
- **Q3**: WFS filtra por intersecao real com o bbox; o novo usa pre-filtro por colunas bbox + `ST_Intersects` exato; resultado deve coincidir.
- **Q4**: layout V3.1 ordena attrs por (municipio, cod_imovel) e poe bloom filter em cod_imovel; o id embute UF e IBGE (`ES-3203205-<hash>`), usado como filtro de municipio. 264 de 131346 ids do ES (e 3 do AC) tem o IBGE do id diferente de `cod_municipio_ibge`: para esses o hint nao acha a linha (um fallback sem hint le so o bloom + ~0,5 MB, nao implementado/medido).
- **Q5**: o WFS nao agrega; a unica via e paginar (teto 10000 feicoes/pagina, `sortBy` obrigatorio). Medimos 5 paginas e extrapolamos o total; nao ha 5 chamadas suficientes para o ES inteiro e nao sobrecarregamos o servidor.
- **Bytes (V3.1)**: o WFS ainda vence em bytes em Q1, Q1b, Q3 e Q4 (kB a 0,2 MB contra 0,26 a 3,2 MB), mas a diferenca caiu de 20-10000x para ~2-14x (Q1 5,5->0,46 MB; Q3 21,8->3,2 MB; Q4 5,5->0,27 MB). Q2 nao melhorou (3,1 MB vs 0,43 MB; filtro por data nao correlaciona com a ordenacao, le a coluna inteira; so e vantagem se o attrs for ordenado/particionado por data). Q5 subiu de 0,15 para 0,36 MB (row groups menores = mais metadados/req) e ainda vence o WFS (~6,7 MB, 14 paginas). Q6 (CSV de atributos): ~5,9 MB lidos contra ~3 MB do WFS CSV gzip extrapolado, porque o parquet entrega 11 colunas e o CSV de saida e gerado localmente; aqui o WFS e menor em bytes mas leva ~16 s em 6 paginas contra ~0,1 s.
- Tempo de parede do WFS varia entre execucoes (RTT TCP 64 ms na V1, 134 ms nesta); os bytes do WFS sao estaveis.
- Duas UFs (ES, AC); um unico snapshot; uma maquina. Sem intervalo de confianca alem de p50/p95 de n=5.
