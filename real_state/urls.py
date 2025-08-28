from django.urls import path
from . import views


urlpatterns = [
    path('demo1', views.index, name='index'),
]