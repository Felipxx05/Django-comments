from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.signout, name='logout'),
    path('login/', views.signin, name='login'),
    path('topics/', views.topics, name='topics'),
    path('forums/<int:subtopic_id>/', views.forums, name='forums'),
    path('forum/<int:forum_id>/', views.forum_detail, name='forum_detail'),
    path('forums/<int:subtopic_id>/create/', views.create_forum, name='create_forum'),
    path('forums/<int:subtopic_id>/update/<int:forum_id>/', views.update_forum, name='update_forum'),
    path('forums/<int:subtopic_id>/delete/<int:forum_id>/', views.delete_forum, name='delete_forum'),
    path('forum/<int:forum_id>/comments/<int:comment_id>/edit/', views.update_comment, name='update_comment'),
    path('forum/<int:forum_id>/comments/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
]