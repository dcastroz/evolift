
from django import forms
from django.contrib import admin

from accounts.permissions import is_administrator

from .models import Exercicio


class ExercicioGeralForm(forms.ModelForm):

    class Meta:
        model = Exercicio

        fields = (
            "nome",
            "descricao",
            "grupo_muscular",
            "equipamento",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.instance.origem = Exercicio.Origem.GERAL
        self.instance.usuario = None
        self.instance.id_externo = None


@admin.register(Exercicio)
class ExercicioAdmin(admin.ModelAdmin):

    form = ExercicioGeralForm

    list_display = (
        "nome",
        "grupo_muscular",
        "equipamento",
        "origem",
    )

    list_filter = (
        "grupo_muscular",
        "equipamento",
    )

    search_fields = (
        "nome",
        "descricao",
        "grupo_muscular",
        "equipamento",
    )

    ordering = ("nome",)

    list_per_page = 20

    actions = None

    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        return queryset.filter(
            origem=Exercicio.Origem.GERAL
        )

    def has_module_permission(self, request):
        return is_administrator(request.user)

    def has_view_permission(self, request, obj=None):
        return (
            is_administrator(request.user)
            and (
                obj is None
                or obj.origem == Exercicio.Origem.GERAL
            )
        )

    def has_add_permission(self, request):
        return is_administrator(request.user)

    def has_change_permission(self, request, obj=None):
        return self.has_view_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if not self.has_view_permission(request, obj):
            return False

        if obj is None:
            return True

        return not (
            obj.treinos_associados.exists()
            or obj.sessoes_registradas.exists()
        )

    def save_model(self, request, obj, form, change):
        obj.origem = Exercicio.Origem.GERAL
        obj.usuario = None
        obj.id_externo = None

        super().save_model(request, obj, form, change)
