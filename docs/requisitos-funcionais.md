# GratiaCare — Documento de Requisitos Funcionais e Técnicos

Versão: 1.0 — Consolidação dos requisitos definidos até o momento
Status: MOD-01 a MOD-05 consolidados funcionalmente; MOD-06 em especificação; MOD-07 e MOD-08 pendentes.

## 1. Visão geral do sistema

O GratiaCare será uma plataforma SaaS para gestão integrada de clínicas, consultórios e organizações de saúde.
O sistema deverá centralizar processos administrativos, operacionais, financeiros e clínicos, permitindo que organizações gerenciem unidades, profissionais, usuários, pacientes, agendamentos, atendimentos e informações clínicas em um ambiente integrado.

### 1.1. Objetivos

- Centralizar a gestão de clínicas e consultórios.
- Permitir o gerenciamento de organizações com uma ou várias unidades.
- Controlar usuários, profissionais e permissões de acesso.
- Gerenciar o cadastro de pacientes e seu histórico.
- Organizar agendas e agendamentos.
- Registrar atendimentos e informações clínicas.
- Integrar os processos administrativos, clínicos e financeiros.
- Oferecer rastreabilidade das operações realizadas.
- Permitir evolução modular da plataforma.

### 1.2. Arquitetura tecnológica planejada

| Camada | Tecnologia |
|---|---|
| Frontend | Vue 3 |
| Componentes visuais | PrimeVue |
| Gerenciamento de estado | Pinia |
| Validação | Vuelidate |
| Backend | Python / Django REST Framework |
| Banco de dados | PostgreSQL |
| Tarefas assíncronas | Celery |
| Mensageria e cache | Redis |
| Comunicação | API REST |
| Documentos | Armazenamento privado |
| Integrações | APIs externas, incluindo WhatsApp |

A arquitetura inicial será baseada em um monólito modular, com separação lógica dos módulos e possibilidade de evolução futura.

## 2. Requisitos transversais

Estes requisitos deverão ser observados por todos os módulos.

### 2.1. Multi-tenancy e isolamento de dados

- RT-001. O sistema deverá permitir o cadastro de múltiplas organizações.
- RT-002. Cada organização deverá possuir seus próprios dados administrativos, operacionais e clínicos.
- RT-003. O acesso aos dados deverá respeitar o contexto da organização selecionada pelo usuário.
- RT-004. Nenhuma organização poderá visualizar ou acessar dados de outra organização sem uma funcionalidade específica e expressamente autorizada.
- RT-005. Uma organização poderá possuir várias unidades.
- RT-006. Os dados compartilhados entre unidades da mesma organização deverão respeitar as regras de acesso e compartilhamento de cada módulo.
- RT-007. A aplicação deverá permitir que o usuário alterne entre organizações e unidades às quais possui vínculo.
- RT-008. A agenda consolidada poderá reunir unidades da mesma organização, mas nunca organizações diferentes.

### 2.2. Segurança e controle de acesso

- RT-009. Todas as permissões deverão ser verificadas no backend.
- RT-010. O frontend deverá ocultar ou desabilitar funcionalidades sem autorização, mas isso não substituirá a validação no servidor.
- RT-011. O sistema deverá controlar permissões por organização, unidade, módulo e operação.
- RT-012. O acesso a informações clínicas deverá exigir autorização específica.
- RT-013. A desativação de um usuário não deverá apagar os registros históricos associados a ele.
- RT-014. A remoção de um vínculo organizacional não deverá remover os demais vínculos do usuário.
- RT-015. O sistema deverá manter histórico de sessões e acessos relevantes.

### 2.3. Auditoria e rastreabilidade

- RT-016. Operações relevantes deverão registrar usuário responsável, data e hora.
- RT-017. Alterações em registros importantes deverão preservar os valores anteriores e posteriores.
- RT-018. Cancelamentos, exclusões lógicas, reativações, unificações e correções deverão ser auditáveis.
- RT-019. Registros clínicos finalizados ou assinados não poderão ser sobrescritos silenciosamente.
- RT-020. Correções em informações clínicas deverão preservar o registro original e identificar a complementação ou retificação.
- RT-021. O sistema deverá manter a autoria histórica mesmo quando um usuário for desativado ou deixar a organização.

### 2.4. LGPD e proteção de dados

- RT-022. O sistema deverá implementar controles compatíveis com a LGPD.
- RT-023. O acesso a dados pessoais e sensíveis deverá observar finalidade, necessidade e autorização.
- RT-024. Documentos clínicos deverão ser armazenados em ambiente privado.
- RT-025. Links de acesso a documentos deverão possuir controles de autorização.
- RT-026. O sistema deverá manter rastreabilidade de consultas e alterações de informações sensíveis.
- RT-027. A exclusão de dados deverá considerar obrigações legais, regulatórias e a preservação de documentos clínicos.

### 2.5. Requisitos de interoperabilidade e conformidade

- RT-028. Os módulos deverão compartilhar informações por meio de serviços e entidades bem definidos, evitando duplicação indevida de dados.
- RT-029. O sistema deverá permitir integração com serviços externos por APIs.
- RT-030. A arquitetura deverá considerar requisitos de segurança, integridade, disponibilidade e rastreabilidade aplicáveis a sistemas de registro eletrônico em saúde.
- RT-031. O projeto deverá considerar os requisitos da NGS2 e uma futura avaliação de conformidade SBIS.
- RT-032. A implementação desses requisitos não deverá ser apresentada como certificação automática do sistema.

## 3. MOD-01 — Plataforma SaaS e Organizações

Status: Consolidado funcionalmente — v1.0

### 3.1. Objetivo

Gerenciar a estrutura principal da plataforma, incluindo organizações contratantes, unidades, planos, assinaturas, pagamentos e limites de utilização.

### 3.2. Organizações

- ORG-001. O sistema deverá permitir o cadastro de organizações.
- ORG-002. O cadastro poderá ser realizado publicamente ou por um administrador da plataforma.
- ORG-003. A organização deverá possuir identificação conforme sua natureza contratual, utilizando CPF para profissional autônomo ou CNPJ quando aplicável.
- ORG-004. O primeiro cadastro da organização deverá criar sua primeira unidade.
- ORG-005. O cadastro deverá identificar o responsável inicial pela organização.
- ORG-006. O responsável deverá receber um convite para acessar a plataforma.
- ORG-007. O responsável deverá validar sua identidade antes de receber acesso administrativo.
- ORG-008. A organização poderá cadastrar unidades adicionais.
- ORG-009. As unidades poderão operar de forma centralizada ou independente, conforme a modalidade escolhida pela organização.
- ORG-010. O sistema deverá permitir que a organização escolha entre uma estrutura de contas centralizada ou contas independentes para suas unidades.
- ORG-011. Na estrutura centralizada, a administração e os vínculos serão gerenciados pela organização, respeitando as permissões por unidade.
- ORG-012. Na estrutura independente, as unidades poderão possuir administração e credenciais próprias, conforme as regras contratuais e de acesso.
- ORG-013. Os dados compartilhados entre unidades deverão respeitar as regras específicas de cada módulo.

### 3.3. Planos e contratação

- ORG-014. O sistema deverá possuir planos comerciais configuráveis.
- ORG-015. O modelo comercial será híbrido: cobrança mensal por organização, com uma unidade incluída no plano e cobrança adicional por unidade extra.
- ORG-016. Os planos poderão estabelecer limites de profissionais e usuários.
- ORG-017. Os planos deverão possuir recursos e funcionalidades configuráveis.
- ORG-018. A habilitação de funcionalidades deverá ser controlada por configurações de recursos, evitando regras comerciais fixas implementadas diretamente no código.
- ORG-019. O sistema deverá permitir período de teste gratuito, com duração configurável.
- ORG-020. As condições de ativação da assinatura deverão ser configuráveis.
- ORG-021. A contratação deverá permitir integração com gateway de pagamento.
- ORG-022. A ativação da assinatura poderá ocorrer automaticamente após a confirmação das condições comerciais e de pagamento.
- ORG-023. O sistema deverá manter histórico de alterações de plano, assinatura e cobrança.

### 3.4. Pagamentos e assinatura

- ORG-024. O sistema deverá registrar pagamentos relacionados às assinaturas.
- ORG-025. O sistema deverá receber notificações do gateway por webhooks autenticados.
- ORG-026. As notificações deverão ser validadas para evitar processamento indevido ou duplicado.
- ORG-027. O sistema deverá manter histórico dos eventos recebidos do gateway.
- ORG-028. O sistema deverá controlar o estado da assinatura e suas alterações.
- ORG-029. A suspensão ou o cancelamento da assinatura não poderá provocar exclusão automática de dados clínicos.
- ORG-030. As regras de restrição de acesso após inadimplência, suspensão ou cancelamento deverão ser configuráveis, preservando a integridade e a disponibilidade dos dados conforme as obrigações aplicáveis.

### 3.5. Limites de utilização

- ORG-031. O sistema deverá acompanhar a utilização dos recursos contratados.
- ORG-032. Deverá ser possível controlar limites de unidades, profissionais, usuários e demais recursos definidos no plano.
- ORG-033. O sistema deverá impedir ou alertar sobre novas inclusões que ultrapassem os limites contratados, conforme a política comercial.
- ORG-034. A administração da plataforma deverá conseguir alterar planos, recursos e limites sem necessidade de alteração do código da aplicação.

### 3.6. Entidades previstas

- `organizations`
- `clinic_units`
- `organization_contacts`
- `plans`
- `plan_features`
- `subscriptions`
- `subscription_items`
- `subscription_history`
- `payments`
- `payment_webhooks`
- `trial_periods`
- `usage_records`

## 4. MOD-02 — Usuários e Permissões

Status: Consolidado funcionalmente — v1.0

### 4.1. Objetivo

Gerenciar as contas de acesso, vínculos com organizações e unidades, perfis, permissões e histórico de utilização da plataforma.

### 4.2. Cadastro e vínculo de usuários

- USR-001. O sistema deverá permitir o cadastro de usuários por meio de usuários autorizados e processos administrativos da plataforma.
- USR-002. Um usuário poderá possuir vínculos com várias organizações.
- USR-003. Cada vínculo deverá possuir permissões e configurações próprias.
- USR-004. O usuário deverá conseguir alternar entre as organizações às quais possui acesso.
- USR-005. O usuário deverá conseguir alternar entre unidades quando possuir autorização.
- USR-006. A existência de uma conta de usuário não deverá significar, automaticamente, a existência de um cadastro profissional.
- USR-007. Um profissional poderá estar cadastrado no sistema sem possuir login.
- USR-008. Um profissional poderá possuir uma conta de usuário, desde que seja criado o vínculo correspondente.
- USR-009. A remoção de um vínculo não poderá excluir o acesso do usuário a outras organizações.
- USR-010. A desativação de uma conta deverá preservar seu histórico de autoria e operações.

### 4.3. Perfis predefinidos

O sistema deverá disponibilizar inicialmente os seguintes perfis:

- Proprietário.
- Administrador.
- Médico.
- Recepcionista.
- Financeiro.
- Administrador SaaS.

- USR-011. Os perfis predefinidos deverão funcionar como modelos iniciais de permissões.
- USR-012. O administrador da organização poderá criar perfis personalizados.
- USR-013. As permissões de cada perfil deverão ser configuráveis.
- USR-014. O sistema deverá permitir permissões individuais adicionais ou restritivas para usuários específicos.

### 4.4. Permissões

- USR-015. As permissões deverão considerar organização, unidade, módulo e operação.
- USR-016. O sistema deverá permitir operações granulares, incluindo visualizar, cadastrar, editar, cancelar, receber, estornar, fechar caixa e exportar.
- USR-017. O acesso ao prontuário deverá exigir permissão clínica específica.
- USR-018. Um usuário da recepção poderá receber permissões financeiras limitadas, conforme autorização da organização.
- USR-019. Um usuário não deverá receber acesso integral ao financeiro apenas por possuir acesso à recepção.
- USR-020. Perfis personalizados não poderão contornar restrições obrigatórias de segurança.
- USR-021. A autorização deverá ser verificada no backend em todas as operações protegidas.
- USR-022. O sistema deverá permitir alteração de permissões sem modificar os registros históricos das operações anteriores.

### 4.5. Sessões e acessos

- USR-023. O sistema deverá gerenciar sessões de usuários.
- USR-024. Deverá manter registros de acessos relevantes.
- USR-025. O sistema deverá permitir desativação de usuários.
- USR-026. A desativação deverá impedir novos acessos conforme as regras de autenticação, sem apagar a autoria de registros anteriores.

### 4.6. Entidades previstas

- `users`
- `user_identities`
- `organization_memberships`
- `unit_memberships`
- `roles`
- `permissions`
- `role_permissions`
- `user_permissions`
- `user_sessions`
- `user_access_logs`

## 5. MOD-03 — Profissionais

Status: Consolidado funcionalmente — v1.0

### 5.1. Objetivo

Gerenciar o cadastro dos profissionais que prestam serviços nas organizações, seus registros profissionais, especialidades, vínculos, unidades de atuação e configurações de atendimento.

### 5.2. Cadastro profissional

- PRO-001. O cadastro de profissionais deverá ser realizado por administrador ou usuário autorizado.
- PRO-002. O profissional não deverá criar automaticamente seu próprio vínculo com uma organização.
- PRO-003. Ao cadastrar um profissional, a organização poderá localizar um cadastro profissional já existente ou criar um novo.
- PRO-004. O cadastro global deverá compartilhar apenas os dados básicos de identificação e registros profissionais previstos para esse fim.
- PRO-005. Dados administrativos, contratuais, financeiros e configurações de atendimento deverão permanecer vinculados à organização correspondente.
- PRO-006. O cadastro profissional deverá ser separado do cadastro de usuário do sistema.
- PRO-007. O cadastro de um profissional não deverá conceder acesso automático a prontuários ou informações de outras organizações.

### 5.3. Especialidades e áreas de atuação

- PRO-008. Um profissional poderá possuir várias especialidades.
- PRO-009. O sistema deverá permitir a indicação de uma especialidade principal.
- PRO-010. O profissional poderá possuir várias áreas de atuação.
- PRO-011. O cadastro deverá preservar os registros profissionais e suas informações pertinentes.

### 5.4. Vínculos com organizações e unidades

- PRO-012. Um profissional poderá atuar em várias organizações.
- PRO-013. Um profissional poderá atuar em várias unidades da mesma organização.
- PRO-014. Cada vínculo deverá possuir configurações independentes.
- PRO-015. O sistema deverá permitir configurar dados específicos do profissional por organização e unidade.
- PRO-016. A inativação ou encerramento de um vínculo deverá preservar o histórico de atuação.
- PRO-017. O encerramento de um vínculo não deverá excluir o cadastro global do profissional.
- PRO-018. A disponibilidade do profissional na agenda deverá considerar os vínculos ativos e as configurações de cada unidade.

### 5.5. Configurações profissionais

- PRO-019. O sistema deverá permitir configurar serviços prestados pelo profissional.
- PRO-020. O sistema deverá permitir configurar remuneração ou condições de repasse, quando aplicável.
- PRO-021. O sistema deverá permitir configurar disponibilidade e horários de atendimento.
- PRO-022. O sistema deverá permitir configurar duração padrão dos atendimentos por profissional e unidade.
- PRO-023. As configurações deverão ser independentes por organização e unidade, quando aplicável.

### 5.6. Entidades previstas

- `professional_registry`
- `professional_credentials`
- `specialties`
- `practice_areas`
- `professional_specialties`
- `professional_organizations`
- `professional_units`
- `professional_settings`
- `professional_services`
- `professional_compensation`
- `professional_availability`

Ponto ainda pendente: definição do escopo de profissões aceitas no cadastro: exclusivamente médicos ou também outras profissões da saúde.

## 6. MOD-04 — Pacientes

Status: Consolidado funcionalmente — v1.0

### 6.1. Objetivo

Gerenciar os dados cadastrais dos pacientes, contatos, endereços, responsáveis, contatos de emergência e histórico administrativo, integrando essas informações aos módulos de agenda, atendimento e financeiro.

### 6.2. Abrangência do cadastro

- PAC-001. O cadastro de pacientes deverá ser independente por organização.
- PAC-002. A mesma pessoa poderá possuir cadastros distintos em organizações diferentes.
- PAC-003. Dentro de uma organização, o cadastro deverá ser único e compartilhado entre suas unidades.
- PAC-004. O cadastro deverá aceitar pacientes de qualquer idade, inclusive recém-nascidos.
- PAC-005. O CPF será obrigatório para todos os pacientes, independentemente da idade.
- PAC-006. O sistema deverá validar o CPF e impedir duplicidade dentro da mesma organização.
- PAC-007. Quando o CPF já estiver cadastrado, o sistema deverá impedir um novo cadastro e apresentar o paciente existente.
- PAC-008. O sistema não deverá solicitar RG como requisito do cadastro.

### 6.3. Dados cadastrais

O cadastro deverá contemplar:

- CPF.
- Nome completo.
- Nome social, quando informado.
- Data de nascimento.
- Sexo, conforme definição do formulário cadastral.
- Demais dados cadastrais aprovados para identificação e contato.

- PAC-009. A data de nascimento não poderá ser futura.
- PAC-010. O sistema deverá validar os campos obrigatórios antes de salvar.
- PAC-011. O sistema não deverá solicitar município ou UF de nascimento.

### 6.4. Telefones e e-mails

- PAC-012. O paciente poderá possuir vários números de telefone.
- PAC-013. Cada telefone poderá ser identificado como WhatsApp.
- PAC-014. O sistema deverá permitir vários endereços de e-mail.
- PAC-015. Não haverá indicação de contato preferencial para ligações ou e-mails nesta versão da especificação.
- PAC-016. O sistema deverá validar telefone, DDD e formato dos e-mails.

### 6.5. Endereço

- PAC-017. O paciente poderá possuir um endereço principal por vez.
- PAC-018. A alteração do endereço deverá preservar o histórico anterior.
- PAC-019. O cadastro do endereço deverá conter CEP, UF, município, bairro, logradouro e número.
- PAC-020. O complemento será opcional.
- PAC-021. O preenchimento do CEP deverá permitir consulta automática dos dados disponíveis.
- PAC-022. Os dados retornados pela consulta poderão ser editados antes de salvar.

### 6.6. Responsáveis legais e contatos de emergência

- PAC-023. O paciente poderá possuir vários responsáveis legais.
- PAC-024. O paciente poderá possuir vários contatos de emergência.
- PAC-025. Responsável legal e contato de emergência deverão ser conceitos distintos.
- PAC-026. Uma mesma pessoa poderá exercer as duas funções.
- PAC-027. O responsável legal poderá ser outro paciente já cadastrado ou uma pessoa externa.
- PAC-028. O sistema deverá preservar os vínculos históricos dessas pessoas.

### 6.7. Observações cadastrais

- PAC-029. O cadastro poderá conter observações administrativas opcionais.
- PAC-030. Essas observações não deverão ser utilizadas como substituto do prontuário ou de registros clínicos.
- PAC-031. O acesso às observações deverá respeitar as permissões aplicáveis.

### 6.8. Situação do paciente

O sistema deverá trabalhar com as seguintes situações:

- Ativo.
- Inativo.
- Falecido.

- PAC-032. Pacientes ativos poderão ser utilizados normalmente nos processos da organização.
- PAC-033. Pacientes inativos não poderão receber novos agendamentos.
- PAC-034. Ao inativar um paciente que possua agendamentos futuros, o sistema deverá apresentar um alerta.
- PAC-035. A inativação não deverá cancelar automaticamente os agendamentos existentes.
- PAC-036. Usuários autorizados poderão reativar pacientes inativos.
- PAC-037. Pacientes marcados como falecidos não poderão ser reativados pela recepção.
- PAC-038. A correção de uma situação de falecimento deverá exigir administrador autorizado, justificativa e auditoria.

### 6.9. Exclusão de pacientes

- PAC-039. A exclusão definitiva somente poderá ocorrer quando não houver registros ou operações vinculados ao paciente além do próprio cadastro.
- PAC-040. A existência de agendamentos, inclusive cancelados, atendimentos, prontuários, pagamentos, receitas, documentos clínicos ou comunicações deverá impedir a exclusão definitiva.
- PAC-041. O backend deverá realizar a verificação das dependências antes de permitir a exclusão.
- PAC-042. A operação deverá ser registrada em auditoria.
- PAC-043. A preservação de registros clínicos e obrigações legais deverá prevalecer sobre a exclusão administrativa.

### 6.10. Unificação de cadastros duplicados

- PAC-044. O sistema deverá permitir unificação de pacientes duplicados por usuários autorizados.
- PAC-045. O usuário deverá selecionar qual cadastro será mantido como principal.
- PAC-046. O processo deverá permitir conciliação dos dados cadastrais.
- PAC-047. Os vínculos e históricos deverão ser transferidos para o cadastro principal, preservando unidade, autoria e origem dos registros.
- PAC-048. O CPF do cadastro principal deverá ser válido.
- PAC-049. O cadastro secundário não deverá permanecer ativo como paciente independente após a unificação.
- PAC-050. A operação deverá exigir justificativa e gerar trilha de auditoria.
- PAC-051. A correção de uma unificação deverá ser restrita a administradores autorizados.
- PAC-052. O sistema deverá preservar informações suficientes para recuperação quando tecnicamente possível.
- PAC-053. Não deverá existir uma ação simples de desfazer unificação disponível a usuários comuns.

### 6.11. Busca e listagem

- PAC-054. O sistema deverá disponibilizar busca única por CPF ou nome completo/social.
- PAC-055. A busca por nome deverá aceitar correspondência parcial.
- PAC-056. A busca por CPF deverá aceitar valores com ou sem pontuação.
- PAC-057. A listagem deverá apresentar, no mínimo, nome, CPF, nascimento, telefone e situação.
- PAC-058. A listagem deverá possuir filtro por situação.
- PAC-059. A listagem deverá permitir paginação e ordenação.
- PAC-060. As ações disponíveis deverão respeitar as permissões do usuário.

### 6.12. Detalhe e histórico

- PAC-061. A tela de detalhe deverá reunir informações do paciente em uma visão integrada.
- PAC-062. A estrutura deverá contemplar abas ou seções para resumo, cadastro, consultas, agenda, profissionais e financeiro.
- PAC-063. As informações de agenda, consultas e financeiro deverão ser obtidas dos respectivos módulos de origem.
- PAC-064. A exibição das informações deverá respeitar permissões específicas.
- PAC-065. O prontuário deverá exigir autorização clínica própria.
- PAC-066. A tela de detalhe deverá disponibilizar ações de visualizar, editar e consultar histórico.
- PAC-067. Ações adicionais, como inativar, reativar, excluir e unificar, deverão aparecer conforme autorização.
- PAC-068. O histórico de alterações será acessado por uma ação na listagem, não como aba obrigatória no detalhe.
- PAC-069. O histórico será somente leitura e deverá apresentar data/hora, usuário, campo alterado, valor anterior, valor novo e operação.

### 6.13. Formulário e validações

- PAC-070. O cadastro será iniciado pelo botão "Novo paciente" na listagem.
- PAC-071. O formulário deverá ser dividido em seções para facilitar o preenchimento.
- PAC-072. Após salvar o cadastro, o sistema deverá abrir a tela de detalhe do paciente.
- PAC-073. O frontend e o backend deverão validar CPF, nascimento, e-mail, telefone e CEP.
- PAC-074. O sistema não deverá permitir anexar documentos pessoais ao cadastro nesta versão da especificação.
- PAC-075. Não deverão existir classificações fixas de paciente como particular, convênio, retorno ou primeira consulta. Essas informações, quando necessárias, deverão pertencer aos processos de atendimento e financeiro.

### 6.14. Entidades previstas

- `patients`
- `patient_phones`
- `patient_emails`
- `patient_addresses`
- `patient_guardians`
- `patient_emergency_contacts`
- `patient_observations`
- `patient_history`
- `patient_merges`

## 7. MOD-05 — Agenda e Agendamentos

Status: Consolidado funcionalmente — v1.0

### 7.1. Objetivo

Gerenciar a disponibilidade dos profissionais, a organização das agendas, os agendamentos, encaixes, atendimentos espontâneos, confirmações, cancelamentos, remarcações, check-in e integração com o atendimento clínico.

### 7.2. Organização das agendas

- AGE-001. O sistema deverá disponibilizar três modos de organização:
  - Agenda por profissional.
  - Agenda por unidade.
  - Agenda consolidada de várias unidades da mesma organização.
- AGE-002. A agenda consolidada não poderá reunir dados de organizações diferentes.
- AGE-003. O usuário poderá alternar entre os modos conforme suas permissões.
- AGE-004. O sistema deverá oferecer visualização diária, semanal e mensal.
- AGE-005. Na visualização diária, deverão ser exibidos horários detalhados.
- AGE-006. Na visualização semanal, deverão ser exibidos os sete dias, organizados por profissional e horário.
- AGE-007. Na visualização mensal, o sistema deverá apresentar a quantidade de agendamentos por dia.
- AGE-008. A seleção de um dia na visualização mensal deverá abrir sua agenda diária.
- AGE-009. O sistema deverá preservar filtros ao alternar entre visualizações e navegar entre períodos, sempre que possível.

### 7.3. Grade visual

- AGE-010. O usuário poderá configurar o início e o fim da janela de horários exibida.
- AGE-011. O usuário poderá escolher intervalos visuais de 15, 30 ou 60 minutos.
- AGE-012. A configuração visual não deverá alterar a duração real dos atendimentos nem a disponibilidade do profissional.
- AGE-013. A agenda deverá utilizar identificação visual para horários disponíveis, confirmados, pendentes, encaixes, bloqueios e conflitos.
- AGE-014. Conflitos e sobreposições deverão permanecer visíveis.
- AGE-015. Nenhum agendamento poderá ser ocultado pela existência de outro no mesmo horário.

### 7.4. Indicadores da agenda

- AGE-016. A agenda deverá apresentar indicadores operacionais.
- AGE-017. Os indicadores deverão contemplar consultas do dia, confirmadas, pendentes, aguardando, em atendimento, concluídas, canceladas e faltas.
- AGE-018. Os indicadores deverão respeitar os filtros ativos e as permissões do usuário.
- AGE-019. A confirmação do agendamento deverá ser independente do status operacional.

### 7.5. Disponibilidade e duração

- AGE-020. A duração padrão será configurada por profissional e unidade.
- AGE-021. A duração padrão não será definida por tipo de consulta nesta versão.
- AGE-022. Ao criar um agendamento, a duração deverá ser preenchida automaticamente com base na configuração vigente.
- AGE-023. Usuários autorizados poderão ajustar a duração de um agendamento específico.
- AGE-024. Alterações na duração padrão não deverão modificar agendamentos já existentes.
- AGE-025. O sistema deverá permitir configurar a grade semanal de cada profissional e unidade.
- AGE-026. A grade deverá aceitar horários diferentes por dia da semana.
- AGE-027. Um mesmo dia poderá possuir vários períodos de atendimento.
- AGE-028. O sistema deverá permitir pausas e dias sem atendimento.
- AGE-029. O sistema deverá permitir exceções, como feriados, férias, afastamentos e indisponibilidades.
- AGE-030. Alterações na grade não deverão modificar agendamentos existentes.
- AGE-031. Antes de salvar alterações na disponibilidade, o sistema deverá identificar conflitos com agendamentos existentes.
- AGE-032. A geração de horários disponíveis deverá considerar grade, unidade, duração, intervalos, agendamentos, bloqueios e exceções.
- AGE-033. A disponibilidade deverá ser revalidada no momento da confirmação do agendamento para evitar dupla reserva.

### 7.6. Intervalo entre atendimentos

- AGE-034. O sistema deverá permitir configurar intervalo entre atendimentos por profissional e unidade.
- AGE-035. O intervalo poderá ser zero.
- AGE-036. O intervalo deverá ser considerado na ocupação da agenda, mas não fará parte da duração clínica do atendimento.
- AGE-037. Alterações no intervalo não deverão modificar agendamentos existentes.

### 7.7. Agendamento normal, encaixe e atendimento espontâneo

- AGE-038. Um agendamento será considerado normal quando ocupar horário disponível conforme a grade.
- AGE-039. Atendimento espontâneo será utilizado quando o paciente chegar sem agendamento e houver disponibilidade para atendimento.
- AGE-040. Encaixe será utilizado quando for necessário inserir um paciente em horário que apresente conflito com agendamento ou bloqueio.
- AGE-041. O sistema deverá disponibilizar uma ação específica denominada "Realizar encaixe".
- AGE-042. O encaixe poderá ocorrer em qualquer horário, inclusive sobrepondo agendamentos ou bloqueios, desde que autorizado.
- AGE-043. A operação de encaixe deverá apresentar os conflitos identificados.
- AGE-044. O usuário deverá confirmar a operação e informar justificativa.
- AGE-045. O sistema deverá verificar a autorização do usuário para realizar ou aprovar o encaixe.
- AGE-046. O sistema deverá permitir múltiplos encaixes simultâneos, sem limite fixo de quantidade.
- AGE-047. Cada encaixe deverá ser autorizado individualmente.
- AGE-048. A inclusão de um encaixe não deverá alterar, cancelar ou excluir agendamentos existentes.
- AGE-049. Todos os agendamentos e encaixes deverão permanecer visíveis.
- AGE-050. A interface deverá identificar visualmente os encaixes.
- AGE-051. Quando vários pacientes ocuparem o mesmo horário, todos deverão ser apresentados sem ocultação.
- AGE-052. O sistema deverá registrar na auditoria o paciente, profissional, unidade, data, horário, duração, conflitos identificados, justificativa, usuário solicitante, autorizador e data/hora da autorização.

### 7.8. Atendimento espontâneo

- AGE-053. A recepção deverá localizar o paciente.
- AGE-054. O usuário deverá selecionar profissional e unidade.
- AGE-055. O sistema deverá verificar a disponibilidade.
- AGE-056. Havendo disponibilidade, deverá ser possível iniciar diretamente o fluxo de atendimento clínico.
- AGE-057. O registro deverá ser identificado como atendimento espontâneo.
- AGE-058. O sistema não deverá criar agendamento retroativo fictício.
- AGE-059. Deverão ser registrados responsável, profissional, unidade, data, horário e histórico da operação.

### 7.9. Criação de agendamentos

- AGE-060. Cada agendamento deverá representar uma consulta individual.
- AGE-061. A recorrência automática ficará fora do escopo inicial.
- AGE-062. O agendamento deverá conter paciente, profissional, unidade, data e horário.
- AGE-063. A duração deverá ser preenchida automaticamente conforme as configurações do profissional e unidade.
- AGE-064. O campo de observação será opcional.
- AGE-065. O sistema deverá validar se o paciente está ativo.
- AGE-066. O sistema deverá validar o vínculo do profissional com a unidade.
- AGE-067. O sistema deverá validar disponibilidade, duração, intervalos e conflitos.
- AGE-068. O backend deverá realizar a validação definitiva antes de confirmar o agendamento.

### 7.10. Antecedência permitida

- AGE-069. A organização poderá configurar antecedência mínima e máxima para agendamentos.
- AGE-070. As unidades poderão possuir configurações próprias, quando permitido pela organização.
- AGE-071. Os valores deverão ser configuráveis.
- AGE-072. Alterações nas regras de antecedência não deverão modificar agendamentos existentes.

### 7.11. Cancelamentos

- AGE-073. A organização poderá configurar regras de cancelamento.
- AGE-074. As unidades poderão personalizar essas regras conforme autorização.
- AGE-075. As regras poderão estabelecer prazo mínimo para cancelamento.
- AGE-076. Cancelamentos fora do prazo poderão exigir autorização específica.
- AGE-077. O motivo do cancelamento deverá ser obrigatório.
- AGE-078. O sistema deverá registrar responsável, data e hora.
- AGE-079. Quando a clínica cancelar um agendamento, o paciente deverá ser notificado conforme as configurações de comunicação.
- AGE-080. O paciente poderá solicitar cancelamento por WhatsApp, respeitando as regras configuradas.
- AGE-081. O cancelamento deverá preservar o histórico do agendamento.

### 7.12. Remarcações

- AGE-082. O sistema deverá permitir remarcação de agendamentos existentes.
- AGE-083. A remarcação poderá alterar data, horário, profissional e unidade, conforme permissões e vínculos.
- AGE-084. A nova disponibilidade deverá ser validada.
- AGE-085. O sistema deverá registrar os dados anteriores e novos.
- AGE-086. O registro deverá identificar autor, data e hora da alteração.
- AGE-087. O paciente deverá ser notificado conforme as regras de comunicação.
- AGE-088. A remarcação deverá operar sobre o agendamento existente, preservando seu histórico, sem criar um novo agendamento desconectado.

### 7.13. Bloqueios de agenda

- AGE-089. O sistema deverá permitir bloqueios por horas, dia inteiro ou vários dias.
- AGE-090. Os bloqueios poderão representar reuniões, compromissos, férias, afastamentos, feriados e outras exceções.
- AGE-091. O bloqueio deverá identificar profissional, unidade, período, motivo e usuário responsável.
- AGE-092. Antes de salvar, o sistema deverá listar agendamentos que conflitam com o bloqueio.
- AGE-093. O bloqueio não deverá cancelar automaticamente agendamentos existentes.
- AGE-094. Um encaixe poderá sobrepor um bloqueio após autorização.
- AGE-095. Alterações e remoções de bloqueios deverão ser auditadas.

### 7.14. Antecipação de consultas

- AGE-096. O sistema não terá lista de espera tradicional nesta versão.
- AGE-097. Quando surgir uma vaga anterior, o sistema poderá sugerir pacientes com consultas futuras que possam antecipar seu atendimento.
- AGE-098. A recepção deverá selecionar manualmente o paciente e oferecer o horário por WhatsApp.
- AGE-099. O sistema não deverá enviar ofertas automaticamente sem decisão humana.
- AGE-100. O aceite do paciente não deverá reservar automaticamente o horário.
- AGE-101. A disponibilidade deverá ser revalidada quando o paciente aceitar.
- AGE-102. Confirmada a antecipação, o agendamento existente deverá ser atualizado e o horário anterior liberado.
- AGE-103. A recusa não deverá cancelar o agendamento original.
- AGE-104. Caso o horário já tenha sido ocupado, o sistema deverá informar a indisponibilidade.
- AGE-105. As sugestões deverão priorizar o mesmo profissional e a mesma unidade.
- AGE-106. Também deverão ser considerados dia da semana, horário igual ou próximo, duração compatível e agendamento futuro ativo.
- AGE-107. Poderão ser sugeridos pacientes de outra unidade ou profissional com prioridade inferior, desde que a transferência seja permitida e o profissional esteja vinculado à unidade de destino.
- AGE-108. O sistema não deverá exigir que o paciente possua preferência de horário previamente cadastrada.
- AGE-109. A faixa aproximada de preferência poderá ser inferida a partir do horário do agendamento original.
- AGE-110. As sugestões deverão ser classificadas em alta, boa ou menor compatibilidade.
- AGE-111. Alta compatibilidade: mesmo profissional, unidade, dia da semana e horário.
- AGE-112. Boa compatibilidade: mesmo dia da semana e horário próximo.
- AGE-113. Menor compatibilidade: outro dia ou horário diferente.
- AGE-114. Dentro de cada grupo, os pacientes deverão ser ordenados pela proximidade da data originalmente agendada.
- AGE-115. A recepção poderá escolher qualquer paciente compatível, independentemente da classificação.

### 7.15. Comunicação por WhatsApp

- AGE-116. O sistema deverá permitir configurar os tipos de mensagens enviados por WhatsApp.
- AGE-117. As configurações poderão ser personalizadas por unidade.
- AGE-118. Os tipos de comunicação deverão incluir novo agendamento, confirmação, lembrete, cancelamento, remarcação e oferta de antecipação.
- AGE-119. A antecedência dos lembretes deverá ser configurável.
- AGE-120. Os modelos de mensagem deverão ser personalizáveis.
- AGE-121. Os templates deverão respeitar as exigências da API oficial do provedor utilizado, inclusive aprovação quando necessária.
- AGE-122. O sistema deverá registrar os estados de envio, incluindo aceito pelo provedor, entregue, lido e falha, conforme informações disponibilizadas pela integração.
- AGE-123. A comunicação deverá respeitar autorizações e preferências do paciente.
- AGE-124. O paciente poderá confirmar ou solicitar cancelamento e remarcação por WhatsApp, conforme as regras configuradas.
- AGE-125. A confirmação poderá ocorrer por resposta ou botão, conforme os recursos da integração.
- AGE-126. A recepção também poderá registrar manualmente a confirmação.
- AGE-127. O prazo de confirmação deverá ser configurável.
- AGE-128. A ausência de resposta não deverá cancelar automaticamente o agendamento.
- AGE-129. A confirmação deverá ser registrada separadamente do status operacional.

### 7.16. Status e confirmação

Os status operacionais serão:

- Agendado.
- Aguardando atendimento.
- Em atendimento.
- Concluído.
- Cancelado.
- Não compareceu.
- Desistiu após chegada.

Os estados de confirmação serão independentes:

- Pendente.
- Confirmado.
- Não confirmado/expirado.

- AGE-130. A confirmação não deverá alterar automaticamente o status operacional.
- AGE-131. O sistema deverá preservar o histórico de mudanças de status.

### 7.17. Chegada e check-in

- AGE-132. A chegada do paciente deverá ser registrada pela recepção.
- AGE-133. A recepção deverá localizar o agendamento e registrar o check-in.
- AGE-134. O sistema deverá registrar data, hora e usuário responsável.
- AGE-135. Após o check-in, o paciente deverá assumir o status "Aguardando atendimento".
- AGE-136. O check-in poderá ser realizado antes ou depois do horário agendado.
- AGE-137. O sistema deverá calcular adiantamento ou atraso em relação ao horário previsto.
- AGE-138. O check-in não deverá iniciar automaticamente o atendimento clínico.
- AGE-139. O horário originalmente agendado deverá ser preservado.

### 7.18. Faltas

- AGE-140. A organização poderá configurar prazo limite para identificação de falta.
- AGE-141. As unidades poderão personalizar esse prazo.
- AGE-142. O sistema deverá identificar agendamentos passados sem check-in ou início de atendimento.
- AGE-143. A recepção ou usuário autorizado poderá registrar a falta.
- AGE-144. O registro deverá identificar autor, data e hora.
- AGE-145. Correções posteriores deverão exigir autorização e auditoria.

### 7.19. Início e término do atendimento

- AGE-146. O profissional deverá iniciar o atendimento por meio de ação específica.
- AGE-147. O sistema deverá registrar data e hora reais do início.
- AGE-148. O registro deverá identificar profissional e agendamento relacionado.
- AGE-149. O status deverá ser atualizado para "Em atendimento".
- AGE-150. A conclusão do prontuário deverá sincronizar o status operacional para "Concluído".
- AGE-151. A sincronização não deverá criar registros duplicados de atendimento.
- AGE-152. Autoria e horários reais deverão ser preservados.
- AGE-153. Registros clínicos assinados não poderão ser alterados por alterações posteriores na agenda.

### 7.20. Atrasos

- AGE-154. O sistema deverá comparar horário agendado, chegada e início efetivo.
- AGE-155. A classificação preliminar do atraso poderá ser automática, mas deverá permitir confirmação humana.
- AGE-156. No início do atendimento, o profissional deverá confirmar ou editar a classificação.
- AGE-157. As classificações deverão incluir atraso do paciente, atraso do profissional, ambos, problema operacional da clínica e outro.
- AGE-158. A opção "Outro" deverá permitir justificativa complementar.
- AGE-159. O sistema deverá registrar profissional responsável, data e hora da avaliação.
- AGE-160. Alterações posteriores deverão exigir autorização e auditoria.
- AGE-161. Se o paciente chegar atrasado e o profissional iniciar o atendimento imediatamente, o atraso do paciente deverá continuar registrado.

### 7.21. Desistência após chegada

- AGE-162. O sistema deverá permitir registrar desistência após o check-in.
- AGE-163. O registro deverá exigir motivo.
- AGE-164. O status "Desistiu após chegada" deverá ser distinto de cancelamento e falta.
- AGE-165. O sistema deverá preservar o registro de check-in e todo o histórico.
- AGE-166. A desistência não deverá criar um atendimento concluído.
- AGE-167. O módulo financeiro poderá tratar eventuais cobranças ou pagamentos relacionados.
- AGE-168. Após a desistência, o horário poderá voltar à disponibilidade se ainda houver tempo útil.
- AGE-169. A disponibilidade deverá ser recalculada considerando duração, intervalos, bloqueios e demais agendamentos.
- AGE-170. A operação não deverá alterar outros agendamentos ou encaixes.
- AGE-171. A liberação deverá ser auditada.

### 7.22. Atendimento em andamento além do horário

- AGE-172. Enquanto o atendimento estiver em andamento, o horário deverá permanecer ocupado.
- AGE-173. O sistema deverá identificar visualmente o estado "Em atendimento".
- AGE-174. O sistema não deverá liberar automaticamente o horário ao ultrapassar a duração prevista.
- AGE-175. Outros agendamentos e encaixes deverão permanecer visíveis.

### 7.23. Receitas e documentos clínicos vinculados à agenda

- AGE-176. Dentro do atendimento, deverá existir opção para emissão de receitas.
- AGE-177. A receita deverá estar vinculada ao paciente e ao atendimento.
- AGE-178. A receita deverá permitir informar medicamentos, dosagem, via, frequência, duração e orientações.
- AGE-179. O profissional deverá poder consultar receitas anteriores conforme suas permissões.
- AGE-180. O sistema deverá permitir pré-visualização, emissão e impressão.
- AGE-181. O histórico deverá identificar profissional e data de emissão.
- AGE-182. Deverão existir duas modalidades: assinatura digital com certificado válido ou documento pronto para impressão, com espaço para assinatura e carimbo manual.
- AGE-183. O sistema deverá distinguir claramente documentos assinados digitalmente daqueles que foram apenas impressos.
- AGE-184. Medicamentos controlados deverão respeitar as exigências específicas aplicáveis, incluindo formato, vias, assinatura e retenção, quando pertinente.
- AGE-185. O sistema deverá disponibilizar catálogo pesquisável de medicamentos.
- AGE-186. O catálogo deverá contemplar princípio ativo, nome comercial, concentração, apresentação, forma farmacêutica, via e fabricante, quando disponível.
- AGE-187. O sistema deverá permitir cadastro manual de medicamento não localizado no catálogo.
- AGE-188. Atualizações do catálogo não deverão alterar receitas já emitidas.
- AGE-189. O sistema deverá permitir emissão de atestados, declarações de comparecimento, solicitações de exames, encaminhamentos e relatórios médicos.
- AGE-190. Os documentos deverão ser gerados em PDF e vinculados ao paciente e ao atendimento.
- AGE-191. Os dados de identificação deverão ser preenchidos automaticamente.
- AGE-192. O conteúdo deverá permitir edição antes da emissão.
- AGE-193. A assinatura poderá ser digital ou manual, conforme a natureza do documento e as exigências legais.
- AGE-194. Documentos emitidos deverão ser preservados.
- AGE-195. Alterações posteriores deverão gerar nova versão ou novo documento, preservando o anterior.
- AGE-196. Os modelos deverão ser personalizáveis por organização e unidade.
- AGE-197. Os modelos poderão conter logotipo, nome ou razão social, CNPJ/CPF, endereço, contatos e informações institucionais.
- AGE-198. O profissional poderá editar o conteúdo específico do documento.
- AGE-199. Alterações nos modelos não deverão modificar documentos anteriormente emitidos.
- AGE-200. O sistema deverá manter versionamento dos modelos.
- AGE-201. O prontuário deverá possuir seção de documentos para receitas, atestados, declarações, solicitações, encaminhamentos e relatórios.
- AGE-202. A seção deverá permitir listagem e filtros por data e tipo.
- AGE-203. Cada documento deverá identificar emissor e atendimento de origem.
- AGE-204. O sistema deverá permitir visualizar e imprimir documentos conforme permissões.

### 7.24. Finalização e reabertura do atendimento

- AGE-205. O atendimento deverá permitir salvamento de informações parciais em rascunho.
- AGE-206. A finalização deverá exigir o preenchimento dos campos clínicos obrigatórios definidos pelo modelo de prontuário.
- AGE-207. O sistema deverá apresentar os campos pendentes antes da finalização.
- AGE-208. A finalização deverá exigir confirmação adicional do profissional.
- AGE-209. O cancelamento da confirmação deverá manter o atendimento aberto.
- AGE-210. O sistema deverá registrar profissional, data e hora da finalização.
- AGE-211. O sistema deverá impedir duplicidade de finalização.
- AGE-212. Registros assinados ou finalizados não poderão ser sobrescritos silenciosamente.
- AGE-213. O sistema deverá permitir reabertura de atendimento concluído por profissional ou usuário com permissão específica.
- AGE-214. A reabertura deverá exigir justificativa.
- AGE-215. O sistema deverá registrar autor, data e hora da reabertura.
- AGE-216. O conteúdo original deverá ser preservado.
- AGE-217. Correções e complementações deverão ser registradas como alterações rastreáveis.
- AGE-218. Documentos assinados não deverão ser alterados automaticamente pela reabertura.
- AGE-219. Após a correção, deverá ser possível realizar nova finalização, mantendo o histórico.

### 7.25. Entidades previstas

- `appointments`
- `appointment_status_history`
- `appointment_confirmations`
- `professional_schedules`
- `schedule_periods`
- `schedule_exceptions`
- `professional_appointment_settings`
- `schedule_blocks`
- `appointment_overlaps`
- `appointment_overlap_authorizations`
- `walk_in_attendances`
- `appointment_checkins`
- `appointment_delay_assessments`
- `appointment_cancellations`
- `appointment_reschedules`
- `appointment_advance_offers`
- `appointment_notifications`
- `notification_templates`
- `clinical_encounters`
- `clinical_documents`
- `clinical_document_versions`
- `prescriptions`
- `prescription_items`
- `medications`
- `medication_catalog_versions`
- `clinical_document_templates`
- `clinical_document_template_versions`

## 8. MOD-06 — Prontuário e Atendimento Clínico

Status: Em especificação — requisitos ainda não consolidados.

### 8.1. Objetivo

Gerenciar o prontuário eletrônico longitudinal dos pacientes e registrar informações clínicas produzidas durante os atendimentos.

### 8.2. Diretrizes já estabelecidas

- Prontuário eletrônico longitudinal.
- Histórico clínico preservado.
- Registro de anamnese.
- Registro de evoluções clínicas.
- Diagnósticos e condições de saúde.
- Alergias.
- Medicamentos.
- Exames.
- Documentos clínicos.
- Controle específico de acesso clínico.
- Auditoria e integridade dos registros.
- Assinatura digital.
- Integração com agenda e atendimento.
- Consideração dos requisitos NGS2 e futura avaliação SBIS.

### 8.3. Estrutura preliminar em avaliação

A estrutura abaixo foi proposta para discussão, mas ainda não foi aprovada:

- Resumo clínico.
- Histórico de atendimentos.
- Anamnese.
- Problemas e condições de saúde.
- Medicamentos.
- Alergias.
- Exames.
- Documentos.
- Histórico de alterações.

Decisão pendente: definir se o prontuário será longitudinal e compartilhado entre todas as unidades de uma mesma organização, sem compartilhamento entre organizações e sempre respeitando permissões.

## 9. MOD-07 — Financeiro

Status: Não especificado.

Temas preliminares a avaliar:

- Contas a pagar e receber.
- Recebimentos de consultas.
- Cobranças e pagamentos.
- Fluxo de caixa.
- Receitas e despesas.
- Repasses profissionais.
- Convênios e operadoras.
- Notas fiscais e recibos.
- Conciliação bancária.
- Centros de custo.
- Fechamento de caixa.
- Relatórios financeiros.
- Integração com agendamentos e atendimentos.
- Regras de cancelamento, desistência e faltas com possíveis cobranças.

Esses itens são possibilidades de escopo, não requisitos aprovados.

## 10. MOD-08 — Relatórios e Indicadores

Status: Não especificado.

Temas preliminares a avaliar:

- Indicadores de atendimentos.
- Indicadores de agendamentos.
- Cancelamentos e faltas.
- Ocupação das agendas.
- Desempenho por profissional.
- Desempenho por unidade.
- Indicadores financeiros.
- Crescimento da base de pacientes.
- Retorno de pacientes.
- Comparativos por períodos.
- Dashboards administrativos.
- Exportação de dados e relatórios.

Esses itens são possibilidades de escopo, não requisitos aprovados.

## 11. Mapa de situação dos módulos

| Módulo | Descrição | Situação |
|---|---|---|
| MOD-01 | Plataforma SaaS e Organizações | Consolidado funcionalmente v1.0 |
| MOD-02 | Usuários e Permissões | Consolidado funcionalmente v1.0 |
| MOD-03 | Profissionais | Consolidado funcionalmente v1.0 |
| MOD-04 | Pacientes | Consolidado funcionalmente v1.0 |
| MOD-05 | Agenda e Agendamentos | Consolidado funcionalmente v1.0 |
| MOD-06 | Prontuário e Atendimento Clínico | Em especificação |
| MOD-07 | Financeiro | Pendente |
| MOD-08 | Relatórios e Indicadores | Pendente |

## 12. Pendências e decisões futuras

Antes de considerar a especificação funcional integralmente concluída, ainda será necessário:

- Definir se o cadastro profissional aceitará apenas médicos ou outras profissões da saúde.
- Aprovar o modelo de compartilhamento longitudinal do prontuário entre unidades.
- Definir detalhadamente os campos, fluxos e regras do MOD-06.
- Especificar integralmente o MOD-07 — Financeiro.
- Especificar integralmente o MOD-08 — Relatórios e Indicadores.
- Detalhar os requisitos de assinatura digital, certificados e documentos conforme cada tipo de documento.
- Definir integrações externas, provedores e regras operacionais de WhatsApp e pagamentos.
- Definir requisitos não funcionais mensuráveis, incluindo desempenho, disponibilidade, backup, recuperação de desastres e monitoramento.

Observação de controle: este documento registra as decisões funcionais consolidadas até o momento. Os itens dos módulos MOD-06, MOD-07 e MOD-08 que aparecem como propostas ou temas preliminares não devem ser tratados como requisitos aprovados até que sejam discutidos e confirmados.
