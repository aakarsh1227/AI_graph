from django.urls import path
from .views import ChatView, index

urlpatterns = [
    path('', index, name='index'), # This uses the 'index' function
    path('api/chat/', ChatView.as_view(), name='chat'),
]