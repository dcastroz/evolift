
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render

from workouts.models import SessaoTreino, Treino, Serie

from .forms import CadastroForm, LoginForm


class EvoliftLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


def cadastro(request):

    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":

        form = CadastroForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    usuario = form.save()

            except IntegrityError:
                form.add_error(
                    "email",
                    "Não foi possível cadastrar este e-mail."
                )

            else:
                login(request, usuario)

                messages.success(
                    request,
                    "Sua conta foi criada com sucesso!"
                )

                return redirect("dashboard")

    else:
        form = CadastroForm()

    return render(
        request,
        "accounts/cadastro.html",
        {"form": form},
    )


@login_required
def dashboard(request):

    treinos = Treino.objects.filter(
        usuario=request.user
    )

    sessoes = SessaoTreino.objects.filter(
        usuario=request.user,
        status=SessaoTreino.Status.CONCLUIDA
    )

    series = Serie.objects.filter(sessao_exercicio__sessao_treino__in=sessoes)
    context = {
        "total_series": series.count(),
        "volume": sum((serie.volume_kg for serie in series), 0),
        "sessoes_abertas": request.user.sessoes.filter(status="em_andamento")[:5],
        "total_treinos": treinos.count(),
        "total_sessoes": sessoes.count(),
        "treinos_recentes": treinos[:5],
        "sessoes_recentes": sessoes[:5],
    }

    return render(
        request,
        "dashboard.html",
        context,
    )
