from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required
from .models import Comment, Category

# Create your views here.
def index(request):
    return render(request, 'index.html')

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
                return redirect('comments')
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
            return redirect('comments')
        else:
            context['error'] = "Invalid username or password"
            return render(request, 'login.html', context)
        
def topics(request):
    categories = Category.objects.all()
    context = {'categories':categories}
    return render(request, 'topics.html', context)

def comments(request):
    return render(request, 'comments.html')
