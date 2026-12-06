import os
from datetime import date
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.contrib.auth.models import User
from ...serializers_registro import RegistroAdministradorSerializer, RegistroMaestroSerializer, RegistroAlumnoSerializer

class Command(BaseCommand):
    help = 'Crea tres cuentas ficticias de prueba; no modifica cuentas existentes.'

    @transaction.atomic
    def handle(self, *args, **options):
        password = os.getenv('DEMO_PASSWORD', '')
        if not password:
            raise CommandError('Define DEMO_PASSWORD antes de ejecutar crear_demo.')
        roles = [('administrador', RegistroAdministradorSerializer), ('maestro', RegistroMaestroSerializer), ('alumno', RegistroAlumnoSerializer)]
        for rol, serializer in roles:
            email = f'demo.{rol}@example.com'
            if User.objects.filter(username=email).exists():
                self.stdout.write(f'Conservada la cuenta existente: {email}')
                continue
            data = dict(first_name='Cuenta', last_name='Demostracion', email=email, password=password,
                        confirmar_password=password, telefono='2225550101', rfc='DEMO000101AB1')
            if rol == 'administrador':
                data.update(clave_admin='DEMO-ADMIN', edad=30, ocupacion='Coordinacion')
            elif rol == 'maestro':
                data.update(id_trabajador='DEMO-MAESTRO', fecha_nacimiento='1990-01-01', cubiculo='A101',
                            area_investigacion='2', materias_json=['Bases de datos', 'Aplicaciones Web'])
            else:
                birth = date(2002, 1, 1); today = date.today()
                data.update(matricula='DEMO-ALUMNO', fecha_nacimiento=birth.isoformat(),
                            edad=today.year-birth.year-((today.month,today.day)<(birth.month,birth.day)),
                            curp='DEMO020101HPLRRR01', ocupacion='Estudiante')
            validacion = serializer(data=data)
            if not validacion.is_valid():
                raise CommandError(str(validacion.errors))
            validacion.save()
            self.stdout.write(self.style.SUCCESS(f'Cuenta creada: {email}'))
