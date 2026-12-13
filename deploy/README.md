# Deploy Docker + Cloudflare Tunnel — 4 Serviços Isolados

Cada solução roda em seu próprio container Docker e subdomínio HTTPS independente (túnel Cloudflare dedicado `inovacar`), evitando qualquer confusão na navegação e na gravação dos vídeos de 3 minutos:

| Serviço | Container | Porta Local | Subdomínio HTTPS Ao Vivo |
| :--- | :--- | :---: | :--- |
| **Hub & Relatório Executivo** | `inovacar-hub` | `127.0.0.1:8090` | `https://car.contardi.dev` (`/relatorio`) |
| **Desafio 1 — *MIR-Concilia*** | `inovacar-d1` | `127.0.0.1:8091` | `https://car-d1.contardi.dev` (`/sw.js`, `/v1/auditoria`) |
| **Desafio 2 — *RefCAR-EO*** | `inovacar-d2` | `127.0.0.1:8092` | `https://car-d2.contardi.dev` (`/v1/benchmark`, `/data/*`) |
| **Desafio 3 — *OpenCAR Engine*** | `inovacar-d3` | `127.0.0.1:8093` | `https://car-d3.contardi.dev` (`/ogc/*`, `/v1/gargalos`, `/docs`) |
| **Túnel Cloudflare** | `inovacar-tunnel` | — | Config em `~/.cloudflared/inovacar.yml` (fora do Git) |

## Operação
```bash
cd CAR
HOST_UID=$(id -u) HOST_GID=$(id -g) docker compose -f deploy/docker-compose.yml up -d --build --remove-orphans
```
