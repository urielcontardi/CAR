# Dicionário de dados — CAR (versão 1.0.0, snapshot 2026-12-15)

_Gerado de `dicionario.json` por `dicionario.py`. Não edite este arquivo à mão._

## Onde estão os dados

- **attrs**: `data/lake/snapshot=*/uf=<UF>/attrs.parquet (atributos, leve)`
- **part**: `data/lake/snapshot=*/uf=<UF>/part.parquet (atributos + geometria)`
- **qualidade**: `data/lake/snapshot=*/qualidade/uf=<UF>/part.parquet (indícios de sobreposição)`

## Base legal

- Lei 12.651/2012 (Código Florestal), art. 29: cria o CAR
- Decreto 7.830/2012: regulamenta o SICAR e o CAR
- IN MMA 2/2014: procedimentos do CAR

## O que NÃO é publicado (LGPD)

Não são publicados CPF/CNPJ, nomes de titulares ou cadastrantes, nome do imóvel, nem contatos. Os dados vêm só das camadas públicas do SICAR, sem esses campos (a API Conecta do SICAR-Imóvel tem cpfCadastrante/nomeCadastrante, que NÃO são usados aqui). O embargo IBAMA entra só como geometria, sem autuado. O código do imóvel não identifica pessoa por si só, mas junto com fontes externas pode; use com finalidade legítima.

## Atenção

- Os campos da camada 'qualidade' são indícios para análise; não constituem decisão jurídica nem acusação.
- Declaração do CAR é autodeclaratória: o contorno e a área são do titular até análise do órgão ambiental.
- Dados refletem o snapshot indicado; o SICAR muda a todo momento.

## Campos

### `cod_imovel`

Código único do imóvel no CAR, no formato UF-código IBGE do município (7 dígitos)-identificador de 32 caracteres. É a chave para ligar as tabelas.

- **Tipo:** texto
- **Tabelas:** attrs, part, qualidade
- **Nome original:** WFS SICAR `cod_imovel`; shapefile da Consulta Pública `cod_imovel`; API Conecta `codigoImovel (a confirmar)`
- **Base legal:** Lei 12.651/2012, art. 29; Decreto 7.830/2012; IN MMA 2/2014

### `uf`

Sigla da Unidade da Federação do imóvel.

- **Tipo:** texto
- **Tabelas:** attrs, part, qualidade
- **Nome original:** WFS SICAR `uf`; shapefile da Consulta Pública `uf`; API Conecta `—`
- **Valores permitidos:**
  - `ES`: Espírito Santo
  - `AC`: Acre
- **Cuidados:**
  - Nesta publicação só ES e AC.

### `municipio`

Nome do município onde fica o imóvel, como o SICAR publica (com acentos).

- **Tipo:** texto
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `municipio`; shapefile da Consulta Pública `municipio`; API Conecta `municipio`

### `cod_municipio_ibge`

Código do município no IBGE (7 dígitos).

- **Tipo:** inteiro
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `cod_municipio_ibge`; shapefile da Consulta Pública `cod_municipio_ibge`; API Conecta `identificadorMunicipio`

### `area_ha`

Área total do imóvel rural declarada no cadastro.

- **Tipo:** decimal — **Unidade:** hectare (ha)
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `area`; shapefile da Consulta Pública `area`; API Conecta `areaTotalImovel`
- **Cuidados:**
  - A unidade não é declarada na camada do SICAR; os valores são compatíveis com hectares.

### `mod_fiscal`

Tamanho do imóvel medido em módulos fiscais (área dividida pelo módulo fiscal do município). Até 4 módulos fiscais = pequena propriedade, em regra.

- **Tipo:** decimal — **Unidade:** módulos fiscais
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `m_fiscal`; shapefile da Consulta Pública `m_fiscal`; API Conecta `numeroModulosFiscais`
- **Base legal:** Lei 12.651/2012, art. 3º, V (pequena propriedade) e art. 3º, parágrafo único; Lei 8.629/1993 (módulo fiscal)
- **Cuidados:**
  - Pode ser zero ou vazio quando o município não tem módulo fiscal informado.

### `status`

Situação do cadastro (CAR) no sistema.

- **Tipo:** texto
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `status_imovel`; shapefile da Consulta Pública `status_imovel`; API Conecta `statusImovel`
- **Base legal:** Decreto 7.830/2012, art. 6º e 7º; IN MMA 2/2014
- **Valores permitidos:**
  - `AT`: Ativo: cadastro concluído e sem pendência registrada. Não significa que foi analisado nem aprovado.
  - `PE`: Pendente: há notificação, sobreposição ou declaração a corrigir.
  - `SU`: Suspenso: cadastro suspenso por decisão administrativa ou judicial.
  - `CA`: Cancelado: cancelado por informação falsa/omissa, prazo de notificação descumprido, decisão ou pedido do titular.
- **Cuidados:**
  - O código RE (Retificado) existe na API Conecta, mas não aparece nesta base.
  - SU consta na camada WFS e em fontes secundárias; o catálogo Conecta lista só AT, PE, CA e RE.

### `condicao`

Em que etapa da análise o cadastro está (condição do cadastro).

- **Tipo:** texto
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `condicao`; shapefile da Consulta Pública `condicao`; API Conecta `—`
- **Base legal:** Lei 12.651/2012, arts. 29 a 30 e 59; Decreto 7.830/2012
- **Valores permitidos:**
  - `Aguardando análise`: Ainda não foi analisado.
  - `Em análise`: Análise em andamento pelo órgão ambiental.
  - `Analisado, aguardando atendimento a notificação`: Foi analisado, há pendências e o titular foi notificado para corrigir.
  - `Analisado, aguardando regularização ambiental (Lei nº 12.651/2012)`: Analisado; há passivo a regularizar (ex.: Reserva Legal, APP) conforme a Lei 12.651/2012.
  - `Analisado, em regularização ambiental (Lei nº 12.651/2012)`: Titular já está regularizando o passivo ambiental.
  - `Analisado, em conformidade com a Lei nº 12.651/2012`: Analisado e em conformidade com o Código Florestal.
  - `Analisado sem pendências`: Analisado, sem pendências.
  - `Cancelado por decisão administrativa`: Cadastro cancelado pelo órgão.
  - `Cancelado por decisão judicial`: Cadastro cancelado por ordem da Justiça.
  - `Cancelado por solicitação do proprietário/possuidor`: Cadastro cancelado a pedido do titular.
- **Cuidados:**
  - A lista foi extraída dos valores reais da base (snapshot 2026-12-15); o SICAR pode criar novos textos.

### `tipo`

Tipo do imóvel declarado no CAR.

- **Tipo:** texto
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `tipo_imovel`; shapefile da Consulta Pública `tipo_imovel`; API Conecta `tipoImovel`
- **Valores permitidos:**
  - `IRU`: Imóvel rural
  - `AST`: Imóvel rural de assentamento da reforma agrária
  - `PCT`: Imóvel rural de povos e comunidades tradicionais

### `data_criacao`

Data em que o cadastro foi feito no SICAR.

- **Tipo:** texto (data/hora ISO 8601, UTC)
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `dat_criacao`; shapefile da Consulta Pública `dat_criacao`; API Conecta `dataCriacaoRegistro`
- **Cuidados:**
  - Guardado como texto ISO; compara-se corretamente como texto.

### `data_atualizacao`

Data da última atualização do cadastro no SICAR.

- **Tipo:** texto (data/hora ISO 8601, UTC)
- **Tabelas:** attrs, part
- **Nome original:** WFS SICAR `data_atualizacao`; shapefile da Consulta Pública `data_atualizacao`; API Conecta `dataAtualizacaoRegistro`
- **Cuidados:**
  - Pode ser vazia (no AC, cerca de 19% dos imóveis). Imóveis sem data não entram em filtros por data.

### `snapshot`

Dia em que esta cópia dos dados foi coletada do SICAR (versão do dado).

- **Tipo:** data
- **Tabelas:** attrs, part, qualidade
- **Nome original:** WFS SICAR `(não existe na fonte; gerado na coleta)`; shapefile da Consulta Pública `(não existe na fonte; gerado na coleta)`; API Conecta `—`

### `xmin`

Menor longitude do retângulo que envolve o imóvel.

- **Tipo:** decimal — **Unidade:** grau (SIRGAS 2000, EPSG:4674)
- **Tabelas:** part
- **Nome original:** WFS SICAR `(calculado da geometria)`; shapefile da Consulta Pública `(calculado da geometria)`; API Conecta `—`

### `ymin`

Menor latitude do retângulo que envolve o imóvel.

- **Tipo:** decimal — **Unidade:** grau (SIRGAS 2000)
- **Tabelas:** part
- **Nome original:** WFS SICAR `(calculado da geometria)`; shapefile da Consulta Pública `(calculado da geometria)`; API Conecta `—`

### `xmax`

Maior longitude do retângulo que envolve o imóvel.

- **Tipo:** decimal — **Unidade:** grau (SIRGAS 2000)
- **Tabelas:** part
- **Nome original:** WFS SICAR `(calculado da geometria)`; shapefile da Consulta Pública `(calculado da geometria)`; API Conecta `—`

### `ymax`

Maior latitude do retângulo que envolve o imóvel.

- **Tipo:** decimal — **Unidade:** grau (SIRGAS 2000)
- **Tabelas:** part
- **Nome original:** WFS SICAR `(calculado da geometria)`; shapefile da Consulta Pública `(calculado da geometria)`; API Conecta `—`

### `geometry`

Contorno do imóvel como declarado no CAR.

- **Tipo:** geometria (polígono) — **Unidade:** SIRGAS 2000, EPSG:4674
- **Tabelas:** part
- **Nome original:** WFS SICAR `the_geom / geom (campo de geometria da camada)`; shapefile da Consulta Pública `the_geom / geom (campo de geometria da camada)`; API Conecta `—`
- **Base legal:** IN MMA 2/2014 (georreferenciamento do perímetro)
- **Cuidados:**
  - Contorno declarado pelo titular; não é levantamento topográfico certificado.

### `geom_valida`

A geometria declarada é válida (sem autointerseção etc.)?

- **Tipo:** booleano
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.

### `geom_corrigivel`

Se a geometria é inválida, ela pôde ser corrigida automaticamente?

- **Tipo:** booleano
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.

### `n_vertices`

Quantidade de pontos do contorno. Valor muito alto ou muito baixo pode indicar desenho de má qualidade.

- **Tipo:** inteiro — **Unidade:** vértices
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`

### `sobreposicao_car_pct`

Parte da área do imóvel que também aparece dentro de outros imóveis do CAR.

- **Tipo:** decimal — **Unidade:** % da área do imóvel
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.
  - Sobreposição entre cadastros é comum e pode ser regular (ex.: posse x propriedade).

### `n_vizinhos_sobrepostos`

Quantos outros imóveis se sobrepõem a este.

- **Tipo:** inteiro — **Unidade:** imóveis
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.

### `sobrepoe_ti_ha`

Área do imóvel que cai dentro de Terra Indígena (FUNAI, tis_poligonais).

- **Tipo:** decimal — **Unidade:** hectare (ha)
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Base legal:** Constituição Federal, art. 231; Decreto 7.830/2012, art. 6º (sobreposição gera pendência)
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.
  - Nulo/ausente = fonte indisponível, não 'zero'.

### `sobrepoe_uc_ha`

Área do imóvel que cai dentro de Unidade de Conservação (base MMA/CNUC via TerraBrasilis/INPE).

- **Tipo:** decimal — **Unidade:** hectare (ha)
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Base legal:** Lei 9.985/2000 (SNUC)
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.
  - A camada usada cobre a Amazônia Legal; para ES pode estar incompleta.

### `sobrepoe_embargo_ibama_ha`

Área do imóvel que cai dentro de área embargada pelo IBAMA (PAMGIA, sem nomes nem CPF).

- **Tipo:** decimal — **Unidade:** hectare (ha)
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.
  - Embargo é ato administrativo; a camada pública não diz se foi levantado depois.

### `sobrepoe_prodes_pos2008_ha`

Área do imóvel com desmatamento detectado pelo PRODES/INPE depois de 22/07/2008.

- **Tipo:** decimal — **Unidade:** hectare (ha)
- **Tabelas:** qualidade
- **Nome original:** WFS SICAR `(derivado – qualidade)`; shapefile da Consulta Pública `(derivado – qualidade)`; API Conecta `—`
- **Base legal:** Lei 12.651/2012, arts. 3º, XXIX-XXX e 59 (marco de 22/07/2008)
- **Cuidados:**
  - Indício para análise; não é decisão jurídica nem prova de irregularidade.
  - Desmatamento pós-2008 pode ter autorização; não prova ilegalidade.

## Fontes

- https://www.gov.br/conecta/catalogo/apis/sicar-imovel
- https://agrobr.dev/docs/sources/sicar/ (camada WFS geoserver.car.gov.br, campos e códigos)
- https://www.gov.br/car/pt-br/canais_atendimento/perguntas-frequentes/retificacao-de-car-e-acompanhamento-da-inscricao-e-da-analise
- https://www.gov.br/car/pt-br/assuntos/o-que-e-o-sicar/modulos-do-sicar
- SICAR WFS: https://geoserver.car.gov.br/geoserver/sicar/ows (camada sicar:sicar_imoveis_<uf>)
- Consulta Pública: https://consultapublica.car.gov.br/publico/imoveis/index (shapefile por município)
- TI: FUNAI Funai:tis_poligonais
- UC: TerraBrasilis/INPE prodes-legal-amz:conservation_units_legal_amazon
- Embargo: IBAMA PAMGIA adm_embargos_ibama_a
- Desmatamento: INPE PRODES yearly_deforestation
