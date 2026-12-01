# language: pt
Funcionalidade: Unidades e estrutura da organização
  Como administrador da organização
  Quero cadastrar unidades adicionais e definir a modalidade de operação
  Para organizar a administração conforme a estrutura contratual

  Contexto:
    Dado que existe uma organização ativa com sua primeira unidade

  Cenário: Organização cadastra unidade adicional
    Quando o administrador cadastra uma segunda unidade na organização
    Então a unidade é criada vinculada à mesma organização
    E a organização passa a ter duas unidades ativas

  Cenário: Estrutura centralizada gerencia administração pela organização
    Dado que a organização opera na modalidade de contas centralizada
    Quando a administração e os vínculos são consultados por unidade
    Então o gerenciamento ocorre pela organização, respeitando permissões por unidade

  Cenário: Estrutura independente permite administração própria da unidade
    Dado que a organização opera na modalidade de contas independentes
    Quando uma unidade possui administração e credenciais próprias conforme regras contratuais
    Então a unidade administra seus dados de forma independente, dentro das regras da plataforma

  Cenário: Dados compartilhados entre unidades respeitam as regras do módulo
    Quando um dado marcado como compartilhável entre unidades é acessado por outra unidade da mesma organização
    Então o compartilhamento respeita as regras específicas configuradas para aquele módulo
