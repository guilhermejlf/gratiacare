# PROJETO — GratiaCare

## Visão

Plataforma SaaS multi-tenant e multiprofissional para gestão de clínicas, consultórios e organizações de saúde — administrativo, operacional, financeiro e clínico num ambiente integrado.

## Usuários

- **Administrador SaaS**: gerencia a plataforma, planos e organizações.
- **Proprietário / Administrador da organização**: gerencia unidades, usuários, profissionais e configurações.
- **Recepcionista**: agenda, check-in, cadastro de pacientes, confirmações.
- **Profissional de saúde** (todas as categorias): agenda, atendimento, prontuário, documentos.
- **Financeiro**: cobranças, recebimentos, repasses.
- **Paciente** (indireto): recebe comunicações por WhatsApp e responde confirmações.

## Escopo (deste roadmap)

- MOD-01 a MOD-05: implementar conforme requisitos consolidados (`docs/requisitos-funcionais.md` v1.1).
- Fundação técnica: backend Django/DRF, frontend Vue 3, PostgreSQL, Redis, Celery, Docker Compose.

## Fora de escopo (por ora)

- MOD-06 (Prontuário completo), MOD-07 (Financeiro), MOD-08 (Relatórios) — requisitos não aprovados.
- Integrações reais com gateway de pagamento e WhatsApp (interfaces/mocks até definição de provedor).
- Assinatura digital com certificado (apenas estrutura até detalhamento).
- Certificação NGS2/SBIS (requisitos considerados, sem certificação).

## Requisitos

Fonte da verdade funcional: `docs/requisitos-funcionais.md` v1.1 (ids RT-*, ORG-*, USR-*, PRO-*, PAC-*, AGE-*, CLI-*).

| Id | Requisito |
|---|---|
| R-MULTI | Multi-tenancy com isolamento total entre organizações (RT-001 a RT-008). |
| R-MULTIPROF | Plataforma multiprofissional: todas as profissões da saúde, conceitos separados (profissão, habilitação, conselho, registro, especialidade, serviço, perfil) (RT-009 a RT-016). |
| R-PERM | Permissões verificadas no backend por organização, unidade, módulo e operação (RT-017 a RT-025). |
| R-AUD | Auditoria e rastreabilidade de operações relevantes, com autoria preservada (RT-026 a RT-031). |
| R-LGPD | Conformidade com a LGPD (Lei 13.709/2018): dados pessoais e sensíveis (saúde, CPF, prontuários) só com finalidade, base legal e retenção definidas; nunca em logs, erros, prompts, fixtures ou commits; testes com dados sintéticos. Obrigatório em todas as fases (RT-032 a RT-037). |
| R-INTEG | Integridade clínica: registros assinados/finalizados nunca sobrescritos silenciosamente (RT-029, RT-030). |
| R-MOD01 | MOD-01 Plataforma SaaS e Organizações (ORG-001 a ORG-034). |
| R-MOD02 | MOD-02 Usuários e Permissões (USR-001 a USR-031). |
| R-MOD03 | MOD-03 Profissionais multiprofissional (PRO-001 a PRO-042). |
| R-MOD04 | MOD-04 Pacientes (PAC-001 a PAC-078). |
| R-MOD05 | MOD-05 Agenda e Agendamentos (AGE-001 a AGE-230). |

## Stack

- Backend: Python + Django + Django REST Framework, PostgreSQL, Celery, Redis (monólito modular).
- Frontend: Vue 3 + PrimeVue + Pinia + Vuelidate.
- Ambiente de desenvolvimento: Docker Compose (PostgreSQL, Redis, app).
- Documentos: armazenamento privado.
- Integrações (WhatsApp, gateway de pagamento): interfaces, provedores a definir.

## Decisões

| Data | Decisão | Motivo |
|---|---|---|
| 2026-11-26 | Abrangência multiprofissional desde o início | Requisito v1.1: plataforma para todas as profissões da saúde |
| 2026-11-26 | Prontuário em modelo híbrido com modelos por profissão | Requisito v1.1 (CLI-001 a CLI-010) |
| 2026-11-26 | Docker Compose para ambiente de desenvolvimento | Paridade com produção (PostgreSQL/Redis) e setup reproduzível |
| 2026-11-26 | Monólito modular | Requisito: evolução futura sem microserviços prematuros |

## Pendências (do documento de requisitos)

- Compartilhamento do prontuário entre unidades da mesma organização.
- Especificação completa de MOD-06, MOD-07 e MOD-08.
- Provedores de WhatsApp e gateway de pagamento.
- Requisitos não funcionais mensuráveis (desempenho, backup, DR).
