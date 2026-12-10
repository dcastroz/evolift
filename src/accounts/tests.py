
from django.test import TestCase
from django.urls import reverse

from .models import Usuario


class UsuarioTests(TestCase):

    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email="usuario@example.com",
            nome="Usuário Teste",
            password="SenhaTeste@123",
        )

    def test_criacao_usuario_comum(self):
        self.assertEqual(self.usuario.perfil, "usuario")
        self.assertTrue(self.usuario.is_active)
        self.assertFalse(self.usuario.is_staff)
        self.assertFalse(self.usuario.is_superuser)

    def test_senha_armazenada_com_hash(self):
        self.assertNotEqual(
            self.usuario.password,
            "SenhaTeste@123",
        )

        self.assertTrue(
            self.usuario.check_password("SenhaTeste@123")
        )

    def test_autenticacao_por_email(self):
        autenticado = self.client.login(
            email="usuario@example.com",
            password="SenhaTeste@123",
        )

        self.assertTrue(autenticado)

    def test_usuario_comum_sem_acesso_admin(self):
        self.client.force_login(self.usuario)

        resposta = self.client.get(
            reverse("admin:index")
        )

        self.assertEqual(resposta.status_code, 302)

    def test_usuario_inativo_nao_autentica(self):
        self.usuario.is_active = False
        self.usuario.save()

        autenticado = self.client.login(
            email="usuario@example.com",
            password="SenhaTeste@123",
        )

        self.assertFalse(autenticado)

    def test_criacao_administrador(self):
        administrador = Usuario.objects.create_superuser(
            email="admin@example.com",
            nome="Administrador Teste",
            password="AdminTeste@123",
        )

        self.assertEqual(
            administrador.perfil,
            "administrador",
        )

        self.assertTrue(administrador.is_staff)
        self.assertTrue(administrador.is_superuser)


class AutenticacaoWebTests(TestCase):

    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email="atleta@example.com",
            nome="Atleta Teste",
            password="TesteSeguro@123",
        )

    def test_dashboard_exige_autenticacao(self):
        resposta = self.client.get(reverse("dashboard"))

        self.assertRedirects(
            resposta,
            "/login/?next=/",
        )

    def test_dashboard_autenticado(self):
        self.client.force_login(self.usuario)

        resposta = self.client.get(reverse("dashboard"))

        self.assertEqual(resposta.status_code, 200)

        self.assertContains(resposta, "Atleta")

    def test_cadastro_publico(self):
        resposta = self.client.post(
            reverse("cadastro"),
            {
                "nome": "Novo Atleta",
                "email": "novo@example.com",
                "password1": "SenhaForte@987",
                "password2": "SenhaForte@987",
                "perfil": "administrador",
                "is_staff": True,
            },
        )

        self.assertRedirects(
            resposta,
            reverse("dashboard"),
        )

        usuario = Usuario.objects.get(
            email="novo@example.com"
        )

        self.assertEqual(usuario.perfil, "usuario")
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)

    def test_login_web(self):
        resposta = self.client.post(
            reverse("login"),
            {
                "username": "atleta@example.com",
                "password": "TesteSeguro@123",
            },
        )

        self.assertRedirects(
            resposta,
            reverse("dashboard"),
        )

    def test_logout_post(self):
        self.client.force_login(self.usuario)

        resposta = self.client.post(
            reverse("logout")
        )

        self.assertRedirects(
            resposta,
            reverse("login"),
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_logout_get_bloqueado(self):
        self.client.force_login(self.usuario)

        resposta = self.client.get(
            reverse("logout")
        )

        self.assertEqual(resposta.status_code, 405)
