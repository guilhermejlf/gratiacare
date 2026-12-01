"""Serviços de domínio do app de organizações."""

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.comum.integracoes.notificacao import obter_canal_notificacao
from apps.organizacoes.modelos import ContatoOrganizacao, Organizacao, Unidade
from apps.organizacoes.modelos_planos import Assinatura, Plano
from apps.organizacoes.validadores import normalizar_documento


@transaction.atomic
def cadastrar_organizacao(
    *,
    documento: str,
    nome: str,
    nome_unidade: str,
    nome_responsavel: str,
    email_responsavel: str,
    natureza: str = "juridica",
    plano: Plano | None = None,
) -> Organizacao:
    """Cadastra organização, primeira unidade e responsável em uma transação.

    O responsável é criado como pendente de validação (sem acesso
    administrativo até validar a identidade) e o convite é disparado pelo
    canal de notificação configurado. Documento já cadastrado é rejeitado
    antes de qualquer persistência.
    """
    documento_normalizado = normalizar_documento(documento)
    if Organizacao.objects.filter(documento=documento_normalizado).exists():
        raise ValidationError({"documento": "Já existe organização cadastrada com este documento."})

    organizacao = Organizacao(natureza=natureza, documento=documento_normalizado, nome=nome)
    organizacao.full_clean()
    organizacao.save()

    Unidade.objects.create(organizacao=organizacao, nome=nome_unidade)
    contato = ContatoOrganizacao.objects.create(
        organizacao=organizacao,
        nome=nome_responsavel,
        email=email_responsavel,
        estado=ContatoOrganizacao.Estado.PENDENTE_VALIDACAO,
    )
    if plano is not None:
        Assinatura.objects.create(organizacao=organizacao, plano=plano)

    obter_canal_notificacao().enviar(
        destinatario=email_responsavel,
        assunto="Convite de acesso à plataforma",
        conteudo=(
            f"Olá, {nome_responsavel}! Valide sua identidade para acessar {nome} "
            f"(organização {organizacao.pk}). Código do convite: {contato.token_convite}."
        ),
    )
    return organizacao
