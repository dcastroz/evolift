
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import include, path
from .views import health

from accounts.views import (
    EvoliftLoginView,
    cadastro,
    dashboard,
)


admin.site.site_header = "Evolift | Administração"

admin.site.site_title = "Evolift Admin"

admin.site.index_title = "Gerenciamento do sistema"


urlpatterns = [
    path("health/", health, name="health"),
    path("exercicios/", include("exercises.urls")),
    path("treinos/", include("workouts.urls")),
    path("", include("reports.urls")),
    path("api/v1/", include("api.urls")),
    path("admin/", admin.site.urls),

    path("", dashboard, name="dashboard"),

    path(
        "login/",
        EvoliftLoginView.as_view(),
        name="login",
    ),

    path(
        "cadastro/",
        cadastro,
        name="cadastro",
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),
]

# Somente no desenvolvimento: permite que os estáticos passem pelo middleware
# quando o servidor é iniciado com --nostatic.
from django.conf import settings
from django.contrib.staticfiles.views import serve
from django.urls import re_path

if settings.DEBUG:
    urlpatterns += [re_path(r"^static/(?P<path>.*)$", serve)]
