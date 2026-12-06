from datetime import date

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import serializers

from .serializers_registro import (
    RegistroAdministradorSerializer,
    RegistroAlumnoSerializer,
    RegistroMaestroSerializer,
)


class EdicionMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Editar los datos conserva la contraseña actual.
        self.fields.pop('password', None)
        self.fields.pop('confirmar_password', None)

    def validate_email(self, value):
        value = value.lower().strip()

        # Permite conservar el correo propio, pero no usar
        # el correo de otra cuenta.
        duplicados = User.objects.filter(
            Q(email__iexact=value) |
            Q(username__iexact=value)
        ).exclude(pk=self.instance.user_id)

        if duplicados.exists():
            raise serializers.ValidationError(
                'Este correo ya está registrado.'
            )

        return value

    def validate(self, attrs):
        nacimiento = attrs.get('fecha_nacimiento')

        if nacimiento:
            hoy = date.today()

            edad = hoy.year - nacimiento.year - (
                (hoy.month, hoy.day) <
                (nacimiento.month, nacimiento.day)
            )

            minimo = 15 if self.role == 'alumno' else 20

            if not minimo <= edad <= 100:
                raise serializers.ValidationError({
                    'fecha_nacimiento':
                        f'La edad debe estar entre {minimo} y 100 años.'
                })

            if (
                self.role == 'alumno'
                and attrs.get('edad') != edad
            ):
                raise serializers.ValidationError({
                    'edad':
                        'La edad no coincide con la fecha de nacimiento.'
                })

            if self.role == 'maestro':
                attrs['edad'] = edad

        return attrs

    @transaction.atomic
    def update(self, instance, validated_data):
        usuario = instance.user

        # Actualizar la cuenta de acceso.
        for campo in ('first_name', 'last_name', 'email'):
            setattr(
                usuario,
                campo,
                validated_data.pop(campo)
            )

        # El correo también funciona como username.
        usuario.username = usuario.email

        usuario.save(update_fields=[
            'first_name',
            'last_name',
            'email',
            'username',
        ])

        # Actualizar los datos del perfil.
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)

        instance.update = timezone.now()
        instance.save()

        return instance


class EditarAdministradorSerializer(
    EdicionMixin,
    RegistroAdministradorSerializer
):
    pass


class EditarAlumnoSerializer(
    EdicionMixin,
    RegistroAlumnoSerializer
):
    pass


class EditarMaestroSerializer(
    EdicionMixin,
    RegistroMaestroSerializer
):
    pass