# GratiaCare

Plataforma SaaS multi-tenant e multiprofissional para gestão de clínicas, consultórios e organizações de saúde.

## Pré-requisitos

- Docker Desktop (com Docker Compose v2)
- Git

## Ambiente de desenvolvimento

1. Clone o repositório e entre na pasta do projeto.
2. Crie o arquivo de ambiente a partir do exemplo:

   ```bash
   cp .env.example .env
   ```

   Ajuste os valores em `.env` se necessário (o arquivo é ignorado pelo git).
   As portas padrão do host são 5433 (PostgreSQL) e 6380 (Redis) para não
   conflitar com instâncias locais; ajuste em `POSTGRES_PORT`/`REDIS_PORT`.

3. Suba a infraestrutura (PostgreSQL e Redis):

   ```bash
   docker compose up -d db redis
   ```

   Verifique a saúde dos serviços:

   ```bash
   docker compose ps
   ```

   `db` e `redis` devem aparecer como `healthy`.

4. Para subir também backend e frontend (disponíveis a partir das tarefas
   T-01-02 e T-01-05, que criam os Dockerfiles), use o perfil `app`:

   ```bash
   docker compose --profile app up -d
   ```

## Serviços

| Serviço | Descrição | Porta padrão |
|---|---|---|
| `db` | PostgreSQL 16 | 5433 |
| `redis` | Redis 7 (cache e broker do Celery) | 6380 |
| `backend` | API Django/DRF | 8000 |
| `frontend` | App Vue 3 (Vite) | 5173 |

## Comandos úteis

```bash
# logs de um serviço
docker compose logs -f db

# derrubar tudo
docker compose down

# derrubar e apagar os volumes de dados
docker compose down -v
```
