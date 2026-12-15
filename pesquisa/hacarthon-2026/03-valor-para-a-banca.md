# haCARthon → InovaCAR: valor demonstrado, não apenas posição

15/12/2026 · Complementa a [revisão do pódio](02-licoes-e-limites-para-v3.md). O recorte aqui são as três primeiras colocadas e o que pode ser transferido para o InovaCAR sem assumir que a nota teve uma causa específica.

Veja a [leitura cruzada das seis transcrições](04-leitura-das-transcricoes.md) para os trechos narrados, as diferenças em relação às demos e os critérios de decisão atuais.

## O que a banca podia avaliar no haCARthon

O [Edital Enap nº 158, item 9.8](https://desafios.enap.gov.br/docs/847/Edital_haCARthon_-_Assinado_-_SEI_0993344_Edital_158.pdf#page=3) indicava a escala de 1 a 10 e remetia os critérios a material complementar. O [Guia do Participante, seção “Seleção das Soluções”](https://desafios.enap.gov.br/docs/850/haCARthon_-_Guia_do_Participante.pdf) lista:

- pertinência temática ao desafio;
- relevância do problema resolvido;
- “Usabilidade e design que priorizem o acesso simplificado e fácil compreensão do usuário”;
- inovação e criatividade da solução.

O guia não explicita pesos por critério. O [Briefing, “Exemplos de soluções”](https://desafios.enap.gov.br/docs/848/haCARthon_-_Briefing_dos_desafios_-_vers%C3%A3o_2.pdf) admitia protótipos, wireframes, fluxogramas, apresentações e vídeos e dizia que não era obrigatório apresentar software funcional ou código-fonte para participar ou ser avaliado. Portanto, posição no pódio não comprova integração, teste com usuários, escala ou operação em produção. A [página oficial](https://desafios.enap.gov.br/desafios/hacarthon/) vincula o resultado e o [catálogo de finalistas](https://repositorio.enap.gov.br/bitstreams/ddc629ba-2216-4863-8e37-2528322383e9/download); não encontramos pareceres individuais que expliquem as notas.

## Evidência por solução

### 1º · MeuCAR — compreender a pendência e saber a quem recorrer

**Verificado na [demo web pública](https://meucar.netlify.app/web.html):** o login gov.br é explicitamente simulado. No perfil fictício de retificação, usamos a autorização simulada obrigatória, deixamos a localização desmarcada e não digitamos credenciais, dados cadastrais ou pessoais.

1. **Entender:** a tela inicial mostra possível sobreposição, situa o CAR em “Ajuste” e oferece “Corrigir meu CAR agora”. O botão abre direto a etapa 3/8 (perímetro) de um cadastro pré-preenchido na demo, sem exigir que a pessoa redesenhe o imóvel do zero.
2. **Agir:** o mapa separa terra, vizinho, APP e Reserva Legal. A orientação em texto associa o vermelho à sobreposição. “Ajustar pontos” habilita edição manual; “Usar contorno sugerido” trocou o desenho da fixture e o estado de “Sobre o vizinho” para “Certinha”; a área exibida passou de 66,6 para 54,0 ha. São valores da demo, não acerto cadastral nem prova de origem oficial do perímetro.
3. **Conferir:** “Confirmar minha terra” abriu cobertura do solo. Seguimos pelas etapas de APP, Reserva Legal e uso restrito até a conferência 8/8. Paramos antes de “Enviar meu CAR”. A inspeção do JavaScript incluído na página mostrou que esse botão chama `finishCadastro()`, que constrói na tela um comprovante com identificador aleatório terminado em `-TST`. O rótulo alternativo é “Salvar no aparelho”, controlado pelo estado simulado de conexão; não verificamos persistência offline, sincronização ou protocolo oficial.

**Pendente:** a ficha (p. 3) menciona encaminhamento a especialistas; o caminho humano não foi concluído no ensaio. Os links do dossiê são [pitch](https://www.youtube.com/watch?v=nOe2CcclsAY) e [vídeo do protótipo](https://www.youtube.com/watch?v=V2h8lSnpd4I). O player deste último apresentou erro antes de validar quadros; a evidência acima veio da demo web e do seu código, não do vídeo.

**Lição para o D1:** abrir direto na pendência e explicar no mapa a decisão executável reduz passos na demo; é **hipótese** que isso melhora a compreensão. Não copiar a certeza de “contorno certo”, o protocolo simulado nem a gamificação como argumento de valor. No caso [sem correção sugerida](../../pocs/desafio-1/v3/ENSAIO-COMPREENSÃO.md), preservar as opções do fluxo oficial e testar acerto sem ajuda.

### 2º · CAR Vivo — ligar as duas pontas de uma pendência

**Verificado: o [HTML do fluxo conectado](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L209-L216) roda em quatro estados, mas todo o ciclo ocorre na mesma página.** Reproduzido em Chromium 143, viewport 1.440 × 1.000, contexto offline com requisições bloqueadas, sem login ou dados reais. O HTML conferiu com o blob Git `6d9e733801cbfa0ae881b62df8b2ee4cd5d4fd36` da revisão `d94f0b4`.

1. **Analista:** revisa mensagem de exemplo, escolhe WhatsApp e/ou e-mail e clica em “Notificar produtor”. O texto alterado foi parar na bolha de um telefone desenhado na página. Mesmo selecionando só e-mail, a bolha apareceu no WhatsApp simulado; o rótulo do envio na mesa mudou para e-mail. [Formulário](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L269-L289) e [evento de envio](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L377-L396).
2. **Produtor:** “Ver o passo a passo” abre a explicação e três passos para agir no serviço oficial. O texto revisado pelo analista não altera esse guia, que é fixo. [Orientação](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L312-L329) e [transição](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L397).
3. **Fim simulado:** “Abrir o SICAR oficial” não abriu URL nem nova aba. A ação exibiu “Retificação concluída” e um recibo fixo, marcou a ficha para revalidação e trocou a ordenação para prioridade, com contador visual de 3 → 2. O caso já era o primeiro; o ensaio verificou o selo de prioridade, não que um item subiu de posição. [Tela final](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L331-L339) e [efeito na fila](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L399-L421).
4. **Reinício:** após concluir, o botão não restaurou a fila. `goSicar()` remove o elemento `sentNote`; `resetDemo()` ainda tenta acessar seu `classList` e gera erro. [Código do reinício](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html#L422-L441).

**Fronteira técnica:** a [Mesa de Análise separada](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/mesa-analise.html#L501-L515) monta uma mensagem e remove o caso da fila local ao confirmar o modal; sua lógica foi lida, não executada. No backend, a [rota de notificação](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/backend/app/routers/__init__.py#L44-L78) usa o texto revisado se fornecido e chama adaptadores. O [leitor](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/backend/app/services/pendencias.py) usa JSON de exemplo; os [adaptadores](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/backend/app/services/canais.py) são simulados. Nada no teste comprova envio, login, retificação, protocolo nem retorno de estado do SICAR.

**Vídeos e transcrições:** o player de [Car Vivo — Projeto Integração](https://www.youtube.com/watch?v=294g5TlVMAo) abriu com 1min59s, mas depois mostrou erro; nenhum trecho visual foi validado no ensaio. A [transcrição do protótipo](transcricoes/04-car-vivo-prototipo.txt) e a [do pitch](transcricoes/03-car-vivo-pitch.txt) passaram por leitura textual; as declarações não substituem a execução do HTML nem provam integração.

**Lição para o InovaCAR:** mostrar na mesma demo a ação da pessoa e como ela muda o trabalho seguinte é mais informativo que exibir uma coleção de telas. No D1, rotular separadamente preparação local, encaminhamento e confirmação oficial; só mudar para “enviado” ou “concluído” quando houver confirmação do sistema competente. Isso não substitui alinhamento com o MIR, linguagem simples, acessibilidade e teste com usuário.

### 3º · CARClick — uma tarefa inteira dentro do QGIS

**Verificado no [vídeo “Equipe 095”](https://www.youtube.com/watch?v=05H88FrFlaI), por amostra de quadros:**

- [0:00](https://www.youtube.com/watch?v=05H88FrFlaI&t=0s): a marca CARClick aparece sobre uma sessão do QGIS. A ficha (p. 5) descreve um plugin; a amostra não comprovou instalação nem carregamento do plugin em um projeto próprio.
- [0:13](https://www.youtube.com/watch?v=05H88FrFlaI&t=13s) e [0:35](https://www.youtube.com/watch?v=05H88FrFlaI&t=35s): a interface distingue novo cadastro, retificação de uso e cobertura, análise de CAR e lote. No modo novo cadastro, a tela oferece formas de indicar o perímetro, classificação automática e “Exportar shapefile (formato CAR)”. Não foi validada a execução de todos esses botões.
- [1:18](https://www.youtube.com/watch?v=05H88FrFlaI&t=78s) e [1:42](https://www.youtube.com/watch?v=05H88FrFlaI&t=102s): em “Análise de um CAR”, a interface mostra entrada por número do CAR, “Buscar imóvel”, “Classificar automaticamente” e classes coloridas sobrepostas a dois perímetros distintos nos quadros. Isso verifica a **saída apresentada** no mapa, não que as classes foram produzidas a partir de imagens reais durante a gravação.

**Declarado, não medido:** a ficha cita Planet atual + SPOT 2008. A [transcrição do pitch](transcricoes/05-carclick-pitch.txt#L55) menciona matriz de confusão, exatidão global e Kappa e promete saída em SIRGAS 2000 no formato do CAR. No fechamento, a equipe ainda aponta o cruzamento temporal como etapa a concluir. Não conferimos um shapefile gerado, a linhagem das imagens ou a acurácia independente; não executamos código do plugin.

**Lição para o D3:** nomear a tarefa e mostrar a saída no ambiente familiar é melhor do que apresentar tecnologia isolada. Na nossa PoC, a evidência mais forte será abrir e conferir o mesmo arquivo espacial no comparador habitual, desde que essa etapa seja um gargalo observado; não afirmar vantagem sobre o QGIS nem copiar uma tese de classificação para o D3.

**Rastreabilidade dos links e limite da verificação:** os seis endereços de vídeo vieram dos dossiês de trabalho. As fichas referenciam pitch e protótipo; não confirmamos pelas anotações do PDF se os destinos embutidos são os mesmos (a tentativa anterior de obter o PDF encontrou 429 na ferramenta web e 403 no shell). A identidade do CARClick no vídeo “Equipe 095” foi conferida pelo quadro de abertura; a interface pública do MeuCAR foi executada no endereço acima. As seis [transcrições dos anexos](transcricoes/README.md) acrescentam evidência textual do que foi narrado, não uma revisão audiovisual integral nem certificação das legendas. Metadados, narração, quadros selecionados, código, navegação em demo e operação real são evidências distintas. Não há parecer público individual verificado que explique as posições.

## A decisão para o InovaCAR é outra

No [Edital nº 299/2026 e documentação vigente](https://desafios.enap.gov.br/desafios/inova-car/), aderência e capacidade de desenvolvimento pesam 2 cada. A usabilidade sustenta essas evidências quando resolve uma etapa observada; não é um peso separado a ser importado da maratona. O D3 exige componente funcional e testável e exclui redesign superficial sem reestruturação técnica, otimização de banco e ganho real de backend. Um protótipo rápido, uma tela clara ou um ZIP recortado estrangeiro não provam, por si só, valor para a pessoa que usa o CAR.

**Hipótese para o D3:** uma pessoa reaproveita a área existente, escolhe conscientemente entre imóveis inteiros e partes internas e entrega um arquivo espacial que outra pessoa abre e confere (fonte, cobertura, data e regra). A principal métrica de usabilidade é **concluir certo, sem ajuda**, não a velocidade da consulta. Primeiro observar a última entrega real sem mostrar a PoC. Se confirmada a dor, comparar mesmo artefato e mesma versão com o melhor fluxo da pessoa, medir erros e retrabalho e demonstrar ganho técnico à parte. Se o fluxo atual já resolve bem ou se a PoC só ganha em milissegundos sem efeito no trabalho, mudar a tese. Ver [guia de retomada](../../docs/00-guia-de-retomada.md) e [evidência de uso](../auditoria-sistemas/02-d3-evidencia-de-uso.md).
