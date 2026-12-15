# OpenCAR V3 · Recortes do CAR

Protótipo local separado da V2 publicada. Primeiro vertical do Desafio 3: pesquisar e baixar apenas os cadastros de Cornélio Procópio (PR) com uma condição específica e, opcionalmente, um limite de módulos fiscais. Não atribui elegibilidade, titularidade nem conformidade ambiental.

A consulta conjunta PR–ES está em `/multifonte`; veja [evidências, limites e reprodução](EVIDENCIAS-MULTIFONTE.md). O fluxo municipal original continua disponível em `/`.

Para usar a [coleta paginada ES de 4.350 feições](AUDITORIA-ORIGEM-ES-2026-12-13.md), mantenha o GeoJSON em `../data/snapshots/2026-12-13/es_afonso_claudio_wfs2.geojson` (ignorado pelo Git) e execute:

```sh
python multifonte.py --es ../data/snapshots/2026-12-13/es_afonso_claudio_wfs2.geojson --db multifonte-wfs2.sqlite3
OPENCAR_MULTI_DB=multifonte-wfs2.sqlite3 uvicorn app:app --host 127.0.0.1 --port 8173
```

O recorte padrão passa a ter 1.536 registros desses dois municípios. Sem `--es`, o importador usa o Parquet histórico parcial. O [benchmark](BENCHMARK-MULTIFONTE.md) distingue origem ao vivo, controle local, tempo humano ainda não medido e QGIS Desktop ainda não exercitado.

## Rodar

A partir da raiz do repositório, com FastAPI, Uvicorn, pytest e HTTPX instalados:

```sh
cd pocs/desafio-3/v3
python ingest.py           # arquivo de referência versionado, sem consultar a origem
python ingest.py --live    # opcional: valida o total do serviço e troca o snapshot atomicamente
uvicorn app:app --host 127.0.0.1 --port 8173
```

Abra `http://127.0.0.1:8173`. Para reproduzir o benchmark, volte ao snapshot histórico (`python ingest.py`). O arquivo histórico não tem data de coleta certificada. A coleta nova registra hora UTC e hash. O nome do município é da fonte; não se infere município do código do cadastro. Os arquivos SQLite são locais e ignorados pelo Git.

## Verificar

Para testar a rota de exportação sem insumos do CAR, execute `python -m pytest -q test_exportacao_sintetica.py`. A saída GeoJSON fictícia versionada está em exemplos/recorte-sintetico.geojson (checkout de desenvolvimento: `pocs/desafio-3/v3/exemplos/recorte-sintetico.geojson`). Os [testes no QGIS Desktop](ENSAIO-DA-TAREFA.md#qgis-desktop--teste-distinto) confirmaram a importação desse arquivo e, em outro ensaio sintético, a leitura paginada da coleção OGC municipal. Nenhum deles valida o recorte real ou certifica conformidade OGC.

```sh
python -m pytest -q
python benchmark_v3.py
npm install --no-save --no-package-lock playwright @axe-core/playwright
npx playwright install chromium
node test_browser.cjs
```

Para testar um Chromium já instalado, defina `CHROME`; para salvar capturas, defina `PREVIEW_ARTIFACTS` com um diretório local preexistente. Testes de axe não certificam WCAG. O CSS GovBR-DS Core 3.7.0 é servido localmente com a licença MIT do Serpro, sem usar marca de órgão público.

## Evidência da iteração

- O IAT retornou 971 registros para a contagem municipal, e a coleta independente devolveu 971. Os campos servidos e contornos coincidiram com os do arquivo histórico.
- O recorte padrão devolveu 24 códigos; a checagem independente confirmou os mesmos códigos e geometrias em GeoJSON, e os mesmos códigos em CSV.
- Arquivo histórico municipal: 1.624.069 bytes. Exportação GeoJSON do recorte: 17.233 bytes; CSV sem geometria: 3.225 bytes. Apenas tamanhos descomprimidos, não tráfego efetivo.
- Medianas locais (5 aquecimentos, 30 amostras): 35,38 ms para ler/filtrar em memória os bytes do GeoJSON municipal; 6,82 ms para a resposta ASGI do recorte em GeoJSON, com índice em condição/módulos. Não são tempos do SICAR, de HTTP público ou de um cliente ArcGIS que já filtra na origem. O arquivo de entrada foi carregado em memória antes da medição.
- O GDAL 3.12.4 leu 24 geometrias via GeoJSON e via driver OAPIF, corrigido o limite pedido pelo cliente. Isso não certifica conformidade OGC nem substitui teste no QGIS desktop.
- Controle adicional: uma chamada direta parametrizada no IAT filtrou os mesmos 24 cadastros (mesmos IDs e geometrias), com 17.053 bytes e 6,71 s observados nessa única requisição. OpenCAR retornou 17.233 bytes. Portanto, não há economia frente à alternativa granular do IAT nesse município; repetir medições comparáveis antes de alegar diferença de latência.
- Cobertura de uma camada municipal não é cobertura de UF. O teste não mede disponibilidade externa, nem produz delta temporal ou liberação legal/de privacidade.

## Aderência e limites

[Edital, Briefing, Manual v3 e cronograma atualizado](https://desafios.enap.gov.br/desafios/inova-car/): o backend consulta uma cópia local indexada, publica dicionário mínimo e transfere apenas os campos e registros necessários, em formatos abertos. Métricas de produção, série repetida de comparação com a alternativa granular na fonte, escala em UFs completas, teste de 10 segundos e revisão externa seguem pendentes. Roteiro em [ROTEIRO.md](ROTEIRO.md).
