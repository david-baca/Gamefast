from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('sala/<str:nombre_sala>/', views.sala, name='sala'),
    path('ip/', views.get_ip_address, name='get_ip'),  # Nueva ruta
]