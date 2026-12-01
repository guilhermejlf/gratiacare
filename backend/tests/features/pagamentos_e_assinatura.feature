# language: pt
Funcionalidade: Pagamentos, webhooks e ciclo de vida da assinatura
  Como plataforma
  Quero registrar pagamentos e receber notificações autenticadas do gateway
  Para manter o estado da assinatura íntegro sem processamento indevido

  Contexto:
    Dado que existe uma organização com assinatura ativa e provedor de pagamento simulado configurado

  Cenário: Webhook autenticado registra evento e atualiza a assinatura
    Quando o gateway envia uma notificação autenticada de pagamento confirmado
    Então o evento é registrado no histórico de webhooks
    E o pagamento é registrado vinculado à assinatura
    E o estado da assinatura é atualizado conforme o evento

  Cenário: Webhook duplicado não processa duas vezes
    Dado que um evento de pagamento confirmado já foi processado
    Quando o gateway reenvia a mesma notificação autenticada
    Então o evento é registrado como duplicado e o processamento anterior é preservado
    E nenhum efeito duplicado ocorre na assinatura

  Cenário: Webhook sem autenticação é rejeitado
    Quando chega uma notificação sem autenticação válida
    Então ela é rejeitada e nada é processado

  Cenário: Suspensão não exclui dados
    Quando a assinatura é suspensa por inadimplência
    Então o estado da assinatura muda para suspensa
    E nenhum dado da organização, unidades ou registros é excluído
    E as restrições de acesso aplicadas seguem a configuração definida

  Cenário: Cancelamento preserva dados e histórico
    Quando a assinatura é cancelada
    Então o estado muda para cancelada com registro no histórico
    E os dados da organização permanecem íntegros e preservados

  Cenário: Histórico de alterações de plano e assinatura é mantido
    Quando plano, assinatura ou cobrança sofrem alterações
    Então cada alteração é registrada no histórico com estado anterior e novo
