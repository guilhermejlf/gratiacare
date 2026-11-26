# GRATIACARE — Documento de Requisitos Funcionais e Técnicos

Versão: 1.1
Status: Consolidação atualizada
Abrangência: Plataforma SaaS multiprofissional para gestão de organizações de saúde.

## Controle de versão

| Versão | Alteração |
|---|---|
| 1.0 | Consolidação dos módulos MOD-01 a MOD-05 e diretrizes iniciais do MOD-06 |
| 1.1 | Definição da abrangência multiprofissional e do modelo híbrido de prontuário |

## 1. VISÃO GERAL DO SISTEMA

### 1.1. Objetivo

O GratiaCare será uma plataforma SaaS para gestão integrada de clínicas, consultórios, centros de saúde e organizações multidisciplinares.
O sistema deverá atender profissionais de todas as profissões da saúde, oferecendo funcionalidades administrativas, operacionais, financeiras e clínicas.
A plataforma deverá permitir que organizações de diferentes portes gerenciem seus profissionais, pacientes, unidades, agendas, atendimentos, prontuários, documentos e operações financeiras.

### 1.2. Abrangência multiprofissional

O GratiaCare deverá atender todas as profissões da saúde, respeitando as competências legais, regulamentações e atribuições de cada categoria.

Entre as categorias contempladas estão:

- Medicina.
- Odontologia.
- Psicologia.
- Fisioterapia.
- Terapia ocupacional.
- Fonoaudiologia.
- Nutrição.
- Enfermagem.
- Farmácia.
- Biomedicina.
- Educação física, quando aplicável à atuação em saúde.
- Outras profissões e categorias regulamentadas da área da saúde.

A lista não será limitativa.
A arquitetura deverá permitir a inclusão de novas profissões sem exigir reconstrução dos módulos principais.

### 1.3. Princípio arquitetural

A plataforma deverá utilizar uma estrutura comum para as funcionalidades administrativas e operacionais, permitindo especializações conforme a profissão.
Não deverá existir um sistema independente para cada categoria profissional.

A estrutura deverá separar:

- Profissão.
- Formação e habilitação.
- Conselho profissional.
- Registro profissional.
- Especialidade.
- Área de atuação.
- Serviço prestado.
- Função organizacional.
- Perfil de acesso.
- Modelo de prontuário.

A profissão do usuário não determinará automaticamente suas permissões.

### 1.4. Arquitetura tecnológica planejada

| Camada | Tecnologia |
|---|---|
| Frontend | Vue 3 |
| Componentes visuais | PrimeVue |
| Gerenciamento de estado | Pinia |
| Validação | Vuelidate |
| Backend | Python / Django REST Framework |
| Banco de dados | PostgreSQL |
| Tarefas assíncronas | Celery |
| Cache e mensageria | Redis |
| Comunicação | API REST |
| Documentos | Armazenamento privado |
| Integrações | APIs externas |

A arquitetura inicial será baseada em monólito modular, com separação lógica dos módulos e possibilidade de evolução futura.

## 2. REQUISITOS TRANSVERSAIS

### 2.1. Multi-tenancy e isolamento

- RT-001. O sistema deverá permitir o cadastro de múltiplas organizações.
- RT-002. Cada organização deverá possuir seus próprios dados administrativos, operacionais e clínicos.
- RT-003. O acesso aos dados deverá respeitar o contexto da organização selecionada pelo usuário.
- RT-004. Nenhuma organização poderá acessar dados de outra organização sem funcionalidade específica e expressamente autorizada.
- RT-005. Uma organização poderá possuir várias unidades.
- RT-006. Os dados compartilhados entre unidades deverão respeitar as regras específicas de cada módulo.
- RT-007. O usuário poderá alternar entre organizações e unidades às quais possui vínculo e autorização.
- RT-008. A agenda consolidada poderá reunir unidades da mesma organização, mas nunca organizações diferentes.

### 2.2. Arquitetura multiprofissional

- RT-009. A plataforma deverá atender profissionais de todas as profissões da saúde.
- RT-010. A inclusão de novas categorias profissionais deverá ser possível sem alterações estruturais frequentes no sistema.
- RT-011. As funcionalidades comuns deverão ser compartilhadas entre as categorias profissionais.
- RT-012. As funcionalidades específicas deverão considerar profissão, especialidade, habilitação, serviço e regulamentação aplicável.
- RT-013. Uma organização poderá possuir profissionais de diferentes categorias.
- RT-014. O sistema deverá permitir organizações multidisciplinares e organizações especializadas em uma única categoria.
- RT-015. A arquitetura deverá permitir lançamento comercial gradual por categorias, sem restringir a abrangência técnica da plataforma.
- RT-016. O sistema não deverá pressupor que todas as profissões utilizam os mesmos documentos, procedimentos, campos clínicos ou modelos de atendimento.

### 2.3. Segurança e permissões

- RT-017. Todas as permissões deverão ser verificadas no backend.
- RT-018. O frontend poderá ocultar ou desabilitar funcionalidades sem autorização, mas não substituirá a validação no servidor.
- RT-019. O sistema deverá controlar permissões por organização, unidade, módulo e operação.
- RT-020. O acesso a informações clínicas deverá exigir autorização específica.
- RT-021. A profissão do usuário não deverá determinar automaticamente suas permissões.
- RT-022. O perfil organizacional e a categoria profissional deverão ser informações independentes.
- RT-023. A desativação de um usuário não deverá apagar registros históricos associados a ele.
- RT-024. A remoção de um vínculo organizacional não deverá remover os demais vínculos do usuário.
- RT-025. O sistema deverá manter histórico de sessões e acessos relevantes.

### 2.4. Auditoria e rastreabilidade

- RT-026. Operações relevantes deverão registrar usuário responsável, data e hora.
- RT-027. Alterações em registros importantes deverão preservar valores anteriores e posteriores.
- RT-028. Cancelamentos, exclusões lógicas, reativações, unificações e correções deverão ser auditáveis.
- RT-029. Registros clínicos finalizados ou assinados não poderão ser sobrescritos silenciosamente.
- RT-030. Correções clínicas deverão preservar o registro original e identificar a complementação ou retificação.
- RT-031. A autoria histórica deverá ser preservada mesmo quando um usuário for desativado ou deixar a organização.

### 2.5. LGPD e proteção de dados

- RT-032. O sistema deverá implementar controles compatíveis com a LGPD.
- RT-033. O acesso a dados pessoais e sensíveis deverá observar finalidade, necessidade e autorização.
- RT-034. Documentos clínicos deverão ser armazenados em ambiente privado.
- RT-035. Links de acesso a documentos deverão possuir controles de autorização.
- RT-036. O sistema deverá manter rastreabilidade de consultas e alterações de informações sensíveis.
- RT-037. A exclusão de dados deverá considerar obrigações legais, regulatórias e a preservação de documentos clínicos.

### 2.6. Interoperabilidade e conformidade

- RT-038. Os módulos deverão compartilhar informações por meio de serviços e entidades bem definidos, evitando duplicação indevida.
- RT-039. O sistema deverá permitir integração com serviços externos por APIs.
- RT-040. A arquitetura deverá considerar segurança, integridade, disponibilidade e rastreabilidade aplicáveis a sistemas de registro eletrônico em saúde.
- RT-041. O projeto deverá considerar requisitos da NGS2 e futura avaliação de conformidade SBIS.
- RT-042. A implementação desses requisitos não deverá ser apresentada como certificação automática.
- RT-043. Documentos e funcionalidades clínicas deverão respeitar as exigências aplicáveis a cada profissão.

## 3. MOD-01 — PLATAFORMA SAAS E ORGANIZAÇÕES

Status: Consolidado funcionalmente — v1.0

### 3.1. Objetivo

Gerenciar organizações contratantes, unidades, planos, assinaturas, pagamentos e limites de utilização da plataforma.

### 3.2. Organizações

- ORG-001. O sistema deverá permitir o cadastro de organizações.
- ORG-002. O cadastro poderá ser realizado publicamente ou por administrador da plataforma.
- ORG-003. A organização deverá possuir identificação conforme sua natureza contratual, utilizando CPF para profissional autônomo ou CNPJ quando aplicável.
- ORG-004. O primeiro cadastro deverá criar a primeira unidade da organização.
- ORG-005. O cadastro deverá identificar o responsável inicial pela organização.
- ORG-006. O responsável deverá receber convite para acessar a plataforma.
- ORG-007. O responsável deverá validar sua identidade antes de receber acesso administrativo.
- ORG-008. A organização poderá cadastrar unidades adicionais.
- ORG-009. As unidades poderão operar de forma centralizada ou independente, conforme a modalidade escolhida.
- ORG-010. O sistema deverá permitir escolha entre estrutura de contas centralizada ou contas independentes.
- ORG-011. Na estrutura centralizada, a administração e os vínculos serão gerenciados pela organização, respeitando permissões por unidade.
- ORG-012. Na estrutura independente, as unidades poderão possuir administração e credenciais próprias, conforme regras contratuais e de acesso.
- ORG-013. Os dados compartilhados entre unidades deverão respeitar as regras específicas de cada módulo.

### 3.3. Planos e contratação

- ORG-014. O sistema deverá possuir planos comerciais configuráveis.
- ORG-015. O modelo comercial será híbrido: mensalidade por organização, com uma unidade incluída e cobrança adicional por unidade extra.
- ORG-016. Os planos poderão estabelecer limites de profissionais e usuários.
- ORG-017. Os planos deverão possuir recursos e funcionalidades configuráveis.
- ORG-018. A habilitação de funcionalidades deverá ser controlada por configurações de recursos, evitando regras comerciais fixas no código.
- ORG-019. O sistema deverá permitir período de teste gratuito com duração configurável.
- ORG-020. As condições de ativação da assinatura deverão ser configuráveis.
- ORG-021. A contratação deverá permitir integração com gateway de pagamento.
- ORG-022. A ativação poderá ocorrer automaticamente após confirmação das condições comerciais e de pagamento.
- ORG-023. O sistema deverá manter histórico de alterações de plano, assinatura e cobrança.

### 3.4. Pagamentos e assinatura

- ORG-024. O sistema deverá registrar pagamentos relacionados às assinaturas.
- ORG-025. O sistema deverá receber notificações do gateway por webhooks autenticados.
- ORG-026. As notificações deverão ser validadas para evitar processamento indevido ou duplicado.
- ORG-027. O sistema deverá manter histórico dos eventos recebidos do gateway.
- ORG-028. O sistema deverá controlar o estado da assinatura e suas alterações.
- ORG-029. Suspensão ou cancelamento da assinatura não poderá provocar exclusão automática de dados clínicos.
- ORG-030. As regras de restrição de acesso após inadimplência, suspensão ou cancelamento deverão ser configuráveis, preservando integridade e disponibilidade dos dados conforme obrigações aplicáveis.

### 3.5. Limites de utilização

- ORG-031. O sistema deverá acompanhar a utilização dos recursos contratados.
- ORG-032. Deverá ser possível controlar limites de unidades, profissionais, usuários e demais recursos definidos no plano.
- ORG-033. O sistema deverá impedir ou alertar sobre novas inclusões que ultrapassem os limites, conforme política comercial.
- ORG-034. A administração da plataforma deverá conseguir alterar planos, recursos e limites sem alteração do código da aplicação.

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

## 4. MOD-02 — USUÁRIOS E PERMISSÕES

Status: Consolidado funcionalmente — v1.0

### 4.1. Objetivo

Gerenciar contas de acesso, vínculos com organizações e unidades, perfis, permissões e histórico de utilização.

### 4.2. Cadastro e vínculo

- USR-001. O sistema deverá permitir cadastro de usuários por meio de usuários autorizados e processos administrativos.
- USR-002. Um usuário poderá possuir vínculos com várias organizações.
- USR-003. Cada vínculo deverá possuir permissões e configurações próprias.
- USR-004. O usuário deverá conseguir alternar entre as organizações às quais possui acesso.
- USR-005. O usuário deverá conseguir alternar entre unidades quando possuir autorização.
- USR-006. A existência de uma conta não deverá significar automaticamente a existência de cadastro profissional.
- USR-007. Um profissional poderá estar cadastrado sem possuir login.
- USR-008. Um profissional poderá possuir conta de usuário, desde que exista o vínculo correspondente.
- USR-009. A remoção de um vínculo não poderá excluir o acesso a outras organizações.
- USR-010. A desativação deverá preservar histórico de autoria e operações.

### 4.3. Perfis predefinidos

O sistema deverá disponibilizar inicialmente:

- Proprietário.
- Administrador.
- Médico.
- Recepcionista.
- Financeiro.
- Administrador SaaS.

- USR-011. Os perfis predefinidos funcionarão como modelos iniciais de permissões.
- USR-012. O administrador poderá criar perfis personalizados.
- USR-013. As permissões de cada perfil deverão ser configuráveis.
- USR-014. O sistema deverá permitir permissões individuais adicionais ou restritivas.

### 4.4. Permissões

- USR-015. As permissões deverão considerar organização, unidade, módulo e operação.
- USR-016. As operações poderão incluir visualizar, cadastrar, editar, cancelar, receber, estornar, fechar caixa e exportar.
- USR-017. O acesso ao prontuário deverá exigir permissão clínica específica.
- USR-018. Um usuário da recepção poderá receber permissões financeiras limitadas.
- USR-019. O acesso à recepção não deverá conceder automaticamente acesso integral ao financeiro.
- USR-020. Perfis personalizados não poderão contornar restrições obrigatórias de segurança.
- USR-021. A autorização deverá ser verificada no backend.
- USR-022. Alterações de permissões não deverão modificar os registros históricos de operações anteriores.

### 4.5. Multiprofissionalidade

- USR-023. A profissão do usuário não deverá determinar automaticamente suas permissões.
- USR-024. O perfil de acesso e a categoria profissional deverão ser informações independentes.
- USR-025. O sistema deverá permitir que profissionais da mesma categoria possuam permissões diferentes.
- USR-026. Um profissional poderá exercer funções administrativas, clínicas ou ambas, conforme autorização.
- USR-027. A habilitação profissional não deverá conceder acesso irrestrito aos registros clínicos da organização.

### 4.6. Sessões e acessos

- USR-028. O sistema deverá gerenciar sessões de usuários.
- USR-029. Deverá manter registros de acessos relevantes.
- USR-030. O sistema deverá permitir desativação de usuários.
- USR-031. A desativação deverá impedir novos acessos conforme as regras de autenticação, sem apagar a autoria de registros anteriores.

### 4.7. Entidades previstas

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

## 5. MOD-03 — PROFISSIONAIS

Status: Consolidado funcionalmente — v1.1, com abrangência multiprofissional.

### 5.1. Objetivo

Gerenciar profissionais de todas as categorias da saúde, suas formações, registros profissionais, especialidades, vínculos organizacionais, serviços e configurações de atendimento.

### 5.2. Cadastro profissional

- PRO-001. O sistema deverá permitir cadastro de profissionais de todas as profissões da saúde.
- PRO-002. O cadastro deverá ser realizado por administrador ou usuário autorizado.
- PRO-003. O profissional não deverá criar automaticamente seu próprio vínculo com uma organização.
- PRO-004. Ao cadastrar um profissional, a organização poderá localizar um cadastro profissional já existente ou criar um novo.
- PRO-005. O cadastro global deverá compartilhar apenas dados básicos de identificação e registros profissionais permitidos.
- PRO-006. Dados administrativos, contratuais, financeiros e configurações de atendimento deverão permanecer vinculados à organização correspondente.
- PRO-007. O cadastro profissional deverá ser independente do cadastro de usuário do sistema.
- PRO-008. O cadastro de um profissional não deverá conceder acesso automático a prontuários ou informações de outras organizações.

### 5.3. Profissões e formações

- PRO-009. O sistema deverá manter catálogo de profissões da saúde.
- PRO-010. O catálogo deverá permitir inclusão e atualização de categorias.
- PRO-011. O cadastro deverá identificar a profissão principal.
- PRO-012. O profissional poderá possuir mais de uma formação ou habilitação.
- PRO-013. O profissional poderá possuir mais de um registro profissional.
- PRO-014. As informações obrigatórias deverão variar conforme profissão e exigências aplicáveis.
- PRO-015. O sistema não deverá pressupor que todas as profissões possuem conselho profissional ou registro da mesma natureza.

### 5.4. Conselhos e registros profissionais

- PRO-016. O sistema deverá permitir registrar conselho profissional, quando aplicável.
- PRO-017. O registro deverá contemplar número, UF, categoria e tipo de registro, conforme aplicável.
- PRO-018. Deverá ser possível registrar mais de um conselho ou jurisdição.
- PRO-019. O sistema deverá permitir armazenar situação do registro quando essa informação estiver disponível e puder ser validada.
- PRO-020. A plataforma deverá permitir atualização dos catálogos de conselhos e registros sem alteração estrutural frequente.

### 5.5. Especialidades e áreas de atuação

- PRO-021. Um profissional poderá possuir várias especialidades.
- PRO-022. O sistema deverá permitir indicar especialidade principal quando aplicável.
- PRO-023. O profissional poderá possuir várias áreas de atuação.
- PRO-024. A classificação deverá respeitar a natureza e as regras da categoria profissional.

### 5.6. Vínculos organizacionais

- PRO-025. Um profissional poderá atuar em várias organizações.
- PRO-026. Um profissional poderá atuar em várias unidades da mesma organização.
- PRO-027. Cada vínculo deverá possuir configurações independentes.
- PRO-028. O sistema deverá permitir configurar dados específicos por organização e unidade.
- PRO-029. A inativação ou encerramento de um vínculo deverá preservar o histórico de atuação.
- PRO-030. O encerramento de um vínculo não deverá excluir o cadastro global do profissional.
- PRO-031. A disponibilidade na agenda deverá considerar vínculos ativos e configurações da unidade.

### 5.7. Serviços profissionais

- PRO-032. O sistema deverá permitir cadastrar serviços prestados por cada profissional.
- PRO-033. Os serviços poderão incluir consultas, sessões, avaliações, procedimentos, terapias e outras modalidades.
- PRO-034. Cada serviço poderá possuir descrição, categoria, duração padrão, valor de referência e configurações específicas.
- PRO-035. Os serviços deverão respeitar competências e habilitações do profissional.
- PRO-036. A organização poderá configurar os serviços disponíveis em cada unidade.
- PRO-037. A mesma categoria profissional poderá oferecer serviços diferentes conforme especialidade e habilitação.
- PRO-038. Os serviços deverão ser configuráveis sem limitar a plataforma a uma única profissão.

### 5.8. Configurações profissionais

- PRO-039. O sistema deverá permitir configurar remuneração ou condições de repasse, quando aplicável.
- PRO-040. O sistema deverá permitir configurar disponibilidade e horários de atendimento.
- PRO-041. O sistema deverá permitir configurar duração padrão dos atendimentos por profissional, unidade e serviço.
- PRO-042. As configurações deverão ser independentes por organização e unidade, quando aplicável.

### 5.9. Entidades previstas

- `professional_registry`
- `professional_credentials`
- `healthcare_professions`
- `professional_councils`
- `specialties`
- `practice_areas`
- `professional_specialties`
- `professional_organizations`
- `professional_units`
- `professional_settings`
- `professional_services`
- `professional_compensation`
- `professional_availability`

## 6. MOD-04 — PACIENTES

Status: Consolidado funcionalmente — v1.1.

### 6.1. Objetivo

Gerenciar dados cadastrais, contatos, endereços, responsáveis, contatos de emergência e histórico administrativo, integrando essas informações aos módulos de agenda, atendimento e financeiro.

### 6.2. Abrangência do cadastro

- PAC-001. O cadastro será independente por organização.
- PAC-002. A mesma pessoa poderá possuir cadastros separados em organizações diferentes.
- PAC-003. Dentro de uma organização, o cadastro será único e compartilhado entre suas unidades.
- PAC-004. O cadastro deverá aceitar pacientes de qualquer idade, inclusive recém-nascidos.
- PAC-005. O CPF será obrigatório para todos os pacientes, independentemente da idade.
- PAC-006. O sistema deverá validar o CPF e impedir duplicidade dentro da organização.
- PAC-007. Quando o CPF já estiver cadastrado, o sistema deverá impedir novo cadastro e apresentar o paciente existente.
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

- PAC-012. O paciente poderá possuir vários telefones.
- PAC-013. Cada telefone poderá ser identificado como WhatsApp.
- PAC-014. O sistema deverá permitir vários e-mails.
- PAC-015. Não haverá indicação de contato preferencial para ligações ou e-mails nesta versão.
- PAC-016. O sistema deverá validar telefone, DDD e formato dos e-mails.

### 6.5. Endereço

- PAC-017. O paciente poderá possuir um endereço principal por vez.
- PAC-018. A alteração do endereço deverá preservar histórico anterior.
- PAC-019. O endereço deverá conter CEP, UF, município, bairro, logradouro e número.
- PAC-020. O complemento será opcional.
- PAC-021. O preenchimento do CEP deverá permitir consulta automática dos dados disponíveis.
- PAC-022. Os dados retornados poderão ser editados antes de salvar.

### 6.6. Responsáveis e contatos de emergência

- PAC-023. O paciente poderá possuir vários responsáveis legais.
- PAC-024. O paciente poderá possuir vários contatos de emergência.
- PAC-025. Responsável legal e contato de emergência serão conceitos distintos.
- PAC-026. Uma mesma pessoa poderá exercer ambas as funções.
- PAC-027. O responsável poderá ser outro paciente cadastrado ou pessoa externa.
- PAC-028. O sistema deverá preservar os vínculos históricos.

### 6.7. Observações

- PAC-029. O cadastro poderá conter observações administrativas opcionais.
- PAC-030. Essas observações não deverão substituir o prontuário ou registros clínicos.
- PAC-031. O acesso deverá respeitar permissões aplicáveis.

### 6.8. Situação do paciente

Situações:

- Ativo.
- Inativo.
- Falecido.

- PAC-032. Pacientes ativos poderão ser utilizados normalmente.
- PAC-033. Pacientes inativos não poderão receber novos agendamentos.
- PAC-034. Ao inativar paciente com agendamentos futuros, o sistema deverá apresentar alerta.
- PAC-035. A inativação não deverá cancelar automaticamente agendamentos existentes.
- PAC-036. Usuários autorizados poderão reativar pacientes inativos.
- PAC-037. Pacientes falecidos não poderão ser reativados pela recepção.
- PAC-038. A correção da situação de falecimento deverá exigir administrador autorizado, justificativa e auditoria.

### 6.9. Exclusão

- PAC-039. A exclusão definitiva somente poderá ocorrer quando não houver registros ou operações vinculados além do cadastro.
- PAC-040. Agendamentos, inclusive cancelados, atendimentos, prontuários, pagamentos, receitas, documentos clínicos ou comunicações deverão impedir a exclusão definitiva.
- PAC-041. O backend deverá verificar as dependências antes de permitir a exclusão.
- PAC-042. A operação deverá ser registrada em auditoria.
- PAC-043. A preservação de registros clínicos e obrigações legais deverá prevalecer sobre a exclusão administrativa.

### 6.10. Unificação

- PAC-044. O sistema deverá permitir unificação de pacientes duplicados por usuários autorizados.
- PAC-045. O usuário deverá selecionar o cadastro principal.
- PAC-046. O processo deverá permitir conciliação dos dados cadastrais.
- PAC-047. Vínculos e históricos deverão ser transferidos ao cadastro principal, preservando unidade, autoria e origem.
- PAC-048. O CPF principal deverá ser válido.
- PAC-049. O cadastro secundário não deverá permanecer ativo como paciente independente.
- PAC-050. A operação deverá exigir justificativa e gerar auditoria.
- PAC-051. A correção deverá ser restrita a administradores autorizados.
- PAC-052. O sistema deverá preservar informações suficientes para recuperação quando tecnicamente possível.
- PAC-053. Não deverá existir ação simples de desfazer unificação para usuários comuns.

### 6.11. Busca e listagem

- PAC-054. Busca única por CPF ou nome completo/social.
- PAC-055. Busca parcial por nome.
- PAC-056. Busca por CPF com ou sem pontuação.
- PAC-057. A listagem deverá apresentar nome, CPF, nascimento, telefone e situação.
- PAC-058. A listagem deverá possuir filtro por situação.
- PAC-059. Deverá permitir paginação e ordenação.
- PAC-060. As ações deverão respeitar permissões.

### 6.12. Detalhe e histórico

- PAC-061. A tela de detalhe deverá reunir informações em visão integrada.
- PAC-062. A estrutura deverá contemplar resumo, cadastro, consultas, agenda, profissionais e financeiro.
- PAC-063. Informações de agenda, consultas e financeiro deverão ser obtidas dos respectivos módulos.
- PAC-064. A exibição deverá respeitar permissões específicas.
- PAC-065. O prontuário deverá exigir autorização clínica própria.
- PAC-066. A tela deverá disponibilizar visualizar, editar e consultar histórico.
- PAC-067. Ações adicionais, como inativar, reativar, excluir e unificar, deverão aparecer conforme autorização.
- PAC-068. O histórico de alterações será acessado por ação na listagem, não como aba obrigatória no detalhe.
- PAC-069. O histórico será somente leitura e apresentará data/hora, usuário, campo, valor anterior, valor novo e operação.

### 6.13. Formulário e validações

- PAC-070. O cadastro será iniciado pelo botão "Novo paciente".
- PAC-071. O formulário deverá ser dividido em seções.
- PAC-072. Após salvar, o sistema deverá abrir o detalhe do paciente.
- PAC-073. Frontend e backend deverão validar CPF, nascimento, e-mail, telefone e CEP.
- PAC-074. O cadastro não deverá permitir anexar documentos pessoais nesta versão.
- PAC-075. Não deverão existir classificações fixas de paciente como particular, convênio, retorno ou primeira consulta.

### 6.14. Integração multiprofissional

- PAC-076. O cadastro do paciente deverá ser compartilhado entre diferentes categorias profissionais da mesma organização, conforme o modelo de compartilhamento aprovado.
- PAC-077. A estrutura cadastral deverá permitir integração com atendimentos de diferentes naturezas.
- PAC-078. A visão integrada deverá apresentar informações provenientes dos módulos de origem, respeitando permissões específicas de cada categoria e profissional.

### 6.15. Entidades previstas

- `patients`
- `patient_phones`
- `patient_emails`
- `patient_addresses`
- `patient_guardians`
- `patient_emergency_contacts`
- `patient_observations`
- `patient_history`
- `patient_merges`

## 7. MOD-05 — AGENDA E AGENDAMENTOS

Status: Consolidado funcionalmente — v1.1, com abrangência multiprofissional.

### 7.1. Objetivo

Gerenciar disponibilidade profissional, agendas, serviços, agendamentos, encaixes, atendimentos espontâneos, confirmações, cancelamentos, remarcações, check-in e integração com atendimento clínico.

### 7.2. Organização das agendas

- AGE-001. O sistema deverá disponibilizar três modos: agenda por profissional, por unidade e consolidada de várias unidades da mesma organização.
- AGE-002. A agenda consolidada não poderá reunir organizações diferentes.
- AGE-003. O usuário poderá alternar entre modos conforme permissões.
- AGE-004. O sistema deverá oferecer visualização diária, semanal e mensal.
- AGE-005. A visualização diária apresentará horários detalhados.
- AGE-006. A visualização semanal apresentará sete dias organizados por profissional e horário.
- AGE-007. A visualização mensal apresentará quantidade de agendamentos por dia.
- AGE-008. A seleção de um dia na visualização mensal deverá abrir a agenda diária.
- AGE-009. Filtros deverão ser preservados ao alternar visualizações e navegar entre períodos, sempre que possível.

### 7.3. Grade visual

- AGE-010. O usuário poderá configurar início e fim da janela exibida.
- AGE-011. O usuário poderá escolher intervalos visuais de 15, 30 ou 60 minutos.
- AGE-012. A configuração visual não alterará duração real ou disponibilidade.
- AGE-013. A agenda deverá identificar visualmente disponíveis, confirmados, pendentes, encaixes, bloqueios e conflitos.
- AGE-014. Conflitos e sobreposições deverão permanecer visíveis.
- AGE-015. Nenhum agendamento poderá ser ocultado pela existência de outro no mesmo horário.

### 7.4. Indicadores

- AGE-016. A agenda deverá apresentar indicadores operacionais.
- AGE-017. Os indicadores contemplarão consultas ou atendimentos do dia, confirmados, pendentes, aguardando, em atendimento, concluídos, cancelados e faltas.
- AGE-018. Os indicadores deverão respeitar filtros e permissões.
- AGE-019. A confirmação deverá ser independente do status operacional.

### 7.5. Disponibilidade e duração

- AGE-020. A disponibilidade será configurada por profissional e unidade.
- AGE-021. A duração padrão deverá considerar profissional, unidade e serviço.
- AGE-022. A duração será preenchida automaticamente conforme a configuração vigente.
- AGE-023. Usuários autorizados poderão ajustar a duração de um agendamento específico.
- AGE-024. Alterações na duração padrão não modificarão agendamentos existentes.
- AGE-025. O sistema permitirá grade semanal por profissional e unidade.
- AGE-026. A grade poderá possuir horários diferentes por dia.
- AGE-027. Um dia poderá possuir vários períodos de atendimento.
- AGE-028. O sistema permitirá pausas e dias sem atendimento.
- AGE-029. O sistema permitirá exceções, como feriados, férias, afastamentos e indisponibilidades.
- AGE-030. Alterações na grade não modificarão agendamentos existentes.
- AGE-031. Antes de salvar alterações, o sistema identificará conflitos com agendamentos existentes.
- AGE-032. A geração de horários disponíveis considerará grade, unidade, profissional, serviço, duração, intervalos, agendamentos, bloqueios e exceções.
- AGE-033. A disponibilidade será revalidada no momento da confirmação para evitar dupla reserva.

### 7.6. Intervalos e ocupação

- AGE-034. O sistema permitirá configurar intervalos entre atendimentos por profissional e unidade.
- AGE-035. O intervalo poderá ser zero.
- AGE-036. O intervalo será considerado na ocupação, mas não fará parte da duração clínica.
- AGE-037. Alterações não modificarão agendamentos existentes.
- AGE-038. O sistema deverá permitir configurações adicionais de preparação e ocupação conforme a natureza do serviço.

### 7.7. Tipos de atendimento na agenda

- AGE-039. Um agendamento será normal quando ocupar horário disponível.
- AGE-040. Atendimento espontâneo será utilizado quando o paciente chegar sem agendamento e houver disponibilidade.
- AGE-041. Encaixe será utilizado quando for necessário inserir paciente em horário com conflito.
- AGE-042. O sistema disponibilizará ação específica "Realizar encaixe".
- AGE-043. O encaixe poderá ocorrer em qualquer horário, inclusive sobrepondo agendamentos ou bloqueios, desde que autorizado.
- AGE-044. A operação deverá apresentar conflitos identificados.
- AGE-045. O usuário deverá confirmar e informar justificativa.
- AGE-046. O sistema verificará autorização para realizar ou aprovar o encaixe.
- AGE-047. O sistema permitirá múltiplos encaixes simultâneos, sem limite fixo.
- AGE-048. Cada encaixe deverá ser autorizado individualmente.
- AGE-049. A inclusão de encaixe não alterará, cancelará ou excluirá agendamentos existentes.
- AGE-050. Todos os agendamentos e encaixes permanecerão visíveis.
- AGE-051. A interface deverá identificar visualmente os encaixes.
- AGE-052. Vários pacientes no mesmo horário deverão ser apresentados sem ocultação.
- AGE-053. A auditoria deverá registrar paciente, profissional, unidade, data, horário, duração, conflitos, justificativa, solicitante, autorizador e data/hora da autorização.

### 7.8. Atendimento espontâneo

- AGE-054. A recepção deverá localizar o paciente.
- AGE-055. O usuário selecionará profissional e unidade.
- AGE-056. O sistema verificará disponibilidade.
- AGE-057. Havendo disponibilidade, será possível iniciar diretamente o fluxo clínico.
- AGE-058. O registro será identificado como atendimento espontâneo.
- AGE-059. O sistema não criará agendamento retroativo fictício.
- AGE-060. Serão registrados responsável, profissional, unidade, data, horário e histórico.

### 7.9. Criação de agendamentos

- AGE-061. Cada agendamento representará um atendimento individual.
- AGE-062. Recorrência automática ficará fora do escopo inicial.
- AGE-063. O agendamento deverá conter paciente, profissional, unidade, data e horário.
- AGE-064. O serviço deverá ser selecionado quando aplicável às configurações da organização.
- AGE-065. A duração será preenchida conforme profissional, unidade e serviço.
- AGE-066. A observação será opcional.
- AGE-067. O sistema validará se o paciente está ativo.
- AGE-068. O sistema validará o vínculo do profissional com a unidade.
- AGE-069. O sistema validará compatibilidade entre profissional, serviço e habilitação cadastrada.
- AGE-070. O sistema validará disponibilidade, duração, intervalos e conflitos.
- AGE-071. O backend realizará a validação definitiva antes de confirmar.

### 7.10. Antecedência

- AGE-072. A organização poderá configurar antecedência mínima e máxima para agendamentos.
- AGE-073. As unidades poderão possuir configurações próprias, quando permitido.
- AGE-074. Os valores serão configuráveis.
- AGE-075. Alterações não modificarão agendamentos existentes.

### 7.11. Cancelamentos

- AGE-076. A organização poderá configurar regras de cancelamento.
- AGE-077. As unidades poderão personalizar as regras conforme autorização.
- AGE-078. As regras poderão estabelecer prazo mínimo para cancelamento.
- AGE-079. Cancelamentos fora do prazo poderão exigir autorização específica.
- AGE-080. O motivo será obrigatório.
- AGE-081. O sistema registrará responsável, data e hora.
- AGE-082. Quando a clínica cancelar, o paciente deverá ser notificado conforme configurações.
- AGE-083. O paciente poderá solicitar cancelamento por WhatsApp conforme as regras.
- AGE-084. O histórico será preservado.

### 7.12. Remarcações

- AGE-085. O sistema permitirá remarcação de agendamentos existentes.
- AGE-086. Poderão ser alterados data, horário, profissional e unidade, conforme permissões e vínculos.
- AGE-087. A nova disponibilidade será validada.
- AGE-088. O sistema registrará dados anteriores e novos.
- AGE-089. O registro identificará autor, data e hora.
- AGE-090. O paciente será notificado conforme regras de comunicação.
- AGE-091. A remarcação operará sobre o agendamento existente, preservando seu histórico.

### 7.13. Bloqueios

- AGE-092. O sistema permitirá bloqueios por horas, dia inteiro ou vários dias.
- AGE-093. Os bloqueios poderão representar reuniões, compromissos, férias, afastamentos, feriados e exceções.
- AGE-094. O bloqueio identificará profissional, unidade, período, motivo e usuário.
- AGE-095. Antes de salvar, o sistema listará agendamentos conflitantes.
- AGE-096. O bloqueio não cancelará automaticamente agendamentos existentes.
- AGE-097. Encaixes poderão sobrepor bloqueios após autorização.
- AGE-098. Alterações e remoções serão auditadas.

### 7.14. Antecipação de consultas e atendimentos

- AGE-099. O sistema não terá lista de espera tradicional nesta versão.
- AGE-100. Quando surgir vaga anterior, o sistema poderá sugerir pacientes com atendimentos futuros compatíveis.
- AGE-101. A recepção selecionará manualmente o paciente e oferecerá o horário por WhatsApp.
- AGE-102. O sistema não enviará ofertas automaticamente sem decisão humana.
- AGE-103. O aceite não reservará automaticamente o horário.
- AGE-104. A disponibilidade será revalidada quando o paciente aceitar.
- AGE-105. Confirmada a antecipação, o agendamento existente será atualizado e o horário anterior liberado.
- AGE-106. A recusa não cancelará o agendamento original.
- AGE-107. Caso o horário tenha sido ocupado, o sistema informará a indisponibilidade.
- AGE-108. As sugestões priorizarão mesmo profissional e unidade.
- AGE-109. Serão considerados dia da semana, horário, duração compatível e atendimento futuro ativo.
- AGE-110. Poderão ser sugeridos pacientes de outra unidade ou profissional com prioridade inferior, desde que a transferência seja permitida e o profissional esteja vinculado à unidade de destino.
- AGE-111. O sistema não exigirá preferência de horário previamente cadastrada.
- AGE-112. A faixa aproximada poderá ser inferida a partir do horário original.
- AGE-113. As sugestões serão classificadas em alta, boa ou menor compatibilidade.
- AGE-114. Alta: mesmo profissional, unidade, dia e horário.
- AGE-115. Boa: mesmo dia da semana e horário próximo.
- AGE-116. Menor: outro dia ou horário diferente.
- AGE-117. Dentro de cada grupo, os pacientes serão ordenados pela proximidade da data original.
- AGE-118. A recepção poderá escolher qualquer paciente compatível.

### 7.15. WhatsApp

- AGE-119. O sistema permitirá configurar tipos de mensagens por WhatsApp.
- AGE-120. As configurações poderão ser personalizadas por unidade.
- AGE-121. Os tipos incluirão novo agendamento, confirmação, lembrete, cancelamento, remarcação e oferta de antecipação.
- AGE-122. A antecedência dos lembretes será configurável.
- AGE-123. Os modelos serão personalizáveis.
- AGE-124. Os templates respeitarão as exigências da API oficial do provedor, inclusive aprovação quando necessária.
- AGE-125. O sistema registrará estados de envio: aceito pelo provedor, entregue, lido e falha, conforme informações disponíveis.
- AGE-126. A comunicação respeitará autorizações e preferências do paciente.
- AGE-127. O paciente poderá confirmar ou solicitar cancelamento e remarcação por WhatsApp, conforme regras.
- AGE-128. A confirmação poderá ocorrer por resposta ou botão.
- AGE-129. A recepção poderá registrar confirmação manualmente.
- AGE-130. O prazo de confirmação será configurável.
- AGE-131. A ausência de resposta não cancelará automaticamente o agendamento.
- AGE-132. A confirmação será registrada separadamente do status operacional.

### 7.16. Status

Status operacionais:

- Agendado.
- Aguardando atendimento.
- Em atendimento.
- Concluído.
- Cancelado.
- Não compareceu.
- Desistiu após chegada.

Estados de confirmação:

- Pendente.
- Confirmado.
- Não confirmado/expirado.

- AGE-133. A confirmação não alterará automaticamente o status operacional.
- AGE-134. O sistema preservará histórico de mudanças de status.

### 7.17. Chegada e check-in

- AGE-135. A chegada será registrada pela recepção.
- AGE-136. A recepção localizará o agendamento e registrará o check-in.
- AGE-137. O sistema registrará data, hora e usuário.
- AGE-138. Após o check-in, o paciente assumirá status "Aguardando atendimento".
- AGE-139. O check-in poderá ocorrer antes ou depois do horário agendado.
- AGE-140. O sistema calculará adiantamento ou atraso.
- AGE-141. O horário originalmente agendado será preservado.
- AGE-142. O check-in não iniciará automaticamente o atendimento clínico.

### 7.18. Faltas

- AGE-143. A organização poderá configurar prazo limite para identificação de falta.
- AGE-144. As unidades poderão personalizar esse prazo.
- AGE-145. O sistema identificará agendamentos passados sem check-in ou início de atendimento.
- AGE-146. A recepção ou usuário autorizado poderá registrar a falta.
- AGE-147. O registro identificará autor, data e hora.
- AGE-148. Correções posteriores exigirão autorização e auditoria.

### 7.19. Início e término

- AGE-149. O profissional iniciará o atendimento por ação específica.
- AGE-150. O sistema registrará data e hora reais.
- AGE-151. O registro identificará profissional e agendamento.
- AGE-152. O status será atualizado para "Em atendimento".
- AGE-153. A conclusão do prontuário sincronizará o status para "Concluído".
- AGE-154. A sincronização não criará atendimentos duplicados.
- AGE-155. Autoria e horários reais serão preservados.
- AGE-156. Registros clínicos assinados não serão alterados por alterações posteriores na agenda.

### 7.20. Atrasos

- AGE-157. O sistema comparará horário agendado, chegada e início efetivo.
- AGE-158. A classificação preliminar poderá ser automática, mas deverá permitir confirmação humana.
- AGE-159. No início, o profissional confirmará ou editará a classificação.
- AGE-160. Classificações: atraso do paciente, do profissional, de ambos, problema operacional da clínica e outro.
- AGE-161. A opção "Outro" permitirá justificativa complementar.
- AGE-162. O sistema registrará profissional, data e hora da avaliação.
- AGE-163. Alterações posteriores exigirão autorização e auditoria.
- AGE-164. Se o paciente chegar atrasado e o profissional iniciar imediatamente, o atraso do paciente continuará registrado.

### 7.21. Desistência após chegada

- AGE-165. O sistema permitirá registrar desistência após check-in.
- AGE-166. O registro exigirá motivo.
- AGE-167. O status será distinto de cancelamento e falta.
- AGE-168. O check-in e todo o histórico serão preservados.
- AGE-169. A desistência não criará atendimento concluído.
- AGE-170. O financeiro poderá tratar eventuais cobranças ou pagamentos.
- AGE-171. O horário poderá voltar à disponibilidade se ainda houver tempo útil.
- AGE-172. A disponibilidade será recalculada considerando duração, intervalos, bloqueios e agendamentos.
- AGE-173. A operação não alterará outros agendamentos ou encaixes.
- AGE-174. A liberação será auditada.

### 7.22. Atendimento em andamento além do horário

- AGE-175. Enquanto estiver em andamento, o horário permanecerá ocupado.
- AGE-176. O sistema identificará visualmente "Em atendimento".
- AGE-177. O horário não será liberado automaticamente ao ultrapassar a duração prevista.
- AGE-178. Outros agendamentos e encaixes permanecerão visíveis.

### 7.23. Integração multiprofissional

- AGE-179. A agenda deverá permitir atendimentos realizados por profissionais de todas as categorias da saúde.
- AGE-180. O agendamento deverá permitir selecionar serviços compatíveis com categoria e habilitação do profissional.
- AGE-181. O sistema deverá suportar consultas, sessões, avaliações, procedimentos, terapias e outras modalidades.
- AGE-182. A duração poderá variar conforme profissional, unidade e serviço.
- AGE-183. A estrutura de agendamento será independente do modelo de prontuário utilizado.
- AGE-184. Uma clínica multidisciplinar poderá organizar diferentes categorias profissionais na mesma unidade.
- AGE-185. A integração com atendimento encaminhará o paciente para o modelo clínico correspondente ao profissional e serviço selecionados.

### 7.24. Receitas e documentos clínicos

- AGE-186. O atendimento deverá permitir emissão de documentos clínicos compatíveis com as atribuições da profissão.
- AGE-187. Para profissionais habilitados a prescrever, o sistema deverá disponibilizar módulo de receitas.
- AGE-188. A receita deverá estar vinculada ao paciente e atendimento.
- AGE-189. A receita deverá permitir informar medicamentos, dosagem, via, frequência, duração e orientações, conforme aplicável.
- AGE-190. O profissional poderá consultar receitas anteriores conforme permissões.
- AGE-191. O sistema permitirá pré-visualização, emissão e impressão.
- AGE-192. O histórico identificará profissional e data de emissão.
- AGE-193. Deverão existir modalidades de assinatura digital com certificado válido e documento pronto para impressão com espaço para assinatura manual, conforme a legislação aplicável.
- AGE-194. O sistema distinguirá documentos assinados digitalmente daqueles apenas impressos.
- AGE-195. Medicamentos sujeitos a controle especial deverão respeitar exigências específicas.
- AGE-196. O sistema deverá disponibilizar catálogo pesquisável de medicamentos para as funcionalidades de prescrição.
- AGE-197. O catálogo contemplará princípio ativo, nome comercial, concentração, apresentação, forma farmacêutica, via e fabricante, quando disponível.
- AGE-198. O sistema permitirá cadastro manual de medicamento ausente.
- AGE-199. Atualizações do catálogo não alterarão receitas emitidas.
- AGE-200. O sistema deverá permitir documentos específicos das diferentes categorias, como atestados, declarações, solicitações, encaminhamentos, relatórios e outros documentos profissionais.
- AGE-201. Os documentos deverão ser gerados em PDF e vinculados ao paciente e atendimento.
- AGE-202. Os dados de identificação serão preenchidos automaticamente.
- AGE-203. O conteúdo permitirá edição antes da emissão.
- AGE-204. A assinatura será digital ou manual, conforme natureza do documento e exigências aplicáveis.
- AGE-205. Documentos emitidos serão preservados.
- AGE-206. Alterações posteriores gerarão nova versão ou novo documento.
- AGE-207. Os modelos serão personalizáveis por organização e unidade.
- AGE-208. Os modelos poderão conter logotipo, nome ou razão social, CNPJ/CPF, endereço, contatos e informações institucionais.
- AGE-209. O profissional poderá editar conteúdo específico do documento.
- AGE-210. Alterações nos modelos não modificarão documentos anteriormente emitidos.
- AGE-211. O sistema manterá versionamento dos modelos.
- AGE-212. O prontuário possuirá seção de documentos.
- AGE-213. A seção permitirá filtros por data e tipo.
- AGE-214. Cada documento identificará emissor e atendimento de origem.
- AGE-215. O sistema permitirá visualizar e imprimir conforme permissões.

### 7.25. Finalização e reabertura

- AGE-216. O atendimento permitirá salvamento parcial em rascunho.
- AGE-217. A finalização exigirá campos clínicos obrigatórios definidos pelo modelo de prontuário.
- AGE-218. O sistema apresentará campos pendentes.
- AGE-219. A finalização exigirá confirmação adicional do profissional.
- AGE-220. O cancelamento da confirmação manterá o atendimento aberto.
- AGE-221. O sistema registrará profissional, data e hora da finalização.
- AGE-222. O sistema impedirá duplicidade de finalização.
- AGE-223. Registros assinados ou finalizados não poderão ser sobrescritos silenciosamente.
- AGE-224. O sistema permitirá reabertura por profissional ou usuário com permissão específica.
- AGE-225. A reabertura exigirá justificativa.
- AGE-226. O sistema registrará autor, data e hora.
- AGE-227. O conteúdo original será preservado.
- AGE-228. Correções e complementações serão registradas.
- AGE-229. Documentos assinados não serão alterados automaticamente.
- AGE-230. Após correção, será possível realizar nova finalização, mantendo o histórico.

### 7.26. Entidades previstas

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

## 8. MOD-06 — PRONTUÁRIO E ATENDIMENTO CLÍNICO

Status: Em especificação.

### 8.1. Objetivo

Gerenciar o prontuário eletrônico longitudinal dos pacientes e registrar informações clínicas produzidas durante os atendimentos realizados por profissionais de todas as categorias da saúde.
O módulo deverá oferecer estrutura comum e modelos específicos por profissão, especialidade e modalidade de atendimento.

### 8.2. Diretriz de modelos híbridos

- CLI-001. O sistema deverá utilizar modelo híbrido de prontuário.
- CLI-002. O GratiaCare deverá disponibilizar modelos iniciais de prontuário por profissão.
- CLI-003. As clínicas poderão personalizar os modelos disponibilizados.
- CLI-004. As clínicas poderão criar modelos próprios, respeitando os requisitos mínimos aplicáveis.
- CLI-005. A estrutura deverá permitir modelos diferentes para profissões, especialidades e serviços.
- CLI-006. A seleção do modelo deverá considerar profissional, profissão, serviço e configuração da organização.
- CLI-007. A alteração de um modelo não deverá modificar atendimentos anteriores.
- CLI-008. Os modelos deverão possuir controle de versão.
- CLI-009. Os modelos deverão permitir campos estruturados, textos livres, formulários, avaliações, escalas e demais elementos necessários.
- CLI-010. A personalização não poderá eliminar requisitos obrigatórios legais, regulamentares ou de integridade aplicáveis.

### 8.3. Estrutura comum

O prontuário deverá possuir estrutura comum para:

- Identificação do paciente.
- Identificação do profissional.
- Organização e unidade.
- Data e hora.
- Atendimento relacionado.
- Registros clínicos.
- Documentos.
- Autoria.
- Histórico.
- Assinaturas, quando aplicáveis.

### 8.4. Funcionalidades clínicas previstas

O módulo deverá contemplar, conforme a categoria profissional:

- Anamnese.
- Avaliações.
- Evoluções clínicas.
- Diagnósticos e condições.
- Problemas de saúde.
- Alergias.
- Medicamentos.
- Exames.
- Documentos.
- Planos de tratamento.
- Acompanhamento terapêutico.
- Procedimentos.
- Histórico clínico.

### 8.5. Diretrizes de integridade

- CLI-011. Os registros clínicos deverão preservar autoria, data, hora e profissional responsável.
- CLI-012. Registros finalizados ou assinados não poderão ser sobrescritos silenciosamente.
- CLI-013. Correções deverão preservar o registro original.
- CLI-014. O sistema deverá registrar alterações e complementações.
- CLI-015. O acesso aos registros deverá respeitar permissões clínicas.
- CLI-016. O sistema deverá preservar histórico de atendimentos e documentos.

### 8.6. Organização preliminar

A estrutura em avaliação poderá contemplar:

- Resumo clínico.
- Histórico de atendimentos.
- Anamnese.
- Problemas e condições de saúde.
- Medicamentos.
- Alergias.
- Exames.
- Documentos.
- Histórico de alterações.

Essa organização ainda não foi aprovada definitivamente.

### 8.7. Compartilhamento entre unidades

A decisão sobre compartilhamento longitudinal entre unidades da mesma organização permanece pendente.
O sistema deverá preservar isolamento entre organizações independentemente da decisão adotada para compartilhamento interno.

## 9. MOD-07 — FINANCEIRO

Status: Não especificado.

Temas preliminares a avaliar:

- Contas a pagar e receber.
- Recebimentos de consultas, sessões, avaliações e procedimentos.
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
- Regras financeiras para cancelamentos, desistências e faltas.
- Diferentes modalidades de cobrança.
- Configurações por serviço, profissional e unidade.

A arquitetura deverá suportar organizações multidisciplinares e diferentes modalidades de atendimento.
Esses itens são possibilidades de escopo, ainda não requisitos aprovados.

## 10. MOD-08 — RELATÓRIOS E INDICADORES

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
- Exportação de dados.
- Indicadores específicos por profissão.
- Indicadores por especialidade e serviço.
- Indicadores de clínicas multidisciplinares.

A estrutura deverá permitir relatórios consolidados e segmentados por profissão, profissional, serviço e unidade.
Esses itens são possibilidades de escopo, ainda não requisitos aprovados.

## 11. SITUAÇÃO DOS MÓDULOS

| Módulo | Descrição | Situação |
|---|---|---|
| MOD-01 | Plataforma SaaS e Organizações | Consolidado funcionalmente v1.0 |
| MOD-02 | Usuários e Permissões | Consolidado funcionalmente v1.0 |
| MOD-03 | Profissionais | Consolidado funcionalmente v1.1 |
| MOD-04 | Pacientes | Consolidado funcionalmente v1.1 |
| MOD-05 | Agenda e Agendamentos | Consolidado funcionalmente v1.1 |
| MOD-06 | Prontuário e Atendimento Clínico | Em especificação |
| MOD-07 | Financeiro | Pendente |
| MOD-08 | Relatórios e Indicadores | Pendente |

## 12. DECISÕES APROVADAS E PENDÊNCIAS

### 12.1. Decisões aprovadas

- O GratiaCare será uma plataforma SaaS multi-tenant.
- O sistema atenderá todas as profissões da saúde.
- A arquitetura será multiprofissional desde o início.
- A mesma organização poderá possuir profissionais de diferentes categorias.
- Profissão, especialidade, habilitação, serviço e perfil de acesso serão conceitos separados.
- O cadastro profissional será independente do cadastro de usuário.
- O prontuário utilizará modelo híbrido.
- O sistema disponibilizará modelos iniciais por profissão.
- As clínicas poderão personalizar e criar modelos de prontuário.
- A agenda deverá suportar diferentes modalidades de atendimento.
- A duração dos atendimentos deverá considerar profissional, unidade e serviço.
- As regras de segurança, auditoria e integridade deverão ser comuns a todos os módulos.

### 12.2. Pendências

- Definir o compartilhamento do prontuário entre unidades da mesma organização.
- Definir detalhadamente a estrutura dos modelos de prontuário.
- Definir campos, formulários e avaliações específicas de cada profissão.
- Definir regras de edição e personalização dos modelos.
- Definir a estrutura detalhada de anamnese e evoluções.
- Definir diagnósticos, condições, alergias e medicamentos.
- Definir planos de tratamento e acompanhamento.
- Definir documentos específicos por profissão.
- Definir regras de assinatura digital.
- Especificar integralmente o MOD-07.
- Especificar integralmente o MOD-08.
- Definir requisitos não funcionais mensuráveis, como desempenho, disponibilidade, backup e recuperação de desastres.

## 13. DIRETRIZ FINAL DO PRODUTO

O GratiaCare deverá ser desenvolvido como uma plataforma única de gestão para organizações de saúde, preparada para atender diferentes profissões e modalidades de atendimento.
A plataforma deverá compartilhar a infraestrutura administrativa e operacional, mas respeitar as diferenças clínicas, documentais, profissionais e regulamentares de cada categoria.
A expansão para novas profissões deverá ocorrer sem comprometer a estrutura central, o isolamento de dados, a segurança, a autoria ou a integridade dos registros.

Princípio central: uma única plataforma de gestão, com experiências e ferramentas clínicas adequadas a cada profissão.
