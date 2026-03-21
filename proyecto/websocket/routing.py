from django.urls import path
from .handlers import GameEventConsumer

websocket_urlpatterns = [
    path('ws/game/<str:nombre_sala>/', GameEventConsumer.as_asgi()),
]
