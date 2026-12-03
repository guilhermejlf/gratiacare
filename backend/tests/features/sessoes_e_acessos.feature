# language: pt
Funcionalidade: Sessões e registros de acesso
  Como plataforma
  Quero gerenciar sessões e registrar acessos relevantes
  Para dar segurança e rastreabilidade ao uso do sistema

  Cenário: Login válido cria sessão registrada
    Dado que existe um usuário ativo com vínculo em uma organização
    Quando ele realiza login com credenciais válidas
    Então uma sessão é registrada com data e hora
    E um registro de acesso de login é criado

  Cenário: Usuário consulta e encerra sessões
    Dado que um usuário possui sessões ativas
    Quando ele consulta suas sessões
    Então visualiza as sessões com identificação e data de criação
    E pode encerrar uma sessão específica

  Cenário: Sessão encerrada não autentica mais
    Dado que um usuário possui uma sessão ativa
    Quando a sessão é encerrada
    Então requisições com o token dessa sessão passam a ser negadas

  Cenário: Usuário desativado não consegue novos acessos
    Dado que um usuário foi desativado pelo administrador
    Quando ele tenta realizar login
    Então a autenticação é negada
    E a autoria de seus registros anteriores é preservada

  Cenário: Acessos relevantes são registrados sem dados sensíveis
    Dado que um usuário realiza login e logout
    Quando os registros de acesso são consultados
    Então constam evento, usuário e data e hora
    E não há senha ou dados sensíveis registrados
