# language: pt
Funcionalidade: Usuários e vínculos organizacionais
  Como plataforma SaaS multiprofissional
  Quero gerenciar contas e vínculos de usuários com organizações e unidades
  Para controlar quem acessa cada estrutura

  Cenário: Usuário autorizado cadastra novo usuário na organização
    Dado que existe uma organização ativa com um usuário autorizado
    Quando o usuário autorizado cadastra um novo usuário com vínculo na organização
    Então o usuário é criado com vínculo ativo naquela organização
    E o vínculo possui perfil e configurações próprios

  Cenário: Usuário possui vínculos com várias organizações
    Dado que um usuário possui vínculos ativos em duas organizações
    Quando ele consulta suas organizações disponíveis
    Então as duas organizações são listadas
    E cada vínculo mantém permissões independentes

  Cenário: Alternância de contexto entre organizações
    Dado que um usuário possui vínculos ativos em duas organizações
    Quando ele seleciona uma organização como contexto ativo
    Então o contexto vigente passa a ser a organização selecionada
    E as operações seguintes respeitam esse contexto

  Cenário: Alternância entre unidades exige autorização
    Dado que um usuário tem vínculo em uma organização com duas unidades
    E possui autorização apenas para uma unidade
    Quando ele tenta selecionar a unidade não autorizada
    Então a alternância é negada

  Cenário: Remoção de vínculo não afeta outras organizações
    Dado que um usuário possui vínculos em duas organizações
    Quando o vínculo com a primeira organização é removido
    Então o vínculo com a segunda organização permanece ativo
    E o usuário continua conseguindo acessar a segunda organização

  Cenário: Desativação de vínculo preserva histórico
    Dado que um usuário realizou operações registradas na organização
    Quando seu vínculo é desativado
    Então o histórico de autoria das operações anteriores é preservado
    E o usuário não consegue mais operar naquela organização
