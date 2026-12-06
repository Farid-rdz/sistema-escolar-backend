from rest_framework import generics, permissions
from rest_framework.response import Response
from ..models import Administradores
from ..serializers import AdminSerializer
from .registro import RegistroAdministradorView


class AdminAll(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AdminSerializer

    def get(self, request, *args, **kwargs):
        if not request.user.groups.filter(name='administrador').exists():
            return Response({'detail': 'Solo administradores pueden consultar esta lista.'}, status=403)
        registros = Administradores.objects.filter(user__is_active=True).select_related('user').order_by('id')
        return Response(self.get_serializer(registros, many=True).data)


class AdminView(RegistroAdministradorView):
    """Ruta del profesor con las validaciones y tablas del proyecto existente."""
    pass
