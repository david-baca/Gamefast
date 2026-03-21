from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from sala.models import Sala, Jugador
import json

# Versión simplificada temporal
class CombatSystem:
    @staticmethod
    def calculate_damage(dano_base, sala):
        return dano_base, 0
    
    @staticmethod
    def calculate_healing(vida_actual, vida_maxima, curacion):
        nueva_vida = min(vida_actual + curacion, vida_maxima)
        return nueva_vida, nueva_vida - vida_actual

class PlayerStats:
    pass

@require_http_methods(["GET"])
def listar_salas(request):
    """API: Lista todas las salas disponibles"""
    salas = Sala.objects.all().values('nombre', 'descripcion', 'ronda_actual')
    
    # Contar jugadores conectados en cada sala
    for sala in salas:
        sala['jugadores_conectados'] = Jugador.objects.filter(
            sala__nombre=sala['nombre'],
            conectado=True
        ).count()
    
    return JsonResponse({'salas': list(salas)})

@require_http_methods(["GET"])
def obtener_jugadores_sala(request, nombre_sala):
    """API: Obtiene jugadores de una sala"""
    try:
        sala = Sala.objects.get(nombre=nombre_sala)
        jugadores = Jugador.objects.filter(
            sala=sala, 
            conectado=True
        ).values(
            'id', 'personaje', 'clase', 'vida_actual', 
            'vida_maxima', 'nivel', 'armadura', 'es_script_master'
        )
        return JsonResponse({'jugadores': list(jugadores)})
    except Sala.DoesNotExist:
        return JsonResponse({'error': 'Sala no encontrada'}, status=404)

@csrf_exempt
@require_http_methods(["POST"])
def aplicar_dano(request):
    """API: Aplica daño a un jugador"""
    try:
        data = json.loads(request.body)
        objetivo_nombre = data.get('objetivo_nombre')
        cantidad = data.get('cantidad', 0)
        es_porcentaje = data.get('es_porcentaje', False)
        tipo_dano = data.get('tipo_dano', 'fisico')
        
        if objetivo_nombre == 'todos':
            jugadores = Jugador.objects.filter(conectado=True, es_script_master=False)
            resultados = []
            for jugador in jugadores:
                resultado = aplicar_dano_individual(jugador, cantidad, es_porcentaje, tipo_dano, jugador.sala)
                resultados.append(resultado)
            return JsonResponse({'success': True, 'resultados': resultados})
        else:
            jugador = Jugador.objects.get(personaje=objetivo_nombre)
            resultado = aplicar_dano_individual(jugador, cantidad, es_porcentaje, tipo_dano, jugador.sala)
            return JsonResponse({'success': True, 'resultado': resultado})
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def aplicar_dano_individual(jugador, cantidad, es_porcentaje, tipo_dano, sala):
    """Función auxiliar para aplicar daño"""
    if es_porcentaje:
        dano_base = int(jugador.vida_maxima * (cantidad / 100))
    else:
        dano_base = cantidad
    
    dano_final, proteccion_aplicada = CombatSystem.calculate_damage(dano_base, sala)
    nueva_vida = max(0, jugador.vida_actual - dano_final)
    
    jugador.vida_actual = nueva_vida
    jugador.save()
    
    return {
        'personaje': jugador.personaje,
        'dano_base': dano_base,
        'dano_final': dano_final,
        'proteccion_aplicada': proteccion_aplicada,
        'vida_actual': nueva_vida,
        'vida_maxima': jugador.vida_maxima,
        'tipo_dano': tipo_dano
    }

@csrf_exempt
@require_http_methods(["POST"])
def aplicar_curacion(request):
    """API: Aplica curación a un jugador"""
    try:
        data = json.loads(request.body)
        objetivo_nombre = data.get('objetivo_nombre')
        cantidad = data.get('cantidad', 0)
        es_porcentaje = data.get('es_porcentaje', False)
        
        if objetivo_nombre == 'todos':
            jugadores = Jugador.objects.filter(conectado=True, es_script_master=False)
            resultados = []
            for jugador in jugadores:
                resultado = aplicar_curacion_individual(jugador, cantidad, es_porcentaje)
                resultados.append(resultado)
            return JsonResponse({'success': True, 'resultados': resultados})
        else:
            jugador = Jugador.objects.get(personaje=objetivo_nombre)
            resultado = aplicar_curacion_individual(jugador, cantidad, es_porcentaje)
            return JsonResponse({'success': True, 'resultado': resultado})
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def aplicar_curacion_individual(jugador, cantidad, es_porcentaje):
    """Función auxiliar para aplicar curación"""
    if es_porcentaje:
        curacion_real = int(jugador.vida_maxima * (cantidad / 100))
    else:
        curacion_real = cantidad
    
    nueva_vida, curacion_efectiva = CombatSystem.calculate_healing(
        jugador.vida_actual, jugador.vida_maxima, curacion_real
    )
    
    jugador.vida_actual = nueva_vida
    jugador.save()
    
    return {
        'personaje': jugador.personaje,
        'curacion': curacion_efectiva,
        'vida_actual': nueva_vida,
        'vida_maxima': jugador.vida_maxima
    }

@require_http_methods(["GET"])
def obtener_estado_jugador(request, personaje):
    """API: Obtiene estado completo de un jugador"""
    try:
        jugador = Jugador.objects.get(personaje=personaje)
        return JsonResponse({
            'personaje': jugador.personaje,
            'clase': jugador.clase,
            'vida_actual': jugador.vida_actual,
            'vida_maxima': jugador.vida_maxima,
            'nivel': jugador.nivel,
            'armadura': jugador.armadura,
            'experiencia': jugador.experiencia,
            'es_script_master': jugador.es_script_master
        })
    except Jugador.DoesNotExist:
        return JsonResponse({'error': 'Jugador no encontrado'}, status=404)

@csrf_exempt
@require_http_methods(["POST"])
def crear_sala_api(request):
    """API: Crear nueva sala"""
    try:
        data = json.loads(request.body)
        nombre_sala = data.get('nombre_sala')
        descripcion = data.get('descripcion', '')
        usuario = data.get('usuario', 'Master')
        
        sala, created = Sala.objects.get_or_create(
            nombre=nombre_sala,
            defaults={'descripcion': descripcion}
        )
        
        return JsonResponse({
            'success': True,
            'sala_nombre': sala.nombre,
            'redirect_url': f'/sala/{sala.nombre}/sm/?usuario={usuario}&personaje={usuario}&es_sm=true'
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def unirse_sala_api(request):
    """API: Unirse a sala existente"""
    try:
        data = json.loads(request.body)
        sala_nombre = data.get('sala_nombre')
        usuario = data.get('usuario')
        personaje = data.get('personaje', usuario)
        clase = data.get('clase', 'guerrero')
        
        # Verificar que la sala existe
        Sala.objects.get(nombre=sala_nombre)
        
        return JsonResponse({
            'success': True,
            'redirect_url': f'/sala/{sala_nombre}/jugador/?usuario={usuario}&personaje={personaje}&clase={clase}'
        })
    except Sala.DoesNotExist:
        return JsonResponse({'error': 'Sala no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@require_http_methods(["GET"])
def estado_sala(request, nombre_sala):
    """API: Obtiene estado completo de la sala"""
    try:
        sala = Sala.objects.get(nombre=nombre_sala)
        jugadores = Jugador.objects.filter(sala=sala, conectado=True).values(
            'personaje', 'clase', 'vida_actual', 'vida_maxima', 
            'nivel', 'armadura', 'es_script_master'
        )
        
        return JsonResponse({
            'sala': {
                'nombre': sala.nombre,
                'descripcion': sala.descripcion,
                'ronda_actual': sala.ronda_actual,
                'proteccion_porcentaje': sala.proteccion_porcentaje,
                'proteccion_puntos': sala.proteccion_puntos,
                'incremento_dano_porcentaje': sala.incremento_dano_porcentaje,
                'incremento_dano_puntos': sala.incremento_dano_puntos
            },
            'jugadores': list(jugadores)
        })
    except Sala.DoesNotExist:
        return JsonResponse({'error': 'Sala no encontrada'}, status=404)

@csrf_exempt
@require_http_methods(["POST"])
def acciones_sm(request, nombre_sala):
    """API: Ejecutar acciones del Script Master"""
    try:
        data = json.loads(request.body)
        accion = data.get('accion')
        
        if accion == 'expulsar_jugador':
            objetivo = data.get('objetivo_nombre')
            Jugador.objects.filter(personaje=objetivo).update(conectado=False)
            return JsonResponse({'success': True, 'mensaje': f'Jugador {objetivo} expulsado'})
            
        elif accion == 'eliminar_jugador':
            objetivo = data.get('objetivo_nombre')
            Jugador.objects.filter(personaje=objetivo).delete()
            return JsonResponse({'success': True, 'mensaje': f'Jugador {objetivo} eliminado'})
            
        elif accion == 'expulsar_todos':
            Jugador.objects.filter(es_script_master=False).update(conectado=False)
            return JsonResponse({'success': True, 'mensaje': 'Todos los jugadores expulsados'})
            
        elif accion == 'resetear_sala':
            Jugador.objects.all().delete()
            return JsonResponse({'success': True, 'mensaje': 'Sala reseteada'})
            
        else:
            return JsonResponse({'error': 'Acción no válida'}, status=400)
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def actualizar_proteccion(request, nombre_sala):
    """API: Actualizar protección del territorio"""
    try:
        data = json.loads(request.body)
        sala = Sala.objects.get(nombre=nombre_sala)
        
        sala.proteccion_porcentaje = data.get('proteccion_porcentaje', 0)
        sala.proteccion_puntos = data.get('proteccion_puntos', 0)
        sala.incremento_dano_porcentaje = data.get('incremento_dano_porcentaje', 0)
        sala.incremento_dano_puntos = data.get('incremento_dano_puntos', 0)
        sala.save()
        
        return JsonResponse({'success': True, 'mensaje': 'Protección actualizada'})
    except Sala.DoesNotExist:
        return JsonResponse({'error': 'Sala no encontrada'}, status=404)

@csrf_exempt
@require_http_methods(["POST"])
def siguiente_ronda_api(request, nombre_sala):
    """API: Avanzar a siguiente ronda"""
    try:
        sala = Sala.objects.get(nombre=nombre_sala)
        sala.ronda_actual += 1
        sala.save()
        
        return JsonResponse({'success': True, 'ronda_actual': sala.ronda_actual})
    except Sala.DoesNotExist:
        return JsonResponse({'error': 'Sala no encontrada'}, status=404)
