from datetime import date
from django.core.exceptions import ValidationError
from django.db.models import Max, Count, Sum, F
from django.utils import timezone
from workouts.models import SessaoTreino, Serie


def periodo(user, params, concluida=True):
    qs = SessaoTreino.objects.filter(usuario=user)
    if concluida:
        qs = qs.filter(status='concluida')
    inicio, fim = params.get('from'), params.get('to')
    try:
        inicio = date.fromisoformat(inicio) if inicio else None
        fim = date.fromisoformat(fim) if fim else None
    except (ValueError, TypeError):
        raise ValidationError('Informe datas válidas no formato AAAA-MM-DD.')
    if inicio and fim and inicio > fim:
        raise ValidationError('A data inicial deve ser anterior ou igual à final.')
    if inicio:
        qs = qs.filter(iniciado_em__date__gte=inicio)
    if fim:
        qs = qs.filter(iniciado_em__date__lte=fim)
    return qs, inicio, fim


def consolidado(user, params):
    qs, inicio, fim = periodo(user, params)
    series = Serie.objects.filter(sessao_exercicio__sessao_treino__in=qs)
    exercicios = series.values('sessao_exercicio__exercicio_id', 'sessao_exercicio__exercicio__nome').annotate(highest=Max('carga_kg'), sets=Count('id')).order_by('sessao_exercicio__exercicio__nome')
    return {'period': {'from': inicio.isoformat() if inicio else None, 'to': fim.isoformat() if fim else None}, 'workout_sessions': qs.count(), 'sets_logged': series.count(), 'total_repetitions': series.aggregate(v=Sum('repeticoes'))['v'] or 0, 'volume_kg': float(sum((s.volume_kg for s in series), 0)), 'exercises': [{'exercise_id': x['sessao_exercicio__exercicio_id'], 'name': x['sessao_exercicio__exercicio__nome'], 'highest_load_kg': float(x['highest']), 'sets': x['sets']} for x in exercicios]}


def evolucao(user, exercicio, params):
    qs, _, _ = periodo(user, params)
    pontos = []
    for sessao in qs.filter(exercicios__exercicio=exercicio).distinct().order_by('iniciado_em'):
        series = Serie.objects.filter(sessao_exercicio__sessao_treino=sessao, sessao_exercicio__exercicio=exercicio).order_by('sessao_exercicio__posicao', 'numero')
        dados = [{'number': s.numero, 'repetitions': s.repeticoes, 'load_kg': float(s.carga_kg)} for s in series]
        if dados:
            pontos.append({'started_at': timezone.localtime(sessao.iniciado_em).isoformat(), 'sets': dados, 'max_load': max(s['load_kg'] for s in dados)})
    return {'exercise_id': exercicio.pk, 'points': pontos}
