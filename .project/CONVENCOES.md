# CONVENÇÕES

## Stack

- Backend: Python 3.12+, Django 5, Django REST Framework, PostgreSQL 16, Celery 5, Redis 7.
- Frontend: Vue 3 (Composition API, `<script setup>`), PrimeVue, Pinia, Vuelidate, Vite.
- Testes backend: pytest + pytest-django; BDD: pytest-bdd com `.feature` em `# language: pt`.
- Testes frontend: Vitest + Vue Test Utils.
- Lint/formatação backend: ruff (lint + format). Tipos: mypy em modo gradual.
- Lint/formatação frontend: eslint + prettier.

## Estrutura de pastas

- `backend/` — projeto Django; um app por módulo (`apps/organizacoes`, `apps/usuarios`, `apps/profissionais`, `apps/pacientes`, `apps/agenda`, `apps/comum`).
- `backend/apps/comum/` — tenant, auditoria, permissões e utilidades compartilhadas.
- `backend/tests/` — testes fora do código de produção; `backend/tests/features/` guarda os `.feature`.
- `frontend/` — projeto Vite/Vue; `frontend/src/modulos/` espelha os módulos.
- `docs/` — documentos de visão e requisitos (fonte funcional da verdade).
- `.project/` — gestão do fluxo de agentes.

## Estilo de código

- **Tudo em português**: identificadores, comentários, mensagens de commit e interface. Exceções: palavras reservadas, convenções obrigatórias de framework (ex.: `settings.py`, `useX` do Vue/Pinia quando idiomático) e nomes de entidades do documento de requisitos já em inglês quando usados como nome de tabela (preferir nomes em português nos models, ex.: `Organizacao`, com `db_table` para compatibilidade se necessário).
- Views DRF magras: regras de negócio em `services.py`/`domain.py` do app.
- Toda operação protegida verifica permissão no backend (permission classes DRF).
- Todo model de tenant carrega `organizacao` (FK) e filtra por ela; nunca queryset "global" sem filtro explícito.
- Auditoria: alterações relevantes usam o utilitário de auditoria de `apps/comum`.
- Configuração só por variáveis de ambiente (`os.environ` via `django-environ`); segredos nunca no código.
- Não criar regra comercial fixa no código: usar configurações (ORG-018).

## Testes

- Testes ficam em `backend/tests/` (unitários) e `backend/tests/features/` (BDD).
- Cenários Gherkin (`.feature`) ficam em `backend/tests/features/`, com `# language: pt`.
- Frontend: `*.spec.js` ao lado do componente ou em `frontend/tests/`.
- Testes usam dados sintéticos; nunca dados pessoais reais (LGPD).

## Design System (obrigatório)

- `docs/design-system.md` (v1.1) é a fonte oficial de identidade visual: paleta, tipografia (Manrope/Inter), espaçamentos, componentes, estrutura de páginas, ícones (Lucide) e responsividade.
- **Toda tela/componente de frontend deve seguir o Design System.** Cores somente via tokens centralizados (`styles/tokens.css`), nunca valores hexadecimais avulsos nos componentes.
- Nenhum módulo cria componente visual paralelo quando já existe equivalente compartilhado (`src/components/`); novos componentes entram primeiro no Design System.
- Estrutura de pastas do frontend segue a seção 10 do documento (`styles/`, `components/`, `layouts/`, `modulos/`).

## Observações

- Integrações externas (WhatsApp, gateway de pagamento) atrás de interfaces em `apps/comum/integracoes/` com implementação simulada até definição de provedor.
