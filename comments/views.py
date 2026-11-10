from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.http import require_http_methods
from .models import Comment, Category, SubCategory, Forum
from .forms import ForumForm, CommentForm
from django.contrib import messages

# Create your views here.
def index(request):
    recent_forums = Forum.objects.select_related(
        'subcategory',
        'user',
    ).order_by('-created_at')[:5]
    return render(request, 'index.html', {'recent_forums': recent_forums})

def signup(request):
    context = {'form':UserCreationForm}
    if request.method == 'GET':
        return render(request, 'signup.html', context)
    else:
        if request.POST['password1'] == request.POST['password2']:
            try:
                user = User.objects.create_user(username=request.POST['username'], password=request.POST['password2'])
                user.save()
                login(request, user)
                return redirect('topics')
            except IntegrityError:
                context['error_user'] = "The username already exists"
                return render(request, 'signup.html', context)
        else:
            context['error_passw'] = "The passwords do not match"
            return render(request, 'signup.html', context)

def signout(request):
    logout(request)
    return redirect('index')

def signin(request):
    context = {'form':AuthenticationForm}
    if request.method == 'GET':
        return render(request, 'login.html', context)
    else:
        user = authenticate(username=request.POST['username'], password=request.POST['password'])
        if user is not None:
            login(request, user)
            return redirect('topics')
        else:
            context['error'] = "Invalid username or password"
            return render(request, 'login.html', context)
        
def topics(request):
    topics = Category.objects.prefetch_related('subcategories').all()
    context = {'topics': topics}
    return render(request, 'topics.html', context)

def subtopics(request):
    subtopics = SubCategory.objects.all()
    context = {'subtopics': subtopics}
    return render(request, 'topics.html', context)
    
def forums(request, subtopic_id):
    subtopic = get_object_or_404(SubCategory, pk=subtopic_id)
    return render(request, 'forums.html', {'subtopic': subtopic})

def create_forum(request, subtopic_id):
    subtopic = get_object_or_404(SubCategory, pk=subtopic_id)
    if not request.user.is_authenticated:
        messages.info(request, "You must be logged in to create a forum.")
        return redirect('login')
    else:
        if request.method == 'POST':
            form = ForumForm(request.POST)
            if form.is_valid():
                new_forum = form.save(commit=False)
                new_forum.subcategory = subtopic
                new_forum.user = request.user
                new_forum.save()
                return redirect('forums', subtopic_id=subtopic.id)
        else:
            form = ForumForm()
        return render(request, 'create_forum.html', {'form': form, 'subtopic': subtopic})

def forum_detail(request, forum_id):
    forum = get_object_or_404(Forum, pk=forum_id)
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        form = CommentForm(request.POST)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.user = request.user
            new_comment.forum = forum
            new_comment.save()
            return redirect('forum_detail', forum_id=forum.id)
    else:
        form = CommentForm()
    return render(request, 'forum_detail.html', {'forum': forum, 'form': form})

@login_required(login_url='login')
def update_forum(request, subtopic_id, forum_id):
    forum = get_object_or_404(
        Forum,
        pk=forum_id,
        subcategory_id=subtopic_id,
        user=request.user,
    )
    if request.method == 'POST':
        form = ForumForm(request.POST, instance=forum)
        if form.is_valid():
            forum_updated = form.save(commit=False)
            forum_updated.is_edited = True
            forum_updated.save()
            return redirect('forum_detail', forum_id=forum.id)
    else:
        form = ForumForm(instance=forum)
    return render(request, 'update_forum.html', {'form': form, 'forum': forum})

@login_required(login_url='login')
@require_POST
def delete_forum(request, subtopic_id, forum_id):
    forum = get_object_or_404(
        Forum,
        pk=forum_id,
        subcategory_id=subtopic_id,
        user=request.user,
    )
    subtopic_id = forum.subcategory_id
    forum.delete()
    return redirect('forums', subtopic_id=subtopic_id)

@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def update_comment(request, forum_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        forum_id=forum_id,
        user=request.user,
    )
    forum = comment.forum
    if request.method == 'POST':
        edit_form = CommentForm(request.POST, instance=comment)
        if edit_form.is_valid():
            comment_updated = edit_form.save(commit=False)
            comment_updated.is_edited = True
            comment_updated.save()
            return redirect('forum_detail', forum_id=forum.id)
    else:
        edit_form = CommentForm(instance=comment)
    return render(request, 'forum_detail.html', {
        'forum': forum,
        'form': CommentForm(),
        'editing_comment': comment,
        'edit_form': edit_form,
    })

@login_required(login_url='login')
@require_POST
def delete_comment(request, forum_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        forum_id=forum_id,
        user=request.user,
    )
    forum = comment.forum
    comment.delete()
    return redirect('forum_detail', forum_id=forum.id)