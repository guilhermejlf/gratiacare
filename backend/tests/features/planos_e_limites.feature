# language: pt
Funcionalidade: Planos, recursos e limites de utilização
  Como administrador da plataforma
  Quero configurar planos comerciais com recursos e limites
  Para controlar o uso contratado por cada organização sem alterar código

  Cenário: Plano configurável define recursos e limites
    Dado que o administrador da plataforma configura um plano com limites de unidades, profissionais e usuários
    E habilita recursos específicos para esse plano
    Então o plano passa a valer para novas contratações com essas configurações
    E as funcionalidades habilitadas são controladas por configuração de recursos

  Cenário: Inclusão dentro do limite é permitida
    Dado que uma organização assina um plano com limite de 2 unidades
    E a organização possui 1 unidade
    Quando ela inclui uma segunda unidade
    Então a inclusão é permitida e a utilização é registrada

  Cenário: Inclusão acima do limite é bloqueada conforme política
    Dado que uma organização assina um plano com limite de 2 unidades
    E a organização já possui 2 unidades
    Quando ela tenta incluir uma terceira unidade
    Então a inclusão é bloqueada ou sinalizada conforme a política comercial configurada

  Cenário: Alteração de plano não exige mudança de código
    Quando o administrador da plataforma altera recursos e limites de um plano existente
    Então as novas configurações passam a valer sem alteração no código da aplicação

  Cenário: Trial gratuito com duração configurável
    Dado que o plano possui período de teste gratuito com duração configurada
    Quando uma organização contrata o plano
    Então a assinatura inicia em período de teste pela duração configurada
