# OpenCAR Recorte · resultado verificável do caso privado de RO

**15/12/2026.** Um recorte poligonal do lote local (1.000 perímetros; não uma UF coberta) pela primeira mancha válida que corta parcialmente os dois polígonos em RO. A seleção foi fixada antes de medir. Entradas ignoradas pelo Git; nenhuma geometria ou identificador cadastral real é parte da PoC versionada. O teste privado (checkout de desenvolvimento: `pocs/desafio-3/recorte/ensaio_privado.py`) imprime apenas resultados agregados e remove os bancos temporários ao terminar.

## Resultado

- **Paridade:** 60 pares com o mesmo GeoJSON de **538 bytes**, com uma feição. O oráculo calculou a interseção direta sobre as 1.000 geometrias, sem bbox nem as duas bases preparadas; confirmou a chave local e área nula de diferença simétrica.
- **GeoParquet 1.1:** p50 **1,413 ms**; p95 **1,563 ms**; CPU p50 **1,393 ms**. Leu 2 de 16 grupos e materializou 128 geometrias (17.520 bytes WKB) para um candidato bbox.
- **SQLite R-tree:** p50 **0,858 ms**; p95 **0,930 ms**; CPU p50 **0,862 ms**. O índice materializou só o candidato: uma geometria, 102 bytes WKB. O filtro de precisão dupla no SQLite é adicional à busca pelo índice R-tree.
- **Preparo e armazenamento:** 141,25 ms de leitura/normalização comum; mais 12,12 ms para GeoParquet (434.699 B) ou 17,62 ms para SQLite (573.440 B), observados uma vez. GeoParquet ocupou menos espaço nesse lote, mas perdeu na consulta. WKB materializado e tamanho de arquivo **não** medem bytes do disco ou da rede.

**Rechecagem:** 60 pares adicionais no mesmo caso mantiveram a igualdade e a ordem local: p50/p95 GeoParquet **1,352/1,525 ms** versus R-tree **0,806/0,966 ms**. Não é avaliação independente da infraestrutura nem amostra de cargas reais.

**Protocolo:** 60 pares após aquecimento das duas rotas; alternância de ordem, mesmo processo e mesma área já carregada. Medem abertura local da base, seleção, interseção GEOS, serialização e hashes. Incluem CPU e latência local, não incluem acesso ao órgão, trabalho humano, cache de SO frio ou instalação. O plano de consulta SQLite usa o índice virtual e busca por chave inteira. Python 3.12.3; GEOS 3.14.1; Shapely 2.2.0; PyArrow 26.0.1; SQLite 3.45.1. Não há equivalência comprovada com PostGIS indexado, WFS do órgão ou carbr-r. Não extrapolar para escala, latência do SICAR ou economia de banda.

**Limite de interpretação:** a contagem de grupos é a seleção enviada ao leitor Arrow após checar as estatísticas de bbox, não instrumentação de leitura física. Não isolamos o efeito da ordenação espacial contra outro Parquet com o mesmo codec e tamanho de grupo, nem variamos a amplitude da área no benchmark real. Os casos sintéticos verificam correção da poda, não latência de outras cargas.

## Reproduzir no checkout privado

Da pasta desta PoC, use os lotes originais. Não monte publicamente, arquive ou compartilhe esses caminhos:

~~~bash
../../../.venv/bin/python ensaio_privado.py --camada ../data/raw/car_ro_sample.geojson \
  --prodes ../data/raw/inpe_prodes_amostra.geojson --repeticoes 60
~~~

SHA-256 das entradas: CAR **9039682861c33925af7aa9f59830c1074e70e483a723b8f2fb18f43b30fc6b10**, Prodes **00e3b8d82c7db3a70781c196fc2ef282e06b11719b55fafb10e834e72f28a735**. A publicação de origem e a data do lote histórico não foram reconfirmadas nesta iteração; os hashes identificam exatamente o que foi ensaiado, não versões oficiais homologadas.

**Decisão:** o recorte exato funciona e evita materializar a camada inteira frente à varredura local. **A hipótese de vantagem de GeoParquet contra o índice local não passou neste caso.** Usar R-tree no piloto, não tentar salvar a arquitetura baixando mais cadastros. Antes de investir numa candidatura, observar a tarefa com alguém que a executa. Se o recorte for gargalo, repetir a mesma entrega frente ao melhor fluxo habitual e a um serviço granular equivalente, com versões, escopos e saídas iguais.
