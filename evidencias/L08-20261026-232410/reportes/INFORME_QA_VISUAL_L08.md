# Informe QA visual L08 — L08-20261026-232410

> Campaña de **diagnóstico** con navegador visible y datos sintéticos. No corrige el producto ni valida científicamente el instrumento vocacional. El piloto con estudiantes sigue bloqueado.

## Resumen

- Periodo: 2026-10-27T04:24:33.002Z → 2026-10-27T04:30:54.764Z (06:22)
- Escenarios: 16 · Pasos: 139
- **PASS 137 · FAIL 0 · BLOCKED 0 · NOT_RUN 2**
- Frontend `ec3a86b` (prep/l08) · Backend `c7a6db6` · Playwright 1.63.0 · Node v24.22.1 · slowMo 400 ms · navegador visible

## Escenarios

| Escenario | Pasada | PASS | FAIL | BLOCKED | NOT_RUN | Duración | Vídeos |
|---|---|---|---|---|---|---|---|
| 01-publico Visitante sin sesión | principal | 8 | 0 | 0 | 0 | 00:14 | [visitante](../videos/01-publico-visitante.webm) |
| 02-estudiante Estudiante de 5.º de secundaria (sintético) | principal | 16 | 0 | 0 | 2 | 00:46 | [estudiante](../videos/02-estudiante-estudiante.webm) |
| 03-orientador Orientador con autorización del estudiante | principal | 13 | 0 | 0 | 0 | 00:15 | [orientador](../videos/03-orientador-orientador.webm), [estudiante](../videos/03-orientador-estudiante.webm) |
| 04-admin Administrador institucional | principal | 13 | 0 | 0 | 0 | 00:15 | [admin](../videos/04-admin-admin.webm) |
| 05-representante Estudiante menor con representante (modo institucional) | representante | 8 | 0 | 0 | 0 | 00:17 | [menor](../videos/05-representante-menor.webm), [admin](../videos/05-representante-admin.webm) |
| 06-seguridad Controles de acceso y sesión | principal | 10 | 0 | 0 | 0 | 00:15 | [anonimo](../videos/06-seguridad-anonimo.webm), [estudiante2](../videos/06-seguridad-estudiante2.webm) |
| 07-responsive-a11y Dispositivos y accesibilidad automática | principal | 14 | 0 | 0 | 0 | 00:22 | [movil](../videos/07-responsive-a11y-movil.webm), [tableta](../videos/07-responsive-a11y-tableta.webm), [escritorio](../videos/07-responsive-a11y-escritorio.webm) |
| P1-proxy Redirecciones, destino y CSP detrás de un proxy local | proxy | 8 | 0 | 0 | 0 | 00:18 | [visitante](../videos/P1-proxy-visitante.webm) |
| R1-bug001 Redirección del middleware, host y CSP | regresiones | 6 | 0 | 0 | 0 | 00:17 | [visitante](../videos/R1-bug001-visitante.webm) |
| R2-bug002 Subida de material a la base de conocimiento | regresiones | 6 | 0 | 0 | 0 | 00:07 | [admin](../videos/R2-bug002-admin.webm) |
| R3-bug003 Diseño adaptable de la portada y el acceso | regresiones | 11 | 0 | 0 | 0 | 00:34 | [visitante](../videos/R3-bug003-visitante.webm) |
| R4-bug004 Panel del estudiante con tareas completadas | regresiones | 5 | 0 | 0 | 0 | 00:34 | [estudiante](../videos/R4-bug004-estudiante.webm) |
| R5-bug005 Portada recorrida completa (whileInView) con y sin movimiento reducido | regresiones | 4 | 0 | 0 | 0 | 00:17 | [escritorio](../videos/R5-bug005-escritorio.webm), [escritorio-reducido](../videos/R5-bug005-escritorio-reducido.webm), [movil](../videos/R5-bug005-movil.webm), [movil-reducido](../videos/R5-bug005-movil-reducido.webm) |
| R6-favicon Favicon con la marca actual | regresiones | 3 | 0 | 0 | 0 | 00:04 | [visitante](../videos/R6-favicon-visitante.webm) |
| R7-ingesta Estado de error visible, reproceso y borrado | regresiones | 5 | 0 | 0 | 0 | 00:09 | [admin](../videos/R7-ingesta-admin.webm) |
| R8-carreras Crear carrera, gestionar salario y borrar | regresiones | 7 | 0 | 0 | 0 | 00:26 | [admin](../videos/R8-carreras-admin.webm) |

## Cobertura de funcionalidades

| Funcionalidad | Ruta | Pasos | Estado |
|---|---|---|---|
| Portada pública y navegación interna | `/` | 7 | PASS |
| Protección de rutas privadas (middleware) | `/dashboard sin sesión` | 2 | PASS |
| Rutas de desarrollo cerradas en producción | `/test-supabase, /test-integration` | 1 | PASS |
| Aviso de términos y privacidad | `/sign-in` | 1 | PASS |
| Inicio de sesión y errores | `/sign-in` | 3 | PASS |
| Registro y validación | `/sign-up` | 7 | PASS |
| Onboarding de tres pasos | `/onboarding` | 4 | PASS |
| Panel del estudiante | `/dashboard` | 1 | PASS |
| Consentimiento informado | `/evaluacion` | 2 | PASS |
| Cuestionario de 40 ítems y autoguardado | `/evaluacion` | 5 | PASS |
| Resultados vocacionales | `/resultados` | 2 | PASS |
| Reporte PDF (estudiante y orientador) | `/api/v1/reportes` | 2 | PASS |
| Reporte HTML accesible (PR-02) | `/api/v1/reportes?formato=html` | 3 | PASS |
| Explicación y opinión sobre recomendaciones | `/resultados (detalle)` | 1 | PASS |
| Ruta de crecimiento | `/mi-ruta` | 1 | PASS |
| Catálogo y detalle de carreras | `/carreras, /carreras/[id]` | 2 | PASS |
| Orientador IA (interfaz sin proveedor) | `/orientador-ia` | 2 | PARCIAL |
| Explorador de carreras con RAG | `/explorar-carreras` | 1 | NOT_RUN |
| Preferencias de notificaciones | `/notificaciones/preferencias` | 1 | PASS |
| Configuración de la cuenta | `/settings` | 1 | PASS |
| Código y autorizaciones de orientadores | `/orientadores` | 3 | PASS |
| Solicitudes del orientador | `/orientador/estudiantes` | 3 | PASS |
| Exportación de analítica del orientador | `/orientador` | 1 | PASS |
| Revocación de acceso del orientador | `/orientador/estudiantes` | 1 | PASS |
| Panel de administración | `/admin` | 1 | PASS |
| Registro de actividad | `/admin/actividad` | 1 | PASS |
| Auditoría exploratoria y casos HIL | `/admin/auditoria` | 2 | PASS |
| Catálogo de carreras (admin) | `/admin/carreras` | 1 | PASS |
| Base de conocimiento (ingesta) | `/admin/knowledge-base` | 1 | PASS |
| Secciones de administración | `/admin/{metricas,feedback,faqs,configuracion,plantillas-email,representantes}` | 6 | PASS |
| Representante legal y verificación institucional | `/evaluacion, /admin/representantes` | 4 | PASS |
| Control de acceso por rol (UI y API) | `/admin, /orientador, /api/v1/admin` | 3 | PASS |
| Protección IDOR de resultados y reportes | `/api/v1/resultados, /api/v1/reportes` | 1 | PASS |
| CSRF y cookie HttpOnly | `/api/v1/auth` | 2 | PASS |
| Ciclo de sesión (cierre, revocación, cookie inválida) | `/auth/logout` | 3 | PASS |
| Escape de HTML en datos del usuario (XSS) | `/onboarding, /settings` | 3 | PASS |
| Diseño adaptable (móvil y tableta) | `390 px, 768 px` | 11 | PASS |
| Navegación con teclado | `/sign-in` | 1 | PASS |
| Accesibilidad automática (axe-core) | `6 vistas` | 12 | PASS |

## Cronología por escenario

### 01-publico — Visitante sin sesión (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Abrir la portada | **PASS** | 3662 ms | Portada cargada: «¡Bienvenido a AmautaIA». Violaciones CSP en consola tras recargar: 0. |
| 2 | 00:04 | visitante | Recorrer la portada hasta «Cómo funciona» | **PASS** | 2104 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:06 | visitante | CTA «Explorar carreras» sin sesión | **PASS** | 1296 ms | OBSERVACIÓN: el CTA público lleva a /sign-in (el catálogo exige sesión); destino conservado: ?next=%2Fcarreras. |
| 4 | 00:07 | visitante | Ruta privada sin sesión | **PASS** | 450 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:08 | visitante | Rutas de prueba cerradas en producción | **PASS** | 431 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:08 | visitante | Aviso de términos sin enlace falso | **PASS** | 447 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:09 | visitante | Inicio de sesión con credenciales incorrectas | **PASS** | 1264 ms | Error mostrado: «Email o contraseña incorrectos». |
| 8 | 00:10 | visitante | Registro con contraseñas distintas | **PASS** | 2529 ms | Comportamiento conforme a lo esperado. |

### 02-estudiante — Estudiante de 5.º de secundaria (sintético) (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | estudiante | Registro por la interfaz | **PASS** | 2592 ms | Cuenta creada; cookie de sesión HttpOnly y SameSite=Lax. |
| 2 | 00:02 | estudiante | Onboarding de tres pasos | **PASS** | 5857 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:08 | estudiante | Panel del estudiante | **PASS** | 4 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:08 | estudiante | Consentimiento informado | **PASS** | 1290 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:10 | estudiante | Autoguardado del cuestionario | **PASS** | 11989 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:22 | estudiante | Completar y enviar el cuestionario | **PASS** | 8921 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:31 | estudiante | Resultados vocacionales | **PASS** | 2920 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:34 | estudiante | Descargar el reporte PDF | **PASS** | 421 ms | PDF descargado (82448 bytes, firma %PDF-), archivo sugerido «reporte-vocacional-34ed03fd-97f3-4581-a293-5e7489c2a67b.pdf». |
| 9 | 00:34 | estudiante | Versión accesible (HTML) del reporte | **PASS** | 1416 ms | Reporte HTML «Reporte vocacional» con lang=es-PE y 2 tabla(s) semántica(s). |
| 10 | 00:35 | estudiante | Detalle de una carrera y opinión | **PASS** | 1673 ms | Comportamiento conforme a lo esperado. |
| 11 | 00:37 | estudiante | Ruta de crecimiento | **PASS** | 829 ms | Comportamiento conforme a lo esperado. |
| 12 | 00:38 | estudiante | Catálogo y búsqueda de carreras | **PASS** | 1317 ms | 12 carrera(s) tras filtrar; detalle abierto en /carreras/2d124d3b-c2b9-438c-a1e6-5b1a6177d8f4. |
| 13 | 00:40 | estudiante | Orientador IA sin proveedor configurado | **PASS** | 2608 ms | Sin proveedor de IA: se muestra «No se pudo completar el mensaje. El servicio de IA no está disponible temporalmente.» (error controlado, sin coste). |
| 14 | — | estudiante | Calidad de las respuestas del Orientador IA | **NOT_RUN** | 0 ms | Requiere proveedor de IA real (OPENAI_API_KEY vacío en E2E); la campaña no consume créditos de IA. |
| 15 | — | estudiante | Explorador de carreras con RAG real | **NOT_RUN** | 0 ms | Requiere embeddings y LLM reales; cubierto de forma determinista por tests/ai/test_rag_adversarial.py del backend. |
| 16 | 00:42 | estudiante | Preferencias de notificaciones | **PASS** | 688 ms | Vista /notificaciones/preferencias cargada sin respuestas 5xx; URL final /notificaciones/preferencias. |
| 17 | 00:43 | estudiante | Configuración de la cuenta | **PASS** | 689 ms | Vista /settings cargada sin respuestas 5xx; URL final /settings. |
| 18 | 00:44 | estudiante | Código de estudiante para orientadores | **PASS** | 448 ms | Comportamiento conforme a lo esperado. |

### 03-orientador — Orientador con autorización del estudiante (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | orientador | Alta y acceso del orientador | **PASS** | 2176 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | orientador | Lista vacía de estudiantes | **PASS** | 440 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:02 | orientador | Código con formato inválido | **PASS** | 834 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:03 | orientador | Solicitar acceso con el código real | **PASS** | 829 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:04 | orientador | Solicitud duplicada | **PASS** | 834 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:05 | orientador | Reporte cerrado sin aprobación | **PASS** | 7 ms | La API respondió 403 sin autorización del estudiante. |
| 7 | 00:05 | estudiante | El estudiante aprueba la solicitud | **PASS** | 2644 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:08 | orientador | Ver el reporte del estudiante | **PASS** | 879 ms | Comportamiento conforme a lo esperado. |
| 9 | 00:09 | orientador | Descargar el PDF del orientador | **PASS** | 416 ms | PDF descargado (82483 bytes, firma %PDF-), archivo sugerido «reporte_vocacional_Estudiante_QA_Visual.pdf». |
| 10 | 00:09 | orientador | Versión HTML para orientador | **PASS** | 1413 ms | Reporte HTML «Reporte para orientador» con lang=es-PE y 2 tabla(s) semántica(s). |
| 11 | 00:11 | orientador | Exportar analítica en CSV | **PASS** | 1699 ms | CSV descargado «reporte_orientacion_2026-10-27.csv» (214 bytes). |
| 12 | 00:12 | estudiante | El estudiante retira el acceso | **PASS** | 859 ms | Comportamiento conforme a lo esperado. |
| 13 | 00:13 | orientador | El orientador pierde el acceso | **PASS** | 461 ms | Comportamiento conforme a lo esperado. |

### 04-admin — Administrador institucional (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | admin | Alta y acceso del administrador | **PASS** | 2228 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | admin | Panel de administración | **PASS** | 626 ms | Vista /admin cargada sin respuestas 5xx; URL final /admin. |
| 3 | 00:03 | admin | Registro de actividad | **PASS** | 425 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:03 | admin | Auditoría exploratoria (Fairness) | **PASS** | 1311 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:04 | admin | Resolver el caso HIL del estudiante | **PASS** | 2141 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:07 | admin | Catálogo de carreras: diálogo «Nueva carrera» | **PASS** | 2153 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:09 | admin | Base de conocimiento: subir material sintético | **PASS** | 1720 ms | POST /api/v1/admin/materiales → HTTP 201; mensaje visible: «✓ "Material sintético QA mvq6pq7y" subido. Procesando en segundo plano…». |
| 8 | 00:11 | admin | Sección Métricas | **PASS** | 582 ms | Vista /admin/metricas cargada sin respuestas 5xx; URL final /admin/metricas. |
| 9 | 00:11 | admin | Sección Opiniones | **PASS** | 583 ms | Vista /admin/feedback cargada sin respuestas 5xx; URL final /admin/feedback. |
| 10 | 00:12 | admin | Sección Preguntas frecuentes | **PASS** | 590 ms | Vista /admin/faqs cargada sin respuestas 5xx; URL final /admin/faqs. |
| 11 | 00:12 | admin | Sección Configuración | **PASS** | 575 ms | Vista /admin/configuracion cargada sin respuestas 5xx; URL final /admin/configuracion. |
| 12 | 00:13 | admin | Sección Plantillas de correo | **PASS** | 583 ms | Vista /admin/plantillas-email cargada sin respuestas 5xx; URL final /admin/plantillas-email. |
| 13 | 00:14 | admin | Sección Representantes | **PASS** | 574 ms | Vista /admin/representantes cargada sin respuestas 5xx; URL final /admin/representantes. |

### 05-representante — Estudiante menor con representante (modo institucional) (representante)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | menor | Registro y onboarding del menor | **PASS** | 8510 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:08 | menor | Consentimiento exige representante | **PASS** | 1302 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:10 | menor | Declarar al representante | **PASS** | 1661 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:12 | menor | El cuestionario sigue bloqueado | **PASS** | 442 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:12 | admin | Alta y acceso del administrador | **PASS** | 2129 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:14 | admin | Verificación requiere método | **PASS** | 452 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:14 | admin | Registrar la verificación institucional | **PASS** | 839 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:16 | menor | El menor accede al cuestionario | **PASS** | 451 ms | Comportamiento conforme a lo esperado. |

### 06-seguridad — Controles de acceso y sesión (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | anonimo | API sin sesión | **PASS** | 486 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:00 | anonimo | Cookie de sesión inválida | **PASS** | 434 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:01 | estudiante2 | Registro con nombre que contiene HTML | **PASS** | 9183 ms | El nombre con HTML se trató como texto: no se creó <img> ni se ejecutó el manejador. |
| 4 | 00:10 | estudiante2 | Estudiante intenta entrar a áreas restringidas | **PASS** | 882 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:11 | estudiante2 | Estudiante llama a la API de administración | **PASS** | 7 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:11 | estudiante2 | IDOR sobre resultados de otro estudiante | **PASS** | 8 ms | Resultados ajenos → 404; reporte ajeno → 404. |
| 7 | 00:11 | estudiante2 | Petición con efectos sin token CSRF | **PASS** | 3 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:11 | estudiante2 | El token no es accesible desde JavaScript | **PASS** | 4 ms | Comportamiento conforme a lo esperado. |
| 9 | 00:11 | estudiante2 | Cierre de sesión desde el menú de cuenta | **PASS** | 1301 ms | Comportamiento conforme a lo esperado. |
| 10 | 00:13 | estudiante2 | Reutilizar la cookie tras cerrar sesión | **PASS** | 434 ms | Comportamiento conforme a lo esperado. |

### 07-responsive-a11y — Dispositivos y accesibilidad automática (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | movil | Portada en móvil | **PASS** | 615 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:01 | movil | Menú de navegación móvil | **PASS** | 1554 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:02 | movil | Inicio de sesión en móvil | **PASS** | 2378 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:05 | movil | Menú lateral móvil del estudiante | **PASS** | 1582 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:06 | movil | Resultados en móvil | **PASS** | 852 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:07 | tableta | Portada en tableta | **PASS** | 611 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:08 | tableta | Inicio de sesión en tableta | **PASS** | 548 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:08 | escritorio | Navegación con teclado en /sign-in | **PASS** | 2133 ms | Orden de foco: AmautaIA → Correo electrónico → Contraseña → Ingresar a mi cuenta. |
| 9 | 00:10 | escritorio | axe-core: portada | **PASS** | 2096 ms | axe (WCAG 2.0–2.2 A/AA) en portada: 0 serias/críticas; menores: ninguna. |
| 10 | 00:12 | escritorio | axe-core: inicio de sesión | **PASS** | 1363 ms | axe (WCAG 2.0–2.2 A/AA) en inicio de sesión: 0 serias/críticas; menores: ninguna. |
| 11 | 00:14 | escritorio | axe-core: registro | **PASS** | 1369 ms | axe (WCAG 2.0–2.2 A/AA) en registro: 0 serias/críticas; menores: ninguna. |
| 12 | 00:16 | movil | axe-core (móvil): panel del estudiante | **PASS** | 1529 ms | axe (WCAG 2.0–2.2 A/AA) en panel del estudiante (móvil): 0 serias/críticas; menores: ninguna. |
| 13 | 00:17 | movil | axe-core (móvil): catálogo de carreras | **PASS** | 1917 ms | axe (WCAG 2.0–2.2 A/AA) en catálogo de carreras (móvil): 0 serias/críticas; menores: ninguna. |
| 14 | 00:19 | movil | axe-core (móvil): orientadores | **PASS** | 1490 ms | axe (WCAG 2.0–2.2 A/AA) en orientadores (móvil): 0 serias/críticas; menores: ninguna. |

### P1-proxy — Redirecciones, destino y CSP detrás de un proxy local (proxy)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Ruta privada vía proxy (reescribe Host) | **PASS** | 550 ms | URL final http://app.amautaia.test:3400/sign-in?next=%2Fdashboard. |
| 2 | 00:01 | visitante | Ruta privada vía proxy (conserva Host) | **PASS** | 461 ms | URL final http://app.amautaia.test:3401/sign-in?next=%2Fdashboard. |
| 3 | 00:01 | visitante | Cabeceras forjadas por el cliente | **PASS** | 9 ms | Location «http://app.amautaia.test:3400/sign-in?next=%2Fdashboard». |
| 4 | 00:01 | visitante | Portada vía proxy sin bloqueos CSP | **PASS** | 3530 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:05 | visitante | Registro y onboarding vía proxy | **PASS** | 8444 ms | Cookie de sesión en app.amautaia.test (HttpOnly=true). |
| 6 | 00:13 | visitante | Destino conservado tras iniciar sesión | **PASS** | 1690 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:15 | visitante | Open redirect bloqueado | **PASS** | 1694 ms | Destino final /dashboard. |
| 8 | 00:17 | visitante | Riesgo documentado: acceso directo sin proxy | **PASS** | 8 ms | Location «http://atacante.example/sign-in?next=%2Fdashboard»: con TRUST_PROXY_HEADERS=true el puerto del frontend debe quedar cerrado al exterior (requisito de despliegue). |

### R1-bug001 — Redirección del middleware, host y CSP (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Ruta privada sin sesión por 127.0.0.1 | **PASS** | 509 ms | URL final 127.0.0.1:3300/sign-in?next=%2Fdashboard. |
| 2 | 00:00 | visitante | Portada sin violaciones CSP | **PASS** | 3541 ms | 0 violaciones de CSP en consola tras cargar y recargar la portada (L06: 2). |
| 3 | 00:04 | visitante | Cabeceras de redirección | **PASS** | 10 ms | Location normal «/sign-in?next=%2Fdashboard»; con X-Forwarded-Host forjado «/sign-in?next=%2Fdashboard». |
| 4 | 00:04 | visitante | Estudiante con perfil completo | **PASS** | 8512 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:13 | visitante | Volver al destino tras iniciar sesión | **PASS** | 1696 ms | Tras iniciar sesión: 127.0.0.1:3300/carreras (L06: el destino no se conservaba). |
| 6 | 00:15 | visitante | Destino externo rechazado | **PASS** | 1703 ms | Destino final /dashboard en http://127.0.0.1:3300. |

### R2-bug002 — Subida de material a la base de conocimiento (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | admin | Alta y acceso del administrador | **PASS** | 2211 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | admin | Subir un .txt sintético | **PASS** | 1700 ms | POST /admin/materiales → 201; aviso: «✓ "Material sintético R2 mvq6lsll" subido. Procesando en segundo plano…». |
| 3 | 00:04 | admin | El documento aparece en la base de conocimiento | **PASS** | 435 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:04 | admin | Estado de procesamiento sin proveedor de IA | **PASS** | 11 ms | status=error; error_message «No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.». El éxito con embeddings se prueba en tests/integration/test_admin_materiales.py. |
| 5 | 00:04 | admin | Archivo duplicado | **PASS** | 1275 ms | POST → 409; alerta: «Ya existe un documento con el mismo contenido.». |
| 6 | 00:05 | admin | Tipo no admitido | **PASS** | 1265 ms | Mensaje: «Tipo de archivo no soportado: application/x-msdownload. Permitidos: PDF, TXT, MD». |

### R3-bug003 — Diseño adaptable de la portada y el acceso (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Portada a 320 px | **PASS** | 3746 ms | Desborde 0 px a 320 px (L06: 11 px a 768). |
| 2 | 00:03 | visitante | Portada a 360 px | **PASS** | 3745 ms | Desborde 0 px a 360 px (L06: 11 px a 768). |
| 3 | 00:07 | visitante | Portada a 390 px | **PASS** | 3530 ms | Desborde 0 px a 390 px (L06: 11 px a 768). |
| 4 | 00:11 | visitante | Portada a 640 px | **PASS** | 3229 ms | Desborde 0 px a 640 px (L06: 11 px a 768). |
| 5 | 00:14 | visitante | Portada a 768 px | **PASS** | 3224 ms | Desborde 0 px a 768 px (L06: 11 px a 768). |
| 6 | 00:17 | visitante | Portada a 820 px | **PASS** | 3231 ms | Desborde 0 px a 820 px (L06: 11 px a 768). |
| 7 | 00:21 | visitante | Portada a 1024 px | **PASS** | 3094 ms | Desborde 0 px a 1024 px (L06: 11 px a 768). |
| 8 | 00:24 | visitante | Portada a 1280 px | **PASS** | 3095 ms | Desborde 0 px a 1280 px (L06: 11 px a 768). |
| 9 | 00:27 | visitante | Portada a 1366 px | **PASS** | 3076 ms | Desborde 0 px a 1366 px (L06: 11 px a 768). |
| 10 | 00:30 | visitante | /sign-in a 768 px | **PASS** | 566 ms | Comportamiento conforme a lo esperado. |
| 11 | 00:31 | visitante | /sign-up a 768 px | **PASS** | 545 ms | Comportamiento conforme a lo esperado. |

### R4-bug004 — Panel del estudiante con tareas completadas (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | estudiante | Registro y onboarding | **PASS** | 8510 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:08 | estudiante | Completar el cuestionario | **PASS** | 18901 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:27 | estudiante | Tarea completada en el panel | **PASS** | 1126 ms | Color calculado rgb(71, 85, 105) (slate-600 ≈ 7,58:1 sobre blanco; L06: slate-400, 2,56:1). |
| 4 | 00:28 | estudiante | axe-core: panel con tareas completadas (móvil 390 px) | **PASS** | 2622 ms | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (móvil 390 px): 0 serias/críticas; menores: ninguna. |
| 5 | 00:31 | estudiante | axe-core: panel con tareas completadas (escritorio 1366 px) | **PASS** | 2281 ms | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (escritorio 1366 px): 0 serias/críticas; menores: ninguna. |

### R5-bug005 — Portada recorrida completa (whileInView) con y sin movimiento reducido (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | escritorio | axe-core: portada completa (escritorio) | **PASS** | 3348 ms | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |
| 2 | 00:00 | escritorio-reducido | axe-core: portada completa (escritorio-reducido) | **PASS** | 3313 ms | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |
| 3 | 00:00 | movil | axe-core: portada completa (movil) | **PASS** | 3950 ms | axe (WCAG 2.0–2.2 A/AA) en portada (movil): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |
| 4 | 00:00 | movil-reducido | axe-core: portada completa (movil-reducido) | **PASS** | 3963 ms | axe (WCAG 2.0–2.2 A/AA) en portada (movil-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |

### R6-favicon — Favicon con la marca actual (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Portada sin respuestas 4xx del frontend | **PASS** | 2129 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | visitante | Metadatos de iconos | **PASS** | 11 ms | icon image/x-icon /favicon.ico \| icon image/svg+xml /icon.svg \| apple-touch-icon image/png /apple-icon.png |
| 3 | 00:02 | visitante | Archivos de icono | **PASS** | 1636 ms | /favicon.ico 200 image/x-icon · /icon.svg 200 image/svg+xml · /apple-icon.png 200 image/png |

### R7-ingesta — Estado de error visible, reproceso y borrado (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | admin | Alta y acceso del administrador | **PASS** | 2235 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | admin | Subir material | **PASS** | 1695 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:04 | admin | Estado de error visible | **PASS** | 1672 ms | Motivo mostrado: «No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.». |
| 4 | 00:05 | admin | Reprocesar | **PASS** | 2362 ms | POST …/procesar → 202; estado final Error (recuperación completa verificada con embeddings deterministas en test_admin_materiales.py). |
| 5 | 00:08 | admin | Eliminar el documento | **PASS** | 865 ms | Comportamiento conforme a lo esperado. |

### R8-carreras — Crear carrera, gestionar salario y borrar (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | admin | Alta y acceso del administrador | **PASS** | 2169 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | admin | Crear carrera | **PASS** | 15691 ms | POST /admin/carreras → 201. |
| 3 | 00:18 | admin | Agregar salario | **PASS** | 3402 ms | POST …/salarios → 201; id devuelto: true. |
| 4 | 00:21 | admin | axe: diálogo de salarios con un registro | **PASS** | 854 ms | axe: 0 serias/críticas; menores: ninguna. |
| 5 | 00:22 | admin | Editar salario | **PASS** | 1262 ms | PUT /api/v1/admin/carreras/salarios/ca0d3daa-befe-4683-aacf-97bab2b8fa3a → 200. |
| 6 | 00:23 | admin | Eliminar salario | **PASS** | 851 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:24 | admin | Eliminar la carrera | **PASS** | 1258 ms | DELETE /admin/carreras/{id} → 204. |

## Fichas de error

No se registraron fichas BUG-L08.
## Observaciones

- **OBS-L08-01** Peticiones DELETE con respuesta 2xx ya recibida (204) aparecen después como net::ERR_ABORTED en el registro del navegador (R7, R8; en L07 ocurría con POST /auth/logout, también 204). Sin efecto funcional: el servidor borra y la interfaz se actualiza. Hipótesis no confirmada: Chromium cancela la lectura del cuerpo vacío no consumido.
- **OBS-L08-02** Desaparecen los 404 del favicon (L07: 3 en la pasada principal); el único 404 restante es /test-supabase, esperado en producción.
- **OBS-L08-03** Con TRUST_PROXY_HEADERS=true el frontend acepta X-Forwarded-Host de quien llegue directamente (P1, paso 8): requisito de despliegue cerrar su puerto al exterior.

## Validación de evidencias

- Vídeos reproducibles: 26/26
- Trazas íntegras con acciones: 24/24
- Sincronización vídeo/contexto (|diferencia| ≤ 2 s): 24/24 actores
- Saneado: 41 valores secretos detectados, 19 archivos redactados, **0 apariciones restantes**.

## Limitaciones

- Ramas locales prep/l08 sin merge, push ni despliegue; CI de GitHub no ejecutada.
- Proxy local en loopback con dominio .test simulado; falta el proxy y el dominio reales.
- Sin proveedor de IA real (NOT_RUN en la calidad del Orientador IA y del RAG).
- axe-core no sustituye la revisión manual con lector de pantalla.
- Datos sintéticos; no es piloto ni validación científica.

## Conclusiones

- La campaña L08 (139 pasos en cuatro pasadas) terminó sin FAIL ni BLOCKED; los 2 NOT_RUN son de IA real.
- La auditoría de API como administrador detectó cuatro defectos de backend que ninguna prueba previa cubría; con la regresión R8 se añadió uno de accesibilidad. Los cinco están corregidos en prep/l08.
- La redirección detrás de un proxy funciona en local en los dos modos de proxy, con destino conservado y sin open redirect.
- El resultado es técnico: el piloto sigue bloqueado.

## Acciones sugeridas para L07

1. Autorizar la integración de prep/l08 y comprobar la CI de GitHub.
2. Validar con el proxy y el dominio reales; cerrar el puerto del frontend.
3. Probar ingesta y RAG con el proveedor de IA autorizado y corpus aprobado.
4. Extender la auditoría por rol a orientador y estudiante con datos válidos.
