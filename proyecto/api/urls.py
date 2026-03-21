from django.urls import path
from . import views

urlpatterns = [
    path('salas/', views.listar_salas, name='listar_salas'),
    path('sala/<str:nombre_sala>/jugadores/', views.obtener_jugadores_sala, name='obtener_jugadores_sala'),
    path('aplicar-dano/', views.aplicar_dano, name='aplicar_dano'),
    path('aplicar-curacion/', views.aplicar_curacion, name='aplicar_curacion'),
    path('jugador/<str:personaje>/', views.obtener_estado_jugador, name='obtener_estado_jugador'),
    path('crear-sala/', views.crear_sala_api, name='crear_sala_api'),
    path('unirse-sala/', views.unirse_sala_api, name='unirse_sala_api'),
    path('sala/<str:nombre_sala>/estado/', views.estado_sala, name='estado_sala'),
    path('sala/<str:nombre_sala>/acciones/', views.acciones_sm, name='acciones_sm'),
    path('sala/<str:nombre_sala>/proteccion/', views.actualizar_proteccion, name='actualizar_proteccion'),
    path('sala/<str:nombre_sala>/ronda/', views.siguiente_ronda_api, name='siguiente_ronda_api'),
]
