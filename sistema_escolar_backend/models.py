from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from rest_framework.authentication import TokenAuthentication
from django.contrib.auth.models import AbstractUser, User
from django.conf import settings

from django.db import models
from django.contrib.auth.models import User

from rest_framework.authentication import TokenAuthentication

class BearerTokenAuthentication(TokenAuthentication):
    keyword = "Bearer"


class Profiles(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="profiles")
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return f"Perfil de {self.user.first_name} {self.user.last_name}"


# Datos específicos de los tres tipos de usuario.
class Administrador(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)
    clave_admin = models.CharField(max_length=30, unique=True)
    telefono = models.CharField(max_length=10)
    rfc = models.CharField(max_length=13)
    edad = models.PositiveSmallIntegerField()
    ocupacion = models.CharField(max_length=100)

class Alumno(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)
    matricula = models.CharField(max_length=30, unique=True)
    fecha_nacimiento = models.DateField()
    curp = models.CharField(max_length=18)
    rfc = models.CharField(max_length=13)
    edad = models.PositiveSmallIntegerField()
    telefono = models.CharField(max_length=10)
    ocupacion = models.CharField(max_length=100)

class Maestro(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    creation = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    update = models.DateTimeField(null=True, blank=True)
    id_trabajador = models.CharField(max_length=30, unique=True)
    fecha_nacimiento = models.DateField()
    telefono = models.CharField(max_length=10)
    rfc = models.CharField(max_length=13)
    cubiculo = models.CharField(max_length=50)
    area_investigacion = models.CharField(max_length=100)
    materias_json = models.JSONField(default=list)
    edad = models.IntegerField(null=True, blank=True)

    @property
    def materias_array(self):
        return self.materias_json

    @materias_array.setter
    def materias_array(self, value):
        self.materias_json = value

# Compatibilidad con los nombres del profesor, usando las mismas tablas existentes.
Administradores = Administrador
Maestros = Maestro
Alumnos = Alumno
