import random
from typing import List, Dict, Optional

# ---------- Elementos ----------
class Elemento:
    def __init__(self, nombre: str):
        self.nombre = nombre

    # Tabla de relaciones (simplificada)
    def es_fuerte_contra(self, otro) -> bool:
        fuertes = {
            "Fuego": "Planta",
            "Agua": "Fuego",
            "Tierra": "Agua",
            "Planta": "Tierra"
        }
        return fuertes.get(self.nombre) == otro.nombre

    def es_debil_contra(self, otro) -> bool:
        return otro.es_fuerte_contra(self)

    def es_inmune(self, otro) -> bool:
        inmunidades = {
            "Fuego": "Fuego",
            "Agua": "Agua",
            "Tierra": "Tierra",
            "Planta": "Planta"
        }
        return inmunidades.get(self.nombre) == otro.nombre


# ---------- Dados ----------
class Dado:
    def __init__(self, caras: int = 20):
        self.caras = caras

    def lanzar(self) -> int:
        return random.randint(1, self.caras)


# ---------- Personaje base ----------
class Personaje:
    def __init__(self, nombre: str, vida_max: int, resistencia: int, agilidad: int, elemento: Elemento):
        self.nombre = nombre
        self.vida_max = vida_max
        self.vida_actual = vida_max
        self.resistencia = resistencia
        self.agilidad = agilidad
        self.elemento = elemento
        self.arma = None
        self.armadura = None
        self.efectos = []   # para futuros efectos

    def esta_vivo(self) -> bool:
        return self.vida_actual > 0

    def recibir_daño(self, cantidad: int, elemento_atacante: Elemento) -> int:
        # Cálculo de daño con resistencias y elementos
        daño_neto = cantidad

        if self.elemento.es_inmune(elemento_atacante):
            return 0
        elif self.elemento.es_debil_contra(elemento_atacante):
            daño_neto = int(daño_neto * 1.5)
        elif self.elemento.es_fuerte_contra(elemento_atacante):
            daño_neto = int(daño_neto * 0.5)

        daño_neto = max(1, daño_neto - self.resistencia)
        self.vida_actual = max(0, self.vida_actual - daño_neto)
        return daño_neto

    def curar(self, cantidad: int):
        self.vida_actual = min(self.vida_max, self.vida_actual + cantidad)

    def atacar(self, objetivo: 'Personaje') -> int:
        if not self.arma:
            daño_base = 5
        else:
            daño_base = self.arma.daño_base

        # Lanzar dado para precisión (ejemplo: si falla, daño 0)
        dado = Dado(20)
        if dado.lanzar() < 5:   # 25% de fallo
            return 0

        daño = daño_base + random.randint(1, 6)
        return objetivo.recibir_daño(daño, self.arma.elemento if self.arma else self.elemento)


# ---------- Jugador ----------
class Jugador(Personaje):
    def __init__(self, nombre: str, raza: str, vida_max: int, resistencia: int, agilidad: int, elemento: Elemento):
        super().__init__(nombre, vida_max, resistencia, agilidad, elemento)
        self.raza = raza
        self.inventario = []
        self.dinero = 0
        self.nivel = 1
        self.experiencia = 0

    def equipar_arma(self, arma):
        self.arma = arma

    def equipar_armadura(self, armadura):
        self.armadura = armadura
        self.resistencia += armadura.defensa


# ---------- Enemigo ----------
class Enemigo(Personaje):
    def __init__(self, nombre: str, vida_max: int, resistencia: int, agilidad: int, elemento: Elemento,
                 recompensa_oro: int, recompensa_items: list):
        super().__init__(nombre, vida_max, resistencia, agilidad, elemento)
        self.recompensa_oro = recompensa_oro
        self.recompensa_items = recompensa_items

    def otorgar_recompensa(self, jugador: Jugador):
        jugador.dinero += self.recompensa_oro
        jugador.inventario.extend(self.recompensa_items)


# ---------- Items ----------
class Item:
    def __init__(self, nombre: str, peso: int):
        self.nombre = nombre
        self.peso = peso


class Arma(Item):
    def __init__(self, nombre: str, peso: int, daño_base: int, elemento: Elemento, raza_preferida: str = None):
        super().__init__(nombre, peso)
        self.daño_base = daño_base
        self.elemento = elemento
        self.raza_preferida = raza_preferida


class Armadura(Item):
    def __init__(self, nombre: str, peso: int, defensa: int):
        super().__init__(nombre, peso)
        self.defensa = defensa


class Pocion(Item):
    def __init__(self, nombre: str, peso: int, cura: int):
        super().__init__(nombre, peso)
        self.cura = cura

    def usar(self, usuario: Personaje):
        usuario.curar(self.cura)


# ---------- Escenarios ----------
class Escenario:
    def aplicar_efecto_entrada(self, personaje: Personaje):
        pass

    def aplicar_efecto_por_turno(self, personaje: Personaje):
        pass


class Masmorra(Escenario):
    def __init__(self, recompensa_extra: int = 100):
        self.recompensa_extra = recompensa_extra

    def aplicar_efecto_entrada(self, personaje: Personaje):
        # Puede dar un pequeño buff
        pass


class Arena(Escenario):
    def aplicar_efecto_por_turno(self, personaje: Personaje):
        # Cada turno pierde 1 de vida por el ambiente hostil
        personaje.recibir_daño(1, Elemento("Normal"))


# ---------- Partida ----------
class Partida:
    def __init__(self, nombre_sala: str, jugadores: List[Jugador] = None):
        self.nombre_sala = nombre_sala
        self.jugadores = jugadores or []
        self.enemigos = []
        self.escenario = None
        self.estado = "esperando"  # esperando, en_curso, finalizada
        self.turno_actual = 0
        self.combatientes = []  # lista combinada de jugadores + enemigos

    def agregar_jugador(self, jugador: Jugador):
        if jugador not in self.jugadores:
            self.jugadores.append(jugador)

    def iniciar(self, escenario: Escenario, enemigos: List[Enemigo]):
        self.escenario = escenario
        self.enemigos = enemigos
        self.combatientes = self.jugadores + self.enemigos
        # Ordenar por agilidad (mayor primero)
        self.combatientes.sort(key=lambda p: p.agilidad, reverse=True)
        self.estado = "en_curso"
        self.turno_actual = 0

    def procesar_turno(self):
        if self.estado != "en_curso":
            return None

        combatiente = self.combatientes[self.turno_actual]
        # Lógica simple: si es enemigo, ataca al jugador con menos vida
        if isinstance(combatiente, Enemigo):
            jugadores_vivos = [j for j in self.jugadores if j.esta_vivo()]
            if jugadores_vivos:
                objetivo = min(jugadores_vivos, key=lambda j: j.vida_actual)
                daño = combatiente.atacar(objetivo)
                return {
                    "tipo": "turno",
                    "atacante": combatiente.nombre,
                    "objetivo": objetivo.nombre,
                    "daño": daño,
                    "vida_restante": objetivo.vida_actual
                }
        else:
            # En turno de jugador, esperamos acción desde cliente
            return {"tipo": "turno_jugador", "jugador": combatiente.nombre}

        # Avanzar turno
        self.turno_actual = (self.turno_actual + 1) % len(self.combatientes)
        return None

    def accion_jugador(self, jugador_nombre: str, accion: str, objetivo_nombre: str = None):
        # Buscar jugador
        jugador = next((j for j in self.jugadores if j.nombre == jugador_nombre), None)
        if not jugador or jugador != self.combatientes[self.turno_actual]:
            return {"error": "No es tu turno"}

        if accion == "atacar" and objetivo_nombre:
            objetivo = next((p for p in self.combatientes if p.nombre == objetivo_nombre and p.esta_vivo()), None)
            if not objetivo:
                return {"error": "Objetivo no válido"}
            daño = jugador.atacar(objetivo)
            resultado = {
                "tipo": "ataque",
                "atacante": jugador.nombre,
                "objetivo": objetivo.nombre,
                "daño": daño,
                "vida_restante": objetivo.vida_actual
            }
            # Verificar si el objetivo murió
            if not objetivo.esta_vivo():
                if isinstance(objetivo, Enemigo):
                    objetivo.otorgar_recompensa(jugador)
                    self.enemigos.remove(objetivo)
                    self.combatientes.remove(objetivo)
                    resultado["muerte"] = True
                    resultado["recompensa_oro"] = objetivo.recompensa_oro
            # Avanzar turno
            self.turno_actual = (self.turno_actual + 1) % len(self.combatientes)
            return resultado
        return {"error": "Acción no reconocida"}