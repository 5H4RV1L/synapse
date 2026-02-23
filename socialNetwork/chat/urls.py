from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_page, name='chat'),
    path('messages/', views.get_messages, name='get_messages'),
    path('send/', views.send_message, name='send_message'),
]