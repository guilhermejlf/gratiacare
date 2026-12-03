"""Modelos de perfis, permissões granulares e permissões individuais.

Decisões de desenho (USR-011 a USR-020, USR-023/024):

- `Permissao` é o catálogo global de operações, com código único legível
  `modulo.operacao` (ex.: `financeiro.receber`). Módulos iniciais, coerentes
  com o produto: `organizacoes` (estrutura e unidades), `usuarios` (vínculos
  e perfis), `recepcao` (pacientes, agenda e atendimentos), `prontuario`
  (registros clínicos), `financeiro` (cobranças e caixa), `relatorios` e
  `plataforma` (administração SaaS).
- `Perfil` é predefinido (global, sem organização) ou personalizado
  (vinculado a uma organização). Perfis personalizados jamais recebem
  permissões marcadas como `restricao_obrigatoria` — ver USR-020 abaixo.
- Restrições obrigatórias de segurança (USR-020): o catálogo marca com
  `restricao_obrigatoria=True` as operações de segurança da plataforma
  (ex.: `plataforma.administrar`). `PerfilPermissao` rejeita a concessão
  dessas permissões a perfis personalizados e `PermissaoIndividual` rejeita
  concedê-las como adicional. Assim, autenticação, isolamento de tenant e
  administração da plataforma não podem ser contornados por configuração
  da organização: a operação é rejeitada na gravação.
- Vínculo com `VinculoOrganizacao.perfil` (texto): o campo texto guarda o
  **nome** do `Perfil`. A resolução (`resolver_perfil`) procura primeiro um
  perfil personalizado da própria organização com aquele nome e, na
  ausência, o predefinido global de mesmo nome. A materialização em FK
  fica para tarefa futura de API (não destrutiva, pois o texto é derivável
  do nome); nesta tarefa o texto é a referência documentada.
- `permissoes_efetivas` combina perfil + permissões individuais: adicionais
  ampliam, restritivas removem — e a restritiva prevalece sobre a adicional
  da mesma operação, pois restrição é decisão de segurança (USR-014).
- Profissão/categoria profissional não participa de nenhum campo ou regra
  deste módulo: permissões derivam exclusivamente de perfil e concessões
  individuais (USR-023/024).
"""

from django.core.exceptions import ValidationError
from django.db import models

from apps.usuarios.modelos_vinculos import VinculoOrganizacao

OPERACOES_POR_MODULO: dict[str, list[str]] = {
    "organizacoes": ["visualizar", "cadastrar", "editar"],
    "usuarios": ["visualizar", "cadastrar", "editar", "cancelar"],
    "recepcao": ["visualizar", "cadastrar", "editar", "cancelar"],
    "prontuario": ["visualizar", "cadastrar", "editar"],
    "financeiro": [
        "visualizar",
        "cadastrar",
        "editar",
        "cancelar",
        "receber",
        "estornar",
        "fechar_caixa",
        "exportar",
    ],
    "relatorios": ["visualizar", "exportar"],
    "plataforma": ["administrar"],
}

RESTRICOES_OBRIGATORIAS: set[str] = {"plataforma.administrar"}


class Permissao(models.Model):
    """Operação do catálogo global, identificada por `modulo.operacao`."""

    codigo = models.CharField(max_length=120, unique=True, verbose_name="código")
    descricao = models.CharField(max_length=200, verbose_name="descrição")
    restricao_obrigatoria = models.BooleanField(
        default=False,
        verbose_name="restrição obrigatória",
        help_text=(
            "Operação de segurança da plataforma (USR-020): não pode ser "
            "concedida a perfis personalizados nem como permissão individual "
            "adicional."
        ),
    )

    class Meta:
        db_table = "permissions_catalog"
        verbose_name = "permissão"
        verbose_name_plural = "permissões"

    def __str__(self) -> str:
        return self.codigo

    @property
    def modulo(self) -> str:
        return self.codigo.split(".", 1)[0]


class Perfil(models.Model):
    """Perfil de acesso: predefinido global ou personalizado por organização."""

    class Tipo(models.TextChoices):
        PREDEFINIDO = "predefinido", "Predefinido"
        PERSONALIZADO = "personalizado", "Personalizado"

    nome = models.CharField(max_length=100, verbose_name="nome")
    tipo = models.CharField(
        max_length=20,
        choices=Tipo.choices,
        default=Tipo.PERSONALIZADO,
        verbose_name="tipo",
    )
    organizacao = models.ForeignKey(
        "organizacoes.Organizacao",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="perfis_personalizados",
        verbose_name="organização",
    )
    ativo = models.BooleanField(default=True, verbose_name="ativo")

    class Meta:
        db_table = "profiles"
        verbose_name = "perfil"
        verbose_name_plural = "perfis"
        constraints = [
            models.UniqueConstraint(
                fields=["nome", "organizacao"],
                name="perfil_nome_unico_por_organizacao",
            ),
            models.UniqueConstraint(
                fields=["nome"],
                condition=models.Q(organizacao__isnull=True),
                name="perfil_predefinido_nome_unico",
            ),
        ]

    def __str__(self) -> str:
        return self.nome

    def clean(self) -> None:
        super().clean()
        if self.tipo == self.Tipo.PREDEFINIDO and self.organizacao_id:
            raise ValidationError({"organizacao": "Perfil predefinido é global, sem organização."})
        if self.tipo == self.Tipo.PERSONALIZADO and not self.organizacao_id:
            raise ValidationError({"organizacao": "Perfil personalizado exige uma organização."})

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)

    def codigos_permissoes(self) -> set[str]:
        """Códigos das permissões configuradas neste perfil."""
        return set(self.vinculos_permissoes.values_list("permissao__codigo", flat=True))


class PerfilPermissao(models.Model):
    """Vínculo configurável entre perfil e permissão do catálogo (USR-013)."""

    perfil = models.ForeignKey(
        Perfil,
        on_delete=models.CASCADE,
        related_name="vinculos_permissoes",
        verbose_name="perfil",
    )
    permissao = models.ForeignKey(
        Permissao,
        on_delete=models.PROTECT,
        related_name="vinculos_perfis",
        verbose_name="permissão",
    )

    class Meta:
        db_table = "profile_permissions"
        verbose_name = "permissão do perfil"
        verbose_name_plural = "permissões dos perfis"
        constraints = [
            models.UniqueConstraint(
                fields=["perfil", "permissao"],
                name="permissao_unica_por_perfil",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.permissao.codigo} em {self.perfil.nome}"

    def clean(self) -> None:
        super().clean()
        if (
            self.perfil_id
            and self.permissao_id
            and self.perfil.tipo == Perfil.Tipo.PERSONALIZADO
            and self.permissao.restricao_obrigatoria
        ):
            raise ValidationError(
                {
                    "permissao": (
                        "Restrição obrigatória de segurança da plataforma (USR-020): "
                        "perfis personalizados não podem receber esta operação."
                    )
                }
            )

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)


class PermissaoIndividual(models.Model):
    """Exceção individual por vínculo organizacional (USR-014).

    `adicional` concede uma operação que o perfil não tem; `restritiva`
    remove uma operação que o perfil teria. A restritiva prevalece sobre
    a adicional na composição das permissões efetivas.
    """

    class Tipo(models.TextChoices):
        ADICIONAL = "adicional", "Adicional"
        RESTRITIVA = "restritiva", "Restritiva"

    vinculo = models.ForeignKey(
        VinculoOrganizacao,
        on_delete=models.CASCADE,
        related_name="permissoes_individuais",
        verbose_name="vínculo organizacional",
    )
    permissao = models.ForeignKey(
        Permissao,
        on_delete=models.PROTECT,
        related_name="concessoes_individuais",
        verbose_name="permissão",
    )
    tipo = models.CharField(max_length=20, choices=Tipo.choices, verbose_name="tipo")

    class Meta:
        db_table = "individual_permissions"
        verbose_name = "permissão individual"
        verbose_name_plural = "permissões individuais"
        constraints = [
            models.UniqueConstraint(
                fields=["vinculo", "permissao"],
                name="permissao_individual_unica_por_vinculo",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.permissao.codigo} ({self.tipo}) de {self.vinculo}"

    def clean(self) -> None:
        super().clean()
        if (
            self.permissao_id
            and self.tipo == self.Tipo.ADICIONAL
            and self.permissao.restricao_obrigatoria
        ):
            raise ValidationError(
                {
                    "permissao": (
                        "Restrição obrigatória de segurança da plataforma (USR-020): "
                        "não pode ser concedida como permissão individual adicional."
                    )
                }
            )

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)


def resolver_perfil(vinculo: VinculoOrganizacao) -> Perfil | None:
    """Resolve o texto `VinculoOrganizacao.perfil` para um `Perfil`.

    Precedência: perfil personalizado ativo da própria organização com o
    nome informado; na ausência, o predefinido global ativo de mesmo nome.
    """
    if not vinculo.perfil:
        return None
    personalizado = Perfil.objects.filter(
        nome=vinculo.perfil,
        organizacao_id=vinculo.organizacao_id,
        tipo=Perfil.Tipo.PERSONALIZADO,
        ativo=True,
    ).first()
    if personalizado:
        return personalizado
    return Perfil.objects.filter(
        nome=vinculo.perfil,
        tipo=Perfil.Tipo.PREDEFINIDO,
        ativo=True,
    ).first()


def permissoes_efetivas(vinculo: VinculoOrganizacao) -> set[str]:
    """Composição das permissões do vínculo (USR-014/015/016).

    Perfil resolvido + adicionais individuais - restritivas individuais;
    a restritiva prevalece sobre a adicional da mesma operação.
    """
    perfil = resolver_perfil(vinculo)
    codigos = perfil.codigos_permissoes() if perfil else set()
    adicionais: set[str] = set()
    restritivas: set[str] = set()
    for individual in vinculo.permissoes_individuais.select_related("permissao"):
        if individual.tipo == PermissaoIndividual.Tipo.ADICIONAL:
            adicionais.add(individual.permissao.codigo)
        else:
            restritivas.add(individual.permissao.codigo)
    return (codigos | adicionais) - restritivas


def usuario_pode(vinculo: VinculoOrganizacao, codigo: str) -> bool:
    """Compatibilidade da T-03-02 delegando ao motor central de autorização.

    A assinatura atual do motor recebe usuário, organização, módulo e
    operação; esta função preserva o uso por vínculo + código completo sem
    duplicar a regra de resolução.
    """
    modulo, separador, operacao = codigo.partition(".")
    if not separador:
        return False
    from apps.usuarios.autorizacao import usuario_pode as usuario_pode_no_contexto

    return usuario_pode_no_contexto(
        vinculo.usuario,
        vinculo.organizacao,
        modulo,
        operacao,
    )
