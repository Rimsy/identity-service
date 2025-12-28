# from django.urls import path
# from .views import LoginAPIView


# urlpatterns = [
#     path('login/', LoginAPIView.as_view(), name='login'),  ]
from django.urls import path
from .views import login_view,register_view,refresh_token_view

urlpatterns = [
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('refresh/', refresh_token_view, name='refresh-token'),
]


