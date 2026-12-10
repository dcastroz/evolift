from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Max
from django.shortcuts import get_object_or_404
from django.utils import timezone
from exercises.services import disponiveis
from .models import Treino, TreinoExercicio, SessaoTreino, SessaoExercicio, Serie


class Conflito(Exception):
    pass


def salvar(obj):
    obj.full_clean()
    obj.save()
    return obj


def treino_proprio(user, pk):
    return get_object_or_404(Treino, pk=pk, usuario=user)


def sessao_propria(user, pk, bloqueio=False):
    qs = SessaoTreino.objects.filter(usuario=user)
    if bloqueio:
        qs = qs.select_for_update()
    return get_object_or_404(qs, pk=pk)


def aberta(sessao):
    if sessao.status != 'em_andamento':
        raise Conflito('Sessão já concluída.')


@transaction.atomic
def adicionar_ao_treino(user, pk, exercicio_id, posicao=None):
    treino = get_object_or_404(Treino.objects.select_for_update(), pk=pk, usuario=user)
    exercicio = get_object_or_404(disponiveis(user), pk=exercicio_id)
    posicao = posicao if posicao is not None else (treino.exercicios.aggregate(v=Max('posicao'))['v'] or 0) + 1
    if treino.exercicios.filter(posicao=posicao).exists():
        raise Conflito('Posição já utilizada.')
    return salvar(TreinoExercicio(treino=treino, exercicio=exercicio, posicao=posicao))


@transaction.atomic
def iniciar(user, treino_id, copiar=False):
    treino = treino_proprio(user, treino_id)
    sessao = salvar(SessaoTreino(usuario=user, treino=treino))
    if copiar:
        for item in treino.exercicios.select_related('exercicio'):
            salvar(SessaoExercicio(sessao_treino=sessao, exercicio=item.exercicio, treino_exercicio=item, posicao=item.posicao))
    return sessao


@transaction.atomic
def adicionar_exercicio(user, sessao_id, exercicio_id, posicao, treino_exercicio_id=None):
    sessao = sessao_propria(user, sessao_id, True)
    aberta(sessao)
    exercicio = get_object_or_404(disponiveis(user), pk=exercicio_id)
    vinculo = None
    if treino_exercicio_id is not None:
        vinculo = get_object_or_404(TreinoExercicio, pk=treino_exercicio_id, treino=sessao.treino, exercicio=exercicio)
    return salvar(SessaoExercicio(sessao_treino=sessao, exercicio=exercicio, posicao=posicao, treino_exercicio=vinculo))


@transaction.atomic
def registrar_serie(user, sessao_id, item_id, dados, serie_id=None):
    sessao = sessao_propria(user, sessao_id, True)
    aberta(sessao)
    item = get_object_or_404(SessaoExercicio, pk=item_id, sessao_treino=sessao)
    serie = get_object_or_404(Serie, pk=serie_id, sessao_exercicio=item) if serie_id else Serie(sessao_exercicio=item)
    for campo in ('numero', 'repeticoes', 'carga_kg'):
        if campo in dados:
            setattr(serie, campo, dados[campo])
    if item.series.filter(numero=serie.numero).exclude(pk=serie.pk).exists():
        raise Conflito('Número de série já utilizado.')
    return salvar(serie)


def resumo(sessao):
    if sessao.status != 'concluida':
        raise Conflito('Conclua a sessão antes de consultar o resumo.')
    exercicios = []
    total = reps = 0
    volume = 0
    for item in sessao.exercicios.select_related('exercicio').prefetch_related('series'):
        series = []
        for s in item.series.all():
            series.append({'number': s.numero, 'repetitions': s.repeticoes, 'load_kg': float(s.carga_kg)})
            total += 1
            reps += s.repeticoes
            volume += s.volume_kg
        exercicios.append({'exercise_id': item.exercicio_id, 'name': item.exercicio.nome, 'sets': series})
    return {'session_id': sessao.pk, 'duration_minutes': sessao.duracao_minutos, 'total_exercises': len(exercicios), 'total_sets': total, 'total_repetitions': reps, 'volume_kg': float(volume), 'exercises': exercicios}


@transaction.atomic
def finalizar(user, pk):
    sessao = sessao_propria(user, pk, True)
    aberta(sessao)
    sessao.status = 'concluida'
    sessao.finalizado_em = timezone.now()
    salvar(sessao)
    dados = resumo(sessao)
    return sessao, dados
