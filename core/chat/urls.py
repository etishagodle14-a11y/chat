from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='chat_index'), # Home page par user list
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('<str:room_name>/', views.room, name='room'),
    path('', views.index, name='chat_index'),
]