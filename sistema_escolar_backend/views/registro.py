from django.db import IntegrityError
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.conf import settings
from ..models import BearerTokenAuthentication
from rest_framework.response import Response
from ..serializers_registro import RegistroAdministradorSerializer, RegistroAlumnoSerializer, RegistroMaestroSerializer

class RegistroView(APIView):
    # Registro público para la práctica local. El rol se fija por la ruta.
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        if self.serializer_class.role == 'administrador' and not settings.ALLOW_PUBLIC_ADMIN_REGISTRATION:
            resultado = BearerTokenAuthentication().authenticate(request)
            if not resultado or not resultado[0].groups.filter(name='administrador').exists():
                return Response({'detail': 'Solo un administrador puede crear administradores en producción.'}, status=403)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = serializer.save()
        except IntegrityError:
            return Response({'non_field_errors': ['El correo o identificador ya está registrado.']}, status=400)
        return Response(result, status=status.HTTP_201_CREATED)

class RegistroAdministradorView(RegistroView):
    serializer_class = RegistroAdministradorSerializer

class RegistroAlumnoView(RegistroView):
    serializer_class = RegistroAlumnoSerializer

class RegistroMaestroView(RegistroView):
    serializer_class = RegistroMaestroSerializer
