from django.urls import path
from . import views as v

urlpatterns = [
    path('', v.lista, name='treinos'),
    path('novo/', v.formulario, name='treino_criar'),
    path('<int:pk>/', v.detalhe, name='treino_detalhe'),
    path('<int:pk>/editar/', v.formulario, name='treino_editar'),
    path('<int:pk>/excluir/', v.excluir, name='treino_excluir'),
    path('<int:pk>/adicionar/', v.adicionar, name='treino_adicionar'),
    path('<int:pk>/remover/<int:item>/', v.remover, name='treino_remover'),
    path('<int:pk>/iniciar/', v.iniciar, name='treino_iniciar'),
    path('sessao/<int:pk>/', v.sessao, name='sessao'),
    path('sessao/<int:pk>/adicionar/', v.sessao_adicionar, name='sessao_adicionar'),
    path('sessao/<int:pk>/serie/<int:item>/', v.serie, name='serie_criar'),
    path('sessao/<int:pk>/serie/<int:item>/<int:serie_id>/', v.serie, name='serie_editar'),
    path('sessao/<int:pk>/finalizar/', v.finalizar, name='sessao_finalizar'),
]
