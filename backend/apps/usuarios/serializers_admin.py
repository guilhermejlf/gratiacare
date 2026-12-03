"""Serializers da API administrativa de usuários, vínculos e permissões."""

from typing import Any
from uuid import uuid4

from django.db import IntegrityError, transaction
from rest_framework import serializers

from apps.usuarios.modelos import Usuario
from apps.usuarios.modelos_permissoes import (
    Perfil,
    PerfilPermissao,
    Permissao,
    PermissaoIndividual,
)
from apps.usuarios.modelos_vinculos import VinculoOrganizacao


class CadastroUsuarioAdminSerializer(serializers.Serializer):
    """Valida e executa o cadastro de usuário com vínculo organizacional."""

    email = serializers.EmailField()
    nome = serializers.CharField(max_length=150)
    senha = serializers.CharField(write_only=True, min_length=8)
    perfil = serializers.CharField(max_length=100)
    configuracoes = serializers.DictField(required=False, default=dict)

    def validate_email(self, valor: str) -> str:
        """E-mail é o identificador de login e precisa ser único."""
        normalizado = valor.strip().lower()
        if Usuario.objects.filter(email__iexact=normalizado).exists():
            raise serializers.ValidationError("Já existe um usuário cadastrado com este e-mail.")
        return normalizado

    def validate_perfil(self, valor: str) -> str:
        """Perfil precisa existir e não pode conter restrição obrigatória (USR-020).

        A resolução segue a mesma precedência de `resolver_perfil`: primeiro o
        personalizado da organização e, na ausência, o predefinido global.
        Perfis que contêm permissões de segurança da plataforma
        (`restricao_obrigatoria`, ex.: `plataforma.administrar`) jamais podem
        ser atribuídos por administradores de organização — isso equivaleria
        a criar administradores da plataforma pela API.
        """
        organizacao = self.context["organizacao"]
        perfil = Perfil.objects.filter(
            nome=valor,
            ativo=True,
            tipo=Perfil.Tipo.PERSONALIZADO,
            organizacao=organizacao,
        ).first()
        if perfil is None:
            perfil = Perfil.objects.filter(
                nome=valor,
                ativo=True,
                tipo=Perfil.Tipo.PREDEFINIDO,
                organizacao__isnull=True,
            ).first()
        if perfil is None:
            raise serializers.ValidationError(
                "Perfil inexistente ou inativo para esta organização."
            )
        proibidas = sorted(
            perfil.vinculos_permissoes.filter(permissao__restricao_obrigatoria=True).values_list(
                "permissao__codigo", flat=True
            )
        )
        if proibidas:
            raise serializers.ValidationError(
                "Restrição obrigatória de segurança da plataforma (USR-020): "
                "perfil com permissões de plataforma "
                f"({', '.join(proibidas)}) não pode ser atribuído por administradores "
                "de organização."
            )
        return valor

    def create(self, validated_data: dict[str, Any]) -> dict[str, Any]:
        """Cria conta e vínculo na organização resolvida da requisição."""
        organizacao = self.context["organizacao"]
        nome = validated_data["nome"].strip()
        try:
            with transaction.atomic():
                usuario = Usuario.objects.create_user(
                    username=f"usuario-{uuid4().hex}",
                    email=validated_data["email"],
                    password=validated_data["senha"],
                    first_name=nome[:150],
                )
                vinculo = VinculoOrganizacao.objects.create(
                    usuario=usuario,
                    organizacao=organizacao,
                    perfil=validated_data["perfil"],
                    configuracoes=validated_data.get("configuracoes") or {},
                )
        except IntegrityError as erro:
            raise serializers.ValidationError(
                {"email": "Já existe um usuário cadastrado com este e-mail."}
            ) from erro
        return {"usuario": usuario, "vinculo": vinculo}


class VinculoAlvoSerializer(serializers.Serializer):
    """Resolve um vínculo da organização por id próprio ou por usuário."""

    vinculo_id = serializers.IntegerField(required=False, min_value=1)
    usuario_id = serializers.IntegerField(required=False, min_value=1)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        vinculo_id = attrs.get("vinculo_id")
        usuario_id = attrs.get("usuario_id")
        if bool(vinculo_id) == bool(usuario_id):
            raise serializers.ValidationError(
                {"vinculo_id": "Informe exatamente um entre vinculo_id e usuario_id."}
            )
        consulta = VinculoOrganizacao.objects.filter(organizacao=self.context["organizacao"])
        if vinculo_id:
            consulta = consulta.filter(pk=vinculo_id)
            campo = "vinculo_id"
        else:
            consulta = consulta.filter(usuario_id=usuario_id)
            campo = "usuario_id"
        vinculo = consulta.select_related("usuario", "organizacao").first()
        if vinculo is None:
            raise serializers.ValidationError({campo: "Vínculo não encontrado nesta organização."})
        attrs["vinculo"] = vinculo
        return attrs


class OperacaoVinculoSerializer(VinculoAlvoSerializer):
    """Payload de ativação ou desativação lógica de vínculo."""

    acao = serializers.ChoiceField(choices=("ativar", "desativar"))

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        attrs = super().validate(attrs)
        if attrs["vinculo"].estado == VinculoOrganizacao.Estado.REMOVIDO:
            raise serializers.ValidationError(
                {"vinculo_id": "Vínculo removido não pode ser alterado."}
            )
        return attrs


class PerfilPersonalizadoAdminSerializer(serializers.Serializer):
    """Valida e cria perfil personalizado com permissões do catálogo."""

    nome = serializers.CharField(max_length=100)
    permissoes = serializers.ListField(
        child=serializers.CharField(max_length=120),
        allow_empty=False,
    )

    def validate_nome(self, valor: str) -> str:
        nome = valor.strip()
        if not nome:
            raise serializers.ValidationError("Informe um nome para o perfil.")
        organizacao = self.context["organizacao"]
        if Perfil.objects.filter(nome=nome, organizacao=organizacao).exists():
            raise serializers.ValidationError(
                "Já existe um perfil com este nome nesta organização."
            )
        return nome

    def validate_permissoes(self, valores: list[str]) -> list[str]:
        codigos = list(dict.fromkeys(valores))
        encontradas = {
            permissao.codigo: permissao
            for permissao in Permissao.objects.filter(codigo__in=codigos)
        }
        desconhecidas = [codigo for codigo in codigos if codigo not in encontradas]
        if desconhecidas:
            raise serializers.ValidationError(
                f"Permissões fora do catálogo: {', '.join(desconhecidas)}."
            )
        proibidas = [codigo for codigo in codigos if encontradas[codigo].restricao_obrigatoria]
        if proibidas:
            raise serializers.ValidationError(
                "Restrição obrigatória de segurança da plataforma (USR-020): "
                f"{', '.join(proibidas)} não pode ser concedida a perfil personalizado."
            )
        self._permissoes_catalogo = [encontradas[codigo] for codigo in codigos]
        return codigos

    def create(self, validated_data: dict[str, Any]) -> Perfil:
        organizacao = self.context["organizacao"]
        with transaction.atomic():
            perfil = Perfil.objects.create(
                nome=validated_data["nome"],
                tipo=Perfil.Tipo.PERSONALIZADO,
                organizacao=organizacao,
            )
            for permissao in self._permissoes_catalogo:
                PerfilPermissao.objects.create(perfil=perfil, permissao=permissao)
        return perfil


class ConcessaoPermissaoIndividualSerializer(VinculoAlvoSerializer):
    """Valida concessão individual adicional ou restritiva."""

    permissao = serializers.CharField(max_length=120)
    tipo = serializers.ChoiceField(choices=PermissaoIndividual.Tipo.choices)

    def validate_permissao(self, valor: str) -> str:
        permissao = Permissao.objects.filter(codigo=valor).first()
        if permissao is None:
            raise serializers.ValidationError("Permissão fora do catálogo.")
        self._permissao_catalogo = permissao
        return valor

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        attrs = super().validate(attrs)
        permissao = self._permissao_catalogo
        if attrs["tipo"] == PermissaoIndividual.Tipo.ADICIONAL and permissao.restricao_obrigatoria:
            raise serializers.ValidationError(
                {
                    "permissao": (
                        "Restrição obrigatória de segurança da plataforma (USR-020): "
                        "não pode ser concedida como adicional."
                    )
                }
            )
        if PermissaoIndividual.objects.filter(
            vinculo=attrs["vinculo"],
            permissao=permissao,
        ).exists():
            raise serializers.ValidationError(
                {"permissao": "Já existe permissão individual para esta operação neste vínculo."}
            )
        attrs["permissao_catalogo"] = permissao
        return attrs

    def create(self, validated_data: dict[str, Any]) -> PermissaoIndividual:
        return PermissaoIndividual.objects.create(
            vinculo=validated_data["vinculo"],
            permissao=validated_data["permissao_catalogo"],
            tipo=validated_data["tipo"],
        )


class RemocaoPermissaoIndividualSerializer(VinculoAlvoSerializer):
    """Resolve a permissão individual que será removida."""

    permissao = serializers.CharField(max_length=120)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        attrs = super().validate(attrs)
        concessao = PermissaoIndividual.objects.filter(
            vinculo=attrs["vinculo"],
            permissao__codigo=attrs["permissao"],
        ).first()
        if concessao is None:
            raise serializers.ValidationError(
                {"permissao": "Permissão individual não encontrada neste vínculo."}
            )
        attrs["concessao"] = concessao
        return attrs


class DesativacaoUsuarioAdminSerializer(serializers.Serializer):
    """Valida usuário vinculado à organização antes da desativação global."""

    usuario_id = serializers.IntegerField(min_value=1)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        vinculo = (
            VinculoOrganizacao.objects.filter(
                organizacao=self.context["organizacao"],
                usuario_id=attrs["usuario_id"],
            )
            .exclude(estado=VinculoOrganizacao.Estado.REMOVIDO)
            .select_related("usuario")
            .first()
        )
        if vinculo is None:
            raise serializers.ValidationError(
                {"usuario_id": "Usuário sem vínculo nesta organização."}
            )
        attrs["vinculo"] = vinculo
        attrs["usuario"] = vinculo.usuario
        return attrs
