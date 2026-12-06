from datetime import date
from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from .tests import IntegracionAPI
from .models import Administrador, Maestro, Alumno

class FuncionesFinales(TestCase):
    setUp = IntegracionAPI.setUp
    datos = IntegracionAPI.datos
    registrar = IntegracionAPI.registrar
    acceder = IntegracionAPI.acceder

    def test_estadisticas_sin_token_y_alumno_prohibido(self):
        self.assertEqual(self.client.get('/estadisticas/').status_code,401)
        self.acceder(self.registrar('alumno'))
        self.assertEqual(self.client.get('/estadisticas/').status_code,403)

    def test_estadisticas_reales_y_activos(self):
        admin = self.registrar('administrador')
        self.registrar('maestro'); self.registrar('alumno')
        maestro = Maestro.objects.get()
        maestro.materias_json = ['Bases de datos', 'Bases de datos', 'Aplicaciones Web']
        maestro.save()
        self.acceder(admin)
        response = self.client.get('/estadisticas/')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data['usuarios_por_rol'], dict(administradores=1,maestros=1,alumnos=1))
        self.assertEqual(sum(d['total'] for d in response.data['alumnos_por_edad']),1)
        self.assertIn('Desarrollo de Software',response.data['maestros_por_area'][0]['etiqueta'])
        self.assertEqual({d['etiqueta']:d['total'] for d in response.data['materias_mas_impartidas']}['Bases de datos'],1)
        maestro.user.is_active=False; maestro.user.save()
        r=self.client.get('/estadisticas/').data
        self.assertEqual(r['usuarios_por_rol']['maestros'],0)
        self.assertEqual(r['materias_mas_impartidas'],[])

    def test_estadisticas_maestro_permitido_y_alumnos_no_ven_maestros(self):
        self.acceder(self.registrar('maestro'))
        self.assertEqual(self.client.get('/estadisticas/').status_code,200)
        self.client.credentials(); self.acceder(self.registrar('alumno'))
        self.assertEqual(self.client.get('/lista-maestros/').status_code,403)
        self.assertEqual(self.client.get('/lista-admins/').status_code,403)

    def test_histograma_limites_y_ocho_materias(self):
        self.registrar('maestro')
        m=Maestro.objects.get();m.materias_json=[f'Materia {i}' for i in range(12)];m.save()
        self.registrar('alumno');a=Alumno.objects.get()
        self.acceder(self.datos('maestro'))
        for edad,etiqueta in [(17,'17 o menos'),(18,'18-20'),(20,'18-20'),(21,'21-23'),(23,'21-23'),(24,'24-26'),(26,'24-26'),(27,'27-29'),(29,'27-29'),(30,'30 o más')]:
            a.edad=edad;a.save()
            response=self.client.get('/estadisticas/').data
            self.assertEqual(len(response['materias_mas_impartidas']),8)
            self.assertEqual(next(d['total'] for d in response['alumnos_por_edad'] if d['etiqueta']==etiqueta),1)

    def test_verificar_sesion_y_revocacion(self):
        self.assertEqual(self.client.get('/verificar-sesion/').status_code,401)
        self.acceder(self.registrar('administrador'))
        r=self.client.get('/verificar-sesion/')
        self.assertEqual(r.status_code,200); self.assertEqual(r.data['rol'],'administrador')
        self.assertNotIn('password',r.data);self.assertNotIn('token',r.data)
        u=User.objects.get();u.is_active=False;u.save()
        self.assertEqual(self.client.get('/verificar-sesion/').status_code,401)

    def test_edicion_tres_roles_conserva_password(self):
        admin=self.registrar('administrador');self.registrar('maestro');self.registrar('alumno')
        self.acceder(admin)
        for rol,modelo,ruta in [('administrador',Administrador,'administradores'),('maestro',Maestro,'maestros'),('alumno',Alumno,'alumnos')]:
            p=modelo.objects.get();password=p.user.password
            data=self.datos(rol);data['first_name']='Actualizado'
            r=self.client.put(f'/api/{ruta}/{p.pk}/',data,format='json')
            self.assertEqual(r.status_code,200,r.data)
            p.user.refresh_from_db();self.assertEqual(p.user.first_name,'Actualizado');self.assertEqual(p.user.password,password)

    def test_bajas_logicas_y_fisicas(self):
        admin=self.registrar('administrador');self.registrar('maestro');self.registrar('alumno')
        self.acceder(admin)
        for modelo,ruta in [(Maestro,'maestros'),(Alumno,'alumnos')]:
            p=modelo.objects.get();uid=p.user_id
            self.assertEqual(self.client.delete(f'/api/{ruta}/{p.pk}/').status_code,204)
            self.assertFalse(User.objects.filter(pk=uid).exists())
        p=Administrador.objects.get()
        self.assertEqual(self.client.delete(f'/api/administradores/{p.pk}/').status_code,204)
        p.refresh_from_db();self.assertFalse(p.user.is_active);self.assertFalse(Token.objects.exists())

    def test_propietario_y_duplicados(self):
        self.registrar('administrador');self.acceder(self.registrar('maestro'))
        p=Administrador.objects.get()
        self.assertEqual(self.client.get(f'/api/administradores/{p.pk}/').status_code,403)
        self.assertEqual(self.client.delete(f'/api/administradores/{p.pk}/').status_code,403)
        m=Maestro.objects.get()
        self.assertEqual(self.client.get(f'/api/maestros/{m.pk}/').status_code,200)
        data=self.datos('maestro');data['email']=self.datos('administrador')['email']
        self.assertEqual(self.client.put(f'/api/maestros/{m.pk}/',data,format='json').status_code,400)

    def test_compatibilidad_rutas_del_profesor(self):
        admin=self.registrar('administrador');self.registrar('maestro');self.registrar('alumno');self.acceder(admin)
        for rol,model,ruta in [('administrador',Administrador,'admin'),('maestro',Maestro,'maestros'),('alumno',Alumno,'alumnos')]:
            p=model.objects.get();url=f'/{ruta}/'
            self.assertEqual(self.client.get(url,{'id':p.pk}).status_code,200)
            data=self.datos(rol);data['id']=p.pk
            if rol=='maestro':data['materias_array']=data.pop('materias_json')
            r=self.client.put(url,data,format='json');self.assertEqual(r.status_code,200,r.data)
        a=Administrador.objects.get()
        self.assertEqual(self.client.patch('/admin/',{'id':a.pk,'is_active':False},format='json').status_code,403)
        self.assertEqual(self.client.delete(f'/maestros/?id={Maestro.objects.get().pk}').status_code,204)
        self.assertEqual(self.client.delete(f'/alumnos/?id={Alumno.objects.get().pk}').status_code,204)

    @override_settings(ALLOW_PUBLIC_ADMIN_REGISTRATION=False)
    def test_alta_admin_produccion_protegida(self):
        data=self.datos('administrador')
        self.assertEqual(self.client.post('/api/administradores/',data,format='json').status_code,403)
        self.assertEqual(self.client.post('/admin/',data,format='json').status_code,403)
        self.assertEqual(User.objects.count(),0)
