from django import forms
from .models import Exercicio


class ExercicioForm(forms.ModelForm):
    class Meta:
        model = Exercicio
        fields = ('nome', 'descricao', 'grupo_muscular', 'equipamento')
        widgets = {'descricao': forms.Textarea(attrs={'rows': 4})}
