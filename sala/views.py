# sala/views.py
from django.shortcuts import render
from .models import Sala, UsuarioConectado# Añade al inicio del archivo
from django.http import JsonResponse
import socket

def get_ip_address(request):
    """Obtiene la IP local del servidor"""
    try:
        # Obtiene la IP local
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return JsonResponse({'ip': ip})
    except:
        # Si falla, devuelve localhost
        return JsonResponse({'ip': '127.0.0.1'})

def index(request):
    return render(request, 'sala/index.html')

def sala(request, nombre_sala):
    sala_obj, created = Sala.objects.get_or_create(nombre=nombre_sala)
    usuarios = UsuarioConectado.objects.filter(sala=sala_obj)
    return render(request, 'sala/sala.html', {
        'nombre_sala': nombre_sala,
        'usuarios_conectados': usuarios
    })