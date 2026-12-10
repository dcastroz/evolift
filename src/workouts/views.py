from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import Count, Max
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from . import services as s
from .forms import TreinoForm, AdicionarForm, SerieForm
from .models import Treino, SessaoTreino, SessaoExercicio, Serie


@login_required
def lista(request):
    q = request.GET.get('q', '').strip()[:200]
    treinos = Treino.objects.filter(usuario=request.user, nome__icontains=q).annotate(total=Count('exercicios'))
    return render(request, 'workouts/lista.html', {'treinos': treinos, 'busca': q})


@login_required
@require_http_methods(['GET', 'POST'])
def formulario(request, pk=None):
    treino = s.treino_proprio(request.user, pk) if pk else Treino(usuario=request.user)
    form = TreinoForm(request.POST if request.method == 'POST' else None, instance=treino)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('treino_detalhe', pk=treino.pk)
    return render(request, 'formulario.html', {'form': form, 'titulo': 'Editar treino' if pk else 'Novo treino', 'voltar': 'treinos'})


@login_required
def detalhe(request, pk):
    treino = s.treino_proprio(request.user, pk)
    return render(request, 'workouts/detalhe.html', {'treino': treino, 'itens': treino.exercicios.select_related('exercicio'), 'form': AdicionarForm(request.user)})


@login_required
@require_POST
def excluir(request, pk):
    treino = s.treino_proprio(request.user, pk)
    try:
        treino.delete()
        messages.success(request, 'Treino excluído.')
    except ProtectedError:
        messages.error(request, 'Treino com histórico não pode ser excluído.')
    return redirect('treinos')


@login_required
@require_POST
def adicionar(request, pk):
    treino = s.treino_proprio(request.user, pk)
    form = AdicionarForm(request.user, request.POST)
    if form.is_valid():
        try:
            s.adicionar_ao_treino(request.user, pk, form.cleaned_data['exercicio'].pk, form.cleaned_data['posicao'])
            return redirect('treino_detalhe', pk=pk)
        except (ValidationError, IntegrityError, s.Conflito) as exc:
            form.add_error(None, str(exc))
    return render(request, 'workouts/detalhe.html', {'treino': treino, 'itens': treino.exercicios.select_related('exercicio'), 'form': form})


@login_required
@require_POST
def remover(request, pk, item):
    treino = s.treino_proprio(request.user, pk)
    get_object_or_404(treino.exercicios, pk=item).delete()
    return redirect('treino_detalhe', pk=pk)


@login_required
@require_POST
def iniciar(request, pk):
    sessao = s.iniciar(request.user, pk, copiar=True)
    return redirect('sessao', pk=sessao.pk)


@login_required
def sessao(request, pk):
    objeto = s.sessao_propria(request.user, pk)
    if objeto.status == 'concluida':
        return render(request, 'workouts/resumo.html', {'sessao': objeto, 'resumo': s.resumo(objeto)})
    itens = list(objeto.exercicios.select_related('exercicio').prefetch_related('series'))
    for item in itens:
        item.proximo = max((x.numero for x in item.series.all()), default=0) + 1
    return render(request, 'workouts/sessao.html', {'sessao': objeto, 'itens': itens, 'form': AdicionarForm(request.user)})


@login_required
@require_POST
def sessao_adicionar(request, pk):
    objeto = s.sessao_propria(request.user, pk)
    form = AdicionarForm(request.user, request.POST)
    if form.is_valid():
        try:
            pos = form.cleaned_data['posicao'] or (objeto.exercicios.aggregate(v=Max('posicao'))['v'] or 0) + 1
            s.adicionar_exercicio(request.user, pk, form.cleaned_data['exercicio'].pk, pos)
        except (ValidationError, IntegrityError, s.Conflito) as exc:
            messages.error(request, str(exc))
    else:
        messages.error(request, 'Confira o exercício e a posição.')
    return redirect('sessao', pk=pk)


@login_required
@require_POST
def serie(request, pk, item, serie_id=None):
    objeto = s.sessao_propria(request.user, pk)
    exercicio = get_object_or_404(SessaoExercicio, pk=item, sessao_treino=objeto)
    existente = get_object_or_404(Serie, pk=serie_id, sessao_exercicio=exercicio) if serie_id else None
    form = SerieForm(request.POST, instance=existente)
    if form.is_valid():
        try:
            s.registrar_serie(request.user, pk, item, form.cleaned_data, serie_id)
            messages.success(request, 'Série registrada.')
        except (ValidationError, IntegrityError, s.Conflito) as exc:
            messages.error(request, str(exc))
    else:
        messages.error(request, 'Informe número e repetições positivos e carga não negativa (até duas casas decimais).')
    return redirect('sessao', pk=pk)


@login_required
@require_POST
def finalizar(request, pk):
    try:
        s.finalizar(request.user, pk)
        messages.success(request, 'Treino concluído!')
    except (ValidationError, IntegrityError, s.Conflito) as exc:
        messages.error(request, str(exc))
    return redirect('sessao', pk=pk)
