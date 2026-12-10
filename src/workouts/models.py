
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from exercises.models import Exercicio


class Treino(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="treinos"
    )

    nome = models.CharField(max_length=150)

    criado_em = models.DateTimeField(auto_now_add=True)

    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "treino"
        verbose_name = "Treino"
        verbose_name_plural = "Treinos"
        ordering = ["-atualizado_em"]

    def __str__(self):
        return self.nome


class TreinoExercicio(models.Model):

    treino = models.ForeignKey(
        Treino,
        on_delete=models.CASCADE,
        related_name="exercicios"
    )

    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.PROTECT,
        related_name="treinos_associados"
    )

    posicao = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    class Meta:
        db_table = "treino_exercicio"
        verbose_name = "Exercício do treino"
        verbose_name_plural = "Exercícios do treino"
        ordering = ["posicao"]

        constraints = [
            models.UniqueConstraint(
                fields=["treino", "posicao"],
                name="treino_exercicio_posicao_unica"
            ),
            models.CheckConstraint(
                condition=models.Q(posicao__gte=1),
                name="treino_exercicio_posicao_positiva"
            )
        ]

    def clean(self):
        super().clean()

        if self.treino_id and self.exercicio_id:

            treino = Treino.objects.filter(
                pk=self.treino_id
            ).first()

            exercicio = Exercicio.objects.filter(
                pk=self.exercicio_id
            ).first()

            if treino and exercicio:
                if (
                    exercicio.origem == Exercicio.Origem.PESSOAL
                    and exercicio.usuario_id != treino.usuario_id
                ):
                    raise ValidationError({
                        "exercicio": (
                            "Este exercício pertence a outro usuário."
                        )
                    })

    def __str__(self):
        return f"{self.treino.nome} - {self.exercicio.nome}"


class SessaoTreino(models.Model):

    class Status(models.TextChoices):
        EM_ANDAMENTO = "em_andamento", "Em andamento"
        CONCLUIDA = "concluida", "Concluída"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sessoes"
    )

    treino = models.ForeignKey(
        Treino,
        on_delete=models.PROTECT,
        related_name="sessoes"
    )

    iniciado_em = models.DateTimeField(
        default=timezone.now
    )

    finalizado_em = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.EM_ANDAMENTO
    )

    class Meta:
        db_table = "sessao_treino"
        verbose_name = "Sessão de treino"
        verbose_name_plural = "Sessões de treino"
        ordering = ["-iniciado_em"]

        indexes = [
            models.Index(
                fields=["usuario", "status", "iniciado_em"],
                name="sessao_usuario_status_idx"
            )
        ]

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(
                        status="em_andamento",
                        finalizado_em__isnull=True
                    )
                    | models.Q(
                        status="concluida",
                        finalizado_em__isnull=False,
                        finalizado_em__gte=models.F("iniciado_em")
                    )
                ),
                name="sessao_status_horarios_validos"
            )
        ]

    def clean(self):
        super().clean()

        if self.treino_id and self.usuario_id:
            if not Treino.objects.filter(
                pk=self.treino_id,
                usuario_id=self.usuario_id
            ).exists():
                raise ValidationError({
                    "treino": "O treino não pertence ao usuário da sessão."
                })

        if self.status == self.Status.EM_ANDAMENTO:
            if self.finalizado_em is not None:
                raise ValidationError({
                    "finalizado_em": (
                        "Uma sessão em andamento não possui término."
                    )
                })

        elif self.status == self.Status.CONCLUIDA:
            if not self.finalizado_em:
                raise ValidationError({
                    "finalizado_em": "Informe o término da sessão."
                })

            if (
                self.iniciado_em
                and self.finalizado_em < self.iniciado_em
            ):
                raise ValidationError({
                    "finalizado_em": (
                        "O término não pode ser anterior ao início."
                    )
                })

    @property
    def duracao_minutos(self):
        if self.finalizado_em:
            diferenca = self.finalizado_em - self.iniciado_em
            return int(diferenca.total_seconds() / 60)

        return None

    def __str__(self):
        return f"{self.treino.nome} - {self.get_status_display()}"


class SessaoExercicio(models.Model):

    sessao_treino = models.ForeignKey(
        SessaoTreino,
        on_delete=models.CASCADE,
        related_name="exercicios"
    )

    exercicio = models.ForeignKey(
        Exercicio,
        on_delete=models.PROTECT,
        related_name="sessoes_registradas"
    )

    treino_exercicio = models.ForeignKey(
        TreinoExercicio,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registros_sessao"
    )

    posicao = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    class Meta:
        db_table = "sessao_exercicio"
        verbose_name = "Exercício da sessão"
        verbose_name_plural = "Exercícios da sessão"
        ordering = ["posicao"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(posicao__gte=1),
                name="sessao_exercicio_posicao_positiva"
            )
        ]

    def clean(self):
        super().clean()

        if not self.sessao_treino_id or not self.exercicio_id:
            return

        sessao = SessaoTreino.objects.filter(
            pk=self.sessao_treino_id
        ).first()

        exercicio = Exercicio.objects.filter(
            pk=self.exercicio_id
        ).first()

        if not sessao or not exercicio:
            return

        if sessao.status == SessaoTreino.Status.CONCLUIDA:
            raise ValidationError(
                "Uma sessão concluída não pode ser modificada."
            )

        if (
            exercicio.origem == Exercicio.Origem.PESSOAL
            and exercicio.usuario_id != sessao.usuario_id
        ):
            raise ValidationError({
                "exercicio": "Este exercício pertence a outro usuário."
            })

        if self.treino_exercicio_id:
            if not TreinoExercicio.objects.filter(
                pk=self.treino_exercicio_id,
                treino_id=sessao.treino_id,
                exercicio_id=self.exercicio_id
            ).exists():
                raise ValidationError({
                    "treino_exercicio": (
                        "O exercício não corresponde ao treino da sessão."
                    )
                })

    def __str__(self):
        return self.exercicio.nome


class Serie(models.Model):

    sessao_exercicio = models.ForeignKey(
        SessaoExercicio,
        on_delete=models.CASCADE,
        related_name="series"
    )

    numero = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    repeticoes = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    carga_kg = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    class Meta:
        db_table = "serie"
        verbose_name = "Série"
        verbose_name_plural = "Séries"
        ordering = ["numero"]

        constraints = [
            models.UniqueConstraint(
                fields=["sessao_exercicio", "numero"],
                name="serie_numero_unico"
            ),
            models.CheckConstraint(
                condition=models.Q(numero__gte=1),
                name="serie_numero_positivo"
            ),
            models.CheckConstraint(
                condition=models.Q(repeticoes__gte=1),
                name="serie_repeticoes_positivas"
            ),
            models.CheckConstraint(
                condition=models.Q(carga_kg__gte=0),
                name="serie_carga_nao_negativa"
            )
        ]

    @property
    def volume_kg(self):
        return self.carga_kg * self.repeticoes

    def clean(self):
        super().clean()

        if self.sessao_exercicio_id:
            if SessaoExercicio.objects.filter(
                pk=self.sessao_exercicio_id,
                sessao_treino__status=SessaoTreino.Status.CONCLUIDA
            ).exists():
                raise ValidationError(
                    "Não é permitido modificar séries de sessões concluídas."
                )

    def __str__(self):
        return (
            f"Série {self.numero} - "
            f"{self.repeticoes} repetições - "
            f"{self.carga_kg} kg"
        )
