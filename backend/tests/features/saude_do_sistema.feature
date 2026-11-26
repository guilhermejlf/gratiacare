# language: pt

Funcionalidade: Saúde do sistema
  Como administrador da plataforma
  Quero um endpoint público de saúde
  Para verificar que o backend está de pé e conectado ao banco

  Cenário: Endpoint de saúde responde disponível
    Dado que o backend está em execução
    Quando eu consulto o endpoint de saúde
    Então a resposta tem status 200
    E o corpo informa que o serviço está disponível

  Cenário: Endpoint de saúde verifica conexão com o banco
    Dado que o backend está em execução
    Quando eu consulto o endpoint de saúde
    Então o corpo confirma a conexão com o banco de dados
