
from django.contrib import admin
from django.urls import path, include

urlpatterns = [

    path('admin/', admin.site.urls),

    # Public chatbot homepage and chatbot URLs
    path('', include('chatbot.urls')),

]
