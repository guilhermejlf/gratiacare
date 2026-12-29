# ROADMAP

## Fase 1 — Fundação técnica e esqueleto do produto

- **Status:** concluida
- **Objetivo:** subir a base executável: projeto Django/DRF (monólito modular), projeto Vue 3 + PrimeVue + Pinia + Vuelidate, Docker Compose com PostgreSQL e Redis, Celery configurado, `.env.example`, comandos de QA funcionando, autenticação base e isolamento de tenant (contexto de organização) preparado.
- **Critérios de sucesso:**
  - `docker compose up` sobe backend, frontend, PostgreSQL e Redis.
  - Todos os comandos de `.project/QA.md` passam no branch base.
  - Backend responde a um endpoint de saúde (`/api/saude/` ou similar) via teste automatizado.
  - Frontend renderiza a tela inicial e consome a API.
  - Nenhum segredo commitado; `.env.example` documenta todas as variáveis.
- **Tarefas:** a definir no `/planejar-fase 1`

## Fase 2 — MOD-01: Plataforma SaaS e Organizações

- **Status:** concluida
- **Objetivo:** implementar ORG-001 a ORG-034: organizações, unidades, contatos, planos, features, assinaturas, trial, limites de uso, histórico; gateway de pagamento por interface (webhook autenticado com provedor simulado).
- **Critérios de sucesso:**
  - Cadastro público e administrativo de organização cria a primeira unidade e dispara convite ao responsável.
  - Planos configuráveis com limites (unidades, profissionais, usuários) bloqueiam/alertam inclusões excedentes.
  - Webhook autenticado registra eventos sem duplicar processamento.
  - Suspensão/cancelamento não exclui dados.
  - Cenários Gherkin da fase aprovados e passando.
- **Tarefas:** T-02-01 a T-02-11 (planejadas e aprovadas em 2026-12-01)

## Fase 3 — MOD-02: Usuários e Permissões

- **Status:** concluida (2026-12-29)
- **Objetivo:** implementar USR-001 a USR-031: usuários, memberships por organização/unidade, perfis predefinidos e personalizados, permissões granulares, sessões e logs de acesso, alternância de contexto.
- **Critérios de sucesso:**
  - Permissão negada no backend mesmo com frontend "liberado" (teste prova).
  - Perfis personalizados não contornam restrições obrigatórias.
  - Desativação preserva autoria; remoção de vínculo preserva outros vínculos.
  - Usuário alterna contexto entre organizações.
- **Tarefas:** T-03-01 a T-03-09 (planejadas e aprovadas em 2026-12-02)

## Fase 4 — MOD-03: Profissionais

- **Status:** a_fazer
- **Objetivo:** implementar PRO-001 a PRO-042: catálogo de profissões, conselhos/registros, formações, especialidades, áreas de atuação, vínculos por organização/unidade, serviços, remuneração e disponibilidade.
- **Critérios de sucesso:**
  - Cadastro multiprofissional com dados obrigatórios variando por profissão.
  - Profissional atua em várias organizações/unidades com configurações independentes.
  - Cadastro profissional separado de usuário, sem acesso automático a prontuários.
  - Encerramento de vínculo preserva histórico.
- **Tarefas:** a definir no `/planejar-fase 4`

## Fase 5 — MOD-04: Pacientes

- **Status:** a_fazer
- **Objetivo:** implementar PAC-001 a PAC-078: cadastro único por organização com CPF obrigatório, contatos, endereços com histórico, responsáveis e contatos de emergência, situações (ativo/inativo/falecido), exclusão condicionada, unificação com auditoria, busca e detalhe integrado.
- **Critérios de sucesso:**
  - CPF inválido ou duplicado na organização é rejeitado; busca aceita CPF com/sem pontuação e nome parcial.
  - Inativo não recebe agendamento; falecido só é corrigido por administrador com auditoria.
  - Exclusão bloqueada por qualquer dependência; unificação transfere vínculos com justificativa e trilha.
  - Histórico de alterações somente leitura com valores anterior/novo.
- **Tarefas:** a definir no `/planejar-fase 5`

## Fase 6 — MOD-05: Agenda e Agendamentos

- **Status:** a_fazer
- **Objetivo:** implementar AGE-001 a AGE-230: agendas (profissional/unidade/consolidada), grade e disponibilidade, agendamentos, encaixes autorizados, atendimento espontâneo, cancelamento/remarcação, bloqueios, antecipação, check-in, faltas, desistências, atrasos, status e confirmação independentes; WhatsApp por interface simulada.
- **Critérios de sucesso:**
  - Revalidação de disponibilidade impede dupla reserva.
  - Encaixe exige autorização, justificativa e auditoria, sem ocultar conflitos.
  - Check-in → aguardando; início → em atendimento; conclusão clínica → concluído.
  - Cancelamento/remarcação preservam histórico e notificam conforme configuração.
- **Tarefas:** a definir no `/planejar-fase 6`

<!-- Status de fase: a_fazer | em_andamento | concluida -->
