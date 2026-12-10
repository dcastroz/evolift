from django import forms
from exercises.services import disponiveis
from exercises.models import Exercicio
from .models import Treino, Serie


class TreinoForm(forms.ModelForm):
    class Meta:
        model = Treino
        fields = ('nome',)


class AdicionarForm(forms.Form):
    exercicio = forms.ModelChoiceField(queryset=Exercicio.objects.none(), label='Exercício')
    posicao = forms.IntegerField(min_value=1, required=False, label='Posição (opcional)')

    def __init__(self, usuario, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['exercicio'].queryset = disponiveis(usuario)


class SerieForm(forms.ModelForm):
    class Meta:
        model = Serie
        fields = ('numero', 'repeticoes', 'carga_kg')
        labels = {'numero': 'Série', 'repeticoes': 'Repetições', 'carga_kg': 'Carga (kg)'}
