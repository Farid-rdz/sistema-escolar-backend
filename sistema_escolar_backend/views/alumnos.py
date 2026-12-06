from rest_framework import generics, permissions
from rest_framework.response import Response
from ..models import Alumnos
from ..serializers import AlumnoSerializer
from .registro import RegistroAlumnoView


class AlumnosAll(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AlumnoSerializer

    def get(self, request, *args, **kwargs):
        registros = Alumnos.objects.filter(user__is_active=True).select_related('user').order_by('id')
        return Response(self.get_serializer(registros, many=True).data)


class AlumnosView(RegistroAlumnoView):
    """Ruta del profesor con las validaciones y tablas del proyecto existente."""
    pass
