from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class LoginPageTests(TestCase):
    def test_login_page_is_available(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Entrar")
        self.assertContains(response, "Usuário")
        self.assertContains(response, "Senha")

    def test_user_can_log_in(self):
        user = get_user_model().objects.create_user(
            username="vinicius",
            password="secure-test-password",
        )

        response = self.client.post(
            reverse("accounts:login"),
            {"username": user.username, "password": "secure-test-password"},
        )

        self.assertRedirects(response, reverse("index"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_login_requires_username_and_password(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "", "password": ""},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].errors["username"], ["Informe o usuário."])
        self.assertEqual(response.context["form"].errors["password"], ["Informe a senha."])
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_rejects_incorrect_password(self):
        get_user_model().objects.create_user(
            username="vinicius",
            password="secure-test-password",
        )

        response = self.client.post(
            reverse("accounts:login"),
            {"username": "vinicius", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["form"].non_field_errors(),
            ["Usuário ou senha inválidos."],
        )
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_user_can_log_out(self):
        user = get_user_model().objects.create_user(
            username="vinicius",
            password="secure-test-password",
        )
        self.client.force_login(user)

        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(response, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)


class RegistrationPageTests(TestCase):
    def test_registration_page_is_available(self):
        response = self.client.get(reverse("accounts:register"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Criar conta")
        self.assertContains(response, "Confirme a senha")

    def test_user_can_register(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "novo_usuario",
                "password1": "A-strong-test-password-483!",
                "password2": "A-strong-test-password-483!",
            },
        )

        user = get_user_model().objects.get(username="novo_usuario")
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertTrue(user.check_password("A-strong-test-password-483!"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "novo_usuario",
                "password1": "A-strong-test-password-483!",
                "password2": "a-different-password",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors["password2"])
        self.assertFalse(
            get_user_model().objects.filter(username="novo_usuario").exists()
        )
