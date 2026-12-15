# InovaCAR · Guia de retomada

**Checkpoint de pesquisa: 15/12/2026.** Objetivo: construir uma candidatura capaz de provar que resolve uma tarefa real melhor que a alternativa habitual. A prioridade é **D3, depois D1; D2 não avança sem referência operacional e ganho medido**. Não há solução liberada para submissão.

## 1. Comece pelas fontes oficiais

- [Página oficial do InovaCAR](https://desafios.enap.gov.br/desafios/inova-car/): abra o **Edital nº 299/2026**, **Manual do Participante v3**, **Briefing dos Desafios** e **cronograma atualizado** antes de fechar escopo. Na última verificação, inscrição até **22/01/2027**; reconfirme a data na página oficial.
- [Regras auditadas](01-regras-do-edital.md) e [avaliação dos dois dossiês](02-avaliacao-dossies.md). Aderência e capacidade de desenvolvimento têm peso 2 cada. Escala, inovação e viabilidade financeira entram com peso 1. A cláusula 4.4 permite no máximo uma solução por desafio por proponente. Protótipo e pitch são entregas separadas, até três minutos cada.
- No D1, descartar chatbot genérico e app paralelo desalinhado ao MIR. No D2, não duplicar análise estadual nem criar dependência fechada. No D3, não oferecer só um mapa, dashboard ou redesenho sem componente funcional, trabalho técnico de backend e ganho demonstrável.

## 2. O que ler antes de decidir a solução

- [O que o pódio do haCARthon entregava e a régua da banca](../pesquisa/hacarthon-2026/03-valor-para-a-banca.md): Guia oficial, fichas, links dos vídeos e inspeção do CAR Vivo. Usabilidade e relevância eram critérios explícitos; não há parecer individual verificado que explique as notas. As trilhas eram diferentes das atuais.
  - [Seis transcrições originais](../pesquisa/hacarthon-2026/transcricoes/README.md) e [leitura cruzada com marcas de tempo](../pesquisa/hacarthon-2026/04-leitura-das-transcricoes.md): comparar afirmação narrada, código, resultado em demo e artefato conferido. Usar só como referência interna.
- [Evidências de uso e comparadores do D3](../pesquisa/auditoria-sistemas/02-d3-evidencia-de-uso.md), [live oficial e teses investigadas](../pesquisa/auditoria-sistemas/03-live-e-teses-inovacar.md) e [uma tese por desafio](../pesquisa/benchmarks-internacionais/02-teses-selecionadas.md). A live informa o contexto, mas não garante API, sandbox ou integração.
- [D3 — comparação com Brasil, LINZ, Esri, USDA e PDOK](../pesquisa/benchmarks-internacionais/03-d3-comparativo-fluxo-atual.md). Selecionar feições inteiras, cortá-las à área e comparar revisões são operações distintas. O LINZ é referência de entrega de vetor cortado, não prova de superioridade em velocidade ou de exportação histórica cortada.
- [Gate técnico do D2](11-criterio-d2-hidrografia.md) e [regras de privacidade do vídeo](12-criterio-privacidade-video.md). Relatórios e números rotulados V2 são históricos, não evidência atual da candidatura.

## 3. Estado que deve sobreviver à troca de agente

**D3 — OpenCAR Recorte.** Verificado: a CLI local corta uma camada datada por um polígono e entrega GeoJSON de interseções de área positiva com procedência. O caso observado no serviço do IAT-PR retornou 44 candidatos por interseção; foi seleção, não recorte na consulta testada. Não generalizar ao SICAR ou ao Brasil. O teste local de índices favoreceu R-tree sobre GeoParquet naquele caso, não mede o servidor atual nem valor humano. A V3 multifonte é outro ensaio, de agregação e CSV em dois municípios; a junção local com recortes prontos foi mais rápida no controle. QGIS Desktop foi exercitado com dados fictícios em ensaios separados; não há validação de entrega real nem afirmação de conformidade OGC.

**D1 — MIR Próximo Passo.** O caso de comparação é sobreposição **sem solução sugerida**: retificar por etapas ou manter para análise. Não confundir esse percurso com a demo binária de concordância/contestação. A demonstração atual usa dados fictícios e rascunho local não enviado; não há protocolo, integração MIR/SICAR, aceite em leitor de tela nem comprovação com produtor. Avaliar acerto da próxima decisão sem ajuda em celular, não rapidez para salvar rascunho.

**D2 — HidroPatch, condicionado.** O roteiro do IAT confirma que a equipe verifica omissões hidrográficas no GeoSICAR. A versão e licença da camada usada na checagem, a referência independente e o retrabalho atribuível a ela não estão comprovados. BHO/ANA, LAGEO ou FBDS não podem ser assumidos como base operacional. Não ampliar a V2 nem usar métricas antigas como validação.

## 4. Primeiro passo pendente — observar, depois comparar

1. **Antes da demo**, pedir a uma pessoa autorizada que trabalha com dados do CAR para refazer uma etapa da última entrega sem expor informação sensível. Anotar o que ela tinha de entregar, qual fonte e ferramenta escolheu, onde teve dúvida/erro e o que precisou repetir. Um caso orienta hipóteses; três sessões independentes são uma meta exploratória, não uma amostra representativa. Não inventar participante nem contatar terceiros sem autorização.
2. Se o atrito for de recorte ou conferência, fixar **a mesma área, fonte, data/versão, campos e artefato espacial** nos dois braços. O comparador principal é o melhor fluxo habitual: consulta nativa seletiva + QGIS Clip ou PostGIS indexado; incluir carbr-r ou outra ferramenta só com insumos equivalentes. Não trocar geometria por CSV nem comparar com download estadual se a fonte já filtra.
3. Medir **conclusão correta sem ajuda**, acerto na primeira entrega, erros de interpretação e retrabalho. Ver se quem recebe o arquivo abre no SIG e entende o que foi cortado, de qual camada e data. Ausência de cobertura não é resultado vazio. Cronometrar até o arquivo válido, incluindo correções. Separadamente, medir custo do backend com saída espacial igual e condições de cache, transferência e preparo documentadas.
4. **Regra de decisão:** se o melhor fluxo já resolve bem, se a dor for outra ou se não houver ganho técnico equivalente, não ampliar a tese só porque a CLI funciona. Só após valor observado decidir se deve entrar no QGIS, numa API ou numa interface nova. Fazer o roteiro do vídeo depois da evidência, não o inverso.

## 5. Limites de distribuição

Este guia e a pesquisa documentam métodos e resultados, não distribuem snapshots, credenciais, geometrias reais ou dados pessoais. As PoCs de desenvolvimento podem conter arquivos locais ignorados e ter uma versão diferente do GitHub. Em um checkout apenas de documentação, não presumir que a árvore de código ou os insumos estejam disponíveis. Exemplo fictício deve ser identificado como tal. A liberação de código, a licença própria e a submissão dependem de verificações e autorização próprias.
