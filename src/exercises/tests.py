
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import Usuario
from .models import Exercicio


class ExercicioTests(TestCase):

    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email="usuario@example.com",
            nome="Usuário Teste",
            password="SenhaTeste@123",
        )

        self.admin = Usuario.objects.create_superuser(
            email="admin@example.com",
            nome="Administrador Teste",
            password="AdminTeste@123",
        )

    def test_exercicio_pessoal_com_proprietario(self):
        exercicio = Exercicio(
            usuario=self.usuario,
            nome="Supino personalizado",
            grupo_muscular="Peitoral",
            origem="pessoal",
        )

        exercicio.full_clean()
        exercicio.save()

        self.assertIsNotNone(exercicio.pk)

    def test_exercicio_pessoal_sem_proprietario(self):
        exercicio = Exercicio(
            nome="Exercício inválido",
            grupo_muscular="Peitoral",
            origem="pessoal",
        )

        with self.assertRaises(ValidationError):
            exercicio.full_clean()

    def test_exercicio_geral_sem_proprietario(self):
        exercicio = Exercicio(
            nome="Agachamento",
            grupo_muscular="Pernas",
            origem="geral",
        )

        exercicio.full_clean()
        exercicio.save()

        self.assertIsNone(exercicio.usuario)

    def test_exercicio_wger_sem_identificador(self):
        exercicio = Exercicio(
            nome="Exercício externo",
            grupo_muscular="Costas",
            origem="wger",
        )

        with self.assertRaises(ValidationError):
            exercicio.full_clean()

    def test_admin_nao_visualiza_exercicio_pessoal(self):
        Exercicio.objects.create(
            usuario=self.usuario,
            nome="ExercicioPrivadoTeste",
            grupo_muscular="Peitoral",
            origem="pessoal",
        )

        self.client.force_login(self.admin)

        resposta = self.client.get(
            reverse("admin:exercises_exercicio_changelist")
        )

        self.assertEqual(resposta.status_code, 200)

        self.assertNotContains(
            resposta,
            "ExercicioPrivadoTeste",
        )

    def test_admin_cadastra_exercicio_geral(self):
        self.client.force_login(self.admin)

        resposta = self.client.post(
            reverse("admin:exercises_exercicio_add"),
            {
                "nome": "Supino reto",
                "descricao": "Exercício de peitoral",
                "grupo_muscular": "Peitoral",
                "equipamento": "Barra",
                "_save": "Salvar",
            },
        )

        self.assertEqual(resposta.status_code, 302)

        self.assertTrue(
            Exercicio.objects.filter(
                nome="Supino reto",
                origem="geral",
                usuario__isnull=True,
            ).exists()
        )


class ExercicioWebTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(email='pessoal@example.com', nome='Pessoa', password='TesteSeguro@123')
        self.outro = Usuario.objects.create_user(email='outro@example.com', nome='Outro', password='TesteSeguro@123')
        self.item = Exercicio.objects.create(usuario=self.outro, origem='pessoal', nome='SegredoABC', grupo_muscular='Peitoral')
        self.client.force_login(self.usuario)

    def test_crud(self):
        self.assertRedirects(self.client.post(reverse('exercicio_criar'), {'nome':'Remada','grupo_muscular':'Costas','origem':'geral','usuario':self.outro.pk}), reverse('exercicios'))
        item = Exercicio.objects.get(usuario=self.usuario)
        self.assertEqual(item.origem, 'pessoal')
        self.assertContains(self.client.get(reverse('exercicios'), {'q':'Remada'}), 'Remada')
        self.assertRedirects(self.client.post(reverse('exercicio_editar',args=[item.pk]), {'nome':'Remada baixa','grupo_muscular':'Costas'}),reverse('exercicios'))
        self.assertRedirects(self.client.post(reverse('exercicio_excluir',args=[item.pk])),reverse('exercicios'))
        self.assertFalse(Exercicio.objects.filter(pk=item.pk).exists())

    def test_isolamento(self):
        self.assertNotContains(self.client.get(reverse('exercicios')), 'SegredoABC')
        self.assertEqual(self.client.get(reverse('exercicio_editar',args=[self.item.pk])).status_code,404)
        self.assertEqual(self.client.post(reverse('exercicio_excluir',args=[self.item.pk])).status_code,404)
