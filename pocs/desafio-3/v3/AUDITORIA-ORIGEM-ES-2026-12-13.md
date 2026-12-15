# Origem capixaba · auditoria de cobertura do recorte D3

**Escopo:** camada pública Geobases-ES `geonode:AREA_IMOVEL_1`, Afonso Cláudio. Sondagem e auditoria em **13/12/2026, 21h54–21h56 BRT** (14/12 00h54–00h56 UTC). Validação de contagem e IDs, não de cobertura estadual, geometria, data de atualização dos cadastros ou disponibilidade contínua.

| Checagem | Resultado |
|---|---:|
| WFS 2.0 `resultType=hits`, município | 4.350 feições |
| WFS 2.0 `resultType=hits`, município + rótulo literal + até 4 módulos | 1.121 feições |
| Paginação municipal: 3 na posição 0 e 3 na 2.000 | 6 IDs distintos |
| Paginação do recorte: 14 páginas de 80 e última de 1; posição 1.121 vazia | 1.121 IDs distintos |
| Interseção com os 507 do recorte ES histórico | 507 IDs |
| Do recorte vivo fora dos **2.000** registros do lote histórico inteiro | 614 IDs |
| Do recorte histórico não encontrado no recorte vivo | 0 IDs |
| IAT-PR, contagem granular separada para o mesmo filtro em Cornélio Procópio | 415 feições |

**O que isso demonstra:** o lote capixaba armazenado omite 614 dos 1.121 IDs retornados no recorte ao vivo. Os 614 não constam nem no lote histórico completo de 2.000. O recorte de demonstração de 922 não é a resposta atual dos dois serviços. O teste não identifica quantos dos 614 já existiam na captura histórica, não valida os 4.350 individualmente e não demonstra mudança cadastral. Não somar as contagens dos órgãos como se as filas fossem institucionalmente equivalentes.

## Reproduzir a auditoria

1. Na [origem WFS de Afonso Cláudio](https://ide.geobases.es.gov.br/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=geonode%3AAREA_IMOVEL_1&resultType=hits&CQL_FILTER=municipio%3D%27Afonso%20Claudio%27), conferir `numberMatched`. Repetir com `CQL_FILTER=municipio='Afonso Claudio' AND des_condic='Aguardando analise' AND mod_fiscal<=4` (codificar pela ferramenta HTTP).
2. Para o recorte, remover `resultType=hits`, aplicar `outputFormat=application/json`, `propertyName=cod_imovel`, `sortBy=cod_imovel A`, `count=80` e `startIndex=0,80,…,1120` em chamadas separadas. Exigir coleção íntegra, mesmo `numberMatched` em todas, quantidade esperada, IDs distintos e ordenação crescente entre páginas. Substituir offsets se a contagem atual mudou. Esta extração não é um snapshot transacional: não prova invariância durante a paginação. Não usar o link `next` sem verificar que preserva os parâmetros do recorte.
3. Selecionar no Parquet histórico as linhas de mesmo rótulo e módulos, comparar o conjunto de IDs e depois verificar a presença dos IDs exclusivos no lote histórico inteiro. Não colocar IDs individuais nos relatórios de divulgação. O Parquet histórico permanece local.
4. O [controle de contagem granular do IAT](https://geopr.iat.pr.gov.br/server/rest/services/Geoprocessamento/imoveis_car/MapServer/0/query?where=municipio%3D%27Cornelio%20Procopio%27%20AND%20des_condic%3D%27Aguardando%20analise%27%20AND%20mod_fiscal%3C%3D4&returnCountOnly=true&f=json) mede contagem, não paridade atual de IDs/geometrias no PR.

**Transportes:** a ferramenta web autorizada respondeu HTTP 200; a execução shell com o proxy configurado recebeu HTTP 403 para a contagem WFS 2.0. A ferramenta web truncou uma página de 100 IDs; a auditoria de IDs usou páginas de 80. O navegador gerenciado, via HTTPS de mesma origem, coletou depois o município com geometrias.

**Coleta municipal com geometrias, 13/12, 21h59 BRT:** 4.350/4.350 IDs únicos, 11 páginas de até 400, total WFS igual antes/depois, apenas seis atributos e geometria EPSG:4326. O recorte recalculado contém os mesmos 1.121 IDs da auditoria por filtro independente. Shapely: 4.350/4.350 geometrias válidas, sem reparo. O GeoJSON de **4.270.890 bytes** tem SHA-256 `b3cd00ceaa62515bb9991831fcc6a27790d79230d72be664047b4080ce8fdc01`, permanece local e traz manifesto com offsets, contagem, bytes e hash de resposta por página, não os corpos brutos separados. O coletor `collect_es_browser.js` (checkout de desenvolvimento: `pocs/desafio-3/v3/collect_es_browser.js`) roda numa aba vazia de credenciais, sobre o endpoint oficial. É coleta paginada validada, não snapshot transacional. O banco derivado local pode ser selecionado separadamente; o Parquet de 2.000 continua reproduzível. Ver [controle direto com os dois serviços](BENCHMARK-MULTIFONTE.md).
