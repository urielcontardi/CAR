# PoC Desafio 1 — MIR-Concilia (Módulo Aberto Offline-First de Pré-Retificação e Conciliação de Divisas)

> **Alinhamento estrito ao Edital nº 299/2026 (Desafio 1):**
> - **NÃO** é chatbot genérico desacoplado do SICAR/MIR.
> - **NÃO** é aplicativo móvel proprietário paralelo fora da arquitetura oficial do Governo Federal (projetado como módulo/Web Component plugável ao **Meu Imóvel Rural — MIR** sob Design System Gov.br).
> - **NÃO** usa gamificação superficial.
> - **CUMPRE OBRIGATORIAMENTE:** Código aberto, **Offline-First** (Service Worker + localStorage + mapa vetorial leve + áudio offline), **Linguagem Simples (Guia Federal)** e **WCAG 2.2 Nível AA / eMAG** (alto contraste, ajuste de fonte, foco visível, landmarks ARIA, skip-link).

---

## 1. Provas Concretas da Dor (Auditoria Real Multi-Estado)
- Na nossa auditoria real sobre **8.463 imóveis em 5 estados**, pequenos produtores (≤4 módulos fiscais) representam **89,1% no PR**, **91,5% em RO**, **96,5% no ES** e **97,7% no AC**.
- A sobreposição crítica de divisa (≥5% da área do imóvel) atinge **54,4% no PR** e **81,8% no AC** — provando que o gargalo do pequeno produtor não é só entender o papel, mas **resolver o limite sobreposto com o vizinho sem internet na roça e sem medo de errar**.

## 2. O que a PoC Entrega
1. **Motor Determinístico do Código Florestal (`motor_codigo_florestal.py`):** aplica literalmente os **Art. 67** (dispensa de recomposição de déficit de Reserva Legal pré-22/07/2008 para ≤4 MF) e **Art. 61-A** (escadinha de APP consolidada: 5m / 8m / 15m) — **zero alucinação jurídica de LLM**.
2. **Interface Offline-First Acessível (`web/index.html` + `web/sw.js`):**
   - Funciona 100% sem internet (Service Worker + mapa SVG leve da faixa de conflito + síntese de voz `pt-BR` offline).
   - Alto contraste, controle de fonte (`A+` / `A-`), navegação por teclado e Linguagem Simples.
   - Gera **convite de conciliação de divisa via WhatsApp** para o vizinho/sindicato e exporta o **pacote validado** pronto para protocolo no aplicativo oficial **Meu Imóvel Rural (MIR)**.

## 3. Como Testar Localmente (incluindo Modo Offline)
```bash
cd CAR/pocs/desafio-1/web
python3 -m http.server 8081
# Abra http://127.0.0.1:8081 -> ative "Offline" no DevTools para testar sem internet!
```
