# PoC Desafio 2 — RefCAR-EO (Atualização *Change-First* das Bases de Referência com Satélites Gratuitos + Auditoria PEC-PCD)

> **Alinhamento ao Edital nº 299/2026 (Desafio 2):** 100% código aberto, zero *vendor lock-in*, **R$ 0,00 de licenciamento**, imagens prioritariamente gratuitas (Sentinel-2 L2A + **INPE Brazil Data Cube CBERS-4A WPM 2m**), remoção automática de nuvens, detecção seletiva *change-first*, especificação explícita de acurácia (**PEC-PCD**, Matriz de Confusão, F1, IoU, Kappa) e exportação **OGC/SICAR-ready**.

---

## 1. Resultados Reais Medidos ao Vivo — Amazônia Legal (Rondônia, 12.132,3 ha)

| Métrica Auditada | Resultado Real Medido | Impacto na Dor da Analista Estadual (*Luana*) |
| :--- | :---: | :--- |
| Área real processada (RO — Amazônia Legal) | **12.132,3 ha** | Recorte real de microbacia/lote estadual |
| Tempo total ponta a ponta (STAC + COG + Mosaico + IA + OGC) | **75,5 segundos** | Contra **+2 anos** no ciclo cartográfico tradicional |
| Custo de licença / *vendor lock-in* | **R$ 0,00 / Nenhum** | 100% código aberto + imagens gratuitas |
| Disponibilidade soberana **INPE BDC CBERS-4A WPM (2m)** | **5 cenas reais (até out/2026)** | Atinge **PEC-PCD Classe A 1:10.000 / 1:25.000** (escala da Análise Dinamizada) |
| Composição livre de nuvens (seca 2024 e seca 2025) | **100,0% cobertura limpa** | Remoção automática via banda `SCL` + mediana temporal |
| **Ganho *Change-First* (território poupado de remapeamento)** | **96,05% poupado** *(só 3,95% mudou)* | Analista foca apenas nos **38,1 ha de supressão** (**11 alertas OGC ≥0,5 ha**) |
| **Auditoria contra Vegetação Nativa Aprovada SEDAM-RO** *(holdout espacial estrito)* | **Acurácia 97,17% · F1 65,6% · Kappa 0,641** | Transparência total de confiança antes de entrar no SICAR |

---

## 2. Como Reproduzir do Zero

```bash
cd CAR
.venv/bin/python pocs/desafio-2/refcar_eo_pipeline.py
# Gera automaticamente:
# - pocs/desafio-2/data/relatorio_refcar_eo.json
# - pocs/desafio-2/data/alertas_change_first_ro.geojson (pronto para QGIS / SICAR)
```
