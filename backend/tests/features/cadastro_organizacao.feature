# language: pt
Funcionalidade: Cadastro de organização
  Como visitante ou administrador da plataforma
  Quero cadastrar uma organização contratante
  Para que ela possa operar a plataforma com sua primeira unidade e responsável

  Contexto:
    Dado que existe um plano comercial ativo disponível para contratação

  Cenário: Cadastro público válido cria organização, primeira unidade e dispara convite
    Quando um visitante envia o cadastro público com CNPJ válido, dados da organização, primeira unidade e responsável
    Então a organização é criada com identificação pelo CNPJ informado
    E a primeira unidade é criada vinculada à organização
    E o responsável inicial é registrado
    E um convite de acesso é disparado ao responsável pelo canal de notificação configurado
    E o responsável não recebe acesso administrativo antes de validar sua identidade

  Cenário: Cadastro administrativo realizado pela plataforma
    Dado que um administrador da plataforma registra uma organização com CNPJ válido, unidade e responsável
    Então a organização é criada com a primeira unidade e o responsável
    E o convite é disparado ao responsável

  Cenário: Profissional autônomo usa CPF como identificação
    Quando um visitante envia o cadastro com natureza contratual de profissional autônomo e CPF válido
    Então a organização é criada com identificação pelo CPF informado

  Cenário: Documento inválido é rejeitado
    Quando um visitante envia o cadastro com CNPJ inválido
    Então o cadastro é rejeitado com erro de validação
    E nenhuma organização é criada

  Cenário: Documento duplicado é rejeitado
    Dado que existe uma organização cadastrada com o CNPJ "11222333000181"
    Quando um visitante envia o cadastro com o CNPJ "11222333000181"
    Então o cadastro é rejeitado com erro de duplicidade
