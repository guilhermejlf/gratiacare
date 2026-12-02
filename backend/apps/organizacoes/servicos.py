"""Serviços de domínio do app de organizações."""

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.comum.integracoes.notificacao import obter_canal_notificacao
from apps.organizacoes.modelos import (
    CompartilhamentoModulo,
    ContatoOrganizacao,
    Organizacao,
    PermissaoUnidade,
    Unidade,
)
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


@transaction.atomic
def cadastrar_unidade(*, organizacao: Organizacao, nome: str) -> Unidade:
    """Cadastra uma unidade adicional vinculada à organização (ORG-008)."""
    if organizacao.estado != Organizacao.Estado.ATIVA:
        raise ValidationError({"organizacao": "Organização inativa não cadastra unidades."})
    unidade = Unidade(organizacao=organizacao, nome=nome)
    unidade.full_clean()
    from apps.organizacoes.servicos_limites import verificar_inclusao

    verificar_inclusao(organizacao=organizacao, recurso="unidade")
    unidade.save()
    return unidade


@transaction.atomic
def definir_administracao_unidade(
    *,
    unidade: Unidade,
    administracao_propria: bool = False,
    credenciais_proprias: bool = False,
) -> Unidade:
    """Define administração/credenciais próprias conforme a estrutura.

    Na estrutura independente a unidade pode ter administração e
    credenciais próprias (ORG-012); na centralizada essas configurações
    são gerenciadas pela organização (ORG-011) e a tentativa é rejeitada.
    """
    if unidade.organizacao.estrutura == Organizacao.Estrutura.CENTRALIZADA and (
        administracao_propria or credenciais_proprias
    ):
        raise ValidationError(
            {"unidade": "Estrutura centralizada: administração gerenciada pela organização."}
        )
    unidade.administracao_propria = administracao_propria
    unidade.credenciais_proprias = credenciais_proprias
    unidade.full_clean()
    unidade.save()
    return unidade


@transaction.atomic
def conceder_permissao_unidade(*, unidade: Unidade, permissao: str) -> PermissaoUnidade:
    """Concede uma permissão a uma unidade, usada na gestão centralizada (ORG-011)."""
    registro = PermissaoUnidade(
        organizacao=unidade.organizacao,
        unidade=unidade,
        permissao=permissao,
    )
    registro.full_clean()
    registro.save()
    return registro


def permissoes_da_unidade(unidade: Unidade) -> list[str]:
    """Lista as permissões configuradas para a unidade."""
    return list(unidade.permissoes.values_list("permissao", flat=True))


@transaction.atomic
def configurar_compartilhamento_modulo(
    *,
    organizacao: Organizacao,
    modulo: str,
    compartilhavel: bool,
) -> CompartilhamentoModulo:
    """Configura se os dados de um módulo são compartilháveis entre unidades (ORG-013)."""
    registro, _ = CompartilhamentoModulo.objects.update_or_create(
        organizacao=organizacao,
        modulo=modulo,
        defaults={"compartilhavel": compartilhavel},
    )
    return registro


def modulo_compartilhavel_entre_unidades(*, organizacao: Organizacao, modulo: str) -> bool:
    """Indica se o módulo é compartilhável entre unidades da organização (ORG-013)."""
    return CompartilhamentoModulo.objects.filter(
        organizacao=organizacao,
        modulo=modulo,
        compartilhavel=True,
    ).exists()
