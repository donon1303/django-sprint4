from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils.timezone import now

from .models import Category, Comment, Post, User


class AccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(username='owner')
        cls.reader = User.objects.create_user(username='reader')
        category = Category.objects.create(title='News', slug='news')
        cls.post = Post.objects.create(
            author=cls.owner, category=category, title='Preview',
            text='Draft', pub_date=now() + timedelta(days=1),
        )
        cls.detail = reverse('blog:post_detail', args=[cls.post.pk])

    def test_scheduled_post(self):
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.detail), 'Preview')
        self.assertNotContains(self.client.get(reverse('blog:index')),
                               'Preview')

    def test_reader_cannot_delete_post_or_change_others_comments(self):
        self.post.pub_date = now() - timedelta(days=1)
        self.post.save()
        comment = Comment.objects.create(
            post=self.post, author=self.owner, text='Original',
        )
        self.client.force_login(self.reader)
        for action in ('edit_comment', 'delete_comment'):
            url = reverse('blog:' + action, args=[self.post.pk, comment.pk])
            self.client.post(url, {'text': 'Changed'})
            comment.refresh_from_db()
            self.assertEqual(comment.text, 'Original')
        self.client.post(reverse('blog:delete_post', args=[self.post.pk]))
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_empty_post_displays_errors(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse('blog:create_post'), {})
        self.assertIn('title', response.context['form'].errors)
