# language: pt

Funcionalidade: Tela inicial do produto
  Como usuário da plataforma
  Quero abrir a aplicação web
  Para ver a tela inicial do GratiaCare consumindo a API

  Cenário: Tela inicial exibe o produto
    Dado que o frontend está em execução
    Quando eu abro a aplicação
    Então a tela exibe o nome "GratiaCare"

  Cenário: Tela inicial mostra o estado da API
    Dado que o frontend está em execução
    Quando eu abro a aplicação
    Então a tela exibe o estado retornado pelo endpoint de saúde da API
