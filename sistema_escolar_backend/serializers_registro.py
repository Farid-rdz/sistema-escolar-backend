from datetime import date
from django.contrib.auth.models import User, Group
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from .models import Administrador, Alumno, Maestro, Profiles

class RegistroBaseSerializer(serializers.Serializer):
    def to_internal_value(self, data):
        data = data.copy()
        for campo in ('rfc', 'curp'):
            if isinstance(data.get(campo), str):
                data[campo] = data[campo].upper()
        # Acepta también fechas ISO con hora, como el backend del profesor.
        fecha = data.get('fecha_nacimiento')
        if isinstance(fecha, str) and len(fecha) > 10:
            from .views.comun import a_fecha
            try:
                data['fecha_nacimiento'] = a_fecha(fecha).date().isoformat()
            except (ValueError, AttributeError):
                raise serializers.ValidationError({'fecha_nacimiento': 'Fecha inválida.'})
        return super().to_internal_value(data)

    first_name = serializers.RegexField(r"^[^\W\d_]+(?:[ \-'][^\W\d_]+)*$", max_length=150)
    last_name = serializers.RegexField(r"^[^\W\d_]+(?:[ \-'][^\W\d_]+)*$", max_length=150)
    email = serializers.EmailField(max_length=40)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirmar_password = serializers.CharField(write_only=True, trim_whitespace=False)
    telefono = serializers.RegexField(r"^\d{10}$")
    rfc = serializers.RegexField(r"^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$")

    def validate_email(self, value):
        value = value.lower().strip()
        if User.objects.filter(email__iexact=value).exists() or User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Este correo ya está registrado.")
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirmar_password']:
            raise serializers.ValidationError({'confirmar_password': 'Las contraseñas no coinciden.'})
        candidate = User(username=attrs['email'], email=attrs['email'], first_name=attrs['first_name'], last_name=attrs['last_name'])
        try:
            validate_password(attrs['password'], candidate)
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': error.messages})
        birth = attrs.get('fecha_nacimiento')
        if birth:
            today = date.today()
            age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
            minimum = 15 if self.role == 'alumno' else 20
            if not minimum <= age <= 100:
                raise serializers.ValidationError({'fecha_nacimiento': f'La edad debe estar entre {minimum} y 100 años.'})
            if 'edad' in attrs and attrs['edad'] != age:
                raise serializers.ValidationError({'edad': 'La edad no coincide con la fecha de nacimiento.'})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        data = dict(validated_data)
        data.pop('confirmar_password')
        password = data.pop('password')
        user_data = {key: data.pop(key) for key in ('first_name', 'last_name', 'email')}
        user = User.objects.create_user(username=user_data['email'], password=password, **user_data)
        group, _ = Group.objects.get_or_create(name=self.role)
        user.groups.add(group)
        Profiles.objects.create(user=user)
        if self.role == "maestro":
            birth = data["fecha_nacimiento"]
            today = date.today()
            data["edad"] = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
        profile = self.profile_model.objects.create(user=user, **data)
        return {'id': profile.pk, 'user_id': user.pk, 'rol': self.role, 'email': user.email, 'message': 'Registro exitoso.'}

class RegistroAdministradorSerializer(RegistroBaseSerializer):
    role = 'administrador'
    profile_model = Administrador
    clave_admin = serializers.CharField(max_length=30, validators=[UniqueValidator(queryset=Administrador.objects.all())])
    edad = serializers.IntegerField(min_value=18, max_value=100)
    ocupacion = serializers.CharField(max_length=100)

class RegistroAlumnoSerializer(RegistroBaseSerializer):
    role = 'alumno'
    profile_model = Alumno
    matricula = serializers.CharField(max_length=30, validators=[UniqueValidator(queryset=Alumno.objects.all())])
    fecha_nacimiento = serializers.DateField()
    curp = serializers.RegexField(r'^[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d$')
    edad = serializers.IntegerField(min_value=15, max_value=100)
    ocupacion = serializers.CharField(max_length=100)

class RegistroMaestroSerializer(RegistroBaseSerializer):
    def to_internal_value(self, data):
        data = data.copy()
        if "materias_json" not in data and "materias_array" in data:
            data["materias_json"] = data["materias_array"]
        return super().to_internal_value(data)

    role = 'maestro'
    profile_model = Maestro
    id_trabajador = serializers.CharField(max_length=30, validators=[UniqueValidator(queryset=Maestro.objects.all())])
    fecha_nacimiento = serializers.DateField()
    cubiculo = serializers.CharField(max_length=50)
    area_investigacion = serializers.CharField(max_length=100)
    materias_json = serializers.ListField(child=serializers.CharField(max_length=100), allow_empty=False, max_length=10)
