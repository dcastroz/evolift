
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
