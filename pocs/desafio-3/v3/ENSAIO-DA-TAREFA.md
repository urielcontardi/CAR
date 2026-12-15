# D3 V3 · ensaio privado da tarefa e protocolo externo

## Tarefa

> Entregue um CSV único de Cornélio Procópio (PR) e Afonso Cláudio (ES), com a condição de origem “Aguardando análise” e até quatro módulos fiscais. Inclua ID, UF, município, condição, módulos, área e fonte de cada linha.

**Comparador forte:** consultas granulares nativas no IAT-PR (ArcGIS REST) e Geobases-ES (WFS), com a melhor ferramenta de junção que a pessoa já usa. O [controle direto](BENCHMARK-MULTIFONTE.md) confirmou que cada órgão consegue entregar o recorte sem baixar a base inteira. A condição é uma igualdade textual, não jurídica. Não compare atualidade de cópias locais com consultas ao vivo como se fossem equivalentes.

## Piloto de máquina, sem pessoa externa

Em loopback, Chromium Playwright a 1.280 × 900 px e contexto novo para cada percurso. Seis pares por limite, ordem alternada. O tempo foi da navegação (e aplicação do filtro para 2 MF) até salvar o CSV. O outro caminho foi da execução do comando Python, com duas respostas prontas em disco e sem rede, até salvar o CSV. A validação foi feita fora do cronômetro nos dois caminhos. Os JSONs reproduzem a projeção filtrada dos dois **lotes preservados** nos envelopes nativos; **não** são os corpos HTTP observados ao vivo. Este ensaio não inclui busca, entendimento, intervenção humana, geração dos recortes, rede externa nem atualização.

| Limite | CSV válido nos dois caminhos | Portal local mediana (mín–máx) | Comando granular mediana (mín–máx) |
|---|---:|---:|---:|
| 4 MF | 1.536: 415 PR + 1.121 ES | 320,5 ms (280–415) | 67,5 ms (64–73) |
| 2 MF | 1.397: 333 PR + 1.064 ES | 404 ms (358–512) | 69 ms (66–72) |

**Resultado:** a rota automatizada com os dois recortes em mãos foi mais rápida neste ambiente. O portal elimina da interação a montagem da junção e mantém origem, contagens e datas no mesmo lugar. **Hipótese:** isso poupa passos e retrabalho quando a pessoa não tem uma automação pronta. Não é evidência de economia de tempo humano, banda ou latência de produção. Os 27 testes Python passaram; o teste do navegador a 360 e 1.280 px verificou a consulta só de contagens, a troca de filtro, a exportação GeoJSON e a navegação para a metodologia, sem violações do axe nas regras exercitadas.

## Reproduzir sem repetir a coleta

Em `pocs/desafio-3/v3/`, com os insumos locais já gerados e Playwright instalado (veja o [README](README.md)):

```bash
umask 077
export OPENCAR_MULTI_DB=multifonte-wfs2.sqlite3
../../../.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8173
```

Em outro terminal, no mesmo diretório:

```bash
umask 077
python=../../../.venv/bin/python
es=../data/snapshots/2026-12-13/es_afonso_claudio_wfs2.geojson
privado=$(mktemp -d)
for limite in 4 2; do
  mkdir -m 700 "$privado/$limite"
  "$python" ensaio_tarefa.py preparar "$privado/$limite" --es "$es" --modulos "$limite"
  node ensaio_browser.cjs "$privado/$limite" "$limite" "$python"
done
# Para checar um CSV feito por uma pessoa, com o mesmo limite:
"$python" ensaio_tarefa.py validar "$privado/4" /caminho/privado/entrega.csv
```

Os arquivos de exercício contêm IDs reais e permanecem locais. A interface de consulta pede `limit=0`; a API detalhada e os arquivos **ainda** expõem ID, e o GeoJSON também contém geometria. Não mostrar download aberto nem dados reais em gravação de divulgação. Não publicar o banco ou as amostras privadas. O validador aceita ordem diferente e tolerância numérica de 1e-9; exige sete campos, chaves fonte/ID completas e únicas e atributos correspondentes. Não imprime IDs nem linhas.

## Sessão externa · ainda não executada

1. Convide primeiro uma pessoa externa indicada pelo Uriel, preferencialmente quem já filtra dados abertos. Registre apenas código anônimo e familiaridade com planilha, GIS e APIs. Use uma estação autorizada; nenhum link público é necessário. Não grave áudio, tela ou nome sem consentimento separado. Não enviar dados brutos ao participante por chat.
2. **10 segundos:** mostre a tela inicial sem explicar objetivo nem solução. Oculte ao terminar e pergunte: “Para quem é esta tela? O que ela permite fazer?” Antes de rodar, defina acerto como reconhecer alguém que precisa consultar dados do CAR de dois lugares e gerar um arquivo com as origens; não exija jargão ou citar estados. Registre resposta anonimizada, confusão com consulta nacional/oficial e aprovação/reprovação.
3. Depois entregue a tarefa acima, igual nos dois caminhos. Use um limite por pessoa nos dois caminhos e alterne a ordem entre pessoas (A→B e B→A); use 2 MF em réplicas independentes ou para diagnóstico do viés do padrão 4 MF. Registre ordem e nunca misture os limites num mesmo par. Dê tempos iguais de orientação. Não ensine como clicar nem bloqueie notebooks, planilhas ou QGIS. Para a linha de base com insumos prontos, dê os dois JSONs granulares e deixe a pessoa optar pela ferramenta habitual ou pelo comparador já pronto (`ensaio_tarefa.py juntar DIRETÓRIO CSV`). Para uma rodada separada de configuração, dê as origens oficiais documentadas; valide contra dados de mesma janela e não publique comparação se a fonte mudou ou falhar. Não usar download massivo como linha de base principal.
4. Inicie o cronômetro na entrega da tarefa e finalize com o CSV declarado pronto. Rode o validador fora do cronômetro. Em caso de erro, registre a primeira tentativa e, se houver, o tempo até corrigir; ajudas e desistências nunca viram zero. Observe passos ativos (consulta/configuração, normalização, junção, revisão), erros, dúvidas e recuperação. Capture também qual rota a pessoa escolheria para executar uma vez e qual escolheria para repetir semanalmente, e por quê.
5. Relate tempos pareados, acerto por rota, passos e ajuda, caso a caso, sem extrapolar. Uma pessoa valida entendimento inicial, não uma taxa populacional. O teste com a fonte ao vivo e um eventual SLA/backend são experimentos separados.

| Participante anônimo / perfil | Limite / ordem | Rota | Tempo até 1ª entrega | Aprovou validador? | Retentativa / ajuda | Passos / dúvidas | Resposta dos 10 s |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — |

## QGIS Desktop · teste distinto

**Primeira checagem segura, sem mover a base real:** em QGIS Desktop, abra recorte-sintetico.geojson (checkout de desenvolvimento: `pocs/desafio-3/v3/exemplos/recorte-sintetico.geojson`) como camada vetorial local e use “Zoom para a camada”. Devem aparecer 3 polígonos fictícios: 2 de `sintetica-a` e 1 de `sintetica-b`, com coordenadas longitude/latitude WGS 84 e identificadores `DEMO-*`. Na tabela, confira as três linhas e a coluna `fonte`; registre a versão, a contagem e se mapa e tabela abriram sem erro. O arquivo foi emitido pela rota real a partir de um SQLite inteiramente fictício. O teste local verifica o contrato e as geometrias; não verifica o QGIS Desktop, os dados reais nem uma conexão OGC. Pode ilustrar o formato num ensaio de vídeo se rotulado como fictício; não misturar suas contagens com as da auditoria PR/ES.

**Verificado em 14/12:** QGIS Desktop 3.44.16-Solothurn abriu o exemplo via interface em display Xvfb; a sonda acionou “Zoom para a camada”, verificou canvas renderizado e leu as três linhas da tabela visível. CRS EPSG:4326, três polígonos válidos e fontes 2+1. O SHA-256 do GeoJSON foi `b232a1148d8bb109f42a0fc939fed7f982b23990db7874cafe5117410b4c8837`. Apenas o exemplo fictício e a sonda entraram no container, sem rede ou portas publicadas. Não foi sessão manual com participante.

Para reproduzir, use a sonda de Desktop (checkout de desenvolvimento: `pocs/desafio-3/v3/exemplos/verificar_qgis_desktop.py`) no QGIS LTR `qgis/qgis@sha256:2412d253c5abba2b1ad53050c0d4a4aeaae0f7abc27cb3714d300204e3bf3232` (linux/amd64). Copie apenas o exemplo e a sonda, monte-os somente para leitura em `/input` e rode `xvfb-run -a qgis --noplugins --noversioncheck --profiles-path /tmp/qgis-config --code /input/verificar_qgis_desktop.py` com `HOME=/tmp`, sem rede e com perfil descartável. A sonda termina o QGIS; não usar em sessão com projeto aberto.

**Conexão OGC experimental · verificada separadamente em 14/12:** no QGIS Desktop 3.44.16, o provedor nativo `OAPIF` abriu a coleção municipal com o app FastAPI real alimentado por SQLite fictício. Dos 104 polígonos fictícios, o filtro entregou 103 únicos e excluiu o registro acima de quatro módulos. O log do serviço comprova leitura de `items?limit=100` e de `items?limit=100&offset=100`. A prévia usou socket Unix e ponte para loopback dentro do container sem rede, sem portas publicadas nem dados reais. Reproduzir pelo ensaio isolado (checkout de desenvolvimento: `pocs/desafio-3/v3/exemplos/verificar_ogc_qgis_desktop.sh`), com a mesma imagem LTR em cache e a venv do repositório: `bash exemplos/verificar_ogc_qgis_desktop.sh` a partir desta pasta. A coleção permanece **municipal, não multifonte**; o endpoint `/conformance` continua sem declaração de classes. Isso verifica compatibilidade neste cliente e caso, não conformidade OGC, desempenho, descoberta por outro cliente ou integração com o SICAR.

**Pendente:** em ambiente autorizado, repetir com o GeoJSON privado somente se a tarefa real exigir geometria. Registrar versão, método e contagens; não salvar projeto com caminhos internos nem fotografar IDs/geometrias reais para divulgação. O GDAL já leu o recorte multifonte; isso não substitui o teste do recorte real no Desktop.
