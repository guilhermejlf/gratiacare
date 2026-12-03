# language: pt
Funcionalidade: Convite e primeiro acesso
  Como responsável convidado de uma nova organização
  Quero ativar minha conta a partir do convite recebido
  Para acessar a plataforma pela primeira vez

  Cenário: Aceite de convite com token válido
    Dado que existe um convite pendente com token válido
    Quando o convidado envia nome e senha para o endpoint de aceite
    Então a conta de usuário é criada ativa
    E o vínculo com a organização é estabelecido
    E o convite não pode ser reutilizado

  Cenário: Token inválido ou já utilizado é rejeitado
    Dado que um convite já foi utilizado
    Quando alguém tenta aceitar com o mesmo token
    Então o aceite é rejeitado com erro claro
    E nenhuma conta adicional é criada

  Cenário: Primeiro acesso após aceite
    Dado que um convidado ativou sua conta pelo convite
    Quando ele realiza login na plataforma
    Então a autenticação é bem-sucedida
    E a organização de origem do convite aparece em seu contexto

  Cenário: Tela de aceite exibe formulário conforme Design System
    Quando o convidado abre o link do convite
    Então a tela exibe campos de nome e senha com confirmação
    E segue a identidade visual do Design System

  Cenário: Área interna exibe contexto e permite alternância
    Dado que o usuário autenticado possui vínculos em organizações
    Quando acessa a área interna
    Então visualiza a organização e unidade do contexto ativo
    E pode alternar entre organizações e unidades autorizadas
