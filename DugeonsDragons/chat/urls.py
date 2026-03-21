from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('sala/<str:room_name>/', views.sala, name='sala'),
    path('trigger/<str:room_name>/', views.trigger_update, name='trigger_update'),
]
