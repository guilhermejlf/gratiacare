# language: pt
Funcionalidade: Autenticação e tela de login
  Como usuário da plataforma
  Quero entrar com minhas credenciais na tela de login
  Para acessar o sistema com segurança

  Cenário: Login válido autentica o usuário
    Dado que existe um usuário ativo com e-mail e senha cadastrados
    Quando ele envia credenciais válidas para o endpoint de login
    Então recebe um token de acesso
    E consegue consultar seus dados básicos no endpoint de sessão

  Cenário: Credenciais inválidas são rejeitadas
    Dado que existe um usuário ativo cadastrado
    Quando ele envia senha incorreta para o endpoint de login
    Então a autenticação é rejeitada com erro 400 ou 401
    E nenhum token é emitido

  Cenário: Endpoint de sessão exige autenticação
    Quando uma requisição sem token consulta o endpoint de sessão
    Então o acesso é negado

  Cenário: Tela de login exibe campos e acesso ao cadastro
    Quando o visitante abre a página de login
    Então a tela exibe campos de e-mail e senha, botão de entrar e um caminho para a tela pública de cadastro
    E segue a identidade visual do Design System

  Cenário: Login pela tela redireciona para a área logada
    Dado que o visitante está na página de login
    Quando ele envia credenciais válidas
    Então é autenticado e direcionado para a área interna
    E suas credenciais permanecem disponíveis para chamadas autenticadas

  Cenário: Erro de login exibe mensagem e preserva o e-mail
    Dado que o visitante está na página de login
    Quando ele envia credenciais inválidas
    Então uma mensagem de erro é exibida
    E o e-mail digitado é preservado e a senha é limpa
