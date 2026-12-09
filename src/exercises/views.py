from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from integrations.services import atualizar_catalogo, CatalogoIndisponivel
from .forms import ExercicioForm
from .models import Exercicio
from .services import disponiveis, buscar


@login_required
def lista(request):
    q = request.GET.get('q', '').strip()[:200]
    origem = request.GET.get('origem', '')
    itens = disponiveis(request.user)
    if origem in Exercicio.Origem.values:
        itens = itens.filter(origem=origem)
    pagina = Paginator(buscar(itens, q), 20).get_page(request.GET.get('page'))
    return render(request, 'exercises/lista.html', {'pagina': pagina, 'busca': q, 'origem': origem})


@login_required
@require_http_methods(['GET', 'POST'])
def formulario(request, pk=None):
    item = get_object_or_404(Exercicio, pk=pk, usuario=request.user, origem='pessoal') if pk else Exercicio(usuario=request.user, origem='pessoal')
    form = ExercicioForm(request.POST if request.method == 'POST' else None, instance=item)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Exercício salvo.')
        return redirect('exercicios')
    return render(request, 'formulario.html', {'form': form, 'titulo': 'Editar exercício' if pk else 'Novo exercício', 'voltar': 'exercicios'})


@login_required
@require_POST
def excluir(request, pk):
    item = get_object_or_404(Exercicio, pk=pk, usuario=request.user, origem='pessoal')
    try:
        item.delete()
        messages.success(request, 'Exercício excluído.')
    except ProtectedError:
        messages.error(request, 'Exercício vinculado a um treino ou sessão. Exclusão bloqueada.')
    return redirect('exercicios')


@login_required
@require_POST
def sincronizar(request):
    try:
        estado = atualizar_catalogo()
        messages.info(request, estado['mensagem'])
    except CatalogoIndisponivel:
        messages.error(request, 'wger indisponível. Os exercícios locais continuam disponíveis.')
    return redirect('exercicios')
