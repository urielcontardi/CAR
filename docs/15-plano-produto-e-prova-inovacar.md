# 15 — OpenCAR Revisa: o total é o mesmo. Posso reutilizar o mapa?

**Decisão proposta · 15/12/2026.** Testar primeiro o **Desafio 3**. No D1, testar compreensão de uma decisão real. Não abrir uma terceira frente de desenvolvimento sem comprovar o problema da base estadual. Esta é uma escolha de onde investir a próxima semana, não uma previsão de colocação.

> **Promessa a testar:** quem já entregou um mapa com dados do CAR pode atualizar a mesma área, saber o que precisa revisar e entregar um arquivo que outra pessoa consegue conferir. Se a fonte falhar, o sistema avisa em vez de apagar imóveis do mapa.

[Nota 13](13-revisao-critica-e-direcionamento-vitoria.md) e [nota 14, parcial](14-ideias-campeao-v4-teses-disruptivas.md) são insumos de outro agente. As decisões abaixo filtram essas sugestões e a [estratégia V3](12-estrategia-para-vencer.md). **Nenhuma nota autoriza coleta, implantação, licença, contato externo ou envio.**

## 1. A cena que a banca precisa entender

**Cenário de teste, não depoimento.** Fernando entrega a uma equipe de pesquisa os trechos dos imóveis declarados dentro de uma microbacia. Sai outra publicação. A equipe pergunta: *“Mudou alguma coisa que afeta o relatório?”* O contador dá sete antes e sete depois. Se ele reutilizar o mapa só por isso, pode entregar um perímetro antigo. Se refizer e conferir tudo, pode repetir trabalho desnecessário.

1. **Retomar.** Fernando abre a entrega anterior. Vê a área, a camada, as duas datas, os campos e a regra: só a parte dentro da microbacia, não o imóvel inteiro.
2. **Decidir onde olhar.** Aciona **Atualizar este recorte**. Recebe uma lista curta: entrou, saiu do recorte, mudou o desenho aqui, mudou apenas um campo ou falta cobertura. Vê antes/depois e uma explicação textual. Mudança fora da área não vira trabalho dentro dela.
3. **Entregar e conferir.** A colega abre o arquivo atualizado no QGIS, localiza o trecho alterado e confirma de onde veio. Um resumo legível e uma receita em formato aberto acompanham o arquivo; não é preciso confiar no portal ou instalar um plugin para conferir.
4. **Saber quando parar.** Se faltar parte da fonte, aparece *“Não foi possível comparar esta área. Sua entrega anterior foi preservada.”* Falta de cobertura não vira “nenhuma mudança”.

**O diferencial que vale provar não é saber que o CAR mudou. É saber se preciso refazer a minha entrega e exatamente onde conferir.** O [estudo de MATOPIBA](https://www.mdpi.com/2073-445X/15/5/700) documenta comparação territorial entre duas datas. Não prova que Fernando faz isso mensalmente, que perde tempo nessa etapa ou que quer outro sistema. Essas são as primeiras perguntas de campo.

## 2. O que aproveitar do pódio do haCARthon

[Resultado oficial](https://desafios.enap.gov.br/desafios/hacarthon/) · [Auditoria das demos](https://github.com/urielcontardi/CAR/blob/cdb3e42de989ced70a04bf07ffbe0e0f6817e20d/pesquisa/hacarthon-2026/03-valor-para-a-banca.md) · [Seis vídeos, trechos e limites](https://github.com/urielcontardi/CAR/blob/cdb3e42de989ced70a04bf07ffbe0e0f6817e20d/pesquisa/hacarthon-2026/04-leitura-das-transcricoes.md). O concurso e as regras mudaram. Não há parecer individual verificado que explique as colocações.

| Solução | O que a pessoa via | Como ir além na nossa demonstração |
|---|---|---|
| **1º MeuCAR** · protótipo 00:23–00:39 | Uma sobreposição levava direto ao ajuste. A demo permitiu conferir o desenho; não houve envio oficial verificado. | Começar no trecho que exige revisão. Destacar o antes/depois e oferecer uma ação, não sete páginas de navegação. |
| **2º CAR Vivo** · 00:56–01:52 | A história acompanhava a pendência do analista ao produtor e de volta. Canais e retorno eram simulados. | Fechar a passagem entre pessoas: quem recebe o mapa consegue reconhecer a edição usada e repetir a conferência sem a ajuda de quem exportou? |
| **3º CARClick** · 00:16–01:12 | O trabalho aparecia dentro do QGIS, com classificação na tela. A exportação foi narrada, não conferida. | Abrir de verdade a saída no SIG, recarregar a camada e conferir a geometria. Se o arquivo falhar, a tarefa não terminou. |

O padrão transferível é **problema reconhecível → ação no ponto de dificuldade → consequência visível para alguém**. Não copiar assistente, pontuação, canais ou paleta de cores. O protótipo precisa sobreviver ao fim do vídeo.

## 3. O que já existe e o que seria novo

**Verificado no código e nos testes locais**, base [700fff9](https://github.com/urielcontardi/CAR/commit/700fff975dd3bd89a6d3233d6dad9b2d119e1bc1):

- O [manifesto de 15/12](../pocs/desafio-3/data/lake/snapshot=2026-12-15/manifest.json) registra contagens iguais às declaradas pelo serviço para ES e AC. Só há **uma data** no lake versionado e não há arquivos das duas UFs nele para refazer a comparação. Igualdade de contagens não verifica conteúdo, unicidade ou estabilidade temporal.
- Rodei o [teste sintético](../pocs/desafio-3/test_changeset.py) com PyArrow 26.0.1 e Shapely 2.2.0. **7 → 7: 1 entrada, 1 saída, 3 atualizações (1 de geometria)**. Três dos seis códigos comuns ficaram iguais, inclusive os dois com anel reordenado ou invertido. São registros fictícios; não são cinco alterações reais do SICAR nem cinco recortes afetados. Nesse exemplo o arquivo de diferenças foi até maior que a segunda cópia (3.740 × 3.573 bytes).
- **Contraprova:** ao omitir B artificialmente entre os lotes ABC e AC, sem manifesto, [o comparador](../pocs/desafio-3/changeset.py) devolveu uma operação `D`. Ele calcula diferença entre conjuntos, não a causa da ausência. O modo `--desde` com uma data também não recupera exclusões. Não chamar uma saída de cancelamento, evasão ou fraude.
- A PoC local de recorte espacial e o comparador entre datas são peças separadas. **Pendente:** ligá-los com duas edições comparáveis, provar a atualização seletiva e validar a entrega por outra pessoa. O [benchmark V3](../pocs/desafio-3/data/benchmark_v3.md) usa rede remota contra servidor local; em Q3 o WFS transferiu 0,23 MB e a alternativa 3,17 MB. Q5 é extrapolação parcial. Não há vantagem geral de latência demonstrada.

<details>
<summary>Reproduzir o exemplo e a contraprova sem baixar dados</summary>

Na raiz do repositório, com as dependências acima e NumPy. O teste existente cria dados fictícios em diretórios temporários. O último assert registra o risco atual, não o comportamento desejado da interface.

~~~bash
cd pocs/desafio-3
python - <<'PY'
from tempfile import TemporaryDirectory
import test_changeset as t
print(t.s)
with TemporaryDirectory() as root:
    lake = t.Path(root)
    for day, ids in [('2026-12-15', 'ABC'), ('2026-12-16', 'AC')]:
        t.snap(lake, day, [t.row(k, t.poly(t.SQ)) for k in ids])
    result = t.cs.build(lake, 'ES', '2026-12-15', '2026-12-16')
    assert result['ops'] == {'D': 1}
PY
~~~

</details>

## 4. Escolhas de escopo

| Das notas | Decisão e razão |
|---|---|
| Histórico, recibo, dicionário, processamento fora da consulta | **Manter**, dentro de uma única tarefa. Mostrar o significado dos campos usados; conferir origem e versão; só calcular de novo o que puder mudar o resultado. Hash confere integridade contra uma referência, não autenticidade oficial nem imutabilidade. |
| Lote bancário, CMN/EUDR e radar antifraude | **Retirar da primeira demo.** O [MMA já distribui CAR × Prodes em CSV, arquivo espacial e consulta](https://www.gov.br/mma/pt-br/assuntos/controle-ao-desmatamento-queimadas-e-ordenamento-ambiental-territorial/controle-do-desmatamento-1/atendimento-ao-manual-de-credito-rural/atendimento-ao-manual-de-credito-rural). Uma interseção não caracteriza irregularidade. Só reconsiderar lote se um usuário autorizado mostrar uma decisão ainda manual; nunca emitir atestado de conformidade. |
| Deduplicação, cinco UFs, trinta coletas, MCP, painel de gargalos | **Adiar.** Sobreposição não identifica duplicata. Não escolher um proprietário ou polígono “verdadeiro”. Dois cortes temporais confiáveis de uma área valem mais para este teste que trinta coletas sem controle. |
| Integração com DSP, MIR ou motor de cálculo | **Propor o ponto de encaixe, não anunciar integração.** Testar um contrato local com entradas e saídas documentadas. Adoção, acesso, versão implantada, desempenho oficial e licença do código próprio continuam pendentes. |

### Como a solução reduziria trabalho no servidor

**Hipótese de implementação, só após observar a dor.** Publicador aberto gera partições espaciais indexadas e um manifesto por edição autorizada, fora da consulta. A API filtra antes de transferir. A receita guarda camada, edição, cobertura, sistema de coordenadas, área de interesse, campos, filtros, regra espacial e versão do algoritmo. Não registrar a área privada em logs ou em um link público.

1. Conferir mesma fonte, licença, cobertura, esquema, chaves únicas e completude das páginas nas duas datas. Data de coleta não é data de publicação nem data do ato. Mudou a receita ou faltou uma página? Não comparar automaticamente.
2. Buscar candidatos pelas **geometrias antigas e novas**. Aplicar o mesmo corte exato nas duas versões, excluir toque de área zero e comparar só geometria e atributos entregues. Um imóvel pode sair do filtro e continuar existindo. Se só mudou fora do recorte, manter a explicação disponível sem pedir revisão.
3. Reutilizar partes iguais e reconstruir as afetadas. Entregar o arquivo inteiro atualizado, uma camada de diferenças e o resumo de origem. Usar o resultado de um recálculo completo independente como controle. Se a atualização incremental custar mais, usar recálculo completo e medir a alternativa. Não ocultar o custo de publicação.

## 5. Teste que decide o investimento

**Primeira sessão, 20 minutos, antes da demo.** Pessoa externa autorizada que já entregou dados do CAR. Não pedir carteira de clientes, coordenadas privadas, credenciais ou processo identificável. Usar uma tarefa pública ou exemplo equivalente descaracterizado.

- **0–5 min:** “Na última vez que pediram uma atualização, o que você teve de entregar? Quem usou o resultado?” Se nunca houve atualização, registrar isso.
- **5–15 min:** “Pode refazer a etapa que precisou repetir? Como você soube que o arquivo estava completo?” Observar a ferramenta escolhida e o que voltou para correção, sem sugerir recibo ou histórico.
- **15–20 min:** “O que faria você devolver este arquivo?” Pedir ao destinatário, quando disponível, que localize fonte, data e mudança. Registrar tarefa, frequência, etapas refeitas, tempo, erro e consequência sem nome ou dados pessoais.

**Regra interna proposta, não estatística nem requisito do edital:** buscar três sessões independentes. Só construir a atualização se **pelo menos duas** mostrarem retrabalho semelhante e existir um par de edições utilizável. Se a dor for apenas recortar, testar só o recorte. Se o fluxo atual já resolver bem, ou faltar a dupla de edições, abandonar o argumento histórico. Sem participação externa, declarar a hipótese não validada.

| Prova | Comparação justa | Critério interno para prosseguir |
|---|---|---|
| **Entrega correta** | Mesma área, datas, filtros, campos, precisão e saída espacial nos dois caminhos. Conferir chaves, geometria, atributos e procedência com recálculo independente. Incluir troca com total igual, mudança externa, saída de filtro, nenhuma mudança e página ausente. | Todos os controles corretos, sem falso cancelamento ou falso “sem mudança”. Um erro crítico interrompe o ensaio. |
| **Ganho humano** | Melhor fluxo habitual, inclusive consulta filtrada + QGIS, PostGIS ou script existente. Alternar ordem com casos equivalentes. Medir primeira entrega válida sem ajuda, correções e tempo até o destinatário aceitar. | Melhorar em pelo menos dois dos três pares, por menos retrabalho ou menor tempo, sem piorar acerto. Publicar pares, falhas e tamanho da amostra, não uma promessa populacional. |
| **Ganho de backend** | Em ambiente próprio, mesmo conjunto, consulta e resultado; comparar serviço indexado com recálculo completo versus atualização seletiva. Mesma rede, máquina, concorrência e cache frio/quente. Medir CPU, bytes lidos e transmitidos, erros e p50/p95; incluir preparação e armazenamento. | Reduzir custo computacional por entrega válida em carga repetida, incluindo o preparo amortizado, sem degradar correção. Se só a interface melhorar, D3 não passa. Não testar carga no governo. |

**Conta para a banca:** custo por entrega válida = (preparo + armazenamento + processamento + tráfego + operação e suporte no período) / entregas válidas no período. Mostrar premissas, fonte dos preços e sensibilidade à frequência de atualização e ao reuso. Testar também a primeira entrega sem cache e uma área com muitas mudanças.

## 6. Duas alternativas, cada qual com uma pessoa e uma decisão

**D1 · “Não entendi o limite. O que acontece se eu mantiver meu desenho?”** É a segunda aposta e pode assumir a prioridade se o D3 falhar. No [caso ilustrado sem solução sugerida](https://www.gov.br/car/pt-br/central-de-conteudo/manuais/manual_retificacao_dinamizada-1.pdf/@@display-file/file#page=12), mostrar no celular o trecho em conflito em texto e mapa, permitir comparar retificar por etapas com manter para análise técnica e explicar o próximo passo oficial. No balcão, a pessoa que orienta não decide pelo titular. Fechar com **“rascunho neste aparelho · não enviado”**. Não tratar sugestão pendente, ausência de sugestão e correção já aplicada como o mesmo fluxo.

- **Prova:** comparar material oficial equivalente com a orientação no ponto da decisão. Sem ajuda, o produtor consegue explicar o problema, escolher o próximo passo adequado ao caso e dizer se algo foi enviado? Testar Linguagem Simples, celular, conexão intermitente, foco, teclado, leitor de tela e alternativa textual ao mapa. Axe/Lighthouse não certificam eMAG ou WCAG 2.2 AA.
- **Fora:** chatbot desacoplado, gamificação superficial, app paralelo ao MIR, assinatura simulada como real, promessa de crédito e “defesa automática”. Só testar imagens antigas como evidência auxiliar datada se a tarefa exigir e houver revisão técnica, licença e resolução suficientes. Nada de aceite automático ou laudo instantâneo.

**D2 · “Já revisei esse trecho de rio. Por que ele voltou em outros cadastros?”** Conservar a ideia **uma feição → várias análises**, não o remapeamento inteiro. A analista revisaria uma proposta de alteração na referência e conferiria em quais casos o resultado muda, sem mexer na malha fundiária. Uma divergência repetida é pista, não prova de erro.

- **Condição até 27/12:** identificar camada efetivamente usada, data, versão, licença e regra; obter referência independente e caso de retrabalho causal. Baixar um GeoPackage e achar imagem não bastam. Sem isso, não submeter D2.
- **Se passar:** uma microbacia, uma classe; comparar base antes/depois sob a mesma regra, validação independente, omissões preservadas à vista, erro posicional e tempo de revisão. Contar apontamentos indevidos removidos **e novos erros**. Não confundir menos alertas com melhor base. Sem homologação automática, PEC-PCD presumido, processo estadual duplicado ou dependência fechada.

## 7. Calendário e prova para a banca

| Janela proposta | Saída que permite avançar |
|---|---|
| **16–19/12** | Observar as entregas, localizar duas edições comparáveis e definir proponente, equipe, disponibilidade e lacuna de domínio. Fechar a decisão D3 por escrito. |
| **20–27/12** | Se D3 passar, construir só a entrega repetível e os controles negativos. Em paralelo, testar a decisão do D1 com caso equivalente. Encerrar D2 em 27/12 se faltar evidência. |
| **28/12–05/01** | Rodar comparação pareada e teste de backend, medir custo, registrar devoluções. Se D3 falhar, concentrar em D1 somente se houver ganho de compreensão. |
| **06–12/01** | Fixar escopo pelo resultado. Repetir com outra área ou caso, conferir acessibilidade, privacidade, integração proposta e versões. Separar fatos de metas no formulário. |
| **13–20/01** | Gravar os dois vídeos, checar cada número com uma segunda pessoa e testar abertura dos arquivos. Meta interna de envio: 20/01, mediante autorização. Sem usar métricas antigas como evidência atual. |

**Vídeo de protótipo sugerido · 2min40s.** 0:00–0:20: duas edições, mesmo total, pergunta do destinatário. 0:20–0:55: repetir a receita, destacar o trecho que mudou. 0:55–1:25: explicar uma saída sem acusar cancelamento. 1:25–1:55: outra pessoa abre a saída no QGIS e confere a edição. 1:55–2:15: interromper uma fonte incompleta sem perder o mapa anterior. 2:15–2:40: conferir saída contra controle e mostrar custo medido. Este é um roteiro de teste, não relato de funções prontas. Identificar exemplos fictícios na tela; não encenar validação externa.

**Pitch separado · 2min40s.** 0:00–0:35: pessoa, entrega recusada ou etapa refeita **se observada**. 0:35–1:10: alternativa atual e ganho medido. 1:10–1:45: por que comparar o resultado territorial, não só cadastros, evita trabalho. 1:45–2:15: quem implementou, como reproduzir e onde encaixa no fluxo público. 2:15–2:40: custo, escala, limites e próximo piloto. Para a aceleração, propor repetir com uma segunda equipe e medir uso recorrente e custo por atualização aceita, não número de acessos.

### Conferência oficial

[Enap](https://desafios.enap.gov.br/desafios/inova-car/) · [Edital 299/2026](https://repositorio.enap.gov.br/server/api/core/bitstreams/4ff759b6-0cfb-42b5-8d6e-caca04c64ff5/content) · [Manual v3](https://desafios.enap.gov.br/docs/923/InovaCAR___Manual_do_Participante_v3.pdf) · [Briefing](https://repositorio.enap.gov.br/server/api/core/bitstreams/61b61be7-bdfd-4ab6-b982-3c6661319b30/content) · [Cronograma atualizado](https://repositorio.enap.gov.br/server/api/core/bitstreams/ba3092a1-1ec5-44d1-aeb0-cf3bd777f007/content). Em 15/12, página, Briefing e cronograma consultados na web; Edital e Manual conferidos nas cópias recebidas porque os links diretos não abriram. Revalidar versões antes de enviar.

- **Aderência e capacidade** têm peso 2 e são os dois primeiros desempates (7.10–7.12). Mostrar tarefa aderente, ganho, responsáveis, experiência verificável, componente aberto reproduzível e limites. **Criatividade, escala e viabilidade**, peso 1 cada: diferença frente ao fluxo habitual, segunda área sob volume e custos de implantação, operação e manutenção. Essa é a régua da seleção, não uma fórmula para prever o Demoday.
- Um proponente pode apresentar soluções para desafios diferentes (4.4). Conferir impedimentos (4.5), representante e capacidade de aceleração; não presumir acúmulo de prêmios. Formulário e dois MP4 separados de até três minutos cada (6.2). **Prazo oficial: 22/01/2027**. Sem alteração após o limite (6.4).
- Código aberto, interoperabilidade, LGPD e privacidade desde o desenho. Antes de liberar, validar licença própria e das dependências, e-PING quando aplicável, publicação documental (13.4) e ausência de dados pessoais, segredos e material de terceiros não autorizado. Não submeter estas notas internas.
