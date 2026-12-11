
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [

    # ==================================
    # STUDENT CHATBOT HOMEPAGE
    # ==================================

    path('',views.home,name='home'),

    # ==================================
    # CHATBOT API
    # ==================================

    path('chat-api/',views.chat_api,name='chat_api'),

    # ==================================
    # ADMIN LOGIN
    # ==================================

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='chatbot/login.html'
        ),
        name='login'
    ),

    # ==================================
    # ADMIN LOGOUT
    # ==================================

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    # ==================================
    # ADMIN DASHBOARD
    # ==================================

    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

    # ==================================
    # CHAT HISTORY API
    # ==================================    

    path(
    'chat-history/',
    views.chat_history_api,
    name='chat_history_api'
),

   path(
    'new-chat/',
    views.new_chat_api,
    name='new_chat_api'
),

]

