from django.shortcuts import render
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.http import HttpResponse

def index(request):
    return render(request, "chat/index.html")

def sala(request, room_name):
    context = {
        "room_name": room_name
    }
    return render(request, "chat/sala.html", context)

def trigger_update(request, room_name):
    mensaje = request.GET.get('mensaje', 'Mensaje de prueba')
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"room_{room_name}",
        {
            "type": "send_update",
            "mensaje": mensaje
        }
    )
    return HttpResponse(f"Mensaje enviado a {room_name}: {mensaje}")
