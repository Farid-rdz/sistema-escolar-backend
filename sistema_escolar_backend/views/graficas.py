from collections import Counter

from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import Administrador, Maestro, Alumno


# Los números coinciden con el catálogo de tu formulario de maestros.
AREAS = {
    "1": "Desarrollo de Software y Arquitecturas Web",
    "2": "Inteligencia Artificial y Ciencia de Datos",
    "3": "Redes, Ciberseguridad y Sistemas Distribuidos",
    "4": "Sistemas Embebidos e Internet de las Cosas (IoT)",
}

RANGOS_EDAD = [
    ("17 o menos", 0, 17),
    ("18-20", 18, 20),
    ("21-23", 21, 23),
    ("24-26", 24, 26),
    ("27-29", 27, 29),
    ("30 o más", 30, None),
]


class EstadisticasView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # El permiso se comprueba en el servidor.
        permitido = request.user.groups.filter(
            name__in=["administrador", "maestro"]
        ).exists()

        if not permitido:
            return Response(
                {
                    "detail":
                        "No tienes permiso para consultar las estadísticas."
                },
                status=403,
            )

        # Se excluyen las cuentas desactivadas.
        administradores = Administrador.objects.filter(
            user__is_active=True
        )
        maestros = Maestro.objects.filter(
            user__is_active=True
        )
        alumnos = Alumno.objects.filter(
            user__is_active=True
        )

        materias = Counter()
        areas = Counter()

        # Consultamos materias_json, que es el campo real de tu modelo.
        for lista, area in maestros.values_list(
            "materias_json",
            "area_investigacion",
        ):
            if isinstance(lista, list):
                # Una materia repetida en un maestro cuenta una sola vez.
                materias_validas = {
                    materia.strip()
                    for materia in lista
                    if isinstance(materia, str) and materia.strip()
                }

                materias.update(materias_validas)

            area = str(area or "").strip()

            if area:
                nombre_area = AREAS.get(area, area)
                areas[nombre_area] += 1

        # Igual que el ejemplo del profesor, usamos la edad almacenada.
        edades = list(
            alumnos.values_list("edad", flat=True)
        )

        # Ordenar por cantidad; en empate, por nombre.
        materias_ordenadas = sorted(
            materias.items(),
            key=lambda elemento: (-elemento[1], elemento[0]),
        )[:8]

        areas_ordenadas = sorted(
            areas.items(),
            key=lambda elemento: (-elemento[1], elemento[0]),
        )

        alumnos_por_edad = []

        for etiqueta, minimo, maximo in RANGOS_EDAD:
            total = sum(
                1
                for edad in edades
                if edad is not None
                and edad >= minimo
                and (maximo is None or edad <= maximo)
            )

            alumnos_por_edad.append({
                "etiqueta": etiqueta,
                "total": total,
            })

        return Response({
            "usuarios_por_rol": {
                "administradores": administradores.count(),
                "maestros": maestros.count(),
                "alumnos": alumnos.count(),
            },
            "materias_mas_impartidas": [
                {
                    "etiqueta": materia,
                    "total": total,
                }
                for materia, total in materias_ordenadas
            ],
            "maestros_por_area": [
                {
                    "etiqueta": area,
                    "total": total,
                }
                for area, total in areas_ordenadas
            ],
            "alumnos_por_edad": alumnos_por_edad,
        })