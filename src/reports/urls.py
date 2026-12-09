from django.urls import path
from . import views
urlpatterns = [path('historico/', views.historico, name='historico'), path('evolucao/', views.progresso, name='evolucao'), path('relatorios/', views.relatorio, name='relatorios')]
