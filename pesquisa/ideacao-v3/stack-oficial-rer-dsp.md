# Stack oficial RER / DSP — levantamento técnico (código lido, não só README)

Fonte: `git clone --depth 1` de `github.com/Rural-Environmental-Registry/*` em `/tmp/rer/` (dez/2026). Caminhos abaixo são relativos à raiz de cada repo. Licença de todos: **GPL-3.0** (`gh repo list` confirma `gpl-3.0`). Copyright: MGI (Governo do Brasil).

Repos existentes (14): `dsp-core, dsp-backend, dsp-frontend, dsp-job-data-migration, dsp-job-geo-file-generation, dsp-docs, rer-core, rer-backend, rer-frontend, rer-gateway, rer-authentication, rer-calc_engine, rer-map_component, geo-dataset-readiness`.

## Resumo executivo

- O DSP **já tem** exatamente o padrão que queremos estender: um job batch (`dsp-job-geo-file-generation`) lê flags de "pendente" no `dsp-db`, exporta de PostGIS e grava objetos no SeaweedFS S3 (bucket `dsp-geo-files`), e o `dsp-backend` serve esses objetos. Hoje só **CSV e GPKG por território (nível 2 e 3) × tema**, sem GeoParquet, sem PMTiles, sem changeset.
- Detecção de mudança existe: `created_at`/`updated_at` (timestamptz) em todas as tabelas + watermark incremental no job de migração + flag `requires_s3_file_regeneration`. **Não há histórico/versionamento nem status de análise no DSP** (só 1 versão corrente por AOI). O histórico existe no **rer-backend** (`property_history` por trigger), mas é o sistema de cadastro, não o DSP público.
- DSP **não expõe atributos ricos** do CAR: o modelo é genérico (`area_of_interest` = imóvel, com colunas extras definidas pelo adotante via YAML). Não existe workflow de análise (pendente/em análise/retificação) em nenhum dos repos.
- `rer-calc_engine` é um motor de workflows SQL/PostGIS via REST (`POST /api/workflows/{nome}/execute`), com workflow `CAR_DPG` que já calcula RL, APP, vegetação nativa, área consolidada. É o ponto natural para "antes × depois" da D1. `rer-map_component` é componente Vue 3 + Leaflet (não MapLibre), embutível via npm.
- Stack local **não foi subido**: daemon Docker (OrbStack) respondeu `EOF` e o build exige compilar ~6 imagens (Maven/Gradle/GeoServer/Node) — estoura o limite de 10 min. Ver seção 6.

---

## 1. Arquitetura do DSP

### 1.1 Módulos (repos) e papel

| Repo | Stack | Papel |
|---|---|---|
| `dsp-core` | Docker Compose + Bash + Python 3 | Orquestra tudo: `config.sh` (wizard → `adopter-config.yaml` → gera JSONs/YAML), `setup.sh` (infra+dados), `start.sh` (backend/frontend/gateway). `docker-compose.yml`, `config/db/*.sql`, `config/ObjectStorage/`, `config/Gateway/nginx/default.conf.template`. |
| `dsp-job-data-migration` | Java 21, Spring Boot 3.4.x, Spring Batch, Maven | ETL: BD do adotante (JDBC) → `dsp-db` + `dsp-geoserver-db` (dual-write). Watermark incremental, reconciliação de órfãos, `kpiCalculationJob`. Pacote `br.car.dsp_batch`. |
| `dsp-job-geo-file-generation` | Java 21, Spring Boot 3.4.2, Spring Batch, Maven, AWS SDK v2 S3, GeoTools `geopackage` 6.6.5 | Pré-gera CSV/GPKG por território e publica no S3. Pacote `br.car.dsp_geo_file`. |
| `dsp-backend` | Java 21, Spring Boot 3.4.2, **Gradle**, JPA/Hibernate (schema `dsp`, `ddl-auto=none`), springdoc | API REST pública, context-path `/dsp-backend`. |
| `dsp-frontend` | Vue 3 + Vite + Tailwind; usa `@rural-environmental-registry/map_component ^1.2.0` (`src/components/DspMapComponent.vue`) | UI de consulta pública. |
| `dsp-core/config/Gateway` | nginx | Entrada única `:8026`; `/dsp/` (front), `/dsp-backend/` (API), `/geoserver-exhibition/{ws}/(wms\|wfs)` e `/geoserver-download/...` com `proxy_cache` (`DSP_GATEWAY_CACHE_TTL=10m`, bypass ligado por padrão). **Não há rota para o S3**. |
| GeoServer Exhibition / Download | GeoServer em Docker | Exhibition = WMS/WFS para o mapa; Download = WFS para exportação (usado pelo backend). Ambos leem só `dsp-geoserver-db`. |
| `dsp-db` | PostgreSQL+PostGIS | Operacional: negócio + `boundary_box`/`centroid_coordinates` (sem polígono). Schemas: `dsp`, `data_migration`, `geo_file_generation`. |
| `dsp-geoserver-db` | PostgreSQL+PostGIS separado | Mesmas tabelas com `geom` completo (MultiPolygon). |
| `dsp-object-storage` | SeaweedFS 4.22 (`weed mini`), perfil Compose `object-storage` | S3 em `:8333`, filer `:8888`, bucket `dsp-geo-files`, creds default `dsp`/`dsp-secret`, path-style (`dsp-core/config/ObjectStorage/docker/{Dockerfile,entrypoint.sh,s3.json}`). |

Fluxo (diagrama no README de cada módulo / `dsp-docs/docs/en/architecture/databases.md`): fonte → migration → {dsp-db, geoserver-db} → geo-file job → SeaweedFS → backend (S3-first, fallback WFS).

### 1.2 `dsp-job-geo-file-generation` em detalhe

- **Linguagem/framework**: Java 21, Spring Boot 3.4.2, Spring Batch, `spring.main.web-application-type=none`. `DspGeoFileGenerationApplication` faz `System.exit(SpringApplication.exit(...))`: **um processo = uma execução** do job (`src/main/java/br/car/dsp_geo_file/DspGeoFileGenerationApplication.java`). `JobRunner` (CommandLineRunner) dispara o job com `timestamp` como JobParameter (`batch/config/JobRunner.java`).
- **Job** `geoFileGenerationJob` (`batch/config/GeoFileGenerationJobConfig.java`): `objectStorageReadinessStep` → decider (`StorageReadyDecider` PROCESS/SKIP) → `geoFileGenerationStep` (chunk-size=1; reader `PendingTerritoryReader`, writer `TerritoryGeoFileWriter`) → `orphanObjectCleanupStep`.
- **Gatilho/agenda**: `config/docker/entrypoint.sh` com `DSP_GEO_FILE_GENERATION_EXECUTION_MODE`: `once` (java -jar e sai), `continuous` (padrão no compose; **supercronic** v0.2.49 com `DSP_GEO_FILE_GENERATION_CRON`, default `0 2 * * *`, TZ `DSP_GEO_FILE_GENERATION_TZ`, `flock /tmp/dsp-geo-file.lock` evita sobreposição), `wait-for-first-load` (espera marker `DSP_FIRST_DATA_LOAD_MARKER=/dsp-batch-markers/first_data_load.ready` criado pela migração). Cron é definido no `./setup.sh`, não no repo do job.
- **O que lê**:
  1. `dsp-db` (`target`): `SELECT id,name,parent_id,... FROM dsp.territory_level_{2,3} WHERE requires_s3_file_regeneration = TRUE` (`territory/TerritoryFileStateRepository.java`; nível 2 antes do 3).
  2. `dsp-geoserver-db` (`geo-target`): features da tabela do tema (`export/FeatureTableResolver.java` resolve colunas via `information_schema`), filtradas por território (`export/TerritoryFeatureFilterBuilder.java`, estratégias `direct`/por AOI via `territory_level_3_id`).
  3. `downloadThemesConfig.json` (`DSP_DOWNLOAD_THEMES_FILE=file:/config/downloadThemesConfig.json`): `themes[]{code,name,typeName,formats[],enabled,territoryFilter}`.
- **O que escreve**: arquivo de staging em `geo-file-generation.staging-dir=/tmp/dsp-geo-files` → `PutObject` com user-metadata `generated-at` (ISO UTC). Exportadores plugáveis: `export/GeoFileExporter.java` (interface), `CsvGeoFileExporter` (geom como `ST_AsText`), `GpkgGeoFileExporter` (`ST_AsBinary`, GeoTools), registrados em `GeoFileExporterRegistry` por nome de formato. **Novo formato = nova implementação de `GeoFileExporter` + listar em `theme.formats[]`** (CONTRIBUTING do módulo diz isso explicitamente).
- **Nomes/chaves** (`storage/S3ObjectKeyBuilder.java`): `{format}/{level-2|level-3}/{slug}_{themeCode}.{ext}`; nível 3: `{slugNivel2}_{slugNivel3}_{themeCode}.{ext}` (slug = sem acento, minúsculo, `[a-z0-9-]`). **É contrato com o backend** (`dsp-backend/.../support/GeoFileObjectKeyBuilder.java`). Granularidade = **município (nível 3) e UF (nível 2)**, não por imóvel.
- **Pós-publicação**: `markGenerated` → `requires_s3_file_regeneration=FALSE, last_generated_s3_file_at=NOW()` só se **todos** os formatos do território publicaram; falha parcial mantém pendente (retry no próximo ciclo). Se arquivo vazio, apaga o objeto existente. `OrphanObjectCleanupService` remove objetos sem (território, tema, formato) válido (ex. renomeação).
- **Env vars** (`application.properties` + `dsp-core/docker-compose.yml`): `SPRING_DATASOURCE_{BATCH,TARGET,GEO_TARGET}_{URL,USERNAME,PASSWORD}` (batch → `dsp-db?currentSchema=geo_file_generation`), `DSP_DOWNLOAD_THEMES_FILE`, `DSP_OBJECT_STORAGE_{ENDPOINT,REGION,BUCKET,ACCESS_KEY,SECRET_KEY,PATH_STYLE_ACCESS}`, `DSP_GEO_FILE_GENERATION_{EXECUTION_MODE,CRON,TZ,RECURRING}`, `DSP_FIRST_DATA_LOAD_MARKER`, `JAVA_OPTS`. O bucket **precisa já existir** (job nunca cria; o `entrypoint.sh` do SeaweedFS cria).
- **Quem seta a flag**: `dsp-job-data-migration/.../geofile/GeoFileRegenerationFlagRepository.java` — após run `COMPLETED`, `UPDATE ... SET requires_s3_file_regeneration=TRUE WHERE created_at > ? OR updated_at > ?` (watermark anterior; `null` = primeira carga, marca tudo) e também marca os pais (nível 3 e 2) de AOIs alteradas. Falha da migração não mexe nas flags.

### 1.3 Esquema `dsp.*` (init SQL em `dsp-core/config/db/`)

`dsp-db` (`dsp-db/01_admin_units.sql`, `01b_area_of_interest.sql`):

```
dsp.territory_level_1 (id varchar(64) PK, name, boundary_box geometry(Polygon),
                       centroid_coordinates geometry(Point), created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz)
dsp.territory_level_2 (… + parent_id -> level_1, requires_s3_file_regeneration bool NOT NULL DEFAULT false, last_generated_s3_file_at timestamptz)
dsp.territory_level_3 (… + parent_id -> level_2, mesmas 2 colunas de flag)
dsp.area_of_interest  (id varchar(255) PK, created_at timestamptz NOT NULL, updated_at timestamptz,
                       territory_level_3_id -> level_3, area numeric, boundary_box geometry(Polygon),
                       centroid_coordinates geometry(Point))   -- + colunas extras do adotante (ALTER ADD COLUMN pelo job)
dsp.kpi_measure       (area_of_interest_id FK sem cascade, value, kpi_name; UNIQUE(aoi,kpi); TRUNCATE+INSERT a cada run)
```

`dsp-geoserver-db` (`dsp-geoserver-db/01*.sql`): mesmas tabelas **sem** bbox/centroid/área, com `geom geometry(MultiPolygon)` + GiST; AOI: `id, created_at, updated_at, territory_level_3_id, geom`.

- **"Tabela de propriedade"** = `dsp.area_of_interest` (genérico; no CAR real o adotante mapeia CAR/imóvel). Ids: `id varchar(255)` (nº do CAR), `territory_level_3_id` (município). Datas: `created_at` (obrigatório, base do watermark), `updated_at` (só se o YAML declara `updated-at-column`). Geometria: só em `dsp-geoserver-db.geom`; bbox/centroide em `dsp-db`. SRID vem do YAML (`LAYER_SRS_*`, default 4326; 4674 comum no Brasil). **`updated_at` é o que habilita detecção de mudança**; **não há coluna de status, versão, nem tombstone de exclusão** (exclusão = reconciliação de órfãos que apaga a linha — `OrphanReconciliationService`, mesmo cron `DSP_MIGRATION_CRON`, default `0 22 * * *`).
- Camadas extras (`batch.layers[]` no `application.yaml` da migração) viram tabelas genéricas `dsp.<layer_name>` só no geo-target, ligadas à AOI por `area-of-interest-id-column`.
- Watermark: tabela `data_migration.BATCH_JOB_EXECUTION_SYNC_STATE`, avança só após `COMPLETED` (`sync/WatermarkChangeDetectionEngine.java`, `SyncStateRepository`); fuso padrão de timestamps sem offset `America/Sao_Paulo` (`batch.source-timezone`).

### 1.4 Como o `dsp-backend` serve downloads

`dsp-backend/src/main/java/br/car/dsp/`:
- `api/DownloadApi.java` / `controller/DownloadController.java`, `service/DownloadService.java`.
- `GET /downloads/file?level2&level3&theme&format`: valida território, conta features no WFS (`GeoServerWfsClient.countFeatures`; 404 se 0), tenta **S3 primeiro** (`PreGeneratedGeoFileService.fetch` → `getObjectAsBytes`, **carrega o objeto inteiro em memória e devolve `byte[]`**), cai para WFS (`downloadCsv/downloadGpkg`) se não houver objeto ou o S3 estiver fora. Formato fora de `csv`/`gpkg` só sai do S3.
- `POST /downloads/search` devolve `lastUpdate` (máx. de um atributo via WFS) e `lastFileGenerated` (HeadObject, metadata `generated-at`).
- `GET /downloads/features-bundle?aoiId&format` monta ZIP por AOI via WFS (sempre WFS, nunca S3).
- Observação importante para nosso pitch: **o S3 hoje não é acessível ao público**, só ao backend (gateway sem rota; `byte[]` em memória). Consumidores de GeoParquet/PMTiles precisam de rota direta (nginx `location` → SeaweedFS `:8333` com `Range`, ou URL pré-assinada) — mudança pequena em `dsp-core/config/Gateway/nginx/default.conf.template`.

---

## 2. Dados públicos e endpoints REST (dsp-backend, base `/dsp-backend`)

Swagger em `/dsp-backend/swagger-ui.html`, OpenAPI em `/api-docs`.

| Método | Rota | Parâmetros | Retorno |
|---|---|---|---|
| GET | `/config/installation` | — | hierarquia (labels L1/L2/L3), telas, KPIs, unidade de área, formatos de data, vista inicial do mapa |
| GET | `/config/about` | — | conteúdo "sobre" |
| GET | `/map/getBaseMaps`, `/map/getLayers` | — | config de camadas WMS (apontam para `/geoserver-exhibition/dsp/wms`) |
| GET | `/territory/options` | `level` (level1/2/3), `parentId` | lista id/nome |
| GET | `/territory/boundary-box` | `level1Ids[]`, `level2Ids[]`, `level3Ids[]` | envelope bbox |
| POST | `/totalizer/getTotalizers` | JSON `{level2Ids[], level3Ids[]}` | KPIs (`name, code, value, subItemName, subItemValue, unitOfMeasurement`) |
| GET | `/totalizer/getDeatilsByIdentifier/{identifier}` (typo histórico) | id da AOI | detalhe |
| GET | `/totalizer/getDetailsByCoordinates` | `lat`, `lng` (usa `boundary_box`) | detalhe |
| GET | `/downloads/themes` | — | temas habilitados |
| POST | `/downloads/search` | JSON `{level1,level2,level3,theme}` | itens (tema, formatos, `lastUpdate`, `lastFileGenerated`) |
| GET | `/downloads/file` | `level2`, `level3?`, `theme`, `format` | arquivo (octet-stream) |
| GET | `/downloads/features-bundle` | `aoiId`, `format` | ZIP |

Atributos públicos de uma AOI (`DetailByIdentifierResponse`): `id, latitude, longitude, territory{L1,L2,L3}, registrationDate, alterationDate, area, otherIds[], attributes{}` (as chaves de `attributes` vêm de `installation-config.json`/colunas extras do adotante). **Filtros suportados são apenas territoriais (L1/L2/L3), tema e id/coordenada**; não há filtro por data, status, bbox arbitrário, área ou paginação de imóveis. Não existe endpoint de lista de imóveis; download em massa é por município/UF.

---

## 3. Orquestração, licença, contribuição, estilo

- **Orquestração**: um único `dsp-core/docker-compose.yml` (rede `dsp_network`, volumes nomeados, `healthcheck`/`depends_on`). Serviços: `dsp-db`, `dsp-geoserver-db`, `dsp-job-migration` (profile `migration`), `dsp-object-storage` + `dsp-job-geo-file-generation` (profile `object-storage`), `dsp-backend`, `dsp-geoserver-exhibition/download`, `dsp-frontend`, `dsp-gateway`. Imagens `*:local` construídas de repos irmãos (`${DSP_JOB_GEO_FILE_GENERATION_PATH:-../job-geo-file-generation}` ou `../dsp-job-geo-file-generation`); `install.sh` usa `ghcr.io/rural-environmental-registry/<img>:${DSP_VERSION}`. `VERSION` do core = 0.0.1.
- **Como adicionar um módulo-job novo**: (1) repo irmão com `Dockerfile` e entrypoint no estilo do geo-file (modos `once`/`continuous` com supercronic + `flock`); (2) serviço novo no `docker-compose.yml` copiando o bloco `dsp-job-geo-file-generation` (profile `object-storage`, mesmas envs `DSP_OBJECT_STORAGE_*`, `depends_on` dos DBs e do storage, volume `dsp_batch_markers`); (3) schema batch próprio no `dsp-db` (padrão `config/db/dsp-db/03_geo_file_generation_batch.sql` → criar `04_...sql`), pois cada job isola seu `BATCH_*`; (4) variáveis de agenda no `setup.sh`/`.env`; (5) opcional: rota no `Gateway/nginx/default.conf.template`; (6) `tests/*.sh` do core garantem que não há binds de config no compose (`test_compose_no_config_binds.sh`). Lista de repos irmãos está hardcoded nos scripts (`scripts/common.sh`) — um módulo novo exige patch no core.
- **Licença**: GPL-3.0. Nos repos `rer-*` o README exige que o autor do PR **ceda o copyright ao MGI** ("assign the copyright … to the MGI"); nos `dsp-*` o CONTRIBUTING só diz que contribuições seguem GPLv3.
- **Contribuição** (`dsp-core/CONTRIBUTING.md`, `dsp-job-geo-file-generation/CONTRIBUTING.md`): issue no `dsp-core` (issues de todos os módulos DSP ficam lá) → fork → branch a partir de **`develop`** (`feat/curto`) → testes (`./mvnw test` ou scripts shell) → PR contra `develop`, ≥1 mantenedor revisa. **Conventional commits** (`feat|fix|docs|refactor`). Docs de plataforma vão em `dsp-docs` em **pt-br e en**. Fluxo de release dos `rer-*`: `develop → release/dev → release/qa → release/prd → main`.
- **Estilo/versões**: Java **21**, Spring Boot **3.4.2** (rer-*: 3.4.3), Lombok, Maven (jobs: `./mvnw`) e **Gradle** (`dsp-backend`, `rer-backend`), UTF-8, pacote raiz `br.car.dsp_geo_file`, testes JUnit em `src/test/java` espelhando pacotes; Bash POSIX nos scripts; sem adotante-específico no compose.

---

## 4. Versionamento / histórico / dicionário / status de análise

| Tema | Onde existe | Detalhe |
|---|---|---|
| Histórico de imóvel | **rer-backend** (cadastro), não DSP | `src/main/resources/db/migration/V8__add-property-history.sql`: tabela `property_history(history_id, property_id, changed_at, change_type 'I'/'U'/'D', geometry, property_name, state_district, municipality, zipcode, location_zone, code, map_image, area, latitude, longitude)` alimentada por trigger `trg_property_audit` (AFTER I/U/D; grava a linha **OLD** em U/D e **NEW** em I). `V9` faz o mesmo para `person`. É um log de mudanças geométricas e cadastrais completo, ideal para "changesets", mas fica no BD privado do cadastro. |
| Temporalidade de vínculos | rer-backend | `domain/TemporalEntity.java` (`from_date`/`to_date`) em `ship` (proprietário/registrador/representante). |
| Campos de auditoria | rer-backend `Property` | `created_at`, `updated_at` (Instant), `code` (código do CAR, imutável: `updatable=false`), `location_zone` (RURAL/URBAN). |
| Versão de regras de cálculo | rer-calc_engine | `spatial_function(name, version, sql_definition, active, created_at, parameters)`; "histórico auditável de funções espaciais" (readme). |
| Dicionário de dados | rer-backend (EAV) | `attribute_definition(type, name, allowed_values[])`, `attribute_set(entity_type)`, `att_set_def`, `attributes(value_string/integer/boolean/date/json)`; API `/v1/admin/attributedefinitions`, `/attributesets`, `/attributetypes`. No DSP: `installation-config.json` (labels/KPIs) e `config/about/*.md`; não há dicionário formal. |
| Status/workflow de análise | **não encontrado** | `grep -iE "status|workflow|analysis|an[aá]lise|retific"` no código Java/SQL do rer-backend e DSP: nenhum estado (pendente/em análise/com pendência/retificado/cancelado). `workflow` no calc_engine = DAG de funções SQL, não fluxo administrativo. `PropertyFilter` do rer-backend só filtra por nome, UF, município, código, proprietário. |
| Processo de migração | DSP | `data_migration.BATCH_*` (Spring Batch: execuções, steps, duração, read/write counts) e `geo_file_generation.BATCH_*` — **único log de processo/tempo disponível**, mas é de execução de job, não de análise de imóvel. |

Implicação: um módulo de **mineração de processos/gargalos** não tem event log nativo de análise. Opções: (i) ingerir o `property_history` do rer-backend como log de eventos (I/U/D com timestamp, case id = `property_id`); (ii) para o DSP, derivar eventos de `created_at`/`updated_at` por AOI (só 2 pontos por caso); (iii) aceitar um log externo (CSV/Parquet) do órgão com estados de análise, publicado no mesmo bucket. O DSP real do CAR (SICAR) tem estados que o repo genérico não modela — o adotante teria que mapeá-los como coluna extra `status`/`situacao` via `additional-columns` do YAML da migração, o que o torna disponível ao job novo.

---

## 5. `rer-map_component` e `rer-calc_engine`

### 5.1 rer-map_component (`@rural-environmental-registry/map_component` v2.0.8, artifact `dpg-mapa`)
- Vue **3** + TypeScript + **Leaflet 1.9.4** (não MapLibre) + Geoman (desenho) + Turf 7.2 + Element Plus; imports de arquivo: `shpjs`, `@tmcw/togeojson` (KML), `papaparse`. Build Vite. `peerDependencies: vue ^3`. Só funciona em apps Vue 3.
- Uso: `import MapaDpg from '@rural-environmental-registry/map_component'` + `import '.../dist/index.css'`; props `layers` (`MapLayers`), `options` (`MapOptionsConfig`: menu de camadas, ferramentas de desenho), `descriptiveMemorial`, `showLoading`, `disableLoading`; eventos `onChildLayerToggle`, `onGroupLayerToggle`, `onDrawing` (polígonos com `drawnArea`); instâncias expostas por ref: `map`, `layerControl`, `drawItemsGroup`, `leaflet`. Tipos de camada: **WMS, GeoJSON, vetor custom** (`docs/properties.md`). **Injeção de painel lateral** por DOM ids `external-id-top-menu` / `external-id-bottom-menu` (`docs/contentInjection.md`) — local ideal para um painel "antes × depois" e tabela de consequências.
- Como o DSP embute: `dsp-frontend/src/components/DspMapComponent.vue` (`<MapaDPG :layers :options :descriptive-memorial .../>`) com camadas WMS vindas de `/dsp-backend/map/getLayers`.
- Limitações para nós: sem camada PMTiles/vector tiles nativa (precisa do plugin `protomaps-leaflet` pelo `leaflet` exposto, ou usar o `map` para registrar um `L.GridLayer`/plugin), sem lado-a-lado nativo (dá para usar duas instâncias ou camadas com estilos distintos/`leaflet-side-by-side` via instância `leaflet`). Nosso D1 hoje usa MapLibre; embutir o componente só vale se o objetivo for aderência ao DSP; senão basta consumir a mesma API de cálculo.

### 5.2 rer-calc_engine
- Java 21, Spring Boot 3.4.3 **WebFlux + R2DBC**, Maven. Dois bancos: `calculator_engine` (schema `engine_configuration`: `spatial_function`, `layer`, `workflow`, `workflow_task` (com `include_in_output`), `task_dependency`) e `postgis_calculator` (schema `geometry_bases` com as funções PL/pgSQL).
- **API** (`docs/swagger.yaml`, `controller/*`): `POST /api/workflows/{workflowName}/execute` body `{"parameters":{...}}`; `GET/POST/DELETE /api/layers`, `/api/layers/{id}`, `/layers/group/{g}`, `/layers/overlap`; `GET/POST/DELETE /api/spatial-functions`, `/active`, `/{name}/{version}`. Pelo rer-backend o base-url é `http://geo-calculation-engine-app:8080/engine/api` (`cardpg.engine.base-url`), workflow `CAR_DPG`.
- **Workflow `CAR_DPG`** (`src/main/resources/db_structure/calculator_engine/evolution_4.sql`): tarefas `RURAL_PROPERTY, HEADQUARTER, NATIVE_VEGETATION, CONSOLIDATED_AREA, LEGAL_RESERVE, …` + rios ≤10 m / >10 m e APP (`ppa_up_to_10m(buffer 30 m, captura 80 m)`, `ppa_wider_than_10m(buffer 50 m)`) em `postgis_calculator/evolution_3.sql`/`evolution_5.sql` (`geometry_bases.legal_reserve`, `consolidated_area(p_rl_min_percent default 50)`). Parâmetros de política (percentuais, buffers) são argumentos SQL — versionáveis.
- **Entrada** (ver `rer-backend/.../api/v1/request/CalculationEngineReq.java`): `{"parameters":{"geojson":{"type":"FeatureCollection","features":[{type:"Feature",geometry:{type,coordinates},properties:{tipo:"<LAYER_CODE>",layerCode:"<LAYER_CODE>"}}]}}}` com camadas tipadas (propriedade, sede, vegetação nativa, área consolidada, hidrografia…). **Saída**: mapa `taskAlias -> GeoJSON/JSONB` (áreas em ha em `AREA_HA`, conforme `docs/CONFIGURACAO_SAIDA_WORKFLOWS.md`).
- **Como terceiros chamam**: HTTP direto no calc_engine (sem auth no código lido; CORS global em `config/CorsGlobalConfiguration.java`) ou via `rer-backend` `POST /v1/calculations/execute` (exige gateway/Keycloak do `rer-core`). Para D1: chamar o engine **duas vezes** (geometria original e retificada) e diferenciar `LEGAL_RESERVE`/APP em ha. Alternativa independente e leve: replicar as regras com Shapely/PostGIS usando o SQL de `evolution_3.sql` como referência normativa (os `DEFAULT`s expõem os parâmetros legais usados pelo CAR DPG).

---

## 6. Rodar o DSP localmente

- Procedimento oficial (`dsp-docs/docs/en/guides/quick-start.md`): clonar `dsp-core` + irmãos → `./setup.sh` (opção 1 "Demonstration, built-in Brazil seed, no JDBC") → `./start.sh` → http://localhost:8026/dsp/ . Seed sintético em `dsp-core/config/db/seed/quickstart/*.sql` (AOIs `DEMO-001…`).
- **Não tentei**: `docker ps` retornou `error during connect … orbstack … EOF` (daemon parado) e o `docker-compose.yml` usa `build:` com contexto de 8+ imagens (Gradle/Maven/Node/GeoServer), muito acima de 10 min e downloads grandes. `install.sh` baixaria imagens publicadas de `ghcr.io/rural-environmental-registry/*:${DSP_VERSION}`, ainda multi-GB. Modo demo **não** sobe SeaweedFS nem o job geo-file (profile `object-storage`, só adotante real) — para testar nosso módulo seria preciso `./setup.sh` em modo adotante ou subir só `dsp-db`, `dsp-geoserver-db`, `dsp-object-storage` + job via `docker compose --profile object-storage up`.
- Alternativa leve de dev para o nosso módulo: `docker compose up dsp-db dsp-geoserver-db` + seed quickstart + SeaweedFS (`chrislusf/seaweedfs:4.22`, imagem pequena) ou MinIO, e rodar o job com `./mvnw spring-boot:run` (README do job: três datasources + bucket pré-existente).

---

## Ponto de integração recomendado

### (a) D3 — job de publicação estática (GeoParquet + PMTiles + changesets diários)

**Novo repo irmão `dsp-job-static-publication`** (Java 21/Spring Batch/Maven, pacote `br.car.dsp_static`), clonando a estrutura do `dsp-job-geo-file-generation`, **ou** (menor atrito) um novo `GeoFileExporter` dentro dele. Recomendação: **repo novo**, porque (1) o job atual é por território com chunk=1 e flag por município, enquanto GeoParquet particionado/PMTiles/changeset são operações **de dataset inteiro**; (2) o contrato `{format}/{level}/{slug}_{theme}.{ext}` é compartilhado com o backend e não deve ser tocado; (3) a Apache Arrow/Parquet/tippecanoe adicionam dependências pesadas.

- **Entrada**: `dsp-geoserver-db.dsp.area_of_interest` (`id, geom, territory_level_3_id, created_at, updated_at` + colunas extras) e `dsp-db.dsp.area_of_interest` (`area`, extras), reaproveitando as 3 datasources (`SPRING_DATASOURCE_*`) e `DownloadThemesService`.
- **Detecção de mudança**: reutilizar a flag `requires_s3_file_regeneration` dos municípios (nível 3) como **partição suja** (partição GeoParquet = `uf=XX/municipio=YYYYYYY`), e `updated_at`/`created_at > watermark` para o **changeset diário**. Limitação a tratar: **exclusões** só aparecem como linha removida (sem tombstone); o changeset precisa diffar `id` do snapshot anterior (manifest de partições com lista de ids/hash por partição) ou pedir uma tabela `dsp.area_of_interest_deleted` ao job de migração (PR pequeno em `OrphanReconciliationService`).
- **Escrita**: mesmo bucket `dsp-geo-files` sob prefixo novo, ex.: `static/v1/car/geoparquet/uf=SP/municipio=3550308/part-0.parquet`, `static/v1/car/tiles/car.pmtiles` (+ `latest.json` manifest com `generated-at`, contagens, hash), `static/v1/car/changes/YYYY-MM-DD.parquet` (ou `.ndjson.gz`) e `changes/index.json`. Mesma metadata `generated-at`; mesmas envs `DSP_OBJECT_STORAGE_*`; staging em `/tmp`; escrever com `PutObject` em ordem **partições → manifest por último** (atomicidade por ponteiro), e `OrphanObjectCleanup` próprio restrito ao prefixo `static/`.
- **Agenda/entrypoint**: copiar `config/docker/entrypoint.sh` (supercronic + `flock`), variável `DSP_STATIC_PUBLICATION_CRON` (default `0 3 * * *`, depois do geo-file das 2h e da migração das 22h).
- **Integração no core**: novo serviço no `dsp-core/docker-compose.yml` (profile `object-storage`), novo `config/db/dsp-db/04_static_publication_batch.sql` (schema `static_publication`), entrada em `scripts/common.sh`/`setup.sh` para o cron; **rota pública de leitura** no nginx do gateway (`location /dsp-static/ { proxy_pass seaweedfs:8333/dsp-geo-files/static/; }` com `Range`, `Cache-Control: immutable` nos Parquet datados, curto no manifest, CORS) — hoje não existe. SeaweedFS suporta Range requests, que PMTiles e DuckDB-WASM exigem.
- **Esforço de PMTiles**: não há lib Java madura de geração; usar `tippecanoe` + `pmtiles` CLI numa imagem multi-stage (GeoJSONSeq exportado do geoserver-db por partição) ou Planetiler. É o ponto de maior risco de build.
- **Processo**: issue no `dsp-core`, fork, branch de `develop`, conventional commits, testes JUnit espelhando o geo-file, docs em `dsp-docs` `pt-br` + `en` (`docs/*/modules/job-static-publication/overview.md`).

### (b) D3 — módulo de gargalos / process mining

**Não há log de eventos de análise no DSP.** Recomendação em duas camadas:
1. **Módulo que consome o changeset do item (a)** como event log mínimo (case = `id` do imóvel; eventos = criação/alteração/remoção com timestamp; atributos = município, UF, área), e que lê, quando existir, uma coluna `situacao/status` mapeada como `additional-columns` no YAML de migração (vira coluna em `dsp.area_of_interest` e entra no Parquet). Saída = tabelas agregadas (tempo mediano entre eventos por UF/município, fila por estado, retrabalho = nº de alterações) publicadas como Parquet em `static/v1/car/analytics/` e/ou escritas em `dsp.*`/`kpi_measure` (padrão `TRUNCATE+INSERT` do `kpiCalculationJob`) — assim o `dsp-backend` e o frontend já as exibem como KPI, sem nova API.
2. **Fonte de verdade de histórico**: para gargalos reais de análise é preciso o **log do SICAR/rer-backend**. No rer-backend o `property_history` (V8, trigger por I/U/D) já é o log de eventos; um `dsp-job-data-migration` com `layers[]` apontando para essa tabela (`source-table: property_history`, `updated-at-column: changed_at`) a traria ao DSP como camada genérica sem código novo. Estados administrativos (em análise, pendente, retificação) **têm de vir do órgão** — o código aberto não os modela; declarar isso como premissa/dependência da proposta.
- Implementação: job Spring Batch no mesmo padrão (ou Python/DuckDB num container leve, já que roda sobre Parquet; `dsp-core` só exige Docker + entrypoint com cron, não exige Java). Menos acoplamento se ler apenas o bucket.

### (c) D1 — tela de consequência (antes × depois, RL/APP)

- **Cálculo**: chamar o `rer-calc_engine` `POST /api/workflows/CAR_DPG/execute` duas vezes (geometria original × retificada, mesmo FeatureCollection de camadas de entrada conforme `CalculationEngineReq`), e subtrair os resultados (`LEGAL_RESERVE`, `ppa_*`, `CONSOLIDATED_AREA`, `AREA_HA`). Se o engine não estiver disponível para a banca/demonstração, replicar a lógica em PostGIS/Shapely tomando `postgis_calculator/evolution_3.sql` e `evolution_5.sql` como especificação (buffers 30/50 m, captura 80 m, RL mínima 50%) — mantém-se coerência normativa e citação do repo oficial. Via `rer-backend` seria `POST /v1/calculations/execute` (nome da rota; requer o stack `rer-core` com Keycloak, mais pesado).
- **Visual**: preferencial = **manter MapLibre próprio** e usar o `rer-map_component` só como alvo de compatibilidade (Leaflet/WMS/GeoJSON, Vue 3): mapa A/B com `onDrawing` (o usuário retifica desenhando com Geoman; o evento já entrega `drawnArea`), painel de consequências injetado em `#external-id-top-menu`/`#external-id-bottom-menu` (tabela antes/depois, delta ha, semáforo de conformidade). Se a meta for demonstrar **encaixe no DSP/RER**, empacotar a tela D1 como componente Vue 3 que usa `MapaDpg` e registra os dois GeoJSON como camadas custom (`layers`), com cortina via plugin Leaflet sobre `mapRef.leaflet/map`.
- **Dados de entrada reais**: geometria atual do imóvel = DSP (`dsp-geoserver-db.area_of_interest.geom`, ou GeoParquet do item (a)); geometria retificada = desenho/import (o componente já importa shp/KML/GeoJSON). Histórico do imóvel (para "antes") = `property_history` do rer-backend quando disponível.
- **Riscos**: calc_engine sem autenticação visível e com carga de PostGIS por requisição (não expor publicamente; proxy no backend nosso); map_component é Leaflet/Vue 3, não se mistura com MapLibre na mesma instância; versões de `spatial_function` mudam resultado — registrar `version` usado na tela para auditabilidade.

---

## Arquivos-chave (para citar na proposta)

- `dsp-job-geo-file-generation/src/main/java/br/car/dsp_geo_file/{batch/config/GeoFileGenerationJobConfig.java, export/GeoFileExporter.java, storage/S3ObjectKeyBuilder.java, territory/TerritoryFileStateRepository.java}`, `config/docker/entrypoint.sh`, `src/main/resources/application.properties`
- `dsp-job-data-migration/src/main/java/br/car/dsp_batch/{geofile/GeoFileRegenerationFlagRepository.java, sync/WatermarkChangeDetectionEngine.java}`, `config/application/application.yaml`
- `dsp-core/{docker-compose.yml, config/db/dsp-db/01_admin_units.sql, 01b_area_of_interest.sql, 03_geo_file_generation_batch.sql, config/db/dsp-geoserver-db/*, config/ObjectStorage/docker/*, config/Gateway/nginx/default.conf.template, CONTRIBUTING.md}`
- `dsp-backend/src/main/java/br/car/dsp/{api/DownloadApi.java, service/DownloadService.java, service/PreGeneratedGeoFileService.java, support/GeoFileObjectKeyBuilder.java, model/AreaOfInterest.java}`
- `dsp-docs/docs/{en,pt-br}/architecture/databases.md`, `modules/job-geo-file-generation/overview.md`
- `rer-backend/src/main/resources/db/migration/V8__add-property-history.sql`, `.../api/v1/request/CalculationEngineReq.java`, `application.properties` (`cardpg.engine.*`)
- `rer-calc_engine/docs/swagger.yaml`, `src/main/resources/db_structure/{calculator_engine/evolution_4.sql, postgis_calculator/evolution_3.sql, evolution_5.sql}`
- `rer-map_component/{readme.md, docs/properties.md, docs/contentInjection.md}`; `dsp-frontend/src/components/DspMapComponent.vue`
