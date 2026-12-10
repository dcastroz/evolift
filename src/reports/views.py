import csv
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator
from exercises.services import disponiveis
from .services import periodo, consolidado, evolucao


def erro(request, exc):
    return render(request, 'reports/erro.html', {'erro': str(exc)}, status=400)


@login_required
def historico(request):
    try:
        qs, _, _ = periodo(request.user, request.GET, concluida=False)
    except ValidationError as exc:
        return erro(request, exc)
    q = request.GET.get('q', '')[:200]
    status = request.GET.get('status', 'concluida')
    if status in ('concluida', 'em_andamento'):
        qs = qs.filter(status=status)
    qs = qs.filter(treino__nome__icontains=q).select_related('treino')
    return render(request, 'reports/historico.html', {'pagina': Paginator(qs, 20).get_page(request.GET.get('page')), 'busca': q, 'status': status})


@login_required
def progresso(request):
    itens = disponiveis(request.user).filter(sessoes_registradas__sessao_treino__usuario=request.user, sessoes_registradas__sessao_treino__status='concluida').distinct()
    pk = request.GET.get('exercise_id')
    try:
        item = get_object_or_404(itens, pk=int(pk)) if pk else itens.first()
        dados = evolucao(request.user, item, request.GET) if item else {'points': []}
    except (ValidationError, ValueError) as exc:
        return erro(request, exc)
    pontos = dados['points']
    cargas = [p['max_load'] for p in pontos]
    limite = max(cargas, default=1) or 1
    grafico = [{'x': round(55 + 690*i/max(1, len(cargas)-1), 2), 'y': round(215 - 185*c/limite, 2), 'carga': c} for i, c in enumerate(cargas)]
    return render(request, 'reports/evolucao.html', {'itens': itens, 'item': item, 'pontos': pontos, 'grafico': grafico, 'linha': ' '.join(f"{p['x']},{p['y']}" for p in grafico), 'maxima': max(cargas, default=0), 'inicial': cargas[0] if cargas else 0, 'ultima': cargas[-1] if cargas else 0})


def celula(valor):
    texto = str(valor)
    return "'" + texto if texto.lstrip().startswith(('=', '+', '-', '@')) or texto.startswith(('\t', '\r', '\n')) else texto


@login_required
def relatorio(request):
    try:
        dados = consolidado(request.user, request.GET)
    except ValidationError as exc:
        return erro(request, exc)
    if request.GET.get('format') == 'csv':
        resposta = HttpResponse(content_type='text/csv; charset=utf-8')
        resposta['Content-Disposition'] = 'attachment; filename="evolift-relatorio.csv"'
        resposta.write('\ufeff')
        writer = csv.writer(resposta, delimiter=';')
        writer.writerow(['Sessões', 'Séries', 'Repetições', 'Volume (kg)'])
        writer.writerow([dados[k] for k in ('workout_sessions', 'sets_logged', 'total_repetitions', 'volume_kg')])
        writer.writerow([])
        writer.writerow(['Exercício', 'Maior carga (kg)', 'Séries'])
        for x in dados['exercises']:
            writer.writerow([celula(x['name']), x['highest_load_kg'], x['sets']])
        return resposta
    return render(request, 'reports/relatorio.html', {'dados': dados})
