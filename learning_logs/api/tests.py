from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient, APITestCase

from learning_logs.models import Entry, Topic


class LearningLogApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="api_user",
            password="secure-test-password",
        )
        self.token = Token.objects.create(user=self.user)
        self.api_client = APIClient()
        self.api_client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

    def test_api_requires_authentication(self):
        client = APIClient()

        response = client.get(reverse("api:topic-list"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_can_obtain_token_with_login_credentials(self):
        response = self.api_client.post(
            reverse("api:token"),
            {"username": self.user.username, "password": "secure-test-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["token"])

    def test_topic_list_only_returns_topics_owned_by_user(self):
        own_topic = Topic.objects.create(text="Meu tópico", owner=self.user)
        other_user = get_user_model().objects.create_user(username="other_api_user")
        Topic.objects.create(text="Tópico privado", owner=other_user)

        response = self.api_client.get(reverse("api:topic-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item["id"] for item in response.data], [own_topic.id])

    def test_topic_creation_assigns_authenticated_user_as_owner(self):
        other_user = get_user_model().objects.create_user(username="other_api_user")

        response = self.api_client.post(
            reverse("api:topic-list"),
            {"text": "Novo tópico", "owner": other_user.pk},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        topic = Topic.objects.get(pk=response.data["id"])
        self.assertEqual(topic.owner, self.user)

    def test_user_cannot_retrieve_another_users_topic(self):
        other_user = get_user_model().objects.create_user(username="other_api_user")
        topic = Topic.objects.create(text="Tópico privado", owner=other_user)

        response = self.api_client.get(reverse("api:topic-detail", args=[topic.pk]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_owner_can_update_and_delete_topic(self):
        topic = Topic.objects.create(text="Título original", owner=self.user)
        detail_url = reverse("api:topic-detail", args=[topic.pk])

        update_response = self.api_client.patch(
            detail_url,
            {"text": "Título atualizado"},
            format="json",
        )
        delete_response = self.api_client.delete(detail_url)

        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Topic.objects.filter(pk=topic.pk).exists())

    def test_entry_creation_requires_a_topic_owned_by_user(self):
        own_topic = Topic.objects.create(text="Meu tópico", owner=self.user)
        other_user = get_user_model().objects.create_user(username="other_api_user")
        other_topic = Topic.objects.create(text="Outro tópico", owner=other_user)

        own_response = self.api_client.post(
            reverse("api:entry-list"),
            {"topic": own_topic.pk, "text": "Anotação permitida"},
            format="json",
        )
        other_response = self.api_client.post(
            reverse("api:entry-list"),
            {"topic": other_topic.pk, "text": "Anotação não permitida"},
            format="json",
        )

        self.assertEqual(own_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(other_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Entry.objects.count(), 1)

    def test_entry_list_only_returns_entries_from_owned_topics(self):
        own_topic = Topic.objects.create(text="Meu tópico", owner=self.user)
        Entry.objects.create(topic=own_topic, text="Minha anotação")
        other_user = get_user_model().objects.create_user(username="other_api_user")
        other_topic = Topic.objects.create(text="Outro tópico", owner=other_user)
        Entry.objects.create(topic=other_topic, text="Anotação privada")

        response = self.api_client.get(reverse("api:entry-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [item["text"] for item in response.data],
            ["Minha anotação"],
        )

    def test_owner_can_update_and_delete_entry(self):
        topic = Topic.objects.create(text="Meu tópico", owner=self.user)
        entry = Entry.objects.create(topic=topic, text="Texto original")
        detail_url = reverse("api:entry-detail", args=[entry.pk])

        update_response = self.api_client.patch(
            detail_url,
            {"text": "Texto atualizado"},
            format="json",
        )
        delete_response = self.api_client.delete(detail_url)

        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Entry.objects.filter(pk=entry.pk).exists())

    def test_token_can_be_revoked(self):
        response = self.api_client.post(reverse("api:token_revoke"))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Token.objects.filter(pk=self.token.pk).exists())
        self.assertEqual(
            self.api_client.get(reverse("api:topic-list")).status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
