import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from sala.models import Sala, Jugador

class GameEventConsumer(AsyncWebsocketConsumer):
    """WebSocket simple que solo envía notificaciones de eventos"""
    
    async def connect(self):
        self.nombre_sala = self.scope['url_route']['kwargs']['nombre_sala']
        self.grupo_sala = f'sala_{self.nombre_sala}'
        
        # Parsear parámetros de conexión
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
        
        await self.channel_layer.group_add(self.grupo_sala, self.channel_name)
        await self.accept()
        
        # Notificar a todos que un nuevo jugador se unió
        await self.notificar_nuevo_jugador()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.grupo_sala, self.channel_name)
        
        # Marcar como desconectado en la base de datos
        await self.marcar_desconectado()
        
        # Notificar a todos que el jugador se fue
        await self.notificar_jugador_salio()
    
    async def receive(self, text_data):
        """Recibe solo notificaciones de eventos"""
        try:
            data = json.loads(text_data)
            evento = data.get('evento')
            
            # Solo reenvía el evento a todos
            if evento in ['nuevo_jugador', 'jugador_salio', 'dano_aplicado', 
                         'curacion_aplicada', 'ronda_avanzada', 'proteccion_actualizada']:
                await self.channel_layer.group_send(
                    self.grupo_sala,
                    {
                        'type': 'propagar_evento',
                        'evento': evento,
                        'data': data.get('data', {})
                    }
                )
        except json.JSONDecodeError:
            pass
    
    async def propagar_evento(self, event):
        """Propaga evento a todos los clientes"""
        await self.send(text_data=json.dumps({
            'evento': event['evento'],
            'data': event['data']
        }))
    
    async def notificar_nuevo_jugador(self):
        """Notifica a todos sobre nuevo jugador"""
        await self.channel_layer.group_send(
            self.grupo_sala,
            {
                'type': 'propagar_evento',
                'evento': 'nuevo_jugador',
                'data': {
                    'personaje': self.personaje,
                    'es_sm': self.es_sm
                }
            }
        )
    
    async def notificar_jugador_salio(self):
        """Notifica a todos que un jugador se fue"""
        await self.channel_layer.group_send(
            self.grupo_sala,
            {
                'type': 'propagar_evento',
                'evento': 'jugador_salio',
                'data': {
                    'personaje': self.personaje
                }
            }
        )
    
    @database_sync_to_async
    def marcar_desconectado(self):
        """Marca al jugador como desconectado en la base de datos"""
        try:
            jugador = Jugador.objects.get(
                personaje=self.personaje,
                sala__nombre=self.nombre_sala
            )
            jugador.conectado = False
            jugador.save()
        except Jugador.DoesNotExist:
            pass
