# Sistema Escolar — integración final

Autor del proyecto: Sandro Farid Díaz Rodríguez, BUAP FCC.

## Cambios incorporados
- Cuatro gráficas como en el ejemplo del profesor: pastel por rol, dona por área,
  ocho materias más impartidas e histograma de edades. Usan registros activos reales.
- Las áreas numéricas se convierten a los nombres de tu catálogo. Las materias se
  cuentan por maestro sin duplicados dentro de su lista. El histograma usa la edad
  almacenada, igual que el ejemplo de clase.
- Estadísticas restringidas a administrador y maestro tanto en API como en rutas/menú.
- Verificación del token antes de la primera navegación, restaurando nombre y rol
  desde el backend. Un error de red no elimina las cookies; un 401/403 sí.
- Guard específico de edición y comprobación de propietario en el servidor.
- Menú móvil conservado y opción Gráficas agregada.
- CRUD propio conservado: PUT para editar, DELETE para baja lógica de administrador
  (is_active=false) y baja física de maestro/alumno. No se cambian tablas ni migraciones.
- Rutas adicionales del profesor disponibles como compatibilidad.
- Angular 20.3.34 conservado; gráficas cargadas de forma diferida.
- Frontend preparado como SPA estática en Vercel y backend para Render + PostgreSQL.

## Qué sigue pendiente para la entrega del profesor
Estos ZIP son código fuente preparado; NO representan una aplicación ya publicada.
Falta crear/conectar dos repositorios públicos, configurar los servicios y variables,
crear cuentas de prueba, validar MySQL en tu laptop y PostgreSQL/HTTPS en producción,
probar desde otro dispositivo y grabar el video de 8–12 minutos. No se incluye una
base de datos personal, tokens ni contraseñas reales.

## Para explicar tu código
El navegador usa un servicio Angular -> HttpClient -> interceptor Bearer -> vista DRF.
La vista valida el rol, agrega datos mediante ORM y devuelve JSON; Chart.js dibuja
las cuatro gráficas mediante ng2-charts. Las interfaces TS describen ese JSON.
Los guards facilitan la navegación; el permiso real siempre se comprueba en Django.
Los formularios convierten la respuesta anidada user a los campos del formulario.
Un PUT valida y guarda cuenta/perfil dentro de una transacción. La baja de un admin
conserva sus registros y revoca su token; las otras bajas borran User con CASCADE.

## Fuentes técnicas
- https://valor-software.com/ng2-charts/
- https://angular.dev/tools/cli/deployment
- https://render.com/docs/deploy-django
- https://neon.com/docs/guides/django

## Instalar backend local (Windows / XAMPP)
Conserva una copia de tu carpeta y exportación SQL actuales antes de sustituir archivos.
Este ZIP no trae el my.cnf privado. Copia TU my.cnf que ya funcionaba desde el backend
anterior. Si no lo tienes, copia my.cnf.example como my.cnf y configura nombre de base,
puerto, usuario y contraseña. No subas my.cnf a GitHub.

Desde la carpeta que contiene manage.py:
```powershell
python3.12 -m venv venv_laptop
.\venv_laptop\Scripts\python.exe -m pip install -r requirements.txt
.\venv_laptop\Scripts\python.exe manage.py check
.\venv_laptop\Scripts\python.exe manage.py migrate
.\venv_laptop\Scripts\python.exe manage.py runserver
```
Mantén MySQL de XAMPP iniciado. Las migraciones existentes se conservan sin cambios;
migrate aplica solo las que falten. No reinicia ni borra tus datos importados.

requirements.txt conserva Django 5.0.2 para reproducir tu entorno local del curso y
la compatibilidad con la versión de MariaDB de XAMPP. Esa rama no debe usarse como
base de un servicio público nuevo. requirements-production.txt utiliza Django 5.2 LTS
con PostgreSQL; no la instales sobre tu entorno XAMPP para evitar incompatibilidades.
Se validan los dos perfiles por separado; cambiar la versión de MySQL/MariaDB exige
una revisión específica. No se incluye tu entorno virtual de la otra computadora.

## Pruebas automatizadas aisladas
```powershell
.\venv_laptop\Scripts\python.exe manage.py test --settings=sistema_escolar_backend.settings_test
.\venv_laptop\Scripts\python.exe manage.py makemigrations --check --dry-run --settings=sistema_escolar_backend.settings_test
```
Usan SQLite temporal, no modifican MySQL ni tu base real.

## API / Postman
Header para rutas protegidas: Authorization: Bearer TU_TOKEN.
POST /login/: {"username":"correo","password":"clave"}; guardar token.
GET /verificar-sesion/ devuelve id/nombre/correo/rol, sin contraseña ni token.
GET /lista-admins/ (admin), /lista-maestros/ (admin/maestro), /lista-alumnos/ (sesión).
GET /estadisticas/ (admin/maestro) devuelve:
```json
{"usuarios_por_rol":{"administradores":1,"maestros":1,"alumnos":1},
 "maestros_por_area":[{"etiqueta":"Inteligencia Artificial y Ciencia de Datos","total":1}],
 "materias_mas_impartidas":[{"etiqueta":"Bases de datos","total":1}],
 "alumnos_por_edad":[{"etiqueta":"17 o menos","total":0}]}
```
El ejemplo abrevia alumnos_por_edad: en la respuesta real siempre hay seis rangos.
POST /api/administradores/, /api/maestros/, /api/alumnos/ registra.
GET / PUT / DELETE /api/administradores/ID/, /api/maestros/ID/, /api/alumnos/ID/.
ID es el id del perfil, no user.id. PUT usa los campos completos del formulario;
contraseñas no se modifican en edición. DELETE responde 204 sin cuerpo.
GET /logout/ revoca token. GET /api/version/ permite comprobar el servicio.

Compatibilidad del profesor, usando las MISMAS tablas/validaciones:
- /admin/?id=ID, /maestros/?id=ID, /alumnos/?id=ID: GET y DELETE.
- PUT /admin/, /maestros/, /alumnos/: id en JSON y campos del formulario.
- PATCH /admin/: {"id":ID,"is_active":false}; solo admin, impide autobaja en esta ruta.
- POST /admin/, /maestros/, /alumnos/: alta compatible.
- /panel/ es el panel Django. /admin/ sin id mediante GET conserva el acceso legado.
Estas rutas no necesitan reemplazar tu colección ni los endpoints /api/ que ya usas.

## Desplegar Render + Neon (pasos aún por ejecutar)
1. Crea un proyecto PostgreSQL en Neon y copia su DATABASE_URL privada con sslmode=require.
2. Sube esta carpeta al repositorio backend; la raíz tiene manage.py y render.yaml.
3. En Render crea un servicio Python con el repositorio, buildCommand=bash build.sh,
   startCommand=bash start.sh. Python 3.12.10; usa requirements-production.txt.
4. Define DJANGO_DEBUG=false y DJANGO_SECRET_KEY (clave aleatoria de al menos 50 caracteres).
5. Define DATABASE_URL, DJANGO_ALLOWED_HOSTS=TU-BACKEND.onrender.com,
   CORS_ALLOWED_ORIGINS=https://TU-FRONTEND.vercel.app,
   CSRF_TRUSTED_ORIGINS=https://TU-FRONTEND.vercel.app. Sin comodines.
6. El arranque ejecuta migrate; está pensado para un servicio de una instancia. Si se
   escala, separar las migraciones a un paso único de despliegue.
7. Consulta /api/version/. Configura API_URL en Vercel y vuelve a desplegar el frontend.
8. Comprueba acceso real a la base, CORS, CRUD, gráficas y persistencia tras reinicio.
El .env.example es una plantilla; las variables se configuran en el panel de Render.
No se lee .env automáticamente. El plan gratuito puede tardar en despertar.
WhiteNoise sirve archivos estáticos; no se utiliza SQLite efímero en producción.
La base MySQL exportada NO se puede importar como SQL directamente en PostgreSQL.
Para la entrega puedes crear datos ficticios; migrar tus registros requiere un proceso
aparte, verificando relaciones, secuencias y contraseñas. No se hizo ninguna migración
contra tu base personal ni contra una instancia real de Neon.

## Cuentas de demostración en producción
Para que un visitante no se otorgue permisos, el registro público de administradores
está bloqueado con DEBUG=false; una cuenta admin autenticada sí puede crear otros.
Para crear el primer admin sin consola del plan gratuito, configura temporalmente:
SEED_DEMO=true y DEMO_PASSWORD con una contraseña fuerte elegida por ti.
start.sh ejecuta crear_demo. Crea:
- demo.administrador@example.com
- demo.maestro@example.com
- demo.alumno@example.com
La contraseña de las tres es la variable DEMO_PASSWORD. El comando valida los campos,
no modifica cuentas existentes y se puede repetir sin duplicarlas.
Después de verificar el alta, elimina DEMO_PASSWORD y SEED_DEMO del servicio y despliega
de nuevo. Conserva demo.administrador como operador; para la demostración de bajas crea
otras cuentas desechables. Comparte solo credenciales ficticias con el profesor.
No se imprime ninguna contraseña en los logs. Localmente el comando también funciona
si defines $env:DEMO_PASSWORD y ejecutas manage.py crear_demo.

## Validación antes de entregar
Además de las pruebas incluidas, debes demostrar MySQL y PostgreSQL reales,
login por rol, datos persistidos, CORS/HTTPS y el video. Nunca subas la base personal,
contraseñas, archivos de credenciales ni entornos virtuales a repositorios públicos.
