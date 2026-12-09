from django.db.models import Q
from .models import Exercicio


def disponiveis(usuario):
    return Exercicio.objects.filter(Q(usuario=usuario, origem='pessoal') | Q(usuario__isnull=True, origem__in=['geral', 'wger']))


def buscar(queryset, texto):
    if texto:
        queryset = queryset.filter(Q(nome__icontains=texto) | Q(grupo_muscular__icontains=texto) | Q(equipamento__icontains=texto) | Q(descricao__icontains=texto))
    return queryset.order_by('nome', 'id')
