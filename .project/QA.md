# QA — comandos de verificação

Comandos exatos, rodados a partir da raiz do repositório. Todos devem passar.

```bash
# testes backend (unitários + BDD)
docker compose exec backend pytest

# lint backend
docker compose exec backend ruff check .

# formatação backend (verificação)
docker compose exec backend ruff format --check .

# tipos backend
docker compose exec backend mypy apps

# testes frontend
docker compose exec frontend npm run test:unit -- --run

# lint frontend
docker compose exec frontend npm run lint

# build frontend (verificação de tipos/empacotamento)
docker compose exec frontend npm run build
```

Observações:

- Os serviços `backend` e `frontend` são definidos no `docker-compose.yml` (fase 1). Até lá, estes comandos não existem — recriar este arquivo ao fim da fase 1 com os comandos testados.
- Rodar `docker compose up -d` antes, se os serviços não estiverem de pé.
