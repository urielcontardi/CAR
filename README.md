# CAR — InovaCAR (Ciclo 1)

Repositório central de pesquisa, avaliação crítica, arquitetura e PoCs para participação no edital **[InovaCAR: Soluções para o Futuro do Cadastro Ambiental Rural — Ciclo 1](https://desafios.enap.gov.br/desafios/inova-car/)** (Edital nº 299/2026 — MGI, FBDS, Enap, Impact Hub Brasil).

> **Prazo final da Fase 1:** **22/01/2027** (Cronograma atualizado em 08/12/2026)  
> **Cláusula 4.4:** o mesmo proponente pode submeter até **1 solução por desafio** (máximo 3 propostas: D1, D2 e D3).

---

## Estrutura do Repositório

```text
CAR/
├── README.md
├── docs/
│   ├── 01-regras-do-edital.md      # Regras vinculantes, pesos, cronograma vigente e proibições
│   ├── 02-avaliacao-dossies.md     # Auditoria crítica dos dossiês anteriores (CAR Claro vs CAR Delta)
│   └── 03-plano-de-ataque.md       # Plano em 4 fases até 20/01/2027 (pesquisa, benchmarks e PoCs)
├── pesquisa/                       # Coletas, scraping, testes reais no SICAR/CAR e benchmarks
│   ├── hacarthon-2026/             # Análise detalhada das soluções vencedoras e finalistas
│   ├── benchmarks-internacionais/  # Referências globais aplicáveis aos Desafios 1, 2 e 3
│   └── auditoria-sistemas/         # Testes práticos em SICAR, MIR, GeoServer e portais estaduais
└── pocs/
    ├── desafio-1/                  # Retificação do CAR (pequeno produtor)
    ├── desafio-2/                  # Atualização de bases de referência geoespaciais
    └── desafio-3/                  # Acesso interoperável e performático aos dados do CAR
```

---

## Princípios de Trabalho

1. **Conformidade estrita ao Edital:** nenhuma ideia avança se descumprir o Edital nº 299/2026, o Manual do Participante v3 ou cair em **"O que NÃO Queremos"** do Briefing.
2. **Evidência acima de narrativa:** todo fato técnico, dor de usuário ou ganho de performance deve ser classificado como **Verificado**, **Hipótese** ou **Pendente**.
3. **Foco nos critérios de maior peso:** **Aderência (peso 2, 1º desempate)** e **Capacidade de desenvolvimento (peso 2, 2º desempate)** valem 4/7 da nota final.
4. **CAR como Bem Público Digital:** núcleo em **código aberto**, sem *vendor lock-in*, com protótipos rodando sobre **dados públicos reais**.
5. **Segurança documental (Cláusula 13.4):** nunca colocar dados pessoais, credenciais ou segredos comerciais nas peças de submissão.
