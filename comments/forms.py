from django.forms import ModelForm
from .models import Forum, Comment

class ForumForm(ModelForm):
    class Meta:
        model = Forum
        fields = ['title', 'description']

class CommentForm(ModelForm):
    class Meta:
        model = Comment
        fields = ['text']