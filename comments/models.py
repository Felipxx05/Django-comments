from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.name

class SubCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    parent = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories')
    def __str__(self):
        return self.name + ' - ' + self.parent.name

class Forum(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    is_edited = models.BooleanField(default=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='forums',
        null=True,
        blank=True,
    )
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE, related_name='forums')
    def __str__(self):
        return self.title

class Comment(models.Model):
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_edited = models.BooleanField(default=False)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_comments', blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    forum = models.ForeignKey(Forum, on_delete=models.CASCADE, related_name='comments')
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Comment by {self.user} ({self.created_at:%Y-%m-%d %H:%M})'