
from django.contrib import admin
from django.urls import path


admin.site.site_header = "Evolift | Administração"

admin.site.site_title = "Evolift Admin"

admin.site.index_title = "Gerenciamento do sistema"


urlpatterns = [
    path("admin/", admin.site.urls),
]
