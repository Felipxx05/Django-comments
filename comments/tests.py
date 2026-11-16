from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Category, Comment, Forum, SubCategory


class SigninTests(TestCase):
    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')


class HomeTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name='Topic')
        self.subtopic = SubCategory.objects.create(name='Subtopic', parent=category)

    def test_homepage_shows_the_five_most_recent_forums(self):
        forums = [
            Forum.objects.create(
                title=f'Forum {number}',
                description='A forum description',
                subcategory=self.subtopic,
            )
            for number in range(6)
        ]

        response = self.client.get(reverse('index'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Recent Forums')
        self.assertContains(response, forums[-1].title)
        self.assertNotContains(response, forums[0].title)
        self.assertLess(
            response.content.decode().index(forums[-1].title),
            response.content.decode().index(forums[-2].title),
        )

    def test_homepage_shows_an_empty_state_when_there_are_no_forums(self):
        response = self.client.get(reverse('index'))

        self.assertContains(response, 'No forums have been published yet.')


class TopicsTests(TestCase):
    def test_topics_only_show_their_own_subtopics(self):
        first_topic = Category.objects.create(name='First topic')
        second_topic = Category.objects.create(name='Second topic')
        first_subtopic = SubCategory.objects.create(
            name='First subtopic',
            parent=first_topic,
        )
        second_subtopic = SubCategory.objects.create(
            name='Second subtopic',
            parent=second_topic,
        )

        response = self.client.get(reverse('topics'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, first_subtopic.name)
        self.assertContains(response, f'href="{reverse("forums", args=[first_subtopic.id])}"')
        self.assertContains(response, f'href="{reverse("forums", args=[second_subtopic.id])}"')
        first_topic_html = response.content.decode().split('<h2>First topic</h2>')[1].split('</ul>')[0]
        self.assertIn(first_subtopic.name, first_topic_html)
        self.assertNotIn('Second subtopic', first_topic_html)


class ForumsListTests(TestCase):
    def test_forum_list_shows_relative_publication_time(self):
        category = Category.objects.create(name='Forum topic')
        subtopic = SubCategory.objects.create(name='Forum subtopic', parent=category)
        Forum.objects.create(
            title='Recent discussion',
            description='A forum description',
            subcategory=subtopic,
        )

        response = self.client.get(reverse('forums', args=[subtopic.id]))

        self.assertEqual(response.status_code, 200)
        forum = Forum.objects.get(title='Recent discussion')
        self.assertContains(
            response,
            f'<a class="forum-card" href="{reverse("forum_detail", args=[forum.id])}">',
        )
        self.assertContains(response, 'Posted ')
        self.assertContains(response, ' ago')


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
            {'title': 'Discussion', 'description': 'A forum description'},
        )

        forum = Forum.objects.get(title='Discussion')
        self.assertEqual(forum.subcategory, self.subtopic)
        self.assertEqual(forum.user, self.user)
        self.assertRedirects(
            response,
            reverse('forums', args=[self.subtopic.id]),
        )


class ForumDetailTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='commenter',
            password='test-password',
        )
        topic = Category.objects.create(name='Comment topic')
        subtopic = SubCategory.objects.create(name='Comment subtopic', parent=topic)
        self.forum = Forum.objects.create(
            title='Discussion',
            description='A forum description',
            subcategory=subtopic,
            user=self.user,
        )

    def test_forum_string_representation_uses_title(self):
        self.assertEqual(str(self.forum), 'Discussion')

    def test_authenticated_user_sees_comment_form(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('forum_detail', args=[self.forum.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '@commenter')
        self.assertContains(response, 'name="text"')

    def test_forum_creator_sees_edit_button(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('forum_detail', args=[self.forum.id]))

        self.assertContains(response, reverse(
            'update_forum',
            args=[self.forum.subcategory_id, self.forum.id],
        ))
        self.assertContains(response, 'Edit Forum')

    def test_other_authenticated_user_does_not_see_edit_button(self):
        other_user = get_user_model().objects.create_user(
            username='another-user',
            password='test-password',
        )
        self.client.force_login(other_user)

        response = self.client.get(reverse('forum_detail', args=[self.forum.id]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Edit Forum')

    def test_anonymous_user_does_not_see_edit_button(self):
        response = self.client.get(reverse('forum_detail', args=[self.forum.id]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Edit Forum')

    def test_forum_and_comments_show_relative_publication_times(self):
        Comment.objects.create(
            text='A recent comment',
            user=self.user,
            forum=self.forum,
        )

        response = self.client.get(reverse('forum_detail', args=[self.forum.id]))

        self.assertContains(response, 'Posted ')
        self.assertContains(response, ' ago', count=2)

    def test_only_forum_creator_can_open_edit_page(self):
        other_user = get_user_model().objects.create_user(
            username='another-user',
            password='test-password',
        )
        url = reverse(
            'update_forum',
            args=[self.forum.subcategory_id, self.forum.id],
        )
        self.client.force_login(self.user)

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.client.force_login(other_user)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_anonymous_user_is_redirected_from_edit_page(self):
        url = reverse(
            'update_forum',
            args=[self.forum.subcategory_id, self.forum.id],
        )

        response = self.client.get(url)

        self.assertRedirects(
            response,
            f'{reverse("login")}?next={url}',
            fetch_redirect_response=False,
        )

    def test_forum_creator_can_delete_forum(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse(
            'delete_forum',
            args=[self.forum.subcategory_id, self.forum.id],
        ))

        self.assertRedirects(
            response,
            reverse('forums', args=[self.forum.subcategory_id]),
        )
        self.assertFalse(Forum.objects.filter(pk=self.forum.id).exists())

    def test_other_user_cannot_delete_forum(self):
        other_user = get_user_model().objects.create_user(
            username='another-user',
            password='test-password',
        )
        self.client.force_login(other_user)

        response = self.client.post(reverse(
            'delete_forum',
            args=[self.forum.subcategory_id, self.forum.id],
        ))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Forum.objects.filter(pk=self.forum.id).exists())

    def test_anonymous_user_is_redirected_from_delete_page(self):
        url = reverse(
            'delete_forum',
            args=[self.forum.subcategory_id, self.forum.id],
        )

        response = self.client.post(url)

        self.assertRedirects(
            response,
            f'{reverse("login")}?next={url}',
            fetch_redirect_response=False,
        )
        self.assertTrue(Forum.objects.filter(pk=self.forum.id).exists())

    def test_delete_forum_rejects_get_requests(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse(
            'delete_forum',
            args=[self.forum.subcategory_id, self.forum.id],
        ))

        self.assertEqual(response.status_code, 405)
        self.assertTrue(Forum.objects.filter(pk=self.forum.id).exists())

    def test_comment_submission_saves_user_and_forum(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('forum_detail', args=[self.forum.id]),
            {'text': 'A useful comment'},
        )

        comment = Comment.objects.get()
        self.assertEqual(comment.text, 'A useful comment')
        self.assertEqual(comment.user, self.user)
        self.assertEqual(comment.forum, self.forum)
        self.assertRedirects(response, reverse('forum_detail', args=[self.forum.id]))

    def test_comment_edit_form_appears_in_forum_detail(self):
        comment = Comment.objects.create(
            text='Original comment',
            user=self.user,
            forum=self.forum,
        )
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('update_comment', args=[self.forum.id, comment.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'forum_detail.html')
        self.assertContains(response, '<textarea')
        self.assertContains(response, 'Original comment')
        self.assertContains(response, 'Save comment')

    def test_comment_author_can_update_comment_inline(self):
        comment = Comment.objects.create(
            text='Original comment',
            user=self.user,
            forum=self.forum,
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('update_comment', args=[self.forum.id, comment.id]),
            {'text': 'Updated comment'},
        )

        comment.refresh_from_db()
        self.assertEqual(comment.text, 'Updated comment')
        self.assertTrue(comment.is_edited)
        self.assertRedirects(
            response,
            reverse('forum_detail', args=[self.forum.id]),
        )

    def test_other_user_cannot_edit_comment_inline(self):
        comment = Comment.objects.create(
            text='Original comment',
            user=self.user,
            forum=self.forum,
        )
        other_user = get_user_model().objects.create_user(
            username='another-user',
            password='test-password',
        )
        self.client.force_login(other_user)

        response = self.client.post(
            reverse('update_comment', args=[self.forum.id, comment.id]),
            {'text': 'Changed by another user'},
        )

        self.assertEqual(response.status_code, 404)
        comment.refresh_from_db()
        self.assertEqual(comment.text, 'Original comment')

    def test_comment_author_sees_delete_button(self):
        comment = Comment.objects.create(
            text='My comment',
            user=self.user,
            forum=self.forum,
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse('forum_detail', args=[self.forum.id]))

        self.assertContains(
            response,
            reverse('delete_comment', args=[self.forum.id, comment.id]),
        )
        self.assertContains(response, 'Delete')

    def test_comment_author_can_delete_comment(self):
        comment = Comment.objects.create(
            text='Comment to delete',
            user=self.user,
            forum=self.forum,
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('delete_comment', args=[self.forum.id, comment.id])
        )

        self.assertRedirects(
            response,
            reverse('forum_detail', args=[self.forum.id]),
        )
        self.assertFalse(Comment.objects.filter(pk=comment.id).exists())

    def test_other_user_cannot_delete_comment(self):
        comment = Comment.objects.create(
            text='Protected comment',
            user=self.user,
            forum=self.forum,
        )
        other_user = get_user_model().objects.create_user(
            username='another-user',
            password='test-password',
        )
        self.client.force_login(other_user)

        response = self.client.post(
            reverse('delete_comment', args=[self.forum.id, comment.id])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Comment.objects.filter(pk=comment.id).exists())

    def test_anonymous_user_cannot_delete_comment(self):
        comment = Comment.objects.create(
            text='Protected comment',
            user=self.user,
            forum=self.forum,
        )
        url = reverse('delete_comment', args=[self.forum.id, comment.id])

        response = self.client.post(url)

        self.assertRedirects(
            response,
            f'{reverse("login")}?next={url}',
            fetch_redirect_response=False,
        )
        self.assertTrue(Comment.objects.filter(pk=comment.id).exists())

    def test_delete_comment_rejects_get_requests(self):
        comment = Comment.objects.create(
            text='Protected comment',
            user=self.user,
            forum=self.forum,
        )
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('delete_comment', args=[self.forum.id, comment.id])
        )

        self.assertEqual(response.status_code, 405)
        self.assertTrue(Comment.objects.filter(pk=comment.id).exists())
