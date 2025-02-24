from django.urls import path
from . import views

urlpatterns = [
    path('', views.UserLoginView.as_view(), name='default'),
]
