# Informe QA visual L07 — L07-20261026-212038

> Campaña de **diagnóstico** con navegador visible y datos sintéticos. No corrige el producto ni valida científicamente el instrumento vocacional. El piloto con estudiantes sigue bloqueado.

## Resumen

- Periodo: 2026-10-27T02:21:00.521Z → 2026-10-27T02:26:01.028Z (05:01)
- Escenarios: 12 · Pasos: 116
- **PASS 114 · FAIL 0 · BLOCKED 0 · NOT_RUN 2**
- Frontend `1562f30` (prep/l07-correcciones) · Backend `ccdad78` · Playwright 1.63.0 · Node v24.22.1 · slowMo 400 ms · navegador visible

## Escenarios

| Escenario | Pasada | PASS | FAIL | BLOCKED | NOT_RUN | Duración | Vídeos |
|---|---|---|---|---|---|---|---|
| 01-publico Visitante sin sesión | principal | 8 | 0 | 0 | 0 | 00:14 | [visitante](../videos/01-publico-visitante.webm) |
| 02-estudiante Estudiante de 5.º de secundaria (sintético) | principal | 16 | 0 | 0 | 2 | 00:46 | [estudiante](../videos/02-estudiante-estudiante.webm) |
| 03-orientador Orientador con autorización del estudiante | principal | 13 | 0 | 0 | 0 | 00:15 | [orientador](../videos/03-orientador-orientador.webm), [estudiante](../videos/03-orientador-estudiante.webm) |
| 04-admin Administrador institucional | principal | 13 | 0 | 0 | 0 | 00:15 | [admin](../videos/04-admin-admin.webm) |
| 05-representante Estudiante menor con representante (modo institucional) | representante | 8 | 0 | 0 | 0 | 00:17 | [menor](../videos/05-representante-menor.webm), [admin](../videos/05-representante-admin.webm) |
| 06-seguridad Controles de acceso y sesión | principal | 10 | 0 | 0 | 0 | 00:15 | [anonimo](../videos/06-seguridad-anonimo.webm), [estudiante2](../videos/06-seguridad-estudiante2.webm) |
| 07-responsive-a11y Dispositivos y accesibilidad automática | principal | 14 | 0 | 0 | 0 | 00:23 | [movil](../videos/07-responsive-a11y-movil.webm), [tableta](../videos/07-responsive-a11y-tableta.webm), [escritorio](../videos/07-responsive-a11y-escritorio.webm) |
| R1-bug001 Redirección del middleware, host y CSP | regresiones | 6 | 0 | 0 | 0 | 00:17 | [visitante](../videos/R1-bug001-visitante.webm) |
| R2-bug002 Subida de material a la base de conocimiento | regresiones | 6 | 0 | 0 | 0 | 00:07 | [admin](../videos/R2-bug002-admin.webm) |
| R3-bug003 Diseño adaptable de la portada y el acceso | regresiones | 11 | 0 | 0 | 0 | 00:34 | [visitante](../videos/R3-bug003-visitante.webm) |
| R4-bug004 Panel del estudiante con tareas completadas | regresiones | 5 | 0 | 0 | 0 | 00:34 | [estudiante](../videos/R4-bug004-estudiante.webm) |
| R5-bug005 Portada recorrida completa (whileInView) con y sin movimiento reducido | regresiones | 4 | 0 | 0 | 0 | 00:18 | [escritorio](../videos/R5-bug005-escritorio.webm), [escritorio-reducido](../videos/R5-bug005-escritorio-reducido.webm), [movil](../videos/R5-bug005-movil.webm), [movil-reducido](../videos/R5-bug005-movil-reducido.webm) |

## Cobertura de funcionalidades

| Funcionalidad | Ruta | Pasos | Estado |
|---|---|---|---|
| Portada pública y navegación interna | `/` | 7 | PASS |
| Protección de rutas privadas (middleware) | `/dashboard sin sesión` | 2 | PASS |
| Rutas de desarrollo cerradas en producción | `/test-supabase, /test-integration` | 1 | PASS |
| Aviso de términos y privacidad | `/sign-in` | 1 | PASS |
| Inicio de sesión y errores | `/sign-in` | 3 | PASS |
| Registro y validación | `/sign-up` | 6 | PASS |
| Onboarding de tres pasos | `/onboarding` | 3 | PASS |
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
| 1 | 00:00 | visitante | Abrir la portada | **PASS** | 3836 ms | Portada cargada: «¡Bienvenido a AmautaIA». Violaciones CSP en consola tras recargar: 0. |
| 2 | 00:04 | visitante | Recorrer la portada hasta «Cómo funciona» | **PASS** | 2101 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:06 | visitante | CTA «Explorar carreras» sin sesión | **PASS** | 1301 ms | OBSERVACIÓN: el CTA público lleva a /sign-in (el catálogo exige sesión); destino conservado: ?next=%2Fcarreras. |
| 4 | 00:07 | visitante | Ruta privada sin sesión | **PASS** | 447 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:08 | visitante | Rutas de prueba cerradas en producción | **PASS** | 426 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:08 | visitante | Aviso de términos sin enlace falso | **PASS** | 451 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:09 | visitante | Inicio de sesión con credenciales incorrectas | **PASS** | 1259 ms | Error mostrado: «Email o contraseña incorrectos». |
| 8 | 00:10 | visitante | Registro con contraseñas distintas | **PASS** | 2528 ms | Comportamiento conforme a lo esperado. |

### 02-estudiante — Estudiante de 5.º de secundaria (sintético) (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | estudiante | Registro por la interfaz | **PASS** | 2581 ms | Cuenta creada; cookie de sesión HttpOnly y SameSite=Lax. |
| 2 | 00:02 | estudiante | Onboarding de tres pasos | **PASS** | 5925 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:08 | estudiante | Panel del estudiante | **PASS** | 6 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:08 | estudiante | Consentimiento informado | **PASS** | 1310 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:10 | estudiante | Autoguardado del cuestionario | **PASS** | 12027 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:22 | estudiante | Completar y enviar el cuestionario | **PASS** | 8961 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:31 | estudiante | Resultados vocacionales | **PASS** | 2943 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:34 | estudiante | Descargar el reporte PDF | **PASS** | 428 ms | PDF descargado (82450 bytes, firma %PDF-), archivo sugerido «reporte-vocacional-e739c1fa-ba0c-4f01-a842-ac37c6c7326a.pdf». |
| 9 | 00:34 | estudiante | Versión accesible (HTML) del reporte | **PASS** | 1378 ms | Reporte HTML «Reporte vocacional» con lang=es-PE y 2 tabla(s) semántica(s). |
| 10 | 00:36 | estudiante | Detalle de una carrera y opinión | **PASS** | 1673 ms | Comportamiento conforme a lo esperado. |
| 11 | 00:37 | estudiante | Ruta de crecimiento | **PASS** | 834 ms | Comportamiento conforme a lo esperado. |
| 12 | 00:38 | estudiante | Catálogo y búsqueda de carreras | **PASS** | 1294 ms | 12 carrera(s) tras filtrar; detalle abierto en /carreras/3dff8129-0a86-43ac-bb2e-4a6d7b8eee8f. |
| 13 | 00:40 | estudiante | Orientador IA sin proveedor configurado | **PASS** | 2603 ms | Sin proveedor de IA: se muestra «No se pudo completar el mensaje. El servicio de IA no está disponible temporalmente.» (error controlado, sin coste). |
| 14 | — | estudiante | Calidad de las respuestas del Orientador IA | **NOT_RUN** | 0 ms | Requiere proveedor de IA real (OPENAI_API_KEY vacío en E2E); la campaña no consume créditos de IA. |
| 15 | — | estudiante | Explorador de carreras con RAG real | **NOT_RUN** | 0 ms | Requiere embeddings y LLM reales; cubierto de forma determinista por tests/ai/test_rag_adversarial.py del backend. |
| 16 | 00:42 | estudiante | Preferencias de notificaciones | **PASS** | 693 ms | Vista /notificaciones/preferencias cargada sin respuestas 5xx; URL final /notificaciones/preferencias. |
| 17 | 00:43 | estudiante | Configuración de la cuenta | **PASS** | 686 ms | Vista /settings cargada sin respuestas 5xx; URL final /settings. |
| 18 | 00:44 | estudiante | Código de estudiante para orientadores | **PASS** | 445 ms | Comportamiento conforme a lo esperado. |

### 03-orientador — Orientador con autorización del estudiante (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | orientador | Alta y acceso del orientador | **PASS** | 2188 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | orientador | Lista vacía de estudiantes | **PASS** | 441 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:02 | orientador | Código con formato inválido | **PASS** | 829 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:03 | orientador | Solicitar acceso con el código real | **PASS** | 828 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:04 | orientador | Solicitud duplicada | **PASS** | 836 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:05 | orientador | Reporte cerrado sin aprobación | **PASS** | 9 ms | La API respondió 403 sin autorización del estudiante. |
| 7 | 00:05 | estudiante | El estudiante aprueba la solicitud | **PASS** | 2638 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:08 | orientador | Ver el reporte del estudiante | **PASS** | 891 ms | Comportamiento conforme a lo esperado. |
| 9 | 00:09 | orientador | Descargar el PDF del orientador | **PASS** | 419 ms | PDF descargado (82484 bytes, firma %PDF-), archivo sugerido «reporte_vocacional_Estudiante_QA_Visual.pdf». |
| 10 | 00:09 | orientador | Versión HTML para orientador | **PASS** | 1424 ms | Reporte HTML «Reporte para orientador» con lang=es-PE y 2 tabla(s) semántica(s). |
| 11 | 00:11 | orientador | Exportar analítica en CSV | **PASS** | 1699 ms | CSV descargado «reporte_orientacion_2026-10-27.csv» (214 bytes). |
| 12 | 00:12 | estudiante | El estudiante retira el acceso | **PASS** | 891 ms | Comportamiento conforme a lo esperado. |
| 13 | 00:13 | orientador | El orientador pierde el acceso | **PASS** | 449 ms | Comportamiento conforme a lo esperado. |

### 04-admin — Administrador institucional (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | admin | Alta y acceso del administrador | **PASS** | 2189 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | admin | Panel de administración | **PASS** | 661 ms | Vista /admin cargada sin respuestas 5xx; URL final /admin. |
| 3 | 00:03 | admin | Registro de actividad | **PASS** | 423 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:03 | admin | Auditoría exploratoria (Fairness) | **PASS** | 1296 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:04 | admin | Resolver el caso HIL del estudiante | **PASS** | 2174 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:07 | admin | Catálogo de carreras: diálogo «Nueva carrera» | **PASS** | 2152 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:09 | admin | Base de conocimiento: subir material sintético | **PASS** | 1718 ms | POST /api/v1/admin/materiales → HTTP 201; mensaje visible: «✓ "Material sintético QA mvq29zhs" subido. Procesando en segundo plano…». |
| 8 | 00:11 | admin | Sección Métricas | **PASS** | 589 ms | Vista /admin/metricas cargada sin respuestas 5xx; URL final /admin/metricas. |
| 9 | 00:11 | admin | Sección Opiniones | **PASS** | 577 ms | Vista /admin/feedback cargada sin respuestas 5xx; URL final /admin/feedback. |
| 10 | 00:12 | admin | Sección Preguntas frecuentes | **PASS** | 584 ms | Vista /admin/faqs cargada sin respuestas 5xx; URL final /admin/faqs. |
| 11 | 00:12 | admin | Sección Configuración | **PASS** | 581 ms | Vista /admin/configuracion cargada sin respuestas 5xx; URL final /admin/configuracion. |
| 12 | 00:13 | admin | Sección Plantillas de correo | **PASS** | 586 ms | Vista /admin/plantillas-email cargada sin respuestas 5xx; URL final /admin/plantillas-email. |
| 13 | 00:14 | admin | Sección Representantes | **PASS** | 577 ms | Vista /admin/representantes cargada sin respuestas 5xx; URL final /admin/representantes. |

### 05-representante — Estudiante menor con representante (modo institucional) (representante)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | menor | Registro y onboarding del menor | **PASS** | 8541 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:09 | menor | Consentimiento exige representante | **PASS** | 1303 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:10 | menor | Declarar al representante | **PASS** | 1652 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:12 | menor | El cuestionario sigue bloqueado | **PASS** | 445 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:12 | admin | Alta y acceso del administrador | **PASS** | 2140 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:14 | admin | Verificación requiere método | **PASS** | 448 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:14 | admin | Registrar la verificación institucional | **PASS** | 838 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:16 | menor | El menor accede al cuestionario | **PASS** | 452 ms | Comportamiento conforme a lo esperado. |

### 06-seguridad — Controles de acceso y sesión (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | anonimo | API sin sesión | **PASS** | 489 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:00 | anonimo | Cookie de sesión inválida | **PASS** | 435 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:01 | estudiante2 | Registro con nombre que contiene HTML | **PASS** | 9219 ms | El nombre con HTML se trató como texto: no se creó <img> ni se ejecutó el manejador. |
| 4 | 00:10 | estudiante2 | Estudiante intenta entrar a áreas restringidas | **PASS** | 884 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:11 | estudiante2 | Estudiante llama a la API de administración | **PASS** | 7 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:11 | estudiante2 | IDOR sobre resultados de otro estudiante | **PASS** | 7 ms | Resultados ajenos → 404; reporte ajeno → 404. |
| 7 | 00:11 | estudiante2 | Petición con efectos sin token CSRF | **PASS** | 3 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:11 | estudiante2 | El token no es accesible desde JavaScript | **PASS** | 3 ms | Comportamiento conforme a lo esperado. |
| 9 | 00:11 | estudiante2 | Cierre de sesión desde el menú de cuenta | **PASS** | 1306 ms | Comportamiento conforme a lo esperado. |
| 10 | 00:13 | estudiante2 | Reutilizar la cookie tras cerrar sesión | **PASS** | 432 ms | Comportamiento conforme a lo esperado. |

### 07-responsive-a11y — Dispositivos y accesibilidad automática (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | movil | Portada en móvil | **PASS** | 633 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:01 | movil | Menú de navegación móvil | **PASS** | 1554 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:02 | movil | Inicio de sesión en móvil | **PASS** | 2378 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:05 | movil | Menú lateral móvil del estudiante | **PASS** | 1594 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:06 | movil | Resultados en móvil | **PASS** | 853 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:07 | tableta | Portada en tableta | **PASS** | 604 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:08 | tableta | Inicio de sesión en tableta | **PASS** | 544 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:08 | escritorio | Navegación con teclado en /sign-in | **PASS** | 2146 ms | Orden de foco: AmautaIA → Correo electrónico → Contraseña → Ingresar a mi cuenta. |
| 9 | 00:10 | escritorio | axe-core: portada | **PASS** | 2098 ms | axe (WCAG 2.0–2.2 A/AA) en portada: 0 serias/críticas; menores: ninguna. |
| 10 | 00:13 | escritorio | axe-core: inicio de sesión | **PASS** | 1347 ms | axe (WCAG 2.0–2.2 A/AA) en inicio de sesión: 0 serias/críticas; menores: ninguna. |
| 11 | 00:14 | escritorio | axe-core: registro | **PASS** | 1544 ms | axe (WCAG 2.0–2.2 A/AA) en registro: 0 serias/críticas; menores: ninguna. |
| 12 | 00:16 | movil | axe-core (móvil): panel del estudiante | **PASS** | 1507 ms | axe (WCAG 2.0–2.2 A/AA) en panel del estudiante (móvil): 0 serias/críticas; menores: ninguna. |
| 13 | 00:17 | movil | axe-core (móvil): catálogo de carreras | **PASS** | 2084 ms | axe (WCAG 2.0–2.2 A/AA) en catálogo de carreras (móvil): 0 serias/críticas; menores: ninguna. |
| 14 | 00:20 | movil | axe-core (móvil): orientadores | **PASS** | 1485 ms | axe (WCAG 2.0–2.2 A/AA) en orientadores (móvil): 0 serias/críticas; menores: ninguna. |

### R1-bug001 — Redirección del middleware, host y CSP (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Ruta privada sin sesión por 127.0.0.1 | **PASS** | 506 ms | URL final 127.0.0.1:3300/sign-in?next=%2Fdashboard. |
| 2 | 00:00 | visitante | Portada sin violaciones CSP | **PASS** | 3549 ms | 0 violaciones de CSP en consola tras cargar y recargar la portada (L06: 2). |
| 3 | 00:04 | visitante | Cabeceras de redirección | **PASS** | 13 ms | Location normal «/sign-in?next=%2Fdashboard»; con X-Forwarded-Host forjado «/sign-in?next=%2Fdashboard». |
| 4 | 00:04 | visitante | Estudiante con perfil completo | **PASS** | 8505 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:13 | visitante | Volver al destino tras iniciar sesión | **PASS** | 1689 ms | Tras iniciar sesión: 127.0.0.1:3300/carreras (L06: el destino no se conservaba). |
| 6 | 00:15 | visitante | Destino externo rechazado | **PASS** | 1681 ms | Destino final /dashboard en http://127.0.0.1:3300. |

### R2-bug002 — Subida de material a la base de conocimiento (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | admin | Alta y acceso del administrador | **PASS** | 2357 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | admin | Subir un .txt sintético | **PASS** | 1712 ms | POST /admin/materiales → 201; aviso: «✓ "Material sintético R2 mvq26x4b" subido. Procesando en segundo plano…». |
| 3 | 00:04 | admin | El documento aparece en la base de conocimiento | **PASS** | 426 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:04 | admin | Estado de procesamiento sin proveedor de IA | **PASS** | 12 ms | status=error; error_message «No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.». El éxito con embeddings se prueba en tests/integration/test_admin_materiales.py. |
| 5 | 00:04 | admin | Archivo duplicado | **PASS** | 1270 ms | POST → 409; alerta: «Ya existe un documento con el mismo contenido.». |
| 6 | 00:06 | admin | Tipo no admitido | **PASS** | 1255 ms | Mensaje: «Tipo de archivo no soportado: application/x-msdownload. Permitidos: PDF, TXT, MD». |

### R3-bug003 — Diseño adaptable de la portada y el acceso (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Portada a 320 px | **PASS** | 3814 ms | Desborde 0 px a 320 px (L06: 11 px a 768). |
| 2 | 00:03 | visitante | Portada a 360 px | **PASS** | 3688 ms | Desborde 0 px a 360 px (L06: 11 px a 768). |
| 3 | 00:07 | visitante | Portada a 390 px | **PASS** | 3537 ms | Desborde 0 px a 390 px (L06: 11 px a 768). |
| 4 | 00:11 | visitante | Portada a 640 px | **PASS** | 3241 ms | Desborde 0 px a 640 px (L06: 11 px a 768). |
| 5 | 00:14 | visitante | Portada a 768 px | **PASS** | 3240 ms | Desborde 0 px a 768 px (L06: 11 px a 768). |
| 6 | 00:18 | visitante | Portada a 820 px | **PASS** | 3226 ms | Desborde 0 px a 820 px (L06: 11 px a 768). |
| 7 | 00:21 | visitante | Portada a 1024 px | **PASS** | 3087 ms | Desborde 0 px a 1024 px (L06: 11 px a 768). |
| 8 | 00:24 | visitante | Portada a 1280 px | **PASS** | 3090 ms | Desborde 0 px a 1280 px (L06: 11 px a 768). |
| 9 | 00:28 | visitante | Portada a 1366 px | **PASS** | 3086 ms | Desborde 0 px a 1366 px (L06: 11 px a 768). |
| 10 | 00:31 | visitante | /sign-in a 768 px | **PASS** | 553 ms | Comportamiento conforme a lo esperado. |
| 11 | 00:31 | visitante | /sign-up a 768 px | **PASS** | 553 ms | Comportamiento conforme a lo esperado. |

### R4-bug004 — Panel del estudiante con tareas completadas (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | estudiante | Registro y onboarding | **PASS** | 8528 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:08 | estudiante | Completar el cuestionario | **PASS** | 18972 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:27 | estudiante | Tarea completada en el panel | **PASS** | 1115 ms | Color calculado rgb(71, 85, 105) (slate-600 ≈ 7,58:1 sobre blanco; L06: slate-400, 2,56:1). |
| 4 | 00:28 | estudiante | axe-core: panel con tareas completadas (móvil 390 px) | **PASS** | 2602 ms | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (móvil 390 px): 0 serias/críticas; menores: ninguna. |
| 5 | 00:31 | estudiante | axe-core: panel con tareas completadas (escritorio 1366 px) | **PASS** | 2290 ms | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (escritorio 1366 px): 0 serias/críticas; menores: ninguna. |

### R5-bug005 — Portada recorrida completa (whileInView) con y sin movimiento reducido (regresiones)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | escritorio | axe-core: portada completa (escritorio) | **PASS** | 3328 ms | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |
| 2 | 00:00 | escritorio-reducido | axe-core: portada completa (escritorio-reducido) | **PASS** | 3352 ms | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |
| 3 | 00:00 | movil | axe-core: portada completa (movil) | **PASS** | 3997 ms | axe (WCAG 2.0–2.2 A/AA) en portada (movil): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |
| 4 | 00:00 | movil-reducido | axe-core: portada completa (movil-reducido) | **PASS** | 3984 ms | axe (WCAG 2.0–2.2 A/AA) en portada (movil-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). |

## Fichas de error

No se registraron fichas BUG-L07.
## Observaciones

- **OBS-L07-01** Cada actor registra un «404 (Not Found)» al abrir el sitio: no hay favicon (ni app/icon ni public/favicon.ico). Ya ocurría en L06 (7 veces); no es una regresión. Prioridad baja.
- **OBS-L07-02** Las peticiones ERR_ABORTED a /carreras/{id} son precargas de enlaces canceladas por la navegación (también en L06); no afectan al usuario.
- **OBS-L07-03** Desaparecieron los errores de consola de L06 vinculados a los defectos: 26 violaciones CSP, 22 fallos de RSC y 2 bloqueos CORS (chat y subida) → 0. El chat sin proveedor responde ahora 503 controlado.

## Validación de evidencias

- Vídeos reproducibles: 22/22
- Trazas íntegras con acciones: 20/20
- Sincronización vídeo/contexto (|diferencia| ≤ 2 s): 20/20 actores
- Saneado: 31 valores secretos detectados, 17 archivos redactados, **0 apariciones restantes**.

## Limitaciones

- Correcciones en ramas locales prep/l07-correcciones (backend ccdad78, frontend 1562f30) sin merge, push ni despliegue.
- Datos sintéticos y servidores aislados; no es un piloto ni validación científica.
- Sin proveedor de IA real (NOT_RUN en la calidad del Orientador IA y del RAG; ingesta en E2E termina en ERROR por falta de embeddings).
- axe-core no sustituye la revisión manual con lector de pantalla.
- BUG-L06-001 no verificado detrás de un proxy ni en despliegue real.

## Conclusiones

- Los cinco defectos de L06 quedaron corregidos en las ramas locales: el paso equivalente de la campaña y su regresión específica pasaron.
- La campaña repetida en las mismas condiciones pasó de 77 a 82 PASS y de 5 a 0 FAIL; los 2 NOT_RUN (IA real) se mantienen.
- No aparecieron incidencias nuevas ni regresiones en los pasos que ya pasaban.
- El resultado es técnico: no valida el instrumento vocacional y el piloto sigue bloqueado.

## Acciones sugeridas para L07

1. Revisar e integrar prep/l07-correcciones (backend y frontend) con autorización; ejecutar la CI.
2. Verificar BUG-L06-001 detrás del proxy del despliegue y decidir TRUST_PROXY_HEADERS.
3. Añadir favicon (OBS-L07-01).
4. Ampliar el barrido de endpoints con una sesión de administrador y cuerpos válidos.
5. Probar la ingesta y el chat con un proveedor de IA autorizado (sin datos reales).
