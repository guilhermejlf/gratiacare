# GRATIACARE

Sistema SaaS de Gestão em Saúde
Documento Geral de Visão e Requisitos Funcionais

- Versão: 1.0
- Status: Em especificação
- Nome do produto: GratiaCare
- Segmento: Tecnologia e gestão em saúde
- Conceito da marca: Inspirado na expressão latina Gratia Plena, da oração Ave-Maria, associando graça, cuidado, confiança e tecnologia.
- Slogan: Onde a tecnologia encontra o cuidado.

## 1. APRESENTAÇÃO DO PROJETO

O GratiaCare será uma plataforma SaaS (Software as a Service) destinada à gestão de clínicas, consultórios e organizações de saúde.

O sistema terá como objetivo centralizar e integrar os processos administrativos, operacionais, financeiros e clínicos das organizações, proporcionando uma gestão eficiente e uma experiência integrada para profissionais e pacientes.

A plataforma permitirá administrar desde o cadastro da organização e suas unidades até o agendamento de consultas, atendimento clínico, prontuário eletrônico, emissão de documentos e controle financeiro.

O GratiaCare será desenvolvido para atender tanto profissionais autônomos quanto clínicas de pequeno, médio e grande porte, permitindo expansão para redes de clínicas com múltiplas unidades.

### 1.1. Objetivos do sistema

- Centralizar a gestão administrativa e clínica.
- Facilitar o gerenciamento de pacientes.
- Organizar agendas e disponibilidade dos profissionais.
- Controlar agendamentos, encaixes e atendimentos espontâneos.
- Disponibilizar prontuário eletrônico integrado.
- Permitir emissão de receitas e documentos clínicos.
- Controlar receitas, despesas, pagamentos e repasses.
- Disponibilizar relatórios e indicadores gerenciais.
- Automatizar comunicações com pacientes.
- Garantir segurança, privacidade e rastreabilidade dos dados.
- Permitir gestão centralizada de múltiplas unidades.
- Oferecer uma plataforma escalável e preparada para evolução.

## 2. ARQUITETURA GERAL

### 2.1. Modelo de negócio

O GratiaCare será uma plataforma SaaS multi-tenant.
Diferentes organizações utilizarão a mesma infraestrutura, mantendo seus dados completamente isolados.
Cada organização poderá possuir uma ou várias unidades de atendimento.

O modelo comercial será híbrido:

- Mensalidade por organização.
- Uma unidade incluída no plano.
- Cobrança adicional por unidade extra.
- Limites configuráveis de profissionais e usuários.
- Recursos e funcionalidades configuráveis por plano.
- Período de teste configurável.
- Integração com gateway de pagamento.

O sistema deverá permitir organizações com gestão centralizada e organizações independentes.

### 2.2. Tecnologias planejadas

| Camada | Tecnologia |
|---|---|
| Frontend | Vue 3 |
| Interface | PrimeVue |
| Estado global | Pinia |
| Validação | Vuelidate |
| Backend | Python / Django REST Framework |
| Banco de dados | PostgreSQL |
| Processamento assíncrono | Celery |
| Filas e cache | Redis |
| Comunicação | API REST |
| Documentos | Armazenamento privado |
| Notificações | Integração com WhatsApp |

### 2.3. Arquitetura de software

A arquitetura será baseada em um monólito modular.
Cada módulo terá responsabilidades próprias, mas poderá compartilhar serviços e entidades quando necessário.

Diretrizes:

- Separação lógica dos módulos.
- Isolamento obrigatório entre organizações.
- Validação de permissões no backend.
- Integração por APIs e serviços internos.
- Auditoria centralizada.
- Armazenamento privado de documentos.
- Processamento assíncrono para operações demoradas.
- Preparação para expansão futura.

## 3. ESTRUTURA DOS MÓDULOS

| Código | Módulo | Situação |
|---|---|---|
| MOD-01 | Plataforma SaaS e Organizações | Consolidado |
| MOD-02 | Usuários e Permissões | Consolidado |
| MOD-03 | Profissionais | Consolidado |
| MOD-04 | Pacientes | Consolidado |
| MOD-05 | Agenda e Agendamentos | Consolidado |
| MOD-06 | Prontuário e Atendimento Clínico | Em especificação |
| MOD-07 | Financeiro | A especificar |
| MOD-08 | Relatórios e Indicadores | A especificar |

Os módulos 07 e 08 representam uma organização preliminar do escopo. Seus requisitos ainda não foram aprovados.

## 4. MOD-01 — PLATAFORMA SaaS E ORGANIZAÇÕES

Status: Consolidado funcionalmente — versão 1.0.

### 4.1. Objetivo

Administrar a estrutura organizacional, comercial e contratual do GratiaCare.

### 4.2. Requisitos funcionais

- Permitir cadastro de organizações.
- Permitir que uma organização possua várias unidades.
- Permitir gestão centralizada ou contas independentes.
- Criar a primeira unidade durante o cadastro inicial da organização.
- Permitir cadastro público ou administrativo.
- Permitir indicação do responsável inicial pela organização.
- Enviar convite ao responsável para validação de identidade.
- Permitir planos comerciais configuráveis.
- Permitir mensalidade por organização.
- Incluir uma unidade no plano padrão e cobrar unidades adicionais.
- Permitir limites configuráveis de profissionais e usuários.
- Permitir funcionalidades específicas por plano.
- Permitir período de teste.
- Integrar com gateway de pagamento.
- Ativar automaticamente a assinatura conforme as condições comerciais.
- Receber webhooks autenticados do gateway.
- Manter histórico de assinaturas e pagamentos.
- Permitir suspensão e cancelamento sem excluir dados clínicos.

### 4.3. Entidades previstas

- organizations
- clinic_units
- organization_contacts
- plans
- plan_features
- subscriptions
- subscription_items
- subscription_history
- payments
- payment_webhooks
- trial_periods
- usage_records

## 5. MOD-02 — USUÁRIOS E PERMISSÕES

Status: Consolidado funcionalmente — versão 1.0.

### 5.1. Objetivo

Gerenciar os usuários, seus vínculos organizacionais e as permissões de acesso.

### 5.2. Perfis predefinidos

- Proprietário.
- Administrador.
- Médico.
- Recepcionista.
- Financeiro.
- Administrador SaaS.

### 5.3. Requisitos funcionais

- Permitir criação e gerenciamento de usuários.
- Permitir perfis predefinidos.
- Permitir criação de perfis personalizados.
- Permitir permissões individuais.
- Controlar permissões por organização, unidade, módulo e operação.
- Permitir ações granulares: visualizar, cadastrar, editar, cancelar, receber, estornar, fechar caixa, exportar etc.
- Permitir permissões financeiras limitadas para recepcionistas.
- Restringir o acesso ao prontuário mediante autorização clínica específica.
- Permitir uma conta vinculada a várias organizações.
- Permitir alternância de contexto entre organizações.
- Isolar os vínculos organizacionais.
- Permitir contas independentes.
- Permitir profissionais sem login no sistema.
- Desativar usuários sem excluir autoria ou histórico.
- Verificar todas as permissões no backend.
- Impedir que perfis personalizados contornem restrições obrigatórias de segurança.

### 5.4. Entidades previstas

- users
- user_identities
- organization_memberships
- unit_memberships
- roles
- permissions
- role_permissions
- user_permissions
- user_sessions
- user_access_logs

## 6. MOD-03 — PROFISSIONAIS

Status: Consolidado funcionalmente — versão 1.0.

### 6.1. Objetivo

Gerenciar os profissionais que prestam serviços nas organizações e unidades.

### 6.2. Requisitos funcionais

- Permitir cadastro por administrador ou usuário autorizado.
- Permitir localizar profissional previamente cadastrado.
- Permitir criar novo cadastro profissional.
- Compartilhar globalmente apenas dados básicos de identificação e registros profissionais.
- Separar informações administrativas por organização.
- Permitir múltiplas especialidades e áreas de atuação.
- Permitir definir especialidade principal.
- Permitir atuação em várias organizações.
- Permitir atuação em várias unidades.
- Manter configurações independentes por organização e unidade.
- Preservar histórico após inativação ou encerramento de vínculo.
- Separar cadastro profissional da conta de usuário.
- Não conceder acesso global a prontuários pelo simples cadastro profissional.

### 6.3. Entidades previstas

- professional_registry
- professional_credentials
- specialties
- practice_areas
- professional_specialties
- professional_organizations
- professional_units
- professional_settings
- professional_services
- professional_compensation
- professional_availability

Ponto pendente: definir se o sistema atenderá exclusivamente médicos ou também outras profissões da saúde.

## 7. MOD-04 — PACIENTES

Status: Consolidado funcionalmente — versão 1.0.

### 7.1. Objetivo

Centralizar o cadastro administrativo dos pacientes e permitir sua integração com os demais módulos.

### 7.2. Cadastro de pacientes

- Cadastro independente por organização.
- Cadastro compartilhado entre todas as unidades da mesma organização.
- CPF obrigatório para todas as idades, inclusive recém-nascidos.
- CPF válido e único dentro da organização.
- Bloqueio de cadastros duplicados.
- Pacientes de qualquer idade.
- RG não será solicitado.
- Dados cadastrais obrigatórios conforme estrutura definida.
- Endereço com CEP, UF, município, bairro, logradouro e número.
- Complemento opcional.
- Preenchimento automático pelo CEP, com possibilidade de edição.

### 7.3. Contatos e responsáveis

- Múltiplos telefones.
- Identificação de telefones com WhatsApp.
- Múltiplos e-mails.
- Múltiplos responsáveis legais.
- Múltiplos contatos de emergência.
- Responsáveis legais e contatos de emergência serão conceitos independentes.
- Uma mesma pessoa poderá exercer as duas funções.
- Responsáveis poderão ser pacientes cadastrados ou pessoas externas.

### 7.4. Histórico cadastral

- Um endereço principal por vez.
- Preservação do histórico de endereços.
- Observações administrativas opcionais.
- Histórico de alterações.
- Identificação de usuário, data, campo e valores anteriores e novos.
- Histórico de alterações somente leitura para usuários comuns.

### 7.5. Situação cadastral

- Ativo.
- Inativo.
- Falecido.

Regras:

- Pacientes inativos não poderão receber novos agendamentos.
- Pacientes inativos poderão ser reativados por usuários autorizados.
- Pacientes falecidos não poderão ser reativados pela recepção.
- Correções de situação de falecido exigirão autorização administrativa e auditoria.

### 7.6. Exclusão e unificação

- Exclusão definitiva somente quando não houver histórico operacional ou clínico.
- Agendamentos, atendimentos, pagamentos e documentos impedem exclusão definitiva.
- Unificação de duplicados por usuários autorizados.
- Seleção de cadastro principal.
- Conciliação de dados.
- Preservação de históricos, vínculos e autoria.
- Correções de unificação restritas a administradores, com justificativa e auditoria.

### 7.7. Busca e listagem

Busca única por:

- CPF.
- Nome completo.
- Nome social.

A busca deverá aceitar pesquisa parcial e CPF com ou sem pontuação.

A listagem deverá apresentar:

- Nome completo ou social.
- CPF.
- Data de nascimento.
- Telefone.
- Situação.
- Ações disponíveis.

Filtros por situação, paginação e ordenação.

### 7.8. Tela de detalhes

A visão integrada poderá conter:

- Resumo.
- Cadastro.
- Consultas.
- Agenda.
- Profissionais.
- Financeiro.

As informações deverão ser obtidas dos módulos de origem e respeitar permissões.
O acesso ao prontuário exigirá autorização clínica específica.

### 7.9. Entidades previstas

- patients
- patient_phones
- patient_emails
- patient_addresses
- patient_guardians
- patient_emergency_contacts
- patient_observations
- patient_history
- patient_merges

## 8. MOD-05 — AGENDA E AGENDAMENTOS

Status: Consolidado funcionalmente — versão 1.0.

### 8.1. Objetivo

Gerenciar disponibilidade, agendamentos, encaixes, confirmações e o fluxo de atendimento.

### 8.2. Organização da agenda

Três modos:

- Agenda por profissional.
- Agenda por unidade.
- Agenda consolidada de várias unidades da mesma organização.

A agenda consolidada não poderá misturar organizações diferentes.

### 8.3. Visualizações

- Dia.
- Semana.
- Mês.

Configuração visual da grade:

- Intervalos de 15 minutos.
- Intervalos de 30 minutos.
- Intervalos de 60 minutos.

A grade visual não modificará a duração real dos atendimentos.

### 8.4. Identificação visual

A agenda deverá identificar:

- Horários disponíveis.
- Agendamentos.
- Pendentes de confirmação.
- Confirmados.
- Encaixes.
- Bloqueios.
- Conflitos.
- Atendimentos em andamento.

Encaixes terão identificação própria e todos os registros deverão permanecer visíveis, inclusive quando houver sobreposições.

### 8.5. Indicadores

- Consultas do dia.
- Confirmadas.
- Pendentes.
- Aguardando atendimento.
- Em atendimento.
- Concluídas.
- Canceladas.
- Não comparecimento.

Situação operacional e confirmação serão independentes.

### 8.6. Disponibilidade profissional

- Duração padrão configurada por profissional e unidade.
- Ajuste individual da duração por agendamento, conforme permissão.
- Grade semanal.
- Múltiplos períodos por dia.
- Pausas.
- Dias sem atendimento.
- Férias.
- Afastamentos.
- Feriados.
- Exceções.
- Intervalos configuráveis entre atendimentos.

Alterações na disponibilidade não modificarão automaticamente os agendamentos existentes.

### 8.7. Geração de horários

Considerar:

- Grade.
- Unidade.
- Profissional.
- Duração.
- Intervalos.
- Agendamentos.
- Bloqueios.
- Exceções.
- Antecedência mínima e máxima.

Revalidar a disponibilidade antes da confirmação para evitar dupla reserva.

### 8.8. Agendamento

Campos obrigatórios:

- Paciente.
- Profissional.
- Unidade.
- Data.
- Horário.

Duração automática e observação opcional.

Validações:

- Paciente ativo.
- Profissional vinculado à unidade.
- Disponibilidade.
- Duração.
- Intervalos.
- Conflitos.
- Antecedência permitida.

### 8.9. Tipos de atendimento

- Agendamento normal: existe horário disponível na grade.
- Atendimento espontâneo: paciente chega sem agendamento e existe disponibilidade.
- Encaixe: inserção em horário que já possui conflito com agendamento ou bloqueio.

Encaixes poderão sobrepor horários existentes, desde que haja autorização, justificativa e auditoria.
Não haverá limite fixo de encaixes simultâneos.

### 8.10. Situação operacional

- Agendado.
- Aguardando atendimento.
- Em atendimento.
- Concluído.
- Cancelado.
- Não compareceu.
- Desistiu após chegada.

A confirmação será separada da situação operacional:

- Pendente.
- Confirmado.
- Não confirmado ou expirado.

### 8.11. Cancelamento e remarcação

A organização poderá configurar políticas de cancelamento, com personalização por unidade.
O sistema deverá registrar motivo, responsável e data.
Remarcações poderão alterar data, horário, profissional e unidade, conforme autorização e vínculo.
O histórico deverá preservar informações anteriores e novas.

### 8.12. Bloqueios

Permitir bloqueios por horas, dia inteiro ou vários dias.

Motivos possíveis:

- Reuniões.
- Compromissos.
- Férias.
- Afastamentos.
- Feriados.
- Indisponibilidades.

O sistema apresentará conflitos antes da confirmação.
Não haverá cancelamento automático de consultas existentes.

### 8.13. Antecipação de consultas

O sistema deverá sugerir pacientes com consultas futuras quando surgir uma vaga anterior.

Critérios:

- Mesmo profissional.
- Mesma unidade.
- Mesmo dia da semana.
- Horário igual ou próximo.
- Duração compatível.

As sugestões serão classificadas por compatibilidade.
A recepção escolherá o paciente e realizará a oferta pelo WhatsApp.
O aceite não reservará automaticamente o horário.
A disponibilidade será revalidada antes da alteração.
Não haverá lista de espera formal.

### 8.14. WhatsApp

Notificações:

- Novo agendamento.
- Confirmação.
- Lembrete.
- Cancelamento.
- Remarcação.
- Oferta de antecipação.

Configurações por organização e unidade.

Registro dos estados:

- Aceito pelo provedor.
- Entregue.
- Lido.
- Falha.

O paciente poderá confirmar ou solicitar cancelamento e remarcação pelo WhatsApp, respeitando as regras configuradas.

### 8.15. Check-in

A recepção será responsável pelo registro da chegada.
O sistema registrará automaticamente data e horário.
O paciente passará para Aguardando atendimento.
O check-in não iniciará automaticamente o atendimento e não modificará o horário original.

### 8.16. Atrasos

O sistema comparará:

- Horário agendado.
- Horário de chegada.
- Horário de início.

A classificação será preliminar e sujeita à confirmação humana.
O profissional confirmará a responsabilidade no momento do início do atendimento.

Classificações:

- Atraso do paciente.
- Atraso do profissional.
- Atraso de ambos.
- Atraso operacional da clínica.
- Outro motivo.

A confirmação registrará profissional, data e horário.

### 8.17. Faltas e desistências

A falta poderá ser registrada pela recepção após prazo configurável pela organização e unidade.
A desistência após check-in será uma situação própria, com motivo obrigatório.
O horário poderá ser liberado novamente após desistência, se ainda houver tempo útil e disponibilidade.

### 8.18. Início e conclusão do atendimento

O profissional acionará o início do atendimento.
O sistema registrará automaticamente o horário.
A agenda permanecerá identificada como Em atendimento até a conclusão.
O profissional poderá salvar o prontuário como rascunho.
A finalização exigirá o preenchimento dos campos clínicos obrigatórios e confirmação.
Atendimentos concluídos poderão ser reabertos mediante autorização e justificativa, preservando o histórico.

### 8.19. Receitas e documentos

Documentos previstos:

- Receitas médicas.
- Atestados.
- Declarações de comparecimento.
- Solicitações de exames.
- Encaminhamentos.
- Relatórios médicos.

Receitas terão catálogo pesquisável de medicamentos e possibilidade de cadastro manual.

O sistema deverá permitir:

- Assinatura digital com certificado válido.
- Impressão para assinatura e carimbo manual.

Documentos serão gerados em PDF.
A organização poderá personalizar modelos com logotipo e informações institucionais, inclusive por unidade.
Os documentos emitidos serão armazenados no histórico clínico e não poderão ser sobrescritos.

### 8.20. Histórico de documentos

O prontuário terá seção Documentos, reunindo todas as receitas e documentos clínicos emitidos.
Será possível consultar, visualizar e imprimir documentos anteriores, conforme permissões.

### 8.21. Entidades previstas

- appointments
- appointment_status_history
- appointment_confirmations
- professional_schedules
- schedule_periods
- schedule_exceptions
- professional_appointment_settings
- schedule_blocks
- appointment_overlaps
- appointment_overlap_authorizations
- walk_in_attendances
- appointment_checkins
- appointment_delay_assessments
- appointment_cancellations
- appointment_reschedules
- appointment_advance_offers
- appointment_notifications
- notification_templates
- clinical_encounters
- clinical_documents
- clinical_document_versions
- prescriptions
- prescription_items
- medications
- medication_catalog_versions
- clinical_document_templates
- clinical_document_template_versions

## 9. MOD-06 — PRONTUÁRIO E ATENDIMENTO CLÍNICO

Status: Em especificação.

### 9.1. Objetivo

Gerenciar as informações clínicas dos pacientes, permitindo registrar, consultar e acompanhar sua trajetória de saúde.
O módulo deverá ser integrado à agenda, aos pacientes e à emissão de documentos.

### 9.2. Diretrizes já estabelecidas

- Prontuário eletrônico longitudinal.
- Histórico clínico preservado.
- Anamnese.
- Evoluções clínicas.
- Diagnósticos.
- Condições de saúde.
- Alergias.
- Medicamentos.
- Exames.
- Documentos clínicos.
- Controle de acesso clínico.
- Auditoria.
- Integridade dos registros.
- Assinatura digital.
- Integração com o atendimento.

### 9.3. Estrutura inicialmente proposta

O prontuário poderá ser organizado nas seguintes seções:

- Resumo clínico.
- Histórico de atendimentos.
- Anamnese.
- Problemas e condições de saúde.
- Medicamentos.
- Alergias.
- Exames.
- Documentos.
- Histórico de alterações.

Essa estrutura ainda depende de aprovação e detalhamento funcional.

### 9.4. Requisitos de conformidade

O desenvolvimento deverá considerar:

- LGPD.
- Requisitos técnicos aplicáveis ao prontuário eletrônico.
- NGS2.
- Assinatura digital.
- Integridade e autenticidade dos documentos.
- Rastreabilidade de operações.
- Controle de acesso.
- Retenção e armazenamento de informações clínicas.
- Possível futura avaliação de conformidade com a SBIS.

A adoção de requisitos técnicos não representa certificação automática.

## 10. MOD-07 — FINANCEIRO

Status: A especificar.

O módulo financeiro deverá ser responsável pelo gerenciamento econômico da organização.
Sua especificação funcional ainda não foi iniciada.

A estrutura geral deverá contemplar a avaliação dos seguintes assuntos:

- Contas a pagar.
- Contas a receber.
- Pagamentos de pacientes.
- Cobranças.
- Fluxo de caixa.
- Despesas.
- Receitas.
- Repasses profissionais.
- Convênios.
- Notas fiscais.
- Recibos.
- Conciliação bancária.
- Centros de custo.
- Relatórios financeiros.
- Controle financeiro por unidade.

Esses itens são propostas iniciais, não requisitos aprovados.

## 11. MOD-08 — RELATÓRIOS E INDICADORES

Status: A especificar.

O módulo deverá oferecer recursos para acompanhamento gerencial e análise da operação.

Temas que deverão ser avaliados:

- Quantidade de atendimentos.
- Agendamentos.
- Cancelamentos.
- Faltas.
- Ocupação das agendas.
- Desempenho por profissional.
- Desempenho por unidade.
- Indicadores financeiros.
- Crescimento da base de pacientes.
- Retorno de pacientes.
- Comparativos por período.
- Exportação de dados.
- Dashboards gerenciais.

Esses itens ainda não foram aprovados como requisitos funcionais.

## 12. REQUISITOS TRANSVERSAIS

Os seguintes requisitos deverão ser aplicados a todos os módulos.

### 12.1. Segurança

- Isolamento entre organizações.
- Controle de acesso por usuário.
- Permissões verificadas no backend.
- Proteção de documentos.
- Controle de sessões.
- Registro de acessos relevantes.

### 12.2. Auditoria

As operações relevantes deverão registrar:

- Usuário responsável.
- Organização.
- Unidade.
- Data e horário.
- Tipo de operação.
- Dados anteriores e novos, quando aplicável.
- Justificativa, quando exigida.

### 12.3. LGPD

O sistema deverá considerar:

- Finalidade do tratamento.
- Controle de acesso.
- Proteção de dados pessoais e sensíveis.
- Segurança no armazenamento.
- Política de retenção.
- Direitos dos titulares.
- Gestão de incidentes.
- Rastreabilidade de acessos e operações.

### 12.4. Integridade clínica

- Preservação de registros clínicos.
- Preservação de autoria.
- Histórico de alterações.
- Controle de versões.
- Proteção de documentos assinados.
- Correções sem sobrescrita silenciosa.

### 12.5. Integração

Os módulos deverão compartilhar informações sem duplicar indevidamente os dados de origem.
As integrações deverão respeitar permissões e isolamento organizacional.

## 13. ETAPAS DO PROJETO

A evolução do GratiaCare deverá seguir uma sequência organizada:

1. Consolidar requisitos funcionais.
2. Finalizar MOD-06 — Prontuário e Atendimento Clínico.
3. Especificar MOD-07 — Financeiro.
4. Especificar MOD-08 — Relatórios e Indicadores.
5. Definir funcionalidades transversais.
6. Consolidar requisitos gerais.
7. Elaborar modelagem do banco de dados.
8. Definir contratos e endpoints das APIs.
9. Criar protótipos das interfaces.
10. Planejar implementação por módulos.
11. Implementar e testar.
12. Validar segurança, privacidade e integridade.
13. Preparar implantação e operação SaaS.

## 14. DIRETRIZES PARA O DESENVOLVIMENTO

- Não alterar regras de negócio aprovadas sem validação.
- Não criar funcionalidades que contrariem requisitos consolidados.
- Garantir que regras críticas sejam executadas no backend.
- Manter separação entre organizações.
- Preservar histórico e autoria.
- Projetar as funcionalidades para utilização em múltiplas unidades.
- Evitar regras comerciais fixas no código.
- Criar estruturas configuráveis quando houver necessidade de variação por organização ou unidade.
- Manter documentação técnica atualizada.
- Desenvolver testes para regras de negócio e permissões.

## 15. SITUAÇÃO ATUAL

| Módulo | Situação |
|---|---|
| MOD-01 — Plataforma SaaS | Funcionalmente consolidado |
| MOD-02 — Usuários e Permissões | Funcionalmente consolidado |
| MOD-03 — Profissionais | Funcionalmente consolidado |
| MOD-04 — Pacientes | Funcionalmente consolidado |
| MOD-05 — Agenda e Agendamentos | Funcionalmente consolidado |
| MOD-06 — Prontuário e Atendimento | Em especificação |
| MOD-07 — Financeiro | A especificar |
| MOD-08 — Relatórios e Indicadores | A especificar |

Observação final: este documento representa a visão geral e a consolidação das decisões funcionais tomadas até o momento. A modelagem definitiva do banco, contratos de API, detalhes técnicos, requisitos regulatórios específicos e prototipação serão tratados em etapas próprias.

---

GRATIACARE — Onde a tecnologia encontra o cuidado.
