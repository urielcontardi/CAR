# D3 · benchmark da mesma tarefa (13/12/2026)

**Tarefa:** obter um CSV único de Cornélio Procópio (PR) e Afonso Cláudio (ES), para o rótulo de origem “Aguardando análise” e até 4 módulos fiscais, com identificador, UF, município, condição, módulos, área e fonte. O comparador é a consulta **granular nativa** das duas origens, não o download estadual inteiro.

| Controle | IAT-PR | Geobases-ES | OpenCAR local |
|---|---:|---:|---:|
| Solicitações de dados para obter o recorte | 1 ArcGIS REST | 1 WFS 2.0 | 1 exportação CSV |
| Registros | 415 | 1.121 | 1.536 |
| Corpo descomprimido, bytes | 83.000 JSON | 279.955 JSON | 162.041 CSV |
| Corpo codificado observado no navegador, bytes | 13.103 | 34.420 | não medido |

- Origem observada às 22h02 de Brasília. IAT: URL do [endpoint ArcGIS](https://geopr.iat.pr.gov.br/server/rest/services/Geoprocessamento/imoveis_car/MapServer/0/query), `where=municipio='Cornelio Procopio' AND des_condic='Aguardando analise' AND mod_fiscal<=4`, `outFields=cod_imovel,cod_estado,municipio,des_condic,mod_fiscal,num_area`, `returnGeometry=false` e `f=json`. ES: WFS 2.0 da [auditoria](AUDITORIA-ORIGEM-ES-2026-12-13.md), mesmo filtro, `propertyName` com os mesmos seis campos, `count=1200,startIndex=0` e sem selecionar geometria. Cada serviço entregou seu recorte sem precisar de download em massa. Não houve deduplicação cruzada inferindo identidade fundiária.
- **Paridade:** 1.536/1.536 IDs por fonte. ES: os seis campos das 1.121 linhas foram idênticos, por SHA-256 das tuplas JSON ordenadas por ID. PR: 328 linhas exatamente iguais; 82 números em módulos e 9 em área diferiram em precisão de ponto flutuante (maiores desvios absolutos de `4,45e-16` e `1,78e-15`); todos os demais campos coincidiram. Paridade PR com tolerância absoluta de `1e-9`, sem arredondar a base armazenada. Não se compararam geometrias nas consultas diretas sem geometria.
- **A leitura dos bytes é descritiva.** Os 362.955 bytes descomprimidos das origens somam JSONs com envelopes nativos; 162.041 bytes é CSV, outro formato. As origens já transferiram 47.523 bytes de corpo codificado nesta observação, enquanto não medimos a exportação OpenCAR por HTTP codificado. Não alegar redução de banda. A origem fornece dados atuais; OpenCAR serve cópias datadas ou históricas, não tem atualização automática validada.

## Controle local de junção automatizada

Reproduzir após gerar o banco com o mesmo GeoJSON do ES: `OPENCAR_MULTI_DB=multifonte-wfs2.sqlite3 python benchmark_multifonte.py --es ../data/snapshots/2026-12-13/es_afonso_claudio_wfs2.geojson`. O comparador começa com respostas JSON locais projetadas e pré-filtradas a partir dos mesmos insumos, sem contabilizar a consulta de origem. A API começa com o SQLite já construído. Alternam-se as ordens em 5 aquecimentos e 30 repetições. Ambos geraram **CSV idêntico byte a byte** (1.536 linhas de dados; 162.041 bytes). Medianas locais: **20,984 ms** para interpretar, juntar e serializar os dois resultados, **30,727 ms** para a chamada ASGI ao OpenCAR. A junção isolada foi mais rápida. Isso **não** é latência de tráfego nem desempenho de produção. No lote anterior de 922 linhas, o controle também foi mais rápido (13,001 ms contra 26,619 ms, nessa execução).

**Diferencial comprovável:** em vez de configurar dois filtros, interpretar dois esquemas e manter uma junção, o consumidor baixa um CSV com a procedência já marcada, sem acionar os órgãos durante a consulta local. A contagem municipal da origem fica distinguível de uma primeira página parcial. Ferramentas dos órgãos já oferecem filtros; reduzir dependências de consumo e tornar cobertura/atualidade verificáveis é mais defensável do que vender velocidade.

## Aceite ainda não realizado: tempo de uma pessoa e QGIS Desktop

Veja [o piloto automatizado e o protocolo externo](ENSAIO-DA-TAREFA.md). O piloto acrescenta um segundo limite com CSV validado e não substitui o teste com uma pessoa.

1. Fornecer a mesma descrição de tarefa e mesma política de consulta às origens. Uma pessoa não envolvida faz os dois percursos em ordem alternada; pode usar a ferramenta que já usa (planilha, QGIS ou notebook). Disponibilizar os links oficiais e não esconder a consulta granular. Registrar, separadamente, a versão com consultas prontas e a descoberta/configuração inicial. Usar outro limite com paridade verificada para reduzir efeito de memorização, se fizer repetição.
2. Cronometrar do início da tarefa até entregar um CSV verificável. Validar contagem, unicidade, seis campos e procedência por linha. Registrar passos ativos, erros/retrabalho, desistências e resposta em 10 segundos sobre para quem serve e qual tarefa resolve. Não extrapolar de uma pessoa ou do cronômetro ASGI.
3. No QGIS Desktop, abrir o GeoJSON exportado e conferir camada, CRS esperado EPSG:4326, geometrias, contagem e identificação por fonte. A jornada OGC API–Features é teste separado: o endpoint OGC experimental atual é **municipal PR**, não multifonte. Não confundir importação offline com conexão ao serviço OGC ou certificação. Não havia QGIS Desktop localizado neste host por PATH, dpkg, Flatpak, Snap ou imagem Docker local correspondente; nenhuma instalação de sistema foi feita.
