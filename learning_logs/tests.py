from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Entry, Topic


class TopicsPageTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="topic_user",
            password="secure-test-password",
        )
        self.user = user
        self.client.force_login(user)

    def test_topics_page_lists_topics(self):
        topic = Topic.objects.create(text="Python", owner=self.user)
        Topic.objects.create(text="Django", owner=self.user)

        response = self.client.get(reverse("topics"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'href="{reverse("topic", args=[topic.id])}"')
        self.assertContains(response, "Python")
        self.assertContains(response, "Django")

    def test_topics_page_links_to_new_topic_form(self):
        response = self.client.get(reverse("topics"))

        self.assertContains(response, f'href="{reverse("new_topic")}"')

    def test_new_topic_form_creates_topic(self):
        response = self.client.post(reverse("new_topic"), {"text": "Django"})

        topic = Topic.objects.get(text="Django")
        self.assertRedirects(response, reverse("topic", args=[topic.pk]))
        self.assertEqual(topic.owner, self.user)

    def test_new_topic_form_requires_topic_name(self):
        response = self.client.post(reverse("new_topic"), {"text": ""})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors["text"])
        self.assertFalse(Topic.objects.filter(owner=self.user).exists())

    def test_topic_page_lists_all_entries(self):
        topic = Topic.objects.create(text="Python", owner=self.user)
        Entry.objects.create(topic=topic, text="Variáveis e tipos")
        Entry.objects.create(topic=topic, text="Funções")
        other_topic = Topic.objects.create(text="Django", owner=self.user)
        Entry.objects.create(topic=other_topic, text="Não deve aparecer")

        response = self.client.get(reverse("topic", args=[topic.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python")
        self.assertContains(response, f'href="{reverse("topics")}"')
        self.assertContains(response, "Variáveis e tipos")
        self.assertContains(response, "Funções")
        self.assertNotContains(response, "Não deve aparecer")

    def test_topic_page_returns_404_for_missing_topic(self):
        response = self.client.get(reverse("topic", args=[999]))

        self.assertEqual(response.status_code, 404)

    def test_topic_page_adds_entry_to_current_topic(self):
        topic = Topic.objects.create(text="Python", owner=self.user)

        response = self.client.post(
            reverse("topic", args=[topic.id]),
            {"text": "Listas e dicionários"},
        )

        self.assertRedirects(response, reverse("topic", args=[topic.id]))
        self.assertTrue(
            Entry.objects.filter(topic=topic, text="Listas e dicionários").exists()
        )

    def test_topic_page_requires_entry_text(self):
        topic = Topic.objects.create(text="Python", owner=self.user)

        response = self.client.post(reverse("topic", args=[topic.id]), {"text": ""})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors["text"])
        self.assertEqual(Entry.objects.filter(topic=topic).count(), 0)

    def test_topic_page_links_to_edit_each_entry(self):
        topic = Topic.objects.create(text="Python", owner=self.user)
        entry = Entry.objects.create(topic=topic, text="Conteúdo original")

        response = self.client.get(reverse("topic", args=[topic.id]))

        self.assertContains(
            response,
            f'href="{reverse("edit_entry", args=[topic.id, entry.id])}"',
        )

    def test_edit_entry_updates_entry_and_returns_to_topic(self):
        topic = Topic.objects.create(text="Python", owner=self.user)
        entry = Entry.objects.create(topic=topic, text="Conteúdo original")

        response = self.client.post(
            reverse("edit_entry", args=[topic.id, entry.id]),
            {"text": "Conteúdo atualizado"},
        )

        self.assertRedirects(response, reverse("topic", args=[topic.id]))
        entry.refresh_from_db()
        self.assertEqual(entry.text, "Conteúdo atualizado")

    def test_edit_entry_cannot_edit_entry_from_another_topic(self):
        topic = Topic.objects.create(text="Python", owner=self.user)
        other_topic = Topic.objects.create(text="Django", owner=self.user)
        entry = Entry.objects.create(topic=other_topic, text="Anotação privada")

        response = self.client.get(reverse("edit_entry", args=[topic.id, entry.id]))

        self.assertEqual(response.status_code, 404)

    def test_topic_pages_require_login(self):
        topic = Topic.objects.create(text="Python", owner=self.user)
        entry = Entry.objects.create(topic=topic, text="Conteúdo")
        urls = [
            reverse("topics"),
            reverse("new_topic"),
            reverse("topic", args=[topic.id]),
            reverse("edit_entry", args=[topic.id, entry.id]),
        ]
        self.client.logout()

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertRedirects(
                    response,
                    f"{reverse('accounts:login')}?next={url}",
                )

    def test_user_sees_only_owned_topics(self):
        other_user = get_user_model().objects.create_user(
            username="other_topic_user",
            password="secure-test-password",
        )
        own_topic = Topic.objects.create(text="Meu tópico", owner=self.user)
        other_topic = Topic.objects.create(text="Tópico de outra pessoa", owner=other_user)

        response = self.client.get(reverse("topics"))

        self.assertContains(response, own_topic.text)
        self.assertNotContains(response, other_topic.text)

    def test_user_cannot_view_or_edit_another_users_topic(self):
        other_user = get_user_model().objects.create_user(
            username="other_topic_user",
            password="secure-test-password",
        )
        topic = Topic.objects.create(text="Tópico privado", owner=other_user)
        entry = Entry.objects.create(topic=topic, text="Anotação privada")

        topic_response = self.client.get(reverse("topic", args=[topic.pk]))
        edit_response = self.client.get(
            reverse("edit_entry", args=[topic.pk, entry.pk])
        )

        self.assertEqual(topic_response.status_code, 404)
        self.assertEqual(edit_response.status_code, 404)

    def test_user_cannot_add_entry_to_another_users_topic(self):
        other_user = get_user_model().objects.create_user(
            username="other_topic_user",
            password="secure-test-password",
        )
        topic = Topic.objects.create(text="Tópico privado", owner=other_user)

        response = self.client.post(
            reverse("topic", args=[topic.pk]),
            {"text": "Anotação não autorizada"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Entry.objects.filter(topic=topic).exists())
