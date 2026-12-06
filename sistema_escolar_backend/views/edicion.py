from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import Administrador, Alumno, Maestro

from ..serializers import (
    AdminSerializer,
    AlumnoSerializer,
    MaestroSerializer,
)

from ..serializers_edicion import (
    EditarAdministradorSerializer,
    EditarAlumnoSerializer,
    EditarMaestroSerializer,
)


class UsuarioDetalleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def obtener_perfil(self, request, pk):
        perfil = get_object_or_404(
            self.modelo.objects.select_related('user'),
            pk=pk,
            user__is_active=True,
        )

        es_admin = request.user.groups.filter(
            name='administrador'
        ).exists()

        # El administrador puede gestionar cualquier perfil.
        # Los demás usuarios sólo pueden gestionar el propio.
        if (
            not es_admin
            and perfil.user_id != request.user.pk
        ):
            raise PermissionDenied(
                'No tienes permiso para modificar este usuario.'
            )

        return perfil

    def get(self, request, pk):
        perfil = self.obtener_perfil(request, pk)

        return Response(
            self.serializer_lectura(perfil).data
        )

    def put(self, request, pk):
        perfil = self.obtener_perfil(request, pk)

        serializer = self.serializer_edicion(
            instance=perfil,
            data=request.data,
        )

        serializer.is_valid(raise_exception=True)

        try:
            with transaction.atomic():
                perfil = serializer.save()
        except IntegrityError:
            return Response(
                {
                    'detail':
                        'El correo o identificador ya está registrado.'
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            self.serializer_lectura(perfil).data
        )

    def delete(self, request, pk):
        perfil = self.obtener_perfil(request, pk)

        with transaction.atomic():
            if self.desactivar:
                # Administradores: baja lógica.
                # Conservamos su cuenta y su perfil.
                perfil.user.is_active = False

                perfil.user.save(
                    update_fields=['is_active']
                )

                perfil.update = timezone.now()

                perfil.save(
                    update_fields=['update']
                )

                # Invalidar sus sesiones de token.
                Token.objects.filter(
                    user_id=perfil.user_id
                ).delete()

            else:
                # Maestros y alumnos: baja física.
                # Al borrar User se eliminan su perfil
                # y token mediante las relaciones CASCADE.
                perfil.user.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


class AdministradorDetalleView(UsuarioDetalleView):
    modelo = Administrador
    serializer_lectura = AdminSerializer
    serializer_edicion = EditarAdministradorSerializer
    desactivar = True


class AlumnoDetalleView(UsuarioDetalleView):
    modelo = Alumno
    serializer_lectura = AlumnoSerializer
    serializer_edicion = EditarAlumnoSerializer
    desactivar = False


class MaestroDetalleView(UsuarioDetalleView):
    modelo = Maestro
    serializer_lectura = MaestroSerializer
    serializer_edicion = EditarMaestroSerializer
    desactivar = False