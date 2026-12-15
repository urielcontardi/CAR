# D3 V3 · validação com duas fontes

> **Checkpoint histórico de 922 registros.** A rodada seguinte obteve a [coleta municipal paginada do ES](AUDITORIA-ORIGEM-ES-2026-12-13.md) e a combinação opcional de 1.536 registros e dois municípios. Consulte o [benchmark equivalente](BENCHMARK-MULTIFONTE.md) antes de reutilizar os números abaixo.

**Pergunta demonstrável:** quais cadastros de até quatro módulos fiscais têm o rótulo de origem “Aguardando análise” nos dois recortes disponíveis? Fernando aplica um filtro e exporta um arquivo com origem identificada por linha. Não é análise de regularidade, nem comparação de desempenho entre órgãos.

| Origem | Protocolo de coleta | Lote local | Selecionados |
|---|---|---:|---:|
| IAT-PR · Cornélio Procópio | ArcGIS REST | 971 | 415 |
| Geobases-ES · Afonso Cláudio | WFS | 2.000 | 507 |
| **Total dos lotes** | | **2.971** | **922** |

- **PR:** reuso do snapshot histórico da primeira iteração. A conferência de 971/971 e identidade com a coleta independente é do checkpoint anterior, não uma coleta desta rodada.
- **ES:** reuso da captura de 13/12/2026 às 19h32 de Brasília. O pedido WFS tinha teto de 2.000 e retornou exatamente 2.000. Não há evidência de total municipal, nem de cobertura estadual. O Parquet local tem 2.000 IDs distintos e SHA-256 `f6ca3ed0c7fa7c48e21bc1a3fd42a6a2f9653fbc9fefbaec3ca8118aac39db0a`. O hash do GeoJSON bruto registrado no manifesto não foi recalculado (original bruto indisponível). As duas tentativas de consulta atual ao host receberam 403 no túnel do proxy; isso não demonstra indisponibilidade da Geobases.
- **Semântica:** o filtro usa o texto cadastral literal `Aguardando analise` nas duas fontes. Não inferimos identidade das filas ou dos processos estaduais. Limite de módulos usa valor da fonte; valores ausentes não entram no filtro.

## Como reproduzir localmente

No diretório `pocs/desafio-3/v3`, com o snapshot PR existente (ou gerado com `python ingest.py`) e o Parquet capixaba local com seu manifesto correspondente:

~~~sh
python multifonte.py
python -m pytest -q
uvicorn app:app --host 127.0.0.1 --port 8173
~~~

Abra `http://127.0.0.1:8173/multifonte`. A rota `/api/multifonte` fornece a fonte e cobertura do lote, os dados paginados e o total por fonte. Os testes leem GeoJSON e Parquet de origem diretamente, calculam o filtro de forma independente e verificam contagem, IDs sem duplicação, fonte no CSV e igualdade de coordenadas no GeoJSON. A ausência do Parquet local faz o teste de paridade real ser pulado; não o trate como validação de ponta a ponta. SQLite e Parquet não são commitados.

**Comparativo correto:** o fluxo manual equivalente exige pelo menos dois resultados de origem e a junção dos esquemas no cliente; o protótipo entrega o recorte conjunto em uma consulta sobre uma cópia local, com rastreabilidade. Isso mostra simplificação do fluxo de consumo, não um ganho de bytes ou de latência sobre os serviços oficiais. Ainda falta comparar com um fluxo real automatizado do usuário e validar atualidade/cobertura da segunda fonte ao vivo.

**Verificações locais:** Chromium a 360 e 1.280 px percorreu a consulta dos dois lotes, alteração do limite e download do CSV, sem violações detectadas pelo axe nas regras exercitadas. GDAL 3.12.4 leu as 922 geometrias do GeoJSON exportado; 922/922 válidas no Shapely, sem reparos. O CSV do recorte tem 98.156 bytes e o GeoJSON 1.063.070 bytes, sem compressão. Esses tamanhos são absolutos, não uma comparação de tráfego entre serviços.

**Marco seguinte:** validar contagem e paginação na origem ES por acesso autorizado, verificar QGIS desktop e comparar tempo para completar a tarefa com uma pessoa externa. O teste local não substitui essas etapas ou a avaliação de privacidade antes de qualquer publicação. Ver [Briefing e documentos oficiais](https://desafios.enap.gov.br/desafios/inova-car/).
