
from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm,
)

from .models import Usuario


class CadastroForm(UserCreationForm):

    class Meta:
        model = Usuario

        fields = (
            "nome",
            "email",
            "password1",
            "password2",
        )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Já existe uma conta com este e-mail."
            )

        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)

        usuario.perfil = Usuario.Perfil.USUARIO
        usuario.is_staff = False
        usuario.is_superuser = False
        usuario.is_active = True

        if commit:
            usuario.save()

        return usuario


class LoginForm(AuthenticationForm):

    username = forms.EmailField(
        label="E-mail",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "Seu e-mail",
                "autocomplete": "email",
                "autofocus": True,
            }
        ),
    )

    password = forms.CharField(
        label="Senha",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Sua senha",
                "autocomplete": "current-password",
            }
        ),
    )
