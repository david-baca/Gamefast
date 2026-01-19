from django.db import models
from django.contrib.auth.models import User

class Sala(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    escenario = models.TextField(blank=True, null=True)  # Descripción del ambiente
    ronda_actual = models.IntegerField(default=1)
    creada = models.DateTimeField(auto_now_add=True)
    script_master = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='salas_como_sm')
    proteccion_porcentaje = models.IntegerField(default=0)  # 0-100%
    proteccion_puntos = models.IntegerField(default=0)      # Protección fija
    incremento_dano_porcentaje = models.IntegerField(default=0)  # 0-100%
    incremento_dano_puntos = models.IntegerField(default=0)      # Incremento fijo
    
    def __str__(self):
        return self.nombre

class Jugador(models.Model):
    CLASES_DND = [
        ('guerrero', 'Guerrero'),
        ('mago', 'Mago'),
        ('clerigo', 'Clérigo'),
        ('picaro', 'Pícaro'),
        ('barbaro', 'Bárbaro'),
        ('druida', 'Druida'),
        ('paladin', 'Paladín'),
        ('brujo', 'Brujo'),
        ('bardo', 'Bardo'),
        ('monje', 'Monje'),
    ]
    
    usuario = models.CharField(max_length=100)
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE)
    personaje = models.CharField(max_length=100, default="Sin nombre")
    clase = models.CharField(max_length=20, choices=CLASES_DND, default='guerrero')
    vida_maxima = models.IntegerField(default=100)
    vida_actual = models.IntegerField(default=100)
    armadura = models.IntegerField(default=10)
    iniciativa = models.IntegerField(default=0)
    nivel = models.IntegerField(default=1)
    experiencia = models.IntegerField(default=0)
    es_script_master = models.BooleanField(default=False)
    conectado = models.BooleanField(default=True)
    ultima_conexion = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('usuario', 'sala')
    
    def __str__(self):
        return f'{self.personaje} ({self.clase}) - {self.vida_actual}/{self.vida_maxima} HP'

class Evento(models.Model):
    TIPOS_EVENTO = [
        ('combate', 'Combate'),
        ('narrativa', 'Narrativa'),
        ('habilidad', 'Habilidad'),
        ('dialogo', 'Diálogo'),
        ('sistema', 'Sistema'),
    ]
    
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE)
    jugador = models.ForeignKey(Jugador, on_delete=models.SET_NULL, null=True, blank=True)
    tipo = models.CharField(max_length=20, choices=TIPOS_EVENTO)
    descripcion = models.TextField()
    datos = models.JSONField(default=dict, blank=True)  # Para almacenar datos adicionales
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'{self.tipo}: {self.descripcion[:50]}...'

class Objeto(models.Model):
    TIPOS_OBJETO = [
        ('arma', 'Arma'),
        ('armadura', 'Armadura'),
        ('pocion', 'Poción'),
        ('consumible', 'Consumible'),
        ('tesoro', 'Tesoro'),
        ('llave', 'Llave'),
    ]
    
    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=20, choices=TIPOS_OBJETO)
    descripcion = models.TextField()
    propiedades = models.JSONField(default=dict)  # daño, curación, etc.
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE, null=True, blank=True)
    jugador = models.ForeignKey(Jugador, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f'{self.nombre} ({self.tipo})'