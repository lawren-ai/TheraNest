from django.urls import path
from . import views

app_name = 'therapy'

urlpatterns = [
    path('chat/', views.chat, name='chat'),

    path('transcribe/', views.transcribe_audio, name='transcribe_audio'),
    path('tts/', views.text_to_speech, name='text_to_speech'),
    path('voices/', views.list_voices, name='list_voices'),
    path('sessions/', views.list_sessions, name='list_sessions'),
    path('sessions/create/', views.create_session, name='create_session'),
    path('sessions/<int:session_id>/', views.get_session, name='get_session'),
    path('sessions/<int:session_id>/delete/', views.delete_session, name='delete_session'),

    path('profile/', views.user_profile, name='user_profile'),

    path('mood/log/', views.log_mood, name='log_mood'),
    path('mood/history/', views.get_mood_history, name='get_mood_history'),



]

