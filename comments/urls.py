from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.signout, name='logout'),
    path('login/', views.signin, name='login'),
    path('topics/', views.topics, name='topics'),
    path('comments/<int:subtopic_id>/', views.forums, name='forums'),
    path('comments/<int:forum_id>/', views.comments, name='comments'),
]