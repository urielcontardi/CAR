# D3 · OpenCAR — rascunho interno de pitch

**Não submeter.** Texto para ensaio e revisão, não vídeo gravado nem prova de valor humano. Alvo narrativo: cerca de 2m30, a cronometrar. Na Fase 1, o [Edital nº 299/2026, cláusulas 6.2–6.3](01-regras-do-edital.md#3-elegibilidade-submissão-e-entregáveis-cláusulas-4-e-6), o Manual v3, o Briefing e o [cronograma oficial atualizado](https://desafios.enap.gov.br/desafios/inova-car/) orientam dois MP4 separados, de até 3 min cada. A data da inscrição segue 22/01/2027 na página oficial checada em 14/12.

## Narração proposta

**0:00–0:25 · Tarefa e contexto.** “Se uma pessoa que trabalha com dados do CAR precisa comparar dois municípios, ela pode precisar entregar um arquivo com o mesmo recorte e saber de onde veio cada linha. O Briefing da Enap aponta downloads volumosos e dificuldade de documentação. Mas duas fontes que testamos já filtram na origem. Nossa hipótese é mais específica: preparar e conferir um recorte comum pode tomar trabalho mesmo quando o filtro já existe.”

**0:25–0:55 · Solução.** “O OpenCAR filtra cópias locais datadas de Cornélio Procópio, no Paraná, e Afonso Cláudio, no Espírito Santo. Em vez de montar a junção na hora de usar o dado, a pessoa aplica um filtro e obtém um único arquivo com a fonte em cada linha. A tela separa o que veio de cada órgão e informa o limite da cobertura. Não é uma consulta ao SICAR em tempo real.”

**0:55–1:30 · Prova e comparação.** “Para o rótulo ‘Aguardando análise’ e até quatro módulos fiscais, as consultas nativas retornaram 415 e 1.121 registros. Conferimos os mesmos registros: 1.536 no recorte de dois municípios. Com os dois resultados já prontos, o script de junção e o OpenCAR produziram o mesmo CSV; o script foi mais rápido no controle local. O que mostramos é entrega unificada e rastreável, não economia de banda nem ganho de tempo da pessoa.”

**1:30–2:00 · O que decide se vale a pena.** “O próximo teste começa pela última entrega de quem usa o CAR, antes de mostrar a ferramenta. Se o gargalo estiver na junção ou na conferência das fontes, vamos comparar tempo até uma entrega válida, erros e retrabalho com a melhor ferramenta habitual. Se estiver em outra etapa, precisamos mudar a proposta. A simplificação da interface, sozinha, também não demonstra ganho técnico no backend.”

**2:00–2:30 · Escala e custo, condicionados.** “Se o ganho se confirmar, o próximo passo é validar novas fontes com versão, licença e cobertura claras, e medir o custo de atualizar e servir a base. A proposta é distribuir o código com exemplos sintéticos e manter separados os dados que não podem ser divulgados. A decisão de escalar depende desses testes, não de projetar o resultado de dois municípios para o país.”

Os intervalos são reservas de tempo para narração e transições, não medição de um vídeo. Cortar explicações repetidas na gravação, nunca os limites da evidência.

## O que mostrar, sem misturar com o vídeo de protótipo

- **Pitch:** três apoios visuais — tarefa proposta; 415 + 1.121 = 1.536 com fonte e recorte; quadro final “comprovado / a medir”. Não mostrar arquivos com registros de verdade. Usar o [estudo MATOPIBA](../pesquisa/auditoria-sistemas/02-d3-evidencia-de-uso.md) apenas como contexto de preparo geoespacial documentado, nunca como prova de junção entre APIs estaduais ou ganho desta PoC.
- **Protótipo separado:** no ensaio privado, mostrar total, fontes e mudança de limite; para a saída, mostrar só o GeoJSON fictício rotulado (checkout de desenvolvimento: `pocs/desafio-3/v3/exemplos/recorte-sintetico.geojson`) ou um agregado sem chaves. Distinguir a contagem real (tela agregada) das 3 feições artificiais do exemplo. O [roteiro técnico](../pocs/desafio-3/v3/ROTEIRO.md) inclui controles de captura e o clipe de 19,57 s, que não é material final.
- **Fontes para revisão:** [controle granular e paridade](../pocs/desafio-3/v3/BENCHMARK-MULTIFONTE.md), [protocolo de teste externo](../pocs/desafio-3/v3/ENSAIO-DA-TAREFA.md) e [privacidade da versão final](12-criterio-privacidade-video.md). O mesmo rótulo nos dois serviços não prova equivalência de processos estaduais.

## Critério para recomendar a candidatura

- **Controle técnico atual:** duas consultas nativas filtradas (ArcGIS REST do IAT-PR e WFS 2.0 do Geobases-ES), não download integral. Com os mesmos recortes preservados, a junção local a partir dos JSONs já filtrados e a chamada local ao OpenCAR com SQLite já construído entregaram CSV idêntico. As medianas foram **20,984 ms para o script** e **30,727 ms para o OpenCAR**. Esse controle exclui rede, preparo inicial, trabalho humano e produção.
- **Aderência ainda pendente:** o [Briefing do D3](01-regras-do-edital.md#desafio-3--ampliação-do-acesso-aos-dados-do-car-fernando-pesquisador--fiscal--mercado) exclui redesign superficial desacompanhado de reestruturação técnica, otimização do banco de dados e ganho real de performance no backend. A PoC tem backend funcional e banco indexado, mas o controle atual não demonstrou ganho técnico. Mesmo que a tarefa fique mais fácil para a pessoa, só recomendar a submissão se houver também evidência técnica comparável, ligada ao gargalo observado.
- **Comparar o mesmo resultado:** manter requisitos do artefato, entradas e critérios de validade iguais nos dois percursos. Se a entrega real exigir geometrias ou histórico, não substituir por CSV para favorecer a PoC.
- **Não vender o filtro como novidade:** o [carbr-r já oferece acesso granular e catálogo de uma republicação nacional](../pesquisa/auditoria-sistemas/02-d3-evidencia-de-uso.md#comparador-brasileiro-adicional-carbr-r--14122026). Considerá-lo, além das fontes nativas e da Base dos Dados, quando o período, a procedência e o artefato forem equivalentes à tarefa observada. Nossa paridade local com IAT e Geobases não é paridade com esse comparador.

**Não liberar este pitch sem:** verificar a tarefa e o comparador com participante externo; reportar qualquer resultado nulo ou negativo; decidir licença e pacote de código limpo sem dados reais; revisar ambos os renders e confirmar o checklist do edital. Não afirmar disponibilidade, cobertura nacional, integração, certificação, custo, ganho de latência, redução de carga do SICAR, QGIS Desktop ou delta temporal sem evidência específica.
