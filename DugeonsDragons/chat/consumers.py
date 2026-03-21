from channels.generic.websocket import AsyncWebsocketConsumer
import json

# Diccionario global: { sala_nombre: cantidad_usuarios }
salas_disponibles = {}

class SalaConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs'].get('room_name', None)
        # Grupo global para todos los que quieren recibir el listado de salas
        self.global_group_name = "salas_global"

        await self.channel_layer.group_add(self.global_group_name, self.channel_name)
        await self.accept()

        if self.room_name:
            # Unirse a la sala real
            await self.channel_layer.group_add(f"room_{self.room_name}", self.channel_name)
            salas_disponibles[self.room_name] = salas_disponibles.get(self.room_name, 0) + 1

        salas_para_enviar = salas_disponibles.copy()  # hacemos una copia para no tocar el original
        salas_para_enviar.pop("salas_global", None) 

        # Mandar a todos el estado actualizado de salas
        await self.channel_layer.group_send(
            self.global_group_name,
            {
                "type": "actualizar_salas",
                "salas": salas_para_enviar
            }
        )

    async def disconnect(self, close_code):
        if self.room_name:
            salas_disponibles[self.room_name] = max(salas_disponibles.get(self.room_name, 1) - 1, 0)
            if salas_disponibles[self.room_name] == 0:
                del salas_disponibles[self.room_name]

        await self.channel_layer.group_discard(self.global_group_name, self.channel_name)
        if self.room_name:
            await self.channel_layer.group_discard(f"room_{self.room_name}", self.channel_name)

        # Mandar actualización de salas a todos
        await self.channel_layer.group_send(
            self.global_group_name,
            {
                "type": "actualizar_salas",
                "salas": salas_disponibles
            }
        )

    # Evento que envía las salas a los clientes
    async def actualizar_salas(self, event):
        await self.send(text_data=json.dumps({
            "tipo": "salas",
            "salas": event["salas"]
        }))

    # Evento para mensajes dentro de una sala
    async def send_update(self, event):
        await self.send(text_data=json.dumps({
            "tipo": "mensaje",
            "mensaje": event["mensaje"]
        }))