
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Exercicio(models.Model):

    class Origem(models.TextChoices):
        PESSOAL = "pessoal", "Pessoal"
        GERAL = "geral", "Catálogo geral"
        WGER = "wger", "Wger"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="exercicios_pessoais"
    )

    nome = models.CharField(max_length=200)

    descricao = models.TextField(blank=True)

    grupo_muscular = models.CharField(
        max_length=100
    )

    equipamento = models.CharField(
        max_length=100,
        blank=True
    )

    origem = models.CharField(
        max_length=10,
        choices=Origem.choices,
        default=Origem.PESSOAL
    )

    id_externo = models.PositiveBigIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    licenca_origem = models.CharField(
        max_length=200,
        blank=True
    )

    url_licenca = models.URLField(
        max_length=500,
        blank=True
    )

    autor_origem = models.TextField(blank=True)

    class Meta:
        db_table = "exercicio"
        verbose_name = "Exercício"
        verbose_name_plural = "Exercícios"
        ordering = ["nome"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(
                        origem="pessoal",
                        usuario__isnull=False
                    )
                    | models.Q(
                        origem__in=["geral", "wger"],
                        usuario__isnull=True
                    )
                ),
                name="exercicio_origem_proprietario_valido"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        origem="wger",
                        id_externo__isnull=False,
                        id_externo__gte=1
                    )
                    | models.Q(
                        origem__in=["pessoal", "geral"],
                        id_externo__isnull=True
                    )
                ),
                name="exercicio_id_externo_valido"
            ),
            models.UniqueConstraint(
                fields=["origem", "id_externo"],
                name="exercicio_origem_id_externo_unico"
            )
        ]

    def clean(self):
        super().clean()

        if self.origem == self.Origem.PESSOAL:
            if not self.usuario_id:
                raise ValidationError({
                    "usuario": "Exercícios pessoais exigem um proprietário."
                })

        elif self.usuario_id:
            raise ValidationError({
                "usuario": "Exercícios de catálogo não possuem proprietário."
            })

        if self.origem == self.Origem.WGER:
            if not self.id_externo:
                raise ValidationError({
                    "id_externo": "Informe o identificador da wger."
                })

        elif self.id_externo is not None:
            raise ValidationError({
                "id_externo": "Identificador reservado aos exercícios externos."
            })

    def __str__(self):
        return self.nome
