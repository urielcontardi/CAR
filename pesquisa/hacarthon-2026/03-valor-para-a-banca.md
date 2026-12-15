# haCARthon → InovaCAR: valor demonstrado, não apenas posição

15/12/2026 · Complementa a [revisão do pódio](02-licoes-e-limites-para-v3.md). O recorte aqui são as três primeiras colocadas e o que pode ser transferido para o InovaCAR sem assumir que a nota teve uma causa específica.

## O que a banca podia avaliar no haCARthon

O [Edital Enap nº 158, item 9.8](https://desafios.enap.gov.br/docs/847/Edital_haCARthon_-_Assinado_-_SEI_0993344_Edital_158.pdf#page=3) indicava a escala de 1 a 10 e remetia os critérios a material complementar. O [Guia do Participante, seção “Seleção das Soluções”](https://desafios.enap.gov.br/docs/850/haCARthon_-_Guia_do_Participante.pdf) lista:

- pertinência temática ao desafio;
- relevância do problema resolvido;
- “Usabilidade e design que priorizem o acesso simplificado e fácil compreensão do usuário”;
- inovação e criatividade da solução.

O guia não explicita pesos por critério. O [Briefing, “Exemplos de soluções”](https://desafios.enap.gov.br/docs/848/haCARthon_-_Briefing_dos_desafios_-_vers%C3%A3o_2.pdf) admitia protótipos, wireframes, fluxogramas, apresentações e vídeos e dizia que não era obrigatório apresentar software funcional ou código-fonte para participar ou ser avaliado. Portanto, posição no pódio não comprova integração, teste com usuários, escala ou operação em produção. A [página oficial](https://desafios.enap.gov.br/desafios/hacarthon/) vincula o resultado e o [catálogo de finalistas](https://repositorio.enap.gov.br/bitstreams/ddc629ba-2216-4863-8e37-2528322383e9/download); não encontramos pareceres individuais que expliquem as notas.

## Evidência por solução

### 1º · MeuCAR — compreender a pendência e saber a quem recorrer

**Verificado na ficha (p. 3):** a proposta usa dados públicos e mapa de erros de divisa em uma jornada guiada sem juridiquês, com encaminhamento a especialistas humanos. Fontes recuperadas: [pitch](https://www.youtube.com/watch?v=nOe2CcclsAY), [vídeo de protótipo](https://www.youtube.com/watch?v=V2h8lSnpd4I) e [interface web](https://meucar.netlify.app/web.html). A interface respondeu e se apresenta como demo; uma mensagem de uso sem internet aparece no texto. Isso não comprova funcionamento offline, sincronização, correção nem encaminhamento no SICAR. **Lição a testar:** a melhor experiência não termina na explicação; a pessoa sabe qual decisão pode tomar e onde pedir ajuda.

### 2º · CAR Vivo — ligar as duas pontas de uma pendência

**Verificado na ficha (p. 4) e no [protótipo HTML na revisão d94f0b4](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/frontend/prototipos/fluxo-completo.html):** o projeto representa o disparo pelo analista, o recebimento e a leitura pelo produtor e o retorno ao SICAR. O código contém etapas “Produtor recebe” e “Lê e corrige”. O [leitor de pendências](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/backend/app/services/pendencias.py) lê exemplos de um JSON local e os [adaptadores de envio](https://github.com/Felipesilva1978/CARVMP/blob/d94f0b4629ef54a7abe6b118c68084121839c208/backend/app/services/canais.py) são explicitamente simulados. Isso é evidência de um percurso representado, não de mensagem enviada, integração homologada ou retificação concluída. [Vídeo apontado no dossiê](https://www.youtube.com/watch?v=2hYGZkCQWKs) (título não confirmado) e [Car Vivo — Projeto Integração](https://www.youtube.com/watch?v=294g5TlVMAo). **Lição a testar:** tornar clara a próxima ação no canal habitual e a fronteira entre simulação, encaminhamento e ato oficial.

### 3º · CARClick — uma tarefa inteira dentro do QGIS

**Verificado na ficha (p. 5):** plugin QGIS para mapear uso e cobertura do solo de um imóvel, com imagem Planet atual e referência SPOT 2008. Links recuperados: [pitch 180s](https://www.youtube.com/watch?v=0gVaRYky2KE) e [Equipe 095](https://www.youtube.com/watch?v=05H88FrFlaI). A ficha permite identificar entrada, ação proposta e saída, mas não atesta acurácia independente, trabalho em lote ou uso operacional. Não foi inspecionado um plugin executável identificado como o do concurso. **Lição a testar no D3:** entregar um artefato útil dentro do fluxo da pessoa; integrar com QGIS é uma opção apenas se a observação mostrar que assim se elimina um passo real.

**Limite da verificação:** os endereços dos seis vídeos vieram dos dossiês de trabalho e responderam no serviço de metadados do YouTube. Isso confirma os endereços e, quando disponíveis, os títulos; não equivale a assistir aos vídeos completos ou reproduzir as demos. As fichas referenciam pitch e protótipo, mas a extração textual não expõe o destino dos links. O guia aceitava vídeos públicos ou não listados.

## A decisão para o InovaCAR é outra

No [Edital nº 299/2026 e documentação vigente](https://desafios.enap.gov.br/desafios/inova-car/), aderência e capacidade de desenvolvimento pesam 2 cada. A usabilidade sustenta essas evidências quando resolve uma etapa observada; não é um peso separado a ser importado da maratona. O D3 exige componente funcional e testável e exclui redesign superficial sem reestruturação técnica, otimização de banco e ganho real de backend. Um protótipo rápido, uma tela clara ou um ZIP recortado estrangeiro não provam, por si só, valor para a pessoa que usa o CAR.

**Hipótese para o D3:** uma pessoa reaproveita a área existente, escolhe conscientemente entre imóveis inteiros e partes internas e entrega um arquivo espacial que outra pessoa abre e confere (fonte, cobertura, data e regra). A principal métrica de usabilidade é **concluir certo, sem ajuda**, não a velocidade da consulta. Primeiro observar a última entrega real sem mostrar a PoC. Se confirmada a dor, comparar mesmo artefato e mesma versão com o melhor fluxo da pessoa, medir erros e retrabalho e demonstrar ganho técnico à parte. Se o fluxo atual já resolve bem ou se a PoC só ganha em milissegundos sem efeito no trabalho, mudar a tese. Ver [guia de retomada](../../docs/00-guia-de-retomada.md) e [evidência de uso](../auditoria-sistemas/02-d3-evidencia-de-uso.md).
