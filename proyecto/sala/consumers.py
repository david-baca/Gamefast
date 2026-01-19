import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Sala, UsuarioConectado

class SalaConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.nombre_sala = self.scope['url_route']['kwargs']['nombre_sala']
        self.grupo_sala = f'sala_{self.nombre_sala}'
        
        # Obtener el nombre de usuario de los parámetros de consulta
        query_params = self.scope['query_string'].decode()
        if query_params and 'usuario=' in query_params:
            self.usuario = query_params.split('usuario=')[1]
        else:
            self.usuario = 'Anónimo'

        # Unirse al grupo de la sala
        await self.channel_layer.group_add(self.grupo_sala, self.channel_name)
        await self.accept()

        # Registrar al usuario como conectado
        await self.registrar_usuario(conectar=True)

        # Notificar a la sala que un usuario se ha unido
        await self.channel_layer.group_send(
            self.grupo_sala,
            {
                'type': 'usuario_conectado',
                'usuario': self.usuario,
                'accion': 'conectado'
            }
        )

    async def disconnect(self, close_code):
        # Eliminar al usuario de la lista de conectados
        await self.registrar_usuario(conectar=False)

        # Notificar a la sala que el usuario se ha ido
        await self.channel_layer.group_send(
            self.grupo_sala,
            {
                'type': 'usuario_conectado',
                'usuario': self.usuario,
                'accion': 'desconectado'
            }
        )

        # Salir del grupo
        await self.channel_layer.group_discard(self.grupo_sala, self.channel_name)

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        mensaje = text_data_json['mensaje']

        # Reenviar el mensaje a todos en la sala
        await self.channel_layer.group_send(
            self.grupo_sala,
            {
                'type': 'mensaje_sala',
                'usuario': self.usuario,
                'mensaje': mensaje
            }
        )

    async def mensaje_sala(self, event):
        # Enviar el mensaje al WebSocket del cliente
        await self.send(text_data=json.dumps({
            'tipo': 'mensaje',
            'usuario': event['usuario'],
            'mensaje': event['mensaje']
        }))

    async def usuario_conectado(self, event):
        # Enviar notificación de conexión/desconexión
        await self.send(text_data=json.dumps({
            'tipo': 'presencia',
            'usuario': event['usuario'],
            'accion': event['accion']
        }))

    @database_sync_to_async
    def registrar_usuario(self, conectar=True):
        sala, created = Sala.objects.get_or_create(nombre=self.nombre_sala)
        if conectar:
            UsuarioConectado.objects.get_or_create(
                usuario=self.usuario,
                sala=sala,
                defaults={'direccion_ip': self.scope['client'][0]}
            )
        else:
            UsuarioConectado.objects.filter(usuario=self.usuario, sala=sala).delete()