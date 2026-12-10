from django.test import TestCase, Client, override_settings
from django.urls import reverse
from accounts.models import Usuario


class SecurityHeadersTests(TestCase):
    def test_login_headers(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("object-src 'none'", response["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", response["Content-Security-Policy"])
        self.assertNotIn("unsafe-inline", response["Content-Security-Policy"])
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["Cross-Origin-Resource-Policy"], "same-origin")
        self.assertEqual(response["Cross-Origin-Embedder-Policy"], "require-corp")
        self.assertIn("camera=()", response["Permissions-Policy"])
        self.assertTrue(response.cookies["csrftoken"]["httponly"])

    def test_swagger_nonce(self):
        response = self.client.get(reverse("swagger"))
        self.assertEqual(response.status_code, 200)
        nonce = response.wsgi_request.csp_nonce
        self.assertIn(f"'nonce-{nonce}'", response["Content-Security-Policy"])
        self.assertContains(response, f'nonce="{nonce}"')
        self.assertNotEqual(nonce, self.client.get(reverse("swagger")).wsgi_request.csp_nonce)
        self.assertNotIn("Cross-Origin-Embedder-Policy", response)

    def test_dashboard_private(self):
        user = Usuario.objects.create_user(email="seguranca@example.com", nome="Teste", password="SenhaTeste@123")
        self.client.force_login(user)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response["Cache-Control"])
        self.assertIn("private", response["Cache-Control"])

    def test_formulario_escapa_entrada(self):
        response = self.client.post(reverse("cadastro"), {
            "nome": 'Nome " <teste>', "email": "invalido",
            "password1": "SenhaTeste@123", "password2": "outra",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "&quot; &lt;teste&gt;")
        self.assertNotContains(response, 'value="SenhaTeste@123"')
