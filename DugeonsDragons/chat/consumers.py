import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .game_logic import Partida, Jugador, Elemento, Enemigo, Arma, Armadura, Arena

# Almacenamiento en memoria de partidas activas
partidas_activas = {}

class GameConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'game_{self.room_name}'

        # Unirse al grupo de la sala
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

        # Si no existe partida para esta sala, crearla
        if self.room_name not in partidas_activas:
            partidas_activas[self.room_name] = Partida(self.room_name)

        # Crear un jugador para este usuario (por simplicidad, con nombre = canal)
        self.jugador = Jugador(
            nombre=self.channel_name[:8],  # nombre temporal
            raza="Humano",
            vida_max=100,
            resistencia=5,
            agilidad=10,
            elemento=Elemento("Fuego")
        )
        # Equipar un arma básica
        self.jugador.equipar_arma(Arma("Espada", 5, 15, Elemento("Fuego")))
        # Agregar a la partida
        partida = partidas_activas[self.room_name]
        partida.agregar_jugador(self.jugador)

        # Enviar estado inicial
        await self.send_estado()

    async def disconnect(self, close_code):
        # Remover jugador de la partida
        partida = partidas_activas.get(self.room_name)
        if partida and self.jugador in partida.jugadores:
            partida.jugadores.remove(self.jugador)
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get('action')
        partida = partidas_activas.get(self.room_name)

        if not partida:
            return

        if action == 'iniciar_partida':
            # Crear algunos enemigos de prueba
            enemigos = [
                Enemigo("Goblin", 30, 2, 8, Elemento("Tierra"), 50, []),
                Enemigo("Orco", 50, 5, 6, Elemento("Fuego"), 80, [])
            ]
            partida.iniciar(Arena(), enemigos)
            await self.broadcast_estado()

        elif action == 'atacar':
            objetivo = data.get('objetivo')
            resultado = partida.accion_jugador(self.jugador.nombre, 'atacar', objetivo)
            if resultado:
                await self.broadcast_mensaje(resultado)
                await self.broadcast_estado()

    async def send_estado(self):
        partida = partidas_activas.get(self.room_name)
        if not partida:
            return
        estado = {
            "tipo": "estado",
            "jugadores": [{"nombre": j.nombre, "vida": j.vida_actual, "vida_max": j.vida_max} for j in partida.jugadores],
            "enemigos": [{"nombre": e.nombre, "vida": e.vida_actual, "vida_max": e.vida_max} for e in partida.enemigos],
            "estado_partida": partida.estado,
            "turno_actual": partida.combatientes[partida.turno_actual].nombre if partida.combatientes else None
        }
        await self.send(text_data=json.dumps(estado))

    async def broadcast_estado(self):
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'game_state',
                'estado': self._get_estado()
            }
        )

    async def broadcast_mensaje(self, mensaje):
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'game_message',
                'mensaje': mensaje
            }
        )

    async def game_state(self, event):
        await self.send(text_data=json.dumps(event['estado']))

    async def game_message(self, event):
        await self.send(text_data=json.dumps(event['mensaje']))

    def _get_estado(self):
        partida = partidas_activas.get(self.room_name)
        if not partida:
            return {}
        return {
            "tipo": "estado",
            "jugadores": [{"nombre": j.nombre, "vida": j.vida_actual, "vida_max": j.vida_max} for j in partida.jugadores],
            "enemigos": [{"nombre": e.nombre, "vida": e.vida_actual, "vida_max": e.vida_max} for e in partida.enemigos],
            "estado_partida": partida.estado,
            "turno_actual": partida.combatientes[partida.turno_actual].nombre if partida.combatientes else None
        }