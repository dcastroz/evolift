from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista, name='exercicios'),
    path('novo/', views.formulario, name='exercicio_criar'),
    path('<int:pk>/editar/', views.formulario, name='exercicio_editar'),
    path('<int:pk>/excluir/', views.excluir, name='exercicio_excluir'),
    path('sincronizar/', views.sincronizar, name='wger_sincronizar'),
]
