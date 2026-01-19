import json
import random
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Sala, Jugador, Evento

class DndSalaConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.nombre_sala = self.scope['url_route']['kwargs']['nombre_sala']
        self.grupo_sala = f'sala_dnd_{self.nombre_sala}'
        
        query_params = self.scope['query_string'].decode()
        params = {}
        if query_params:
            for param in query_params.split('&'):
                if '=' in param:
                    key, value = param.split('=')
                    params[key] = value
        
        self.usuario = params.get('usuario', 'Anónimo')
        self.es_sm = params.get('es_sm', 'false').lower() == 'true'
        self.personaje = params.get('personaje', self.usuario)
        self.clase = params.get('clase', 'guerrero')
        
        await self.channel_layer.group_add(self.grupo_sala, self.channel_name)
        await self.accept()
        
        jugador_obj = await self.registrar_jugador()
        await self.enviar_evento_sistema(f'🎮 {self.personaje} se ha unido')
        
        if self.es_sm:
            await self.enviar_controles_sm()
        
        await self.enviar_lista_jugadores_a_todos()

    async def disconnect(self, close_code):
        await self.marcar_desconectado()
        await self.enviar_evento_sistema(f'👋 {self.personaje} se ha ido')
        await self.enviar_lista_jugadores_a_todos()
        await self.channel_layer.group_discard(self.grupo_sala, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            tipo = data.get('tipo', '')
            
            if tipo == 'solicitar_jugadores':
                jugadores = await self.obtener_jugadores_conectados()
                await self.send(json.dumps({
                    'tipo': 'lista_jugadores',
                    'jugadores': jugadores
                }))
            elif tipo == 'accion_sm':
                await self.procesar_accion_sm(data)
            elif tipo == 'solicitar_estado':
                await self.enviar_estado_jugador_por_nombre(data.get('personaje'))
                
        except Exception as e:
            print(f"Error: {e}")

    async def procesar_accion_sm(self, data):
        if not self.es_sm:
            return
            
        accion = data.get('accion', '')
        
        if accion == 'aplicar_dano':
            await self.aplicar_dano(data)
        elif accion == 'aplicar_curacion':
            await self.aplicar_curacion(data)
        elif accion == 'siguiente_ronda':
            await self.siguiente_ronda()
        elif accion == 'generar_ataque':
            await self.generar_ataque_aleatorio(data)
        elif accion == 'expulsar_jugador':
            await self.expulsar_jugador(data)
        elif accion == 'eliminar_jugador':
            await self.eliminar_jugador(data)
        elif accion == 'expulsar_todos':
            await self.expulsar_todos_jugadores()
        elif accion == 'resetear_sala':
            await self.resetear_sala_completa()
        elif accion == 'actualizar_proteccion':
            await self.actualizar_proteccion_sala(data)

    async def aplicar_dano(self, data):
        objetivo_nombre = data.get('objetivo_nombre')
        cantidad = data.get('cantidad', 0)
        es_porcentaje = data.get('es_porcentaje', False)
        tipo_dano = data.get('tipo_dano', 'fisico')
        
        if not objetivo_nombre or cantidad <= 0:
            return
        
        # Obtener datos de protección de la sala
        sala = await self.obtener_sala()
        
        if objetivo_nombre == 'todos':
            jugadores = await self.obtener_todos_jugadores()
            for jugador in jugadores:
                if not jugador.es_script_master:
                    await self.aplicar_dano_individual(jugador, cantidad, es_porcentaje, tipo_dano, sala)
            return
        
        jugador = await self.obtener_jugador_por_nombre(objetivo_nombre)
        if jugador:
            await self.aplicar_dano_individual(jugador, cantidad, es_porcentaje, tipo_dano, sala)

    async def aplicar_dano_individual(self, jugador, cantidad, es_porcentaje, tipo_dano, sala):
        # Calcular daño base
        if es_porcentaje:
            dano_base = int(jugador.vida_maxima * (cantidad / 100))
        else:
            dano_base = cantidad
        
        # APLICAR PROTECCIÓN DEL TERRITORIO
        dano_final = dano_base
        
        # 1. Restar protección en puntos
        if sala.proteccion_puntos > 0:
            dano_final = max(0, dano_final - sala.proteccion_puntos)
        
        # 2. Aplicar protección porcentual
        if sala.proteccion_porcentaje > 0:
            reduccion = int(dano_final * (sala.proteccion_porcentaje / 100))
            dano_final = max(0, dano_final - reduccion)
        
        # 3. Aplicar incremento de daño
        if sala.incremento_dano_puntos > 0:
            dano_final += sala.incremento_dano_puntos
        
        if sala.incremento_dano_porcentaje > 0:
            incremento = int(dano_final * (sala.incremento_dano_porcentaje / 100))
            dano_final += incremento
        
        nueva_vida = max(0, jugador.vida_actual - dano_final)
        await self.actualizar_vida_jugador(jugador.id, nueva_vida)
        
        # Calcular protección aplicada
        proteccion_aplicada = dano_base - dano_final
        
        await self.channel_layer.group_send(self.grupo_sala, {
            'type': 'evento_dano',
            'objetivo': jugador.personaje,
            'dano': dano_base,
            'dano_final': dano_final,
            'proteccion_aplicada': max(0, proteccion_aplicada),
            'vida_actual': nueva_vida,
            'vida_maxima': jugador.vida_maxima,
            'tipo_dano': tipo_dano
        })
        
        if nueva_vida == 0:
            await self.enviar_evento_sistema(f'💀 {jugador.personaje} ha caído!')

    async def aplicar_curacion(self, data):
        objetivo_nombre = data.get('objetivo_nombre')
        cantidad = data.get('cantidad', 0)
        es_porcentaje = data.get('es_porcentaje', False)
        
        if not objetivo_nombre or cantidad <= 0:
            return
        
        if objetivo_nombre == 'todos':
            jugadores = await self.obtener_todos_jugadores()
            for jugador in jugadores:
                if not jugador.es_script_master:
                    await self.aplicar_curacion_individual(jugador, cantidad, es_porcentaje)
            return
        
        jugador = await self.obtener_jugador_por_nombre(objetivo_nombre)
        if jugador:
            await self.aplicar_curacion_individual(jugador, cantidad, es_porcentaje)

    async def aplicar_curacion_individual(self, jugador, cantidad, es_porcentaje):
        if es_porcentaje:
            curacion_real = int(jugador.vida_maxima * (cantidad / 100))
        else:
            curacion_real = cantidad
        
        nueva_vida = min(jugador.vida_maxima, jugador.vida_actual + curacion_real)
        curacion_efectiva = nueva_vida - jugador.vida_actual
        
        if curacion_efectiva > 0:
            await self.actualizar_vida_jugador(jugador.id, nueva_vida)
            
            await self.channel_layer.group_send(self.grupo_sala, {
                'type': 'evento_curacion',
                'objetivo': jugador.personaje,
                'curacion': curacion_efectiva,
                'vida_actual': nueva_vida,
                'vida_maxima': jugador.vida_maxima
            })

    async def siguiente_ronda(self):
        sala = await self.obtener_sala()
        nueva_ronda = sala.ronda_actual + 1
        await self.actualizar_ronda_sala(sala.id, nueva_ronda)
        
        await self.channel_layer.group_send(self.grupo_sala, {
            'type': 'cambio_ronda',
            'ronda': nueva_ronda
        })

    async def generar_ataque_aleatorio(self, data):
        objetivos = data.get('objetivos', [])
        if not objetivos:
            objetivos = await self.obtener_nombres_jugadores()
        
        sala = await self.obtener_sala()
        
        for objetivo in objetivos:
            jugador = await self.obtener_jugador_por_nombre(objetivo)
            if jugador and not jugador.es_script_master:
                dano_base = random.randint(5, 25)
                
                # Aplicar protección del territorio
                dano_final = dano_base
                if sala.proteccion_puntos > 0:
                    dano_final = max(0, dano_final - sala.proteccion_puntos)
                
                if sala.proteccion_porcentaje > 0:
                    reduccion = int(dano_final * (sala.proteccion_porcentaje / 100))
                    dano_final = max(0, dano_final - reduccion)
                
                nueva_vida = max(0, jugador.vida_actual - dano_final)
                await self.actualizar_vida_jugador(jugador.id, nueva_vida)
                
                tipo = random.choice(['fuego', 'frio', 'electrico', 'veneno'])
                
                await self.channel_layer.group_send(self.grupo_sala, {
                    'type': 'evento_dano',
                    'objetivo': objetivo,
                    'dano': dano_base,
                    'dano_final': dano_final,
                    'proteccion_aplicada': max(0, dano_base - dano_final),
                    'vida_actual': nueva_vida,
                    'vida_maxima': jugador.vida_maxima,
                    'tipo_dano': tipo,
                    'fuente': 'ambiente'
                })

    async def actualizar_proteccion_sala(self, data):
        if not self.es_sm:
            return
        
        proteccion_porcentaje = data.get('proteccion_porcentaje', 0)
        proteccion_puntos = data.get('proteccion_puntos', 0)
        incremento_dano_porcentaje = data.get('incremento_dano_porcentaje', 0)
        incremento_dano_puntos = data.get('incremento_dano_puntos', 0)
        
        sala = await self.obtener_sala()
        await self.actualizar_proteccion_sala_db(
            sala.id,
            proteccion_porcentaje,
            proteccion_puntos,
            incremento_dano_porcentaje,
            incremento_dano_puntos
        )
        
        mensaje = f'🛡️ Protección actualizada: {proteccion_porcentaje}%, +{proteccion_puntos} pts | '
        mensaje += f'Daño: +{incremento_dano_porcentaje}%, +{incremento_dano_puntos} pts'
        await self.enviar_evento_sistema(mensaje)

    async def expulsar_jugador(self, data):
        objetivo_nombre = data.get('objetivo_nombre')
        if objetivo_nombre:
            await self.marcar_jugador_desconectado_por_nombre(objetivo_nombre)
            await self.enviar_evento_sistema(f'👢 {objetivo_nombre} expulsado')
            await self.enviar_lista_jugadores_a_todos()

    async def eliminar_jugador(self, data):
        objetivo_nombre = data.get('objetivo_nombre')
        if objetivo_nombre:
            eliminado = await self.eliminar_jugador_por_nombre(objetivo_nombre)
            if eliminado:
                await self.enviar_evento_sistema(f'🗑️ {objetivo_nombre} eliminado')
                await self.enviar_lista_jugadores_a_todos()

    async def expulsar_todos_jugadores(self):
        jugadores = await self.obtener_jugadores_sala()
        for jugador in jugadores:
            if not jugador.es_script_master:
                await self.marcar_jugador_desconectado_por_nombre(jugador.personaje)
        await self.enviar_evento_sistema('👥❌ Todos expulsados')
        await self.enviar_lista_jugadores_a_todos()

    async def resetear_sala_completa(self):
        await self.eliminar_todos_jugadores()
        await self.enviar_evento_sistema('🔄 Sala reseteada')
        await self.enviar_lista_jugadores_a_todos()

    async def enviar_estado_jugador_por_nombre(self, nombre_personaje):
        jugador = await self.obtener_jugador_por_nombre(nombre_personaje)
        if jugador:
            await self.channel_layer.group_send(self.grupo_sala, {
                'type': 'estado_jugador_especifico',
                'personaje': jugador.personaje,
                'clase': jugador.clase,
                'vida_actual': jugador.vida_actual,
                'vida_maxima': jugador.vida_maxima,
                'armadura': jugador.armadura,
                'nivel': jugador.nivel,
                'experiencia': jugador.experiencia,
                'es_sm': jugador.es_script_master
            })

    async def enviar_controles_sm(self):
        await self.send(json.dumps({
            'tipo': 'controles_sm',
            'mensaje': 'Control total como SM'
        }))

    async def enviar_evento_sistema(self, mensaje):
        await self.channel_layer.group_send(self.grupo_sala, {
            'type': 'evento_sistema',
            'mensaje': mensaje
        })

    async def enviar_lista_jugadores_a_todos(self):
        jugadores = await self.obtener_jugadores_conectados()
        await self.channel_layer.group_send(self.grupo_sala, {
            'type': 'lista_jugadores',
            'jugadores': jugadores
        })

    async def evento_dano(self, event):
        await self.send(json.dumps({
            'tipo': 'evento_dano',
            'objetivo': event['objetivo'],
            'dano': event['dano'],
            'dano_final': event['dano_final'],
            'proteccion_aplicada': event['proteccion_aplicada'],
            'vida_actual': event['vida_actual'],
            'vida_maxima': event['vida_maxima'],
            'tipo_dano': event.get('tipo_dano', 'fisico'),
            'fuente': event.get('fuente', 'sm')
        }))

    async def evento_curacion(self, event):
        await self.send(json.dumps({
            'tipo': 'evento_curacion',
            'objetivo': event['objetivo'],
            'curacion': event['curacion'],
            'vida_actual': event['vida_actual'],
            'vida_maxima': event['vida_maxima']
        }))

    async def cambio_ronda(self, event):
        await self.send(json.dumps({
            'tipo': 'cambio_ronda',
            'ronda': event['ronda']
        }))

    async def evento_sistema(self, event):
        await self.send(json.dumps({
            'tipo': 'evento_sistema',
            'mensaje': event['mensaje']
        }))

    async def lista_jugadores(self, event):
        await self.send(json.dumps({
            'tipo': 'lista_jugadores',
            'jugadores': event['jugadores']
        }))

    async def estado_jugador_especifico(self, event):
        if event['personaje'] == self.personaje:
            await self.send(json.dumps({
                'tipo': 'estado_jugador',
                'personaje': event['personaje'],
                'clase': event['clase'],
                'vida_actual': event['vida_actual'],
                'vida_maxima': event['vida_maxima'],
                'armadura': event['armadura'],
                'nivel': event['nivel'],
                'experiencia': event['experiencia'],
                'es_sm': event['es_sm']
            }))

    @database_sync_to_async
    def registrar_jugador(self):
        vida_por_clase = {
            'guerrero': 120, 'barbaro': 130, 'paladin': 110,
            'mago': 80, 'brujo': 85, 'clerigo': 90,
            'picaro': 85, 'bardo': 85, 'monje': 95, 'druida': 100
        }
        
        armadura_por_clase = {
            'guerrero': 16, 'barbaro': 14, 'paladin': 18,
            'mago': 12, 'brujo': 13, 'clerigo': 17,
            'picaro': 14, 'bardo': 13, 'monje': 15, 'druida': 14
        }
        
        sala, _ = Sala.objects.get_or_create(nombre=self.nombre_sala)
        
        jugador, created = Jugador.objects.get_or_create(
            usuario=self.usuario,
            sala=sala,
            defaults={
                'personaje': self.personaje,
                'clase': self.clase,
                'es_script_master': self.es_sm,
                'conectado': True,
                'vida_maxima': vida_por_clase.get(self.clase, 100),
                'vida_actual': vida_por_clase.get(self.clase, 100),
                'armadura': armadura_por_clase.get(self.clase, 10)
            }
        )
        
        if not created:
            jugador.personaje = self.personaje
            jugador.clase = self.clase
            jugador.conectado = True
            if jugador.vida_actual <= 0:
                jugador.vida_actual = jugador.vida_maxima
            jugador.save()
        
        return jugador

    @database_sync_to_async
    def obtener_sala(self):
        return Sala.objects.get(nombre=self.nombre_sala)

    @database_sync_to_async
    def actualizar_proteccion_sala_db(self, sala_id, proteccion_porcentaje, proteccion_puntos, 
                                      incremento_dano_porcentaje, incremento_dano_puntos):
        Sala.objects.filter(id=sala_id).update(
            proteccion_porcentaje=proteccion_porcentaje,
            proteccion_puntos=proteccion_puntos,
            incremento_dano_porcentaje=incremento_dano_porcentaje,
            incremento_dano_puntos=incremento_dano_puntos
        )

    @database_sync_to_async
    def marcar_desconectado(self):
        Jugador.objects.filter(
            usuario=self.usuario,
            sala__nombre=self.nombre_sala
        ).update(conectado=False)

    @database_sync_to_async
    def marcar_jugador_desconectado_por_nombre(self, nombre_personaje):
        Jugador.objects.filter(
            personaje=nombre_personaje,
            sala__nombre=self.nombre_sala
        ).update(conectado=False)
        return True

    @database_sync_to_async
    def obtener_jugador_por_nombre(self, nombre_personaje):
        return Jugador.objects.filter(
            personaje=nombre_personaje,
            sala__nombre=self.nombre_sala
        ).first()

    @database_sync_to_async
    def actualizar_vida_jugador(self, jugador_id, nueva_vida):
        Jugador.objects.filter(id=jugador_id).update(vida_actual=nueva_vida)
        return True

    @database_sync_to_async
    def actualizar_ronda_sala(self, sala_id, nueva_ronda):
        Sala.objects.filter(id=sala_id).update(ronda_actual=nueva_ronda)
        return True

    @database_sync_to_async
    def obtener_jugadores_conectados(self):
        jugadores = Jugador.objects.filter(
            sala__nombre=self.nombre_sala,
            conectado=True
        ).values(
            'personaje', 'clase', 'vida_actual', 
            'vida_maxima', 'nivel', 'armadura', 'es_script_master'
        )
        return list(jugadores)

    @database_sync_to_async
    def obtener_jugadores_sala(self):
        return list(Jugador.objects.filter(
            sala__nombre=self.nombre_sala
        ))

    @database_sync_to_async
    def obtener_nombres_jugadores(self):
        return list(Jugador.objects.filter(
            sala__nombre=self.nombre_sala,
            conectado=True,
            es_script_master=False
        ).values_list('personaje', flat=True))

    @database_sync_to_async
    def obtener_todos_jugadores(self):
        return list(Jugador.objects.filter(
            sala__nombre=self.nombre_sala,
            es_script_master=False,
            conectado=True
        ))

    @database_sync_to_async
    def eliminar_jugador_por_nombre(self, nombre_personaje):
        deleted, _ = Jugador.objects.filter(
            personaje=nombre_personaje,
            sala__nombre=self.nombre_sala
        ).delete()
        return deleted > 0

    @database_sync_to_async
    def eliminar_todos_jugadores(self):
        Jugador.objects.filter(
            sala__nombre=self.nombre_sala
        ).delete()
        return True