# Deploy Docker + Cloudflare Tunnel (`https://car.contardi.dev`)

Stack conteinerizada e isolada para expor o **InovaCAR Hub** (Relatório Executivo + as 3 PoCs D1, D2 e D3 + OGC API - Features) com HTTPS real via Cloudflare Tunnel dedicado (`inovacar`), sem interferir nos demais serviços do servidor.

## Rotas Publicadas
- `https://car.contardi.dev/` — Hub Unificado InovaCAR
- `https://car.contardi.dev/relatorio` — Relatório Executivo Visual (exportável em PDF)
- `https://car.contardi.dev/d3` — **Desafio 3 (*OpenCAR Engine*)** + `/ogc/collections` + `/v1/gargalos` + `/docs`
- `https://car.contardi.dev/d2/` — **Desafio 2 (*RefCAR-EO*)** Visualizador 3 Biomas sobre Satélite
- `https://car.contardi.dev/d1/` — **Desafio 1 (*MIR-Concilia*)** Gov.br Offline-First (Service Worker ativo em HTTPS)

## Operação
```bash
cd CAR
HOST_UID=$(id -u) HOST_GID=$(id -g) docker compose -f deploy/docker-compose.yml up -d --build
docker logs -f inovacar-web
```
*(Credenciais do túnel ficam fora do repositório, montadas somente-leitura de `~/.cloudflared/`.)*
