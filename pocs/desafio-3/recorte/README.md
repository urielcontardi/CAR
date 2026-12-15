# OpenCAR Recorte · PoC D3

**Checkpoint 15/12/2026:** PoC funcional em linha de comando. No ensaio com dados reais, as duas rotas entregaram a mesma interseção, mas GeoParquet perdeu para SQLite R-tree. A rota local padrão é a indexada; nenhuma vantagem de candidatura foi comprovada. Ver [benchmark](BENCHMARK.md).

## Tarefa e evidência

**Uma operação:** uma área poligonal + uma camada de perímetros do CAR com versão → GeoJSON das interseções de área positiva, com procedência verificável. A [entrega pública CAR × Prodes](https://www.gov.br/mma/pt-br/assuntos/controle-ao-desmatamento-queimadas-e-ordenamento-ambiental-territorial/controle-do-desmatamento-1/atendimento-ao-manual-de-credito-rural) e a [nota técnica do INPE, pp. 2–3](https://terrabrasilis.dpi.inpe.br/app/prodes/mcr/dados/NT_BaseMCR_CARxPRODES_INPE.pdf#page=2) documentam essa operação como **uma etapa** de um trabalho real. Não reproduzimos limiares, cálculo de hectares, agregação anual, faixa de exclusão, finalidade regulatória ou a base nacional publicada. Não classificamos pessoas ou cadastros.

**Controle executado:** reutilizamos um lote histórico local de 1.000 perímetros (origem anotada no lote: SEDAM-RO WFS, camada declarada) e uma mancha válida do lote local rotulado Prodes em RO. Nas amostras, a inspeção encontrou 12 pares RO com área positiva, seis com corte parcial dos dois polígonos. Caso fixado antes de medir a PoC: primeira mancha válida em ordem do arquivo, rotulada RO, que corta parcialmente pelo menos um perímetro; posição 553, ano 2020. O GeoJSON de entrada tem 1.176.998 bytes e o controle materializou os 1.000 perímetros para obter uma interseção. É uma observação de máquina, não prova de gargalo do WFS ou de demanda do usuário por esse arquivo.

## Plano e regra de decisão

1. **Reprodução local:** reaproveitar os dois lotes e fixar entrada, área e regra geométrica. Sem coleta nova de CAR e sem contato com terceiros.
2. **Implementação:** usar bbox para selecionar candidatos e GEOS para cortar pelo polígono real. Comparar GeoParquet 1.1 com poda de grupos e SQLite R-tree com o mesmo núcleo, contrato de saída e versão. Incluir cenários sintéticos de toque sem área, recorte côncavo, buraco, saída vazia e múltiplas partes.
3. **Verificação:** conferir chaves locais e geometria contra oráculo direto; exigir o mesmo GeoJSON nos dois caminhos. Medir p50/p95, CPU, bytes de geometria materializada, tamanho de saída e custo de preparo. Não confundir bytes lógicos com tráfego. Se GeoParquet não ganhar do índice para o caso, manter o resultado negativo; não ampliar a coleta para defender arquitetura.

**Limites de produto:** o comparador R-tree é forte no laboratório, não equivale a PostGIS ou WFS do órgão. Ainda faltam sessão com usuário externo, melhor fluxo real ponta a ponta e validação de ganho no backend frente a serviço granular equivalente. Os [requisitos e exclusões do D3](../../../docs/01-regras-do-edital.md#6-matriz-de-requisitos-e-proibições-por-desafio-briefing-oficial) não permitem vender apenas mapa, catálogo ou filtros. Sem promessa de integração, conformidade ou escala. [Privacidade](../../../docs/12-criterio-privacidade-video.md): só exemplos sintéticos no Git e em qualquer prévia visual; nenhum dado real, identificador original, deploy público ou submissão.

## Rodar agora com dados fictícios

Na pasta CAR, com a venv existente (Python 3.12, NumPy, Shapely 2.2, PyArrow 26 e SQLite com R-tree):

~~~bash
cd pocs/desafio-3/recorte
PY=../../../.venv/bin/python
DEMO=$(mktemp -d /tmp/opencar-demo.XXXXXX)
"$PY" exemplo.py "$DEMO/entrada"
"$PY" recorte.py preparar --camada "$DEMO/entrada/camada.geojson" --base "$DEMO/base" --versao ficticio-v1
"$PY" recorte.py recortar --base "$DEMO/base" --aoi "$DEMO/entrada/concava.geojson" --saida "$DEMO/resultado.geojson"
"$PY" -m pytest -q -p no:cacheprovider test_recorte.py
printf 'Saída fictícia: %s\n' "$DEMO/resultado.geojson"
~~~

Resultado esperado: **3 recortes poligonais**, de 6 candidatos pelo retângulo. Uma feição fora do polígono côncavo, uma dentro do buraco e o toque sem área ficam de fora. A área pequena retorna 1; a área vazia, 0. O GeoJSON fictício já gerado (checkout de desenvolvimento: `pocs/desafio-3/recorte/exemplos/recorte-ficticio.geojson`) é o artefato espacial para abrir num SIG, sem mapa-base. Não houve teste desta versão no QGIS Desktop. Para repetir com GeoParquet, passe **--rota parquet** e um arquivo de saída novo. **comparar --base … --aoi …** executa os dois caminhos e exige igualdade byte a byte.

**Contrato:** GeoJSON RFC 7946 (lon/lat, 2D), uma camada de polígonos válidos e uma única área Polygon ou MultiPolygon. Não reprojeta, não simplifica, não corrige silenciosamente geometrias inválidas e não calcula hectares. Mantém buracos e múltiplas partes. A única propriedade da saída é **feicao_local**, o ordinal do snapshot: não é ID CAR. O manifesto registra versão e hash da entrada; o comando de recorte informa hash da área e do arquivo produzido. Nenhuma rota de rede. Não há instalação nova nem licença de distribuição decidida nesta rodada.

**Aceite verificado:** 14 testes passaram numa pasta temporária contendo somente o núcleo, o gerador fictício, o teste e a amostra. A CLI recriou o GeoJSON fictício byte a byte e recusou sobrescrever a saída, usando a venv existente. Sem banco real, Git ou servidor no ensaio sintético; não é teste de instalação limpa.
