# language: pt
Funcionalidade: Perfis e permissões granulares
  Como administrador de uma organização
  Quero configurar perfis e permissões por módulo e operação
  Para controlar o que cada usuário pode fazer

  Cenário: Perfis predefinidos disponíveis como modelos iniciais
    Dado que a plataforma foi inicializada
    Então existem perfis predefinidos: Proprietário, Administrador, Médico, Recepcionista, Financeiro e Administrador SaaS
    E cada perfil possui um conjunto inicial de permissões por módulo e operação

  Cenário: Administrador cria perfil personalizado
    Dado que um administrador está autenticado na organização
    Quando ele cria um perfil personalizado com permissões selecionadas
    Então o perfil é registrado na organização
    E pode ser atribuído a vínculos de usuários

  Cenário: Permissão é verificada no backend
    Dado que um usuário sem permissão de editar no módulo financeiro
    Quando ele tenta executar a operação de edição no financeiro
    Então o backend nega a operação com erro de permissão

  Cenário: Permissões individuais adicionais ampliam o perfil
    Dado que um recepcionista sem acesso a recebimentos
    Quando o administrador concede a permissão individual de receber pagamentos
    Então o usuário passa a poder executar apenas essa operação financeira
    E continua sem acesso integral ao financeiro

  Cenário: Permissões individuais restritivas limitam o perfil
    Dado que um usuário com perfil que permite cancelar atendimentos
    Quando o administrador aplica restrição individual nessa operação
    Então o usuário perde a capacidade de cancelar atendimentos
    E as demais permissões do perfil permanecem

  Cenário: Acesso ao prontuário exige permissão clínica específica
    Dado que um usuário sem permissão clínica de prontuário
    Quando ele tenta acessar o prontuário de um paciente
    Então o backend nega o acesso

  Cenário: Perfil personalizado não contorna restrições obrigatórias
    Dado que existe uma restrição obrigatória de segurança na plataforma
    Quando um administrador tenta criar perfil personalizado que a viole
    Então a operação é rejeitada ou a restrição prevalece no uso

  Cenário: Alteração de permissões não altera histórico de operações
    Dado que um usuário executou operações registradas com determinado perfil
    Quando suas permissões são alteradas
    Então os registros históricos das operações anteriores permanecem inalterados

  Cenário: Profissão não determina permissões automaticamente
    Dado que dois profissionais da mesma categoria na organização
    Quando recebem perfis de acesso diferentes
    Então possuem permissões diferentes apesar da mesma categoria profissional
