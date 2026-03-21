Proyecto: Soteky Web (Django)
Documento de diseño – Lógica secuencial y vistas

1. Vista inicial – Start / Lobby principal

Objetivo

Permitir al jugador entrar a una sala existente o crear una nueva.

Funcionalidades

Listado de salas disponibles:

Nombre de la sala
Estado:
Esperando jugadores
En configuración
En partida (no accesible)

Botón “Unirse” (solo si la sala está abierta)

Opción “Crear nueva sala”
Campo: nombre de la sala

El creador se convierte en SM (Sala Master)


2. Vista de sala de espera – Waiting Room
Objetivo

Configurar a cada participante antes de iniciar la partida.

Roles

Jugador

SM (Sala Master)

2.1 Configuración del jugador

Cada jugador debe definir su personaje una sola vez.

Datos del jugador

Nombre del personaje

Raza (catálogo predefinido)

2.2 Configuración de habilidades

Cada jugador define exactamente 3 habilidades.

Por cada habilidad:

Nombre de la habilidad
Atributos que modifica:

	Ataque
	Defensa
	Vida
	Mana
	Energía
	Agilidad
	Sigilo

typo.
solo existen 3 habilidades asi que de igual manera solo existen 3 tipos 

	Tipo arena - que afecta a todos los participantes (jugadores y/o monstruos)

	maximo de puntos a definir a voluntad 10

	Tipo ayuda - habilidad que solo podras aplicar a terceros.

	maximo de puntos a definir a voluntad 15

	Tipo personal - habilidad que solo podras aplicar a ti mismo

	maximo de puntos a definir a voluntad 5

sera posible poner numeros negativos para objenber mas puntos es decir poner -50 de vida en global para darles +50 de defenza a todos en la arena.

"toods en la arena igual implica moustros"


Turnos

Cantidad de turnos que el efecto permanece activo

esto no podra ser definido por los jugadores ni por sm sera un algoridmo random que elgira un numero del 1 al 4


Modifica las reglas temporales del combate

2.3 Confirmación final

Botón “Guardar configuración”

Al guardar:

El jugador ya no puede modificar nada

Se marca como Listo

2.4 Cálculo de estadísticas finales (automático)

Al confirmar, el sistema genera estadísticas base mediante un cálculo semi-random para definir

rangos maximos.

Vida
Mana (combate mágico)
Energía (combate físico)

Constantes.

Ataque
Defensa
Inteligencia
Agilidad
Sigilo

A partir de aquí el jugador no interactúa más con configuración.

3. Control del SM – Panel del Sala Master

Objetivo
Administrar la partida y dar inicio al combate.

Funcionalidades

Ver lista de jugadores:
Estado (listo / no listo)

Estadísticas base

Botón “Iniciar partida” 
solo si todos los jugadores ya le dieron a gurdar sus estadisticas el sm tendra la oportunidad de un boton de iniicar partiota para que nadie mas se pueda unir y empear el juego.


4. Inicio de partida – Transición a combate

Cuando el SM inicia la partida:

Todos los jugadores son redirigidos a la Vista de Jugador

El SM es redirigido a su Vista de SM

El sistema crea un Monstruo inicial

5. Monstruo
Características

Definidas completamente por el SM:

Vida

Ataque

Defensa

Tipo de daño

Habilidades

El monstruo actúa como un enemigo común contra todos los jugadores.

6. Vista del jugador – Panel de combate individual

Objetivo

Mostrar información personal del jugador durante la partida.

Contenido
Estadísticas actuales:

Vida
Mana
Energía

Habilidades disponibles:
Estado (activas / en cooldown / desactivadas)

Efectos activos:

Buffs
Debuffs
Efectos de arena

El jugador no decide nada, el SM controla la resolución del combate.

7. Vista del SM – Panel de combate
Objetivo

Gestionar acciones de combate y reglas.

Funcionalidades

Formulario de ataque:
Objetivo (jugador o monstruo)
Tipo de ataque:

	Mana
	Energía
	Daño base

Resolución del daño

El sistema calcula el daño final considerando:

Estadísticas del atacante
Defensa del objetivo
Tipo de daño
Modificadores de arena
Habilidades activas
Turnos restantes de efectos

8. Vista global – Arena
Objetivo

Ser una vista pública y neutral, separada de jugadores y SM.

Contenido

Estado actual de la partida:

Vida de cada jugador
Vida del monstruo

Ventajas activas en la arena:

Qué habilidad las activó
Turno de quien es.

Reglas especiales activas

Esta vista sirve como:
Observador
Debug visual
Control de balance


9. Flujo resumido

Start → elegir o crear sala

Sala de espera → configuración de jugador

Guardar → cálculo de stats

SM inicia partida

Creación de monstruo

Combate controlado por SM

Arena muestra estado global

Jugadores consultan su estado


!IMPORTANTE

El sistema implementa un modelo de comunicación orientado a eventos en el cual el canal WebSocket se utiliza exclusivamente como un bus de notificación de eventos, sin transportar datos de estado ni lógica de negocio.

Cada evento emitido representa un cambio significativo en el dominio del juego. Los clientes, al recibir un evento, deciden de forma autónoma qué información consultar mediante endpoints HTTP/JSON especializados.