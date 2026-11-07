from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Category, Forum, SubCategory


class SigninTests(TestCase):
    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')


class TopicsTests(TestCase):
    def test_topics_only_show_their_own_subtopics(self):
        first_topic = Category.objects.create(name='First topic')
        second_topic = Category.objects.create(name='Second topic')
        first_subtopic = SubCategory.objects.create(
            name='First subtopic',
            parent=first_topic,
        )
        SubCategory.objects.create(name='Second subtopic', parent=second_topic)

        response = self.client.get(reverse('topics'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, first_subtopic.name)
        self.assertContains(response, f'href="{reverse("comments", args=[first_topic.id])}"')
        self.assertContains(response, f'href="{reverse("comments", args=[second_topic.id])}"')
        first_topic_html = response.content.decode().split('<h2>First topic</h2>')[1].split('</ul>')[0]
        self.assertIn(first_subtopic.name, first_topic_html)
        self.assertNotIn('Second subtopic', first_topic_html)


class CreateForumTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='forum-author',
            password='test-password',
        )
        self.client.force_login(self.user)
        topic = Category.objects.create(name='Topic')
        self.subtopic = SubCategory.objects.create(name='Subtopic', parent=topic)

    def test_create_forum_associates_it_with_the_subtopic(self):
        response = self.client.post(
            reverse('create_forum', args=[self.subtopic.id]),
            {'name': 'Discussion', 'description': 'A forum description'},
        )

        forum = Forum.objects.get(name='Discussion')
        self.assertEqual(forum.subcategory, self.subtopic)
        self.assertRedirects(
            response,
            reverse('forums', args=[self.subtopic.id]),
        )
