from datetime import date
from django.contrib.auth.models import User, Group
from django.test import TestCase, TransactionTestCase
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from .models import Administrador, Alumno, Maestro, Profiles


class IntegracionAPI(TestCase):
    def setUp(self):
        self.client = APIClient()

    def datos(self, rol):
        birth = date(2000, 1, 2)
        today = date.today()
        data = dict(first_name='Farid', last_name='Prueba', email=f'{rol}@example.com',
                    password='Luna!83Bosque$42', confirmar_password='Luna!83Bosque$42',
                    telefono='2221234567', rfc='AAAA000102AB1')
        if rol == 'administrador':
            data.update(clave_admin='ADM01', edad=26, ocupacion='Estudiante')
        else:
            data['fecha_nacimiento'] = birth.isoformat()
            if rol == 'alumno':
                data.update(matricula='202600001', curp='AAAA000102HPLRRR01',
                            edad=today.year-birth.year-((today.month,today.day)<(birth.month,birth.day)),
                            ocupacion='Estudiante')
            else:
                data.update(id_trabajador='M001', cubiculo='A1', area_investigacion='1',
                            materias_json=['Bases de datos'])
        return data

    def registrar(self, rol, ruta=None):
        rutas = {'administrador':'/api/administradores/', 'maestro':'/api/maestros/', 'alumno':'/api/alumnos/'}
        data = self.datos(rol)
        result = self.client.post(ruta or rutas[rol], data, format='json')
        self.assertEqual(result.status_code, 201, result.data)
        return data

    def acceder(self, data):
        result = self.client.post('/login/', {'username':data['email'], 'password':data['password']}, format='json')
        self.assertEqual(result.status_code, 200, result.data)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+result.data['token'])
        return result.data

    def test_tres_registros_login_listados_sesion_logout(self):
        for rol, ruta in [('administrador','/lista-admins/'), ('maestro','/lista-maestros/'), ('alumno','/lista-alumnos/')]:
            with self.subTest(rol=rol):
                self.client.credentials()
                data = self.registrar(rol)
                login = self.acceder(data)
                user = User.objects.get(email=data['email'])
                self.assertEqual(login['rol'], rol)
                self.assertEqual(login['id'], user.id)
                listado = self.client.get(ruta)
                self.assertEqual(listado.status_code,200)
                self.assertEqual(listado.data[0]['user']['email'],data['email'])
                if rol == 'maestro':
                    self.assertEqual(listado.data[0]['materias_array'], ['Bases de datos'])
                self.assertEqual(self.client.get('/me/').data['id'],user.id)
                self.assertEqual(self.client.get('/logout/').status_code,200)
                self.assertFalse(Token.objects.filter(user=user).exists())
                self.assertEqual(self.client.get(ruta).status_code,401)

    def test_rutas_del_profesor_guardan_en_las_mismas_tablas(self):
        for rol, ruta, model in [('administrador','/admin/',Administrador),('maestro','/maestros/',Maestro),('alumno','/alumnos/',Alumno)]:
            self.registrar(rol,ruta)
            self.assertEqual(model.objects.count(),1)
        self.assertEqual(Profiles.objects.count(),3)

    def test_materias_array_del_profesor(self):
        data = self.datos('maestro')
        data['materias_array'] = data.pop('materias_json')
        r = self.client.post('/maestros/',data,format='json')
        self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(Maestro.objects.get().materias_json,['Bases de datos'])

    def test_normalizacion_de_campos_del_profesor(self):
        data = self.datos('maestro')
        data['rfc'] = data['rfc'].lower()
        data['fecha_nacimiento'] += 'T00:00:00Z'
        response = self.client.post('/maestros/', data, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Maestro.objects.get().rfc, 'AAAA000102AB1')
        self.assertEqual(Maestro.objects.get().fecha_nacimiento.isoformat(), '2000-01-02')

    def test_listados_exigen_token(self):
        for ruta in ['/lista-admins/','/lista-maestros/','/lista-alumnos/','/me/','/logout/']:
            self.assertEqual(self.client.get(ruta).status_code,401)

    def test_contrasenas_y_duplicados_siguen_validandose(self):
        data = self.datos('administrador')
        data['confirmar_password']='OtraClave123!'
        self.assertEqual(self.client.post('/admin/',data,format='json').status_code,400)
        self.assertEqual(User.objects.count(),0)
        data = self.registrar('administrador')
        self.assertEqual(self.client.post('/admin/',data,format='json').status_code,400)
        self.assertEqual(User.objects.count(),1)

    def test_login_incorrecto_no_crea_token(self):
        data = self.registrar('alumno')
        r = self.client.post('/login/',{'username':data['email'],'password':'incorrecta'},format='json')
        self.assertEqual(r.status_code,400)
        self.assertFalse(Token.objects.exists())

    def test_usuario_sin_rol_o_perfil_no_recibe_token(self):
        user = User.objects.create_user(username='sinperfil@example.com',password='Luna!83Bosque$42')
        credentials = dict(username=user.username,password='Luna!83Bosque$42')
        self.assertEqual(self.client.post('/login/',credentials,format='json').status_code,403)
        user.groups.add(Group.objects.create(name='maestro'))
        self.assertEqual(self.client.post('/login/',credentials,format='json').status_code,403)
        self.assertFalse(Token.objects.filter(user=user).exists())

    def test_panel_version_y_token_invalido(self):
        self.assertEqual(self.client.get('/panel/').status_code,302)
        self.assertEqual(self.client.get('/admin/').status_code,302)
        self.assertEqual(self.client.get('/api/version/').status_code,200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer incorrecto')
        self.assertEqual(self.client.get('/lista-alumnos/').status_code,401)


class ConservacionMigracion(TransactionTestCase):
    def test_registros_anteriores_permanecen(self):
        before = [('sistema_escolar_backend','0003_alter_administrador_id_alter_alumno_id_and_more')]
        after = [('sistema_escolar_backend','0004_integrar_login_listados')]
        executor = MigrationExecutor(connection)
        executor.migrate(before)
        apps = executor.loader.project_state(before).apps
        old_user = apps.get_model('auth','User').objects.create(username='anterior@example.com')
        apps.get_model('sistema_escolar_backend','Maestro').objects.create(
            user_id=old_user.id,id_trabajador='ANT1',fecha_nacimiento='1990-01-01',
            telefono='2221234567',rfc='AAAA900101AB1',cubiculo='A1',area_investigacion='1',
            materias_json=['Bases de datos'])
        apps.get_model('sistema_escolar_backend','Profiles').objects.create(user_id=old_user.id)
        executor = MigrationExecutor(connection)
        executor.migrate(after)
        self.assertEqual(Maestro.objects.get().materias_json,['Bases de datos'])
        self.assertEqual(Maestro.objects.get().user_id,old_user.id)
        self.assertEqual(Profiles.objects.count(),1)
