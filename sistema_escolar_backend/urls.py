from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.decorators.csrf import csrf_exempt

from .views.bootstrap import VersionView
from .views import administradores, maestros, alumnos, auth
from .views.users import Userme
from .views.graficas import EstadisticasView

from .views.compatibilidad import (
    AdminCompatible,
    MaestroCompatible,
    AlumnoCompatible,
)

from .views.edicion import (
    AdministradorDetalleView,
    AlumnoDetalleView,
    MaestroDetalleView,
)

from .views.registro import (
    RegistroAdministradorView,
    RegistroAlumnoView,
    RegistroMaestroView,
)


admin_panel = admin.site.urls


@csrf_exempt
def admin_compatible(request):
    if (
        request.method in ("POST", "PUT", "PATCH", "DELETE")
        or request.GET.get("id")
    ):
        return AdminCompatible.as_view()(request)

    return admin.site.admin_view(admin.site.index)(request)


urlpatterns = [
    # Registro de usuarios.
    path(
        "api/administradores/",
        RegistroAdministradorView.as_view(),
    ),
    path(
        "api/alumnos/",
        RegistroAlumnoView.as_view(),
    ),
    path(
        "api/maestros/",
        RegistroMaestroView.as_view(),
    ),

    # Panel Django y rutas compatibles con el profesor.
    path("panel/", admin.site.urls),
    path("admin/", admin_compatible),
    path(
        "admin/",
        include(
            (admin_panel[0], admin_panel[1]),
            namespace="admin-legacy",
        ),
    ),
    path("alumnos/", AlumnoCompatible.as_view()),
    path("maestros/", MaestroCompatible.as_view()),

    # Listados.
    path("lista-admins/", administradores.AdminAll.as_view()),
    path("lista-maestros/", maestros.MaestrosAll.as_view()),
    path("lista-alumnos/", alumnos.AlumnosAll.as_view()),

    # Estadísticas.
    path("estadisticas/", EstadisticasView.as_view()),

    # Sesión.
    path("login/", auth.CustomAuthToken.as_view()),
    path("verificar-sesion/", auth.VerificarSesion.as_view()),
    path("logout/", auth.Logout.as_view()),
    path("me/", Userme.as_view()),
    path("api-auth/", include("rest_framework.urls")),

    # Información del servicio.
    path(
        "api/version/",
        VersionView.as_view(),
        name="api-version",
    ),

    # Consulta, edición y eliminación.
    path(
        "api/administradores/<int:pk>/",
        AdministradorDetalleView.as_view(),
    ),
    path(
        "api/maestros/<int:pk>/",
        MaestroDetalleView.as_view(),
    ),
    path(
        "api/alumnos/<int:pk>/",
        AlumnoDetalleView.as_view(),
    ),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )