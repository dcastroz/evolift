from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.permissions import AllowAny
from . import views as v


def rota(classe, *metodos):
    return classe.as_view(http_method_names=[*metodos, 'options', 'head'])


urlpatterns = [
    path('csrf', rota(v.Csrf, 'get')),
    path('users', rota(v.Cadastro, 'post')),
    path('auth/login', rota(v.Login, 'post')),
    path('auth/logout', rota(v.Logout, 'post')),
    path('exercises', rota(v.Exercicios, 'get', 'post')),
    path('exercises/<int:pk>', rota(v.ExercicioDetalhe, 'get', 'patch', 'delete')),
    path('external/exercises', rota(v.Externo, 'get')),
    path('workouts', rota(v.Treinos, 'get', 'post')),
    path('workouts/<int:pk>', rota(v.TreinoDetalhe, 'get', 'patch', 'delete')),
    path('workouts/<int:pk>/exercises', rota(v.TreinoItens, 'post')),
    path('workouts/<int:pk>/exercises/<int:item>', rota(v.TreinoItens, 'delete')),
    path('workout-sessions', rota(v.Sessoes, 'get', 'post')),
    path('workout-sessions/<int:pk>', rota(v.SessaoDetalhe, 'get')),
    path('workout-sessions/<int:pk>/exercises', rota(v.SessaoItens, 'post')),
    path('workout-sessions/<int:pk>/exercises/<int:item>/sets', rota(v.Series, 'post')),
    path('workout-sessions/<int:pk>/exercises/<int:item>/sets/<int:serie_id>', rota(v.Series, 'patch')),
    path('workout-sessions/<int:pk>/finish', rota(v.Finalizar, 'post')),
    path('workout-sessions/<int:pk>/summary', rota(v.Resumo, 'get')),
    path('search', rota(v.Busca, 'get')),
    path('progress', rota(v.Progresso, 'get')),
    path('reports/summary', rota(v.Relatorio, 'get')),
    path('admin/exercises', rota(v.CatalogoGeral, 'get', 'post')),
    path('admin/exercises/<int:pk>', rota(v.CatalogoDetalhe, 'get', 'patch', 'delete')),
    path('admin/users', rota(v.ContasAdmin, 'get')),
    path('admin/users/<int:pk>', rota(v.ContaDetalhe, 'get', 'patch')),
    path('schema/', SpectacularAPIView.as_view(permission_classes=[AllowAny]), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema', template_name='api/swagger.html', permission_classes=[AllowAny]), name='swagger'),
]
