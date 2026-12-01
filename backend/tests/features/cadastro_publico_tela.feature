# language: pt
Funcionalidade: Tela pública de cadastro de organização
  Como visitante
  Quero preencher o formulário público de cadastro
  Para contratar a plataforma para minha organização

  Cenário: Formulário exibe campos do cadastro conforme o Design System
    Quando o visitante abre a página pública de cadastro
    Então a tela exibe os campos de organização (natureza contratual, documento, nome), primeira unidade e responsável
    E segue a identidade visual do Design System

  Cenário: Validação apresenta erros de campos obrigatórios
    Dado que o visitante está na página pública de cadastro
    Quando envia o formulário sem preencher campos obrigatórios
    Então mensagens de validação são exibidas nos campos correspondentes
    E os dados já digitados são preservados

  Cenário: Envio válido confirma o cadastro
    Dado que o visitante preencheu o formulário com dados válidos
    Quando envia o cadastro
    Então uma confirmação de envio é exibida
