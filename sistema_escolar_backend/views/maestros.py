from rest_framework import generics, permissions
from rest_framework.response import Response
from ..models import Maestros
from ..serializers import MaestroSerializer
from .registro import RegistroMaestroView


class MaestrosAll(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = MaestroSerializer

    def get(self, request, *args, **kwargs):
        if not request.user.groups.filter(name__in=['administrador', 'maestro']).exists():
            return Response({'detail': 'No tienes permiso para consultar maestros.'}, status=403)
        registros = Maestros.objects.filter(user__is_active=True).select_related('user').order_by('id')
        return Response(self.get_serializer(registros, many=True).data)


class MaestrosView(RegistroMaestroView):
    """Ruta del profesor con las validaciones y tablas del proyecto existente."""
    pass
