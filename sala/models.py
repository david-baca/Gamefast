from django.db import models

# Create your models here.
# sala/models.py
from django.db import models

class Sala(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    creada = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

class UsuarioConectado(models.Model):
    usuario = models.CharField(max_length=100)
    sala = models.ForeignKey(Sala, on_delete=models.CASCADE)
    direccion_ip = models.GenericIPAddressField(null=True, blank=True)
    conectado_desde = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'sala')

    def __str__(self):
        return f'{self.usuario} en {self.sala.nombre}'