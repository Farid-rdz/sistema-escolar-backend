from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Profiles

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name", "email")

class ProfilesSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Profiles
        fields = "__all__"


from .models import Administradores, Maestros, Alumnos

#Definimos el serializer para administradores
class AdminSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Administradores
        fields = '__all__'

#Definimos el serializer para maestros
class MaestroSerializer(serializers.ModelSerializer):
    materias_array = serializers.JSONField(source="materias_json", read_only=True)
    user=UserSerializer(read_only=True)
    class Meta:
        model = Maestros
        fields = '__all__'
        
class AlumnoSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Alumnos
        fields = "__all__"