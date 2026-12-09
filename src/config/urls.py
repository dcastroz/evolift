
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import path

from accounts.views import (
    EvoliftLoginView,
    cadastro,
    dashboard,
)


admin.site.site_header = "Evolift | Administração"

admin.site.site_title = "Evolift Admin"

admin.site.index_title = "Gerenciamento do sistema"


urlpatterns = [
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
