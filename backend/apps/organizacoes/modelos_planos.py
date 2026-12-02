"""Modelos de planos comerciais, recursos configuráveis e assinaturas."""

import json
from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.serializers.json import DjangoJSONEncoder
from django.db import models, transaction
from django.utils import timezone

from apps.comum.modelos import ModeloTenant
from apps.organizacoes.modelos_uso import RegistroUso  # noqa: F401


def retrato(instancia):
    """Retrato apenas de campos comerciais, sem dados pessoais."""
    return json.loads(
        json.dumps(
            {
                campo.attname: getattr(instancia, campo.attname)
                for campo in instancia._meta.concrete_fields
            },
            cls=DjangoJSONEncoder,
        )
    )


def restricoes_acesso_padrao() -> dict:
    """Política de restrição por estado quando o plano não customiza (ORG-030)."""
    return {
        "teste": "acesso_normal",
        "ativa": "acesso_normal",
        "suspensa": "bloqueio_total",
        "cancelada": "bloqueio_total",
    }


def registrar_historico(assinatura, tipo, anterior, novo):
    HistoricoAssinatura.objects.create(
        organizacao_id=assinatura.organizacao_id,
        assinatura=assinatura,
        tipo=tipo,
        estado_anterior=anterior,
        estado_novo=novo,
    )


class ConsultaComHistorico(models.QuerySet):
    """Impede escritas em lote que ignorariam validação e histórico de save/delete."""

    def update(self, **kwargs):
        raise ValidationError("Altere registros individualmente para preservar o histórico.")

    def bulk_create(self, objs, **kwargs):
        raise ValidationError("Crie registros individualmente para preservar o histórico.")

    def bulk_update(self, objs, fields, **kwargs):
        raise ValidationError("Altere registros individualmente para preservar o histórico.")

    def delete(self):
        raise ValidationError("Exclua registros individualmente para preservar o histórico.")


class Recurso(models.Model):
    """Funcionalidade da plataforma habilitável por configuração de plano."""

    codigo = models.SlugField(max_length=100, unique=True, verbose_name="código")
    descricao = models.CharField(max_length=200, verbose_name="descrição")

    class Meta:
        db_table = "plan_features"
        verbose_name = "recurso"
        verbose_name_plural = "recursos"

    def __str__(self) -> str:
        return self.codigo


class Plano(models.Model):
    """Plano comercial configurável (ORG-014 a ORG-018, ORG-034).

    Modelo híbrido (ORG-015): mensalidade por organização com
    `unidades_incluidas` unidades inclusas e adicional de
    `preco_unidade_extra` por unidade excedente.
    """

    objects = ConsultaComHistorico.as_manager()

    nome = models.CharField(max_length=200, unique=True, verbose_name="nome")
    preco_base = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="preço base mensal"
    )
    unidades_incluidas = models.PositiveIntegerField(default=1, verbose_name="unidades incluídas")
    preco_unidade_extra = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="preço por unidade extra",
    )
    limite_unidades = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="limite de unidades"
    )
    limite_profissionais = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="limite de profissionais"
    )
    limite_usuarios = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="limite de usuários"
    )

    class PoliticaLimite(models.TextChoices):
        BLOQUEAR = "bloquear", "Bloquear"
        ALERTAR = "alertar", "Alertar"

    class PoliticaAcesso(models.TextChoices):
        ACESSO_NORMAL = "acesso_normal", "Acesso normal"
        SOMENTE_LEITURA = "somente_leitura", "Somente leitura"
        BLOQUEIO_TOTAL = "bloqueio_total", "Bloqueio total"

    politica_limite = models.CharField(
        max_length=10, choices=PoliticaLimite.choices, default=PoliticaLimite.BLOQUEAR
    )
    dias_teste = models.PositiveIntegerField(default=0, verbose_name="dias de teste gratuito")
    ativacao_automatica = models.BooleanField(default=True)
    bloquear_acesso_suspensa = models.BooleanField(default=True)
    restricoes_acesso = models.JSONField(
        default=restricoes_acesso_padrao,
        verbose_name="restrições de acesso por estado",
        help_text=(
            "Mapa estado da assinatura -> política de restrição "
            "(acesso_normal, somente_leitura, bloqueio_total) consumida pela "
            "camada de acesso (ORG-030)."
        ),
    )

    @transaction.atomic
    def save(self, *args, **kwargs):
        self._validar_restricoes_acesso()
        anterior = type(self).objects.select_for_update().filter(pk=self.pk).first()
        super().save(*args, **kwargs)
        self.refresh_from_db()
        if anterior and retrato(anterior) != retrato(self):
            for assinatura in self.assinaturas.all():
                registrar_historico(assinatura, "plano", retrato(anterior), retrato(self))

    recursos = models.ManyToManyField(
        Recurso,
        through="RecursoDePlano",
        related_name="planos",
        verbose_name="recursos",
    )

    LIMITES = ("limite_unidades", "limite_profissionais", "limite_usuarios")

    class Meta:
        db_table = "plans"
        verbose_name = "plano"
        verbose_name_plural = "planos"

    def __str__(self) -> str:
        return self.nome

    def recurso_habilitado(self, codigo: str) -> bool:
        """Informa se o recurso está habilitado para este plano (ORG-018)."""
        return self.vinculos_recursos.filter(recurso__codigo=codigo, habilitado=True).exists()

    def limite(self, nome_limite: str) -> int | None:
        """Retorna o limite configurado; ``None`` significa ilimitado."""
        if nome_limite not in self.LIMITES:
            raise ValidationError({"limite": "Limite desconhecido."})
        return getattr(self, nome_limite)

    def quantidade_permitida(self, nome_limite: str, quantidade: int) -> bool:
        """Informa se a quantidade respeita o limite configurado."""
        limite = self.limite(nome_limite)
        return limite is None or quantidade <= limite

    def _validar_restricoes_acesso(self) -> None:
        """Garante que a configuração só use estados e políticas conhecidos."""
        if not isinstance(self.restricoes_acesso, dict):
            raise ValidationError({"restricoes_acesso": "Deve ser um mapa estado -> política."})
        estados = set(Assinatura.Estado.values)
        politicas = set(self.PoliticaAcesso.values)
        for estado, politica in self.restricoes_acesso.items():
            if estado not in estados:
                raise ValidationError({"restricoes_acesso": f"Estado desconhecido: {estado}."})
            if politica not in politicas:
                raise ValidationError({"restricoes_acesso": f"Política desconhecida: {politica}."})

    def preco_mensal(self, quantidade_unidades: int = 1) -> Decimal:
        """Mensalidade híbrida: base + adicional por unidade extra (ORG-015)."""
        extras = max(0, quantidade_unidades - self.unidades_incluidas)
        return self.preco_base + extras * self.preco_unidade_extra


class RecursoDePlano(models.Model):
    """Vínculo configurável entre plano e recurso (habilitado/desabilitado)."""

    objects = ConsultaComHistorico.as_manager()

    plano = models.ForeignKey(
        Plano,
        on_delete=models.CASCADE,
        related_name="vinculos_recursos",
        verbose_name="plano",
    )
    recurso = models.ForeignKey(
        Recurso,
        on_delete=models.CASCADE,
        related_name="vinculos_planos",
        verbose_name="recurso",
    )
    habilitado = models.BooleanField(default=True, verbose_name="habilitado")

    class Meta:
        db_table = "plan_feature_configs"
        verbose_name = "recurso do plano"
        verbose_name_plural = "recursos dos planos"
        constraints = [
            models.UniqueConstraint(fields=["plano", "recurso"], name="recurso_unico_por_plano")
        ]

    def __str__(self) -> str:
        estado = "habilitado" if self.habilitado else "desabilitado"
        return f"{self.recurso.codigo} {estado} em {self.plano.nome}"

    @transaction.atomic
    def save(self, *args, **kwargs):
        anterior = type(self).objects.select_for_update().filter(pk=self.pk).first()
        super().save(*args, **kwargs)
        self.refresh_from_db()
        antigo = retrato(anterior) if anterior else {}
        if antigo != retrato(self):
            planos = {self.plano_id}
            if anterior:
                planos.add(anterior.plano_id)
            for assinatura in Assinatura.objects.filter(plano_id__in=planos):
                registrar_historico(assinatura, "plano", antigo, retrato(self))

    @transaction.atomic
    def delete(self, *args, **kwargs):
        for assinatura in self.plano.assinaturas.all():
            registrar_historico(assinatura, "plano", retrato(self), {})
        return super().delete(*args, **kwargs)


class Assinatura(ModeloTenant):
    """Vínculo da organização ao plano contratado."""

    class Estado(models.TextChoices):
        TESTE = "teste", "Em teste"
        ATIVA = "ativa", "Ativa"
        SUSPENSA = "suspensa", "Suspensa"
        CANCELADA = "cancelada", "Cancelada"

    objects = ConsultaComHistorico.as_manager()

    plano = models.ForeignKey(
        Plano,
        on_delete=models.PROTECT,
        related_name="assinaturas",
        verbose_name="plano",
    )
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.ATIVA,
        verbose_name="estado",
    )
    inicio = models.DateField(default=timezone.localdate, verbose_name="início")
    fim_teste = models.DateField(null=True, blank=True, verbose_name="fim do período de teste")

    class Meta:
        db_table = "organization_subscriptions"
        verbose_name = "assinatura"
        verbose_name_plural = "assinaturas"

    def __str__(self) -> str:
        return f"{self.organizacao} - {self.plano}"

    confirmada = models.BooleanField(default=False)
    valor_cobranca = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))

    TRANSICOES = {
        Estado.TESTE: {Estado.ATIVA, Estado.SUSPENSA, Estado.CANCELADA},
        Estado.ATIVA: {Estado.SUSPENSA, Estado.CANCELADA},
        Estado.SUSPENSA: {Estado.ATIVA, Estado.CANCELADA},
        Estado.CANCELADA: set(),
    }

    @transaction.atomic
    def save(self, *args, **kwargs):
        anterior = (
            type(self)
            .objects.select_for_update()
            .filter(pk=self.pk, organizacao_id=self.organizacao_id)
            .first()
        )
        if not self._state.adding and not anterior:
            raise ValidationError({"organizacao": "Não é permitido transferir a assinatura."})
        if (
            not anterior
            and self._state.adding
            and self.inicio
            and self.plano_id
            and self.plano.dias_teste
        ):
            self.fim_teste = self.inicio + timedelta(days=self.plano.dias_teste)
            if self.estado == self.Estado.ATIVA and self.em_periodo_teste():
                self.estado = self.Estado.TESTE
        if self.estado not in self.Estado.values:
            raise ValidationError({"estado": "Estado desconhecido."})
        if anterior and self.estado != anterior.estado:
            if self.estado not in self.TRANSICOES[anterior.estado]:
                raise ValidationError({"estado": "Transição de estado inválida."})
            if self.estado == self.Estado.ATIVA and not self.confirmada:
                raise ValidationError(
                    {"confirmada": "Ativação exige confirmação comercial ou pagamento."}
                )
        super().save(*args, **kwargs)
        self.refresh_from_db()
        novo = retrato(self)
        antigo = retrato(anterior) if anterior else {}
        if antigo != novo:
            tipo = "contratacao" if not anterior else "assinatura"
            if anterior and anterior.plano_id != self.plano_id:
                tipo = "plano"
            elif anterior and anterior.valor_cobranca != self.valor_cobranca:
                tipo = "cobranca"
            registrar_historico(self, tipo, antigo, novo)

    def em_periodo_teste(self, referencia: date | None = None) -> bool:
        """Informa se a assinatura está no período de teste configurado."""
        if not self.fim_teste:
            return False
        return (referencia or timezone.localdate()) < self.fim_teste

    def politica_acesso(self) -> str:
        """Política de restrição vigente para o estado atual (ORG-030).

        A configuração vem de ``plano.restricoes_acesso``; em suspensão, o
        interruptor ``bloquear_acesso_suspensa`` desligado libera acesso
        normal independentemente do mapa.
        """
        if self.estado == self.Estado.SUSPENSA and not self.plano.bloquear_acesso_suspensa:
            return str(Plano.PoliticaAcesso.ACESSO_NORMAL)
        padrao = restricoes_acesso_padrao()
        restricoes = self.plano.restricoes_acesso or {}
        return restricoes.get(self.estado, padrao[self.estado])

    def uso_unidades(self) -> int:
        """Quantidade de unidades já registradas pela organização."""
        from apps.organizacoes.modelos import Unidade

        return Unidade.objects.filter(organizacao=self.organizacao).count()

    def permite_nova_unidade(self) -> bool:
        """Verifica o limite de unidades do plano contra o uso atual."""
        return self.plano.politica_limite == Plano.PoliticaLimite.ALERTAR or (
            self.plano.quantidade_permitida("limite_unidades", self.uso_unidades() + 1)
        )

    def incluir_unidade(self, nome: str):
        """Cria unidade respeitando o limite configurado no plano."""
        from apps.organizacoes.servicos import cadastrar_unidade

        return cadastrar_unidade(organizacao=self.organizacao, nome=nome)


class HistoricoAssinatura(ModeloTenant):
    """Eventos comerciais com retratos anterior/novo e instante da alteração."""

    assinatura = models.ForeignKey(Assinatura, on_delete=models.PROTECT, related_name="historico")
    tipo = models.CharField(max_length=30)
    estado_anterior = models.JSONField(default=dict)
    estado_novo = models.JSONField(default=dict)
    quando = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        db_table = "subscription_history"
        ordering = ["quando", "pk"]


class ItemAssinatura(ModeloTenant):
    """Componente de cobrança contratado, por exemplo unidade extra."""

    objects = ConsultaComHistorico.as_manager()

    assinatura = models.ForeignKey(Assinatura, on_delete=models.PROTECT, related_name="itens")
    descricao = models.CharField(max_length=200)
    quantidade = models.PositiveIntegerField(default=1)
    valor_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "subscription_items"

    def clean(self):
        super().clean()
        if self.assinatura.organizacao_id != self.organizacao_id:
            raise ValidationError({"assinatura": "Assinatura de outra organização."})
        if self.quantidade < 1 or self.valor_unitario < 0:
            raise ValidationError("Quantidade positiva e valor não negativo são obrigatórios.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        self.full_clean()
        anterior = (
            type(self)
            .objects.select_for_update()
            .filter(pk=self.pk, organizacao_id=self.organizacao_id)
            .first()
        )
        if not self._state.adding and (
            not anterior or anterior.assinatura_id != self.assinatura_id
        ):
            raise ValidationError("Não é permitido transferir itens entre assinaturas.")
        super().save(*args, **kwargs)
        self.refresh_from_db()
        antigo = retrato(anterior) if anterior else {}
        if antigo != retrato(self):
            registrar_historico(self.assinatura, "cobranca", antigo, retrato(self))

    @transaction.atomic
    def delete(self, *args, **kwargs):
        registrar_historico(self.assinatura, "cobranca", retrato(self), {})
        return super().delete(*args, **kwargs)
