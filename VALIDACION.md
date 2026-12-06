# Validación de esta integración

## Comprobado en este entorno
- Compilación Angular de producción correcta, sin el aviso anterior de presupuesto inicial.
- 14 pruebas de Angular ejecutadas en Chromium: sesión, interceptor, guards y servicio de estadísticas.
- 20 pruebas de backend con Django 5.0.2 y las mismas 20 con Django 5.2.20,
  mediante SQLite temporal: registros, login/logout, permisos, estadísticas, rangos,
  materias repetidas, rutas compatibles, edición sin cambiar contraseña y bajas.
- Sin migraciones nuevas pendientes; archivos originales de migración idénticos a los recibidos.
- check --deploy con configuración de producción: sin avisos.
- Navegador con API real sobre base temporal: cuatro canvas, tres listados, recarga
  con sesión, actualización de datos, tema claro/oscuro, móvil de 390 px sin desbordamiento,
  apertura de menú móvil, bloqueo de gráficas al alumno y rechazo de token revocado.
- npm audit --omit=dev: cero vulnerabilidades conocidas reportadas al comprobarlo.
- Auditoría completa: 16 avisos de desarrollo pendientes (15 moderados, 1 alto).

## Límites de estas comprobaciones
No se ha conectado a tu base MySQL personal ni a una base PostgreSQL remota real.
No se ha publicado un servicio de Render, un sitio Vercel ni repositorios de GitHub.
Las pruebas automáticas no prueban por sí solas que la entrega final ya esté completa.
Debes ejecutar los proyectos con tus datos, comprobar el despliegue HTTPS real y
preparar el video y la revisión individual de código.

No uses audit fix --force para ocultar avisos; la propuesta observada cambia la
versión principal de Angular CLI. Las herramientas de desarrollo también deben
mantenerse y revisarse; no se declaran libres de riesgo.
