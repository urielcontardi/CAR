# 05 — Plano de Scripts de Longa Duração (14–21 Dias) para Blindar os Pitches

> **Janela disponível:** 13/12/2026 → **05/01/2027** (~23 dias antes da gravação dos vídeos).  
> **Princípio:** enquanto concorrentes mostram slides ou mocks de um único dia, nós apresentamos **séries temporais reais coletadas por semanas**, com hashes SHA-256 e métricas irrebatíveis.

---

## Script 1 — Monitor Contínuo de Disponibilidade + Snapshots Diários (`monitor_e_snapshots.py` — JÁ PRONTO E EM CAMPO!)
- **Arquivo:** `pocs/desafio-3/monitor_e_snapshots.py`
- **Status:** **Captura Dia 1 (`2026-12-13`) já executada!**
  - `pr_cornelio_procopio`: 971 imóveis (`sha256=4ddf5ab1d586...`)
  - `es_afonso_claudio`: 2.000 imóveis (`sha256=f0d706532c54...`)
  - `SICAR_GeoServer_WFS`: **FALHA (`RemoteDisconnected`, 40,3 ms)** registrada em `uptime_log.jsonl`.
- **Frequência recomendada:**
  - *Uptime probe:* a cada 1–4 horas por 14–21 dias → gera gráfico real de **% de tempo fora do ar / latência do SICAR legado** vs **100% de disponibilidade em <60 ms do OpenCAR Engine**.
  - *Snapshot diário:* 1x por dia por 14–21 dias → assim que ocorrer qualquer retificação, inclusão ou mudança de fase oficial em PR ou ES, o script dispara automaticamente `compute_deltas` e salva o **delta real auditável entre duas datas oficiais**!
- **Como agendar:** via `/schedule` (cron recorrente do agente) ou `crontab` local:
  ```cron
  0 */4 * * * cd /home/urielcontardi/.openclaw/workspace/bot-5cc86da8-65f5-45aa-bf92-7f4ab2af46e2/CAR && .venv/bin/python pocs/desafio-3/monitor_e_snapshots.py >> pocs/desafio-3/data/monitoring/cron.log 2>&1
  ```

---

## Script 2 — Processamento em Lote Multi-Bioma (*RefCAR-EO* — Desafio 2)
- **Escopo:** expandir `pocs/desafio-2/refcar_eo_pipeline.py` para rodar em lote (várias horas em background) sobre **3 municípios/bacias inteiros em 3 biomas** (ex.: **Rondônia / Amazônia Legal**, **Mato Grosso / Cerrado** e **Paraná ou Espírito Santo / Mata Atlântica**), integrando:
  1. Composição livre de nuvens Sentinel-2 L2A (2024 vs 2025/2026);
  2. Fusão/refino espacial real com as cenas **CBERS-4A WPM (2m)** do **INPE Brazil Data Cube** nos polígonos de alerta detectados (mostrando antes/depois em 2m!);
  3. Relatório consolidado de acurácia (IoU, F1, Kappa, PEC-PCD) e tempo/custo real por 100.000 hectares.
- **Valor para o Pitch do Desafio 2:** provar que um **município inteiro** (não só um quadradinho de teste) é atualizado em horas por centavos de computação, poupando >90% de trabalho manual da analista estadual (*Luana*).

---

## Script 3 — Censo Completo de Conflitos e Perfil da Agricultura Familiar (Desafio 1 + Desafio 3)
- **Escopo:** varredura paginada respeitosa de **1 estado inteiro** (ex.: todos os imóveis públicos do Espírito Santo ou 30–50 municípios em 5 UFs, dezenas de milhares de imóveis) rodando por algumas horas para gerar:
  1. Estatística em escala real de **% de pequenos produtores ≤4 MF** afetados por sobreposição crítica ≥5%;
  2. Distribuição real de gargalos (`des_condic`) por região/bioma;
  3. Prova de escala do **OpenCAR Engine** sobre **100.000+ imóveis reais** (confirmando que a latência continua sub-100ms em GeoParquet + DuckDB mesmo com 10x–20x mais volume!).
