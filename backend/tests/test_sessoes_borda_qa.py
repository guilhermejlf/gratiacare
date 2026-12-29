"""Testes de borda adicionados pelo QA para T-03-07 (não commitados)."""

import pytest
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.usuarios.modelos_sessoes import RegistroAcesso, SessaoUsuario
from tests.test_sessoes import (
    SENHA_SINTETICA,
    URL_LOGIN,
    URL_ME,
    URL_SESSOES,
    autenticar_com_token,
    criar_contexto_usuario,
    criar_usuario,
    realizar_login,
)

pytestmark = pytest.mark.django_db


def test_qa_delete_em_sessao_de_outro_usuario_e_negado():
    contexto = criar_contexto_usuario()
    outro = criar_usuario("qa.outro@example.com", "qa-outro-usuario")
    sessao_alheia = SessaoUsuario.objects.create(usuario=outro)
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]

    resposta_delete = cliente.delete(
        f"{URL_SESSOES}{sessao_alheia.pk}/", **autenticar_com_token(cliente, token)
    )
    resposta_delete_encerrar = cliente.delete(
        f"{URL_SESSOES}{sessao_alheia.pk}/encerrar/", **autenticar_com_token(cliente, token)
    )

    assert resposta_delete.status_code == 404
    assert resposta_delete_encerrar.status_code == 404
    sessao_alheia.refresh_from_db()
    assert sessao_alheia.encerrada_em is None
    assert contexto["usuario"].pk != outro.pk


def test_qa_endpoints_de_sessao_exigem_autenticacao():
    cliente = APIClient()
    assert cliente.get(URL_SESSOES).status_code in (401, 403)
    assert cliente.post(f"{URL_SESSOES}1/encerrar/").status_code in (401, 403)
    assert cliente.delete(f"{URL_SESSOES}1/").status_code in (401, 403)


def test_qa_token_de_sessao_encerrada_manualmente_e_negado_por_mim():
    """Verificação própria do QA: encerrar sessão nega o token mesmo existente."""
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]
    credenciais = autenticar_com_token(cliente, token)
    assert cliente.get(URL_ME, **credenciais).status_code == 200

    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    sessao.encerrada_em = sessao.criado_em
    sessao.save(update_fields=["encerrada_em"])

    resposta = cliente.get(URL_ME, **credenciais)
    assert resposta.status_code in (401, 403)
    assert Token.objects.filter(key=token).exists()


def test_qa_encerramento_idempotente_nao_duplica_registro():
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    token = realizar_login(cliente).json()["token"]
    sessao = SessaoUsuario.objects.get(usuario=contexto["usuario"])
    resposta = cliente.post(
        f"{URL_SESSOES}{sessao.pk}/encerrar/", **autenticar_com_token(cliente, token)
    )
    assert resposta.status_code == 204
    total = RegistroAcesso.objects.filter(
        sessao=sessao, evento=RegistroAcesso.Evento.SESSAO_ENCERRADA
    ).count()

    from apps.usuarios.modelos_sessoes import encerrar_sessao

    sessao.refresh_from_db()
    assert encerrar_sessao(sessao) is False
    assert (
        RegistroAcesso.objects.filter(
            sessao=sessao, evento=RegistroAcesso.Evento.SESSAO_ENCERRADA
        ).count()
        == total
    )


def test_qa_resposta_de_login_invalido_nao_vaza_senha():
    criar_contexto_usuario()
    cliente = APIClient()
    resposta = cliente.post(
        URL_LOGIN, {"email": "sessao.sintetica@example.com", "senha": "errada"}, format="json"
    )
    assert resposta.status_code in (400, 401)
    assert SENHA_SINTETICA not in resposta.content.decode()
    assert "errada" not in resposta.content.decode()


def test_qa_sessoes_de_logins_distintos_compartilham_token_documentado():
    """Documenta comportamento: DRF emite um token por usuário; encerrar uma
    sessão remove o token compartilhado e derruba a credencial das demais."""
    contexto = criar_contexto_usuario()
    cliente = APIClient()
    primeiro = realizar_login(cliente).json()["token"]
    segundo = realizar_login(cliente).json()["token"]
    sessoes = list(SessaoUsuario.objects.filter(usuario=contexto["usuario"]).order_by("id"))
    assert len(sessoes) == 2

    if primeiro == segundo:
        resposta = cliente.post(
            f"{URL_SESSOES}{sessoes[0].pk}/encerrar/", **autenticar_com_token(cliente, segundo)
        )
        assert resposta.status_code == 204
        sessoes[1].refresh_from_db()
        # Limitação conhecida: a segunda sessão consta ativa mas o token morreu.
        assert sessoes[1].encerrada_em is None
        assert not Token.objects.filter(key=segundo).exists()
