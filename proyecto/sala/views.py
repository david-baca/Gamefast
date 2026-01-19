from django.shortcuts import render, redirect
from django.http import JsonResponse
import socket
from .models import Sala, Jugador

def index_dnd(request):
    """Página principal D&D"""
    return render(request, 'sala/index_dnd.html')

def crear_sala_dnd(request):
    """Crear nueva sala D&D"""
    if request.method == 'POST':
        nombre_sala = request.POST.get('nombre_sala')
        descripcion = request.POST.get('descripcion', '')
        usuario = request.POST.get('usuario', 'Master')
        
        # Crear sala
        sala, created = Sala.objects.get_or_create(
            nombre=nombre_sala,
            defaults={'descripcion': descripcion}
        )
        
        # Redirigir al SM
        return redirect(f'/sala/{nombre_sala}/sm/?usuario={usuario}&personaje={usuario}&es_sm=true')
    
    return render(request, 'sala/crear_sala.html')

def sala_sm(request, nombre_sala):
    """Vista para Script Master"""
    sala_obj, created = Sala.objects.get_or_create(nombre=nombre_sala)
    jugadores = Jugador.objects.filter(sala=sala_obj, conectado=True)
    
    return render(request, 'sala/sm.html', {
        'nombre_sala': nombre_sala,
        'sala': sala_obj,
        'jugadores': jugadores
    })

def sala_jugador(request, nombre_sala):
    """Vista para jugadores normales"""
    usuario = request.GET.get('usuario', 'Anónimo')
    personaje = request.GET.get('personaje', usuario)
    clase = request.GET.get('clase', 'guerrero')
    
    sala_obj, created = Sala.objects.get_or_create(nombre=nombre_sala)
    
    return render(request, 'sala/jugador.html', {
        'nombre_sala': nombre_sala,
        'usuario': usuario,
        'personaje': personaje,
        'clase': clase,
        'sala': sala_obj
    })

def unirse_sala_dnd(request, nombre_sala):
    """Unirse a una sala existente"""
    if request.method == 'POST':
        usuario = request.POST.get('usuario')
        personaje = request.POST.get('personaje', usuario)
        clase = request.POST.get('clase', 'guerrero')
        
        return redirect(f'/sala/{nombre_sala}/jugador/?usuario={usuario}&personaje={personaje}&clase={clase}')
    
    return render(request, 'sala/unirse_sala.html', {'nombre_sala': nombre_sala})

def get_ip_address(request):
    """Obtiene la IP local del servidor"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return JsonResponse({'ip': ip})
    except:
        return JsonResponse({'ip': '127.0.0.1'})