"""Rutas del profesor que reutilizan las tablas, validaciones y permisos actuales."""
from rest_framework import permissions
from rest_framework.response import Response
from .edicion import AdministradorDetalleView, MaestroDetalleView, AlumnoDetalleView
from .registro import RegistroAdministradorView, RegistroMaestroView, RegistroAlumnoView

class CompatibilidadMixin:
    def get_authenticators(self):
        # Permitir los mismos registros públicos que las rutas /api/.
        if self.request.method == 'POST':
            return self.registro().get_authenticators()
        return super().get_authenticators()

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def post(self, request):
        # Reutiliza también la política de alta de administradores en producción.
        return self.registro().post(request)

    def perfil_id(self, request):
        value = request.query_params.get('id') if request.method in ('GET', 'DELETE') else request.data.get('id')
        try:
            value = int(value)
            return value if value > 0 else None
        except (ValueError, TypeError):
            return None

    def get(self, request):
        pk = self.perfil_id(request)
        if pk is None: return Response({'detail': 'Indica un id de perfil válido.'}, status=400)
        return super().get(request, pk)

    def put(self, request):
        pk = self.perfil_id(request)
        if pk is None: return Response({'detail': 'Indica un id de perfil válido.'}, status=400)
        return super().put(request, pk)

    def delete(self, request):
        pk = self.perfil_id(request)
        if pk is None: return Response({'detail': 'Indica un id de perfil válido.'}, status=400)
        return super().delete(request, pk)

class AdminCompatible(CompatibilidadMixin, AdministradorDetalleView):
    registro = RegistroAdministradorView
    def patch(self, request):
        if request.data.get('is_active') is not False:
            return Response({'detail': 'Solo se permite is_active=false.'}, status=400)
        if not request.user.groups.filter(name='administrador').exists():
            return Response({'detail': 'Solo administradores pueden desactivar administradores.'}, status=403)
        pk = self.perfil_id(request)
        if pk is None: return Response({'detail': 'Indica un id de perfil válido.'}, status=400)
        perfil = self.obtener_perfil(request, pk)
        if perfil.user_id == request.user.id:
            return Response({'detail': 'No puedes desactivar tu propia cuenta por esta ruta.'}, status=403)
        AdministradorDetalleView.delete(self, request, pk)
        return Response({'message': 'Administrador desactivado correctamente.'})

class MaestroCompatible(CompatibilidadMixin, MaestroDetalleView):
    registro = RegistroMaestroView

class AlumnoCompatible(CompatibilidadMixin, AlumnoDetalleView):
    registro = RegistroAlumnoView
