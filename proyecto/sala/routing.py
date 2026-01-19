from django.urls import re_path
from . import consumers_dnd

websocket_urlpatterns = [
    re_path(r'ws/dnd/(?P<nombre_sala>\w+)/$', consumers_dnd.DndSalaConsumer.as_asgi()),
]