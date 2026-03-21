from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_dnd, name='index_dnd'),
    path('crear-sala/', views.crear_sala_dnd, name='crear_sala_dnd'),
    path('sala/<str:nombre_sala>/sm/', views.sala_sm, name='sala_sm'),
    path('sala/<str:nombre_sala>/jugador/', views.sala_jugador, name='sala_jugador'),
    path('sala/<str:nombre_sala>/unirse/', views.unirse_sala_dnd, name='unirse_sala_dnd'),
    path('ip/', views.get_ip_address, name='get_ip'),
]
