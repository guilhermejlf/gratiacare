# ESTADO

- **Fase atual:** 4 — MOD-03 Profissionais (a planejar)
- **Branch base:** main
- **Tarefa em execução:** nenhuma
- **Progresso da fase:** Fase 3 concluída em 2026-12-29; próxima: planejar Fase 4.

## Bloqueios

- `CORS_ALLOWED_ORIGINS=http://localhost:5173` adicionada ao `.env` local em 2026-12-01 (autorizado pelo usuário); em novos ambientes, copiar de `.env.example`.

- Verificações de frontend do QA foram resolvidas em T-01-05: serviço frontend existe e todos os comandos do QA.md rodam verdes.
- Provedores de WhatsApp e gateway de pagamento indefinidos — usar interfaces/mocks até decisão.
- Compartilhamento do prontuário entre unidades: decisão pendente (afeta MOD-06, fora do roadmap atual).

## Log de eventos

| Data | Evento |
|---|---|
| 2026-11-26 | Projeto inicializado; documentos de visão e requisitos v1.1 em `docs/` |
| 2026-11-26 | Fase 1 planejada e aprovada; 7 tarefas (T-01-01 a T-01-07) criadas |
| 2026-11-27 | T-01-04 concluída e mesclada: Celery/Redis no backend, worker no compose |
| 2026-11-27 | T-01-05 concluída e mesclada: esqueleto do frontend Vue 3 com PrimeVue/Pinia/Vuelidate/Vitest |
| 2026-11-30 | T-01-06 concluída e mesclada: tela inicial consome `/api/saude/`; CORS configurado no backend (decisão do usuário) |
| 2026-11-30 | Design System v1.1 arquivado em `docs/design-system.md` (+ referência visual); convenções atualizadas; T-01-08 criada |
| 2026-12-01 | T-01-08 concluída e mesclada: tokens, tipografia Manrope/Inter, preset PrimeVue e estilos globais no frontend |
| 2026-12-01 | T-01-07 concluída e mesclada: QA.md validado (todos os comandos verdes) + base de isolamento de tenant (`ModeloTenant`, contexto por `ContextVar`) |
| 2026-12-01 | **Fase 1 concluída** — critérios de sucesso verificados; `CELERY_BROKER_URL` obsoleto removido do `.env.example` |
| 2026-12-01 | Fase 2 planejada e aprovada: 5 `.feature` (cadastro, unidades, planos/limites, pagamentos/assinatura, tela pública) + 11 tarefas (T-02-01 a T-02-11) |
| 2026-12-02 | Fase 2 expandida: T-02-12 (auth por token + Usuario customizado) e T-02-13 (tela de login + router + guarda) adicionadas a pedido do usuário; identidade visual v1.1 arquivada em `docs/identidade-visual/` com referências de tela |
| 2026-12-02 | **Fase 2 concluída** — MOD-01 entregue: organizações, unidades, planos, assinaturas/trial, pagamentos/webhook, limites, suspensão sem exclusão, cadastro público (wizard 4 etapas) e login real. 252 testes backend + 42 frontend verdes. |
| 2026-12-02 | Fase 3 planejada e aprovada: 4 `.feature` (usuários/vínculos, perfis/permissões, sessões/acessos, convite) + 9 tarefas (T-03-01 a T-03-09) |
| 2026-12-29 | **Fase 3 concluida** - MOD-02 entregue: vinculos org/unidade, 6 perfis predefinidos + personalizados, motor de autorizacao com restricoes incontornaveis, API administrativa, aceite de convite, contexto de trabalho integrado ao tenant, sessoes/logs, frontend aceite + seletor de contexto. 405 testes backend + 66 frontend verdes. Pendente para fases seguintes: telas administrativas completas de usuarios/perfis, recuperacao de senha, multiplos tokens por usuario (limitacao DRF), ressalva QA T-03-05 sobre reativacao de vinculo por convites futuros. |
