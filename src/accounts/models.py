
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("O e-mail é obrigatório.")

        email = self.normalize_email(email).strip().lower()

        usuario = self.model(email=email, **extra_fields)
        usuario.set_password(password)
        usuario.save(using=self._db)

        return usuario

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("perfil", "usuario")

        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("perfil", "administrador")

        if extra_fields["is_staff"] is not True:
            raise ValueError("O administrador deve possuir is_staff=True.")

        if extra_fields["is_superuser"] is not True:
            raise ValueError("O superusuário deve possuir is_superuser=True.")

        if extra_fields["perfil"] != "administrador":
            raise ValueError("Perfil administrativo obrigatório.")

        return self._create_user(email, password, **extra_fields)


class Usuario(AbstractUser):

    class Perfil(models.TextChoices):
        USUARIO = "usuario", "Usuário"
        ADMINISTRADOR = "administrador", "Administrador"

    username = None
    first_name = None
    last_name = None

    email = models.EmailField(
        "e-mail",
        unique=True
    )

    nome = models.CharField(
        "nome completo",
        max_length=150
    )

    perfil = models.CharField(
        max_length=20,
        choices=Perfil.choices,
        default=Perfil.USUARIO
    )

    is_active = models.BooleanField(
        "ativo",
        default=True,
        db_column="ativo"
    )

    date_joined = models.DateTimeField(
        "criado em",
        default=timezone.now,
        db_column="criado_em"
    )

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome"]

    class Meta:
        db_table = "usuario"
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"
        ordering = ["nome"]

        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="usuario_email_unico_ci"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        perfil="usuario",
                        is_staff=False,
                        is_superuser=False
                    )
                    | models.Q(
                        perfil="administrador",
                        is_staff=True
                    )
                ),
                name="usuario_perfil_permissoes_validas"
            )
        ]

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def get_full_name(self):
        return self.nome

    def get_short_name(self):
        return self.nome.split()[0] if self.nome else self.email

    def __str__(self):
        return self.email
