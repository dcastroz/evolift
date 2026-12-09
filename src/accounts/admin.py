
from django.contrib import admin
from django.contrib.auth.models import Group

from .models import Usuario
from .permissions import is_administrator


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):

    list_display = (
        "nome",
        "email",
        "perfil",
        "is_active",
        "date_joined",
    )

    list_filter = (
        "perfil",
        "is_active",
        "date_joined",
    )

    search_fields = (
        "nome",
        "email",
    )

    ordering = ("nome",)

    list_per_page = 20

    readonly_fields = (
        "perfil",
        "date_joined",
        "last_login",
    )

    fieldsets = (
        (
            "Dados pessoais",
            {
                "fields": (
                    "nome",
                    "email",
                )
            },
        ),
        (
            "Controle de acesso",
            {
                "fields": (
                    "perfil",
                    "is_active",
                )
            },
        ),
        (
            "Informações da conta",
            {
                "fields": (
                    "date_joined",
                    "last_login",
                )
            },
        ),
    )

    def has_module_permission(self, request):
        return is_administrator(request.user)

    def has_view_permission(self, request, obj=None):
        return is_administrator(request.user)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        if not is_administrator(request.user):
            return False

        if obj is None:
            return True

        return (
            obj.perfil == Usuario.Perfil.USUARIO
            and not obj.is_superuser
            and not obj.is_staff
        )

    def has_delete_permission(self, request, obj=None):
        return False


if admin.site.is_registered(Group):
    admin.site.unregister(Group)
