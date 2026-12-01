# ESTADO

- **Fase atual:** 1
- **Branch base:** main
- **Tarefa em execução:** nenhuma
- **Progresso da fase:** T-01-01 a T-01-06 e T-01-08 concluídas; T-01-07 pendente.

## Bloqueios

- O `.env` local do usuário não contém `CORS_ALLOWED_ORIGINS` — sem ela, recriações do backend perdem a autorização CORS e a tela mostra "API indisponível". Valor documentado no `.env.example` (`http://localhost:5173`); adicionar ao `.env` é ação do usuário.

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
