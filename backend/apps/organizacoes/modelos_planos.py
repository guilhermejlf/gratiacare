"""Modelos de planos comerciais, recursos configuráveis e assinaturas."""

from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.comum.modelos import ModeloTenant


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
    dias_teste = models.PositiveIntegerField(default=0, verbose_name="dias de teste gratuito")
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

    def preco_mensal(self, quantidade_unidades: int = 1) -> Decimal:
        """Mensalidade híbrida: base + adicional por unidade extra (ORG-015)."""
        extras = max(0, quantidade_unidades - self.unidades_incluidas)
        return self.preco_base + extras * self.preco_unidade_extra


class RecursoDePlano(models.Model):
    """Vínculo configurável entre plano e recurso (habilitado/desabilitado)."""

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


class Assinatura(ModeloTenant):
    """Vínculo da organização ao plano contratado."""

    class Estado(models.TextChoices):
        TESTE = "teste", "Em teste"
        ATIVA = "ativa", "Ativa"
        SUSPENSA = "suspensa", "Suspensa"
        CANCELADA = "cancelada", "Cancelada"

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

    def save(self, *args, **kwargs):
        if self.inicio and self.plano_id and self.plano.dias_teste:
            self.fim_teste = self.inicio + timedelta(days=self.plano.dias_teste)
            if self.estado == self.Estado.ATIVA and self.em_periodo_teste():
                self.estado = self.Estado.TESTE
        super().save(*args, **kwargs)

    def em_periodo_teste(self, referencia: date | None = None) -> bool:
        """Informa se a assinatura está no período de teste configurado."""
        if not self.fim_teste:
            return False
        return (referencia or timezone.localdate()) < self.fim_teste

    def uso_unidades(self) -> int:
        """Quantidade de unidades já registradas pela organização."""
        from apps.organizacoes.modelos import Unidade

        return Unidade.objects.filter(organizacao=self.organizacao).count()

    def permite_nova_unidade(self) -> bool:
        """Verifica o limite de unidades do plano contra o uso atual."""
        return self.plano.quantidade_permitida("limite_unidades", self.uso_unidades() + 1)

    def incluir_unidade(self, nome: str):
        """Cria unidade respeitando o limite configurado no plano."""
        if not self.permite_nova_unidade():
            raise ValidationError({"unidades": "Limite de unidades do plano atingido."})
        from apps.organizacoes.modelos import Unidade

        return Unidade.objects.create(organizacao=self.organizacao, nome=nome)
