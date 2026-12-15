# D3 — Demonstração, primeira iteração (2m30s)

> **Registro de iterações internas.** Não usar os passos antigos de abrir detalhe/arquivo real ou o baseline de download integral em material de candidatura. Para pitch, ver o [rascunho separado e auditável](../../../docs/13-pitch-d3-rascunho.md). Na demonstração, mostrar somente a consulta agregada ou a saída sintética explicitamente marcada.

**Pergunta:** quais cadastros de até quatro módulos fiscais em Cornélio Procópio aparecem como analisados e aguardando resposta a uma notificação na camada pública do IAT?

- **0:00–0:25:** Fernando abre o serviço de origem. Para esta tarefa, o fluxo de referência é baixar a camada municipal e depois filtrar localmente.
- **0:25–0:55:** abre o OpenCAR, confirma município, condição e limite. A lista mostra o total da consulta e de onde veio o recorte.
- **0:55–1:25:** abre um resultado e verifica a condição original, a geometria declarada e o metadado da coleta. Não confunde condição cadastral com regularidade ambiental.
- **1:25–2:05:** baixa apenas a seleção em GeoJSON, abre no QGIS; usa o link CSV para repetir a consulta em Python.
- **2:05–2:30:** apresenta paridade e medição com método. Não apresenta QGIS, delta temporal ou ganho externo como validados até verificar cada um.

**Aceite da primeira iteração:** consulta reproduzível; conjunto baixado idêntico à filtragem independente da fonte; erros e resultados vazios claros; navegação por teclado e fluxo utilizável em 360 px. O teste de 10 s, a gravação e a revisão externa são aceites separados.

## Revisão para a coleta municipal paginada · vídeo-alvo 2m35s

- **0:00–0:20:** “Preciso de um CSV para comparar o mesmo recorte em dois municípios, com a origem em cada linha.” Mostrar os dois resultados oficiais sem expor IDs: IAT 415 e Geobases 1.121.
- **0:20–0:47:** mostrar a evidência de cobertura: a captura antiga parava no teto de 2.000, com só 507 dos 1.121 IDs ES do recorte atual; 614 estavam fora do lote inteiro. Não afirmar que o portal dos órgãos esconde registros: WFS permite paginar e os dois serviços também filtram.
- **0:47–1:35:** no OpenCAR local, aplicar até 4 módulos, ler os dois manifestos e baixar um só arquivo do recorte de 1.536 linhas de dados. Mostrar o CSV sem divulgar identificadores individuais na gravação. Não apresentar o rótulo de condição como equivalência jurídica.
- **1:35–2:10:** mostrar rastreabilidade e paridade no [benchmark](BENCHMARK-MULTIFONTE.md). Se o QGIS Desktop for validado e estiver disponível, mostrar a importação; senão, demonstrar GeoJSON na aplicação e omitir a alegação de validação do QGIS.
- **2:10–2:35:** fechar com o que a solução elimina — montar e manter a junção — e o que ainda é limite: duas amostras municipais e cópias locais, sem atualização automática, sem promessa de menos banda ou menor latência.

Tempo estimado, não medição de vídeo. Revalidar privacidade e fazer ensaio cronometrado antes de qualquer gravação definitiva.

## Ensaio técnico da captura agregada · 14/12/2026

- **Verificado:** gravação privada, sem instalar dependências, usando Chrome/Playwright em Xvfb isolado e GStreamer (`ximagesrc → x264enc → mp4mux`). MP4/H.264 de 19,568 s, 1.280×900, 12 qps, uma trilha de vídeo, sem áudio. A pasta temporária está em modo `700` e o MP4 em `600`, fora do Git. SHA-256: `e732fa90b2116d9d7bc604a4ab76477c8910cb8fd990b75664633d73c30c4e7c`.
- **Escopo:** até 4 módulos (1.536 cadastros) → até 2 (1.397) → página de fontes e limites. As duas respostas tinham `cadastros=[]`. O wrapper temporário em loopback permitiu telas, assets e agregados `limit=0`; consultas com linhas, CSV, GeoJSON e Swagger devolveram HTTP 403 nos controles. A captura não abriu arquivos de saída. A prévia foi encerrada.
- **Revisão:** em 20 quadros amostrados a 1 qps, com inspeção ampliada nos três estados, não foram observados códigos de imóvel nem geometrias. A barra com endereço local e o aviso de tradução entraram na imagem. No próximo ensaio, gravar apenas a área útil e revisar a renderização final inteira. Usar artefato sintético rotulado ou agregado seguro para mostrar saída, não o CSV real.
- **Não comprovado por este clipe:** demonstração completa sob o alvo de 2m40s, compreensão em 10 s, qualidade da narração, ganho humano, aceite externo, QGIS Desktop ou revisão de privacidade das peças definitivas. Não anexar nem tratar como vídeo final de protótipo ou pitch.
