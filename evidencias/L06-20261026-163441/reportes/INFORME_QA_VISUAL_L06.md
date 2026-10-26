# Informe QA visual L06 — L06-20261026-163441

> Campaña de **diagnóstico** con navegador visible y datos sintéticos. No corrige el producto ni valida científicamente el instrumento vocacional. El piloto con estudiantes sigue bloqueado.

## Resumen

- Periodo: 2026-10-26T21:35:04.193Z → 2026-10-26T21:38:19.768Z (03:16)
- Escenarios: 7 · Pasos: 84
- **PASS 78 · FAIL 4 · BLOCKED 0 · NOT_RUN 2**
- Frontend `af4e818` (prep/visual-qa-l06) · Backend `75a9e7a` · Playwright 1.63.0 · Node v24.22.1 · slowMo 400 ms · navegador visible

## Escenarios

| Escenario | Pasada | PASS | FAIL | BLOCKED | NOT_RUN | Duración | Vídeos |
|---|---|---|---|---|---|---|---|
| 01-publico Visitante sin sesión | principal | 7 | 1 | 0 | 0 | 00:22 | [visitante](../videos/01-publico-visitante.webm) |
| 02-estudiante Estudiante de 5.º de secundaria (sintético) | principal | 16 | 0 | 0 | 2 | 00:46 | [estudiante](../videos/02-estudiante-estudiante.webm) |
| 03-orientador Orientador con autorización del estudiante | principal | 13 | 0 | 0 | 0 | 00:16 | [orientador](../videos/03-orientador-orientador.webm), [estudiante](../videos/03-orientador-estudiante.webm) |
| 04-admin Administrador institucional | principal | 12 | 1 | 0 | 0 | 00:15 | [admin](../videos/04-admin-admin.webm) |
| 05-representante Estudiante menor con representante (modo institucional) | representante | 8 | 0 | 0 | 0 | 00:17 | [menor](../videos/05-representante-menor.webm), [admin](../videos/05-representante-admin.webm) |
| 06-seguridad Controles de acceso y sesión | principal | 10 | 0 | 0 | 0 | 00:15 | [anonimo](../videos/06-seguridad-anonimo.webm), [estudiante2](../videos/06-seguridad-estudiante2.webm) |
| 07-responsive-a11y Dispositivos y accesibilidad automática | principal | 12 | 2 | 0 | 0 | 00:38 | [movil](../videos/07-responsive-a11y-movil.webm), [tableta](../videos/07-responsive-a11y-tableta.webm), [escritorio](../videos/07-responsive-a11y-escritorio.webm) |

## Cobertura de funcionalidades

| Funcionalidad | Ruta | Pasos | Estado |
|---|---|---|---|
| Portada pública y navegación interna | `/` | 3 | PASS |
| Protección de rutas privadas (middleware) | `/dashboard sin sesión` | 1 | FAIL |
| Rutas de desarrollo cerradas en producción | `/test-supabase, /test-integration` | 1 | PASS |
| Aviso de términos y privacidad | `/sign-in` | 1 | PASS |
| Inicio de sesión y errores | `/sign-in` | 3 | PASS |
| Registro y validación | `/sign-up` | 5 | PASS |
| Onboarding de tres pasos | `/onboarding` | 2 | PASS |
| Panel del estudiante | `/dashboard` | 1 | PASS |
| Consentimiento informado | `/evaluacion` | 2 | PASS |
| Cuestionario de 40 ítems y autoguardado | `/evaluacion` | 4 | PASS |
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
| Base de conocimiento (ingesta) | `/admin/knowledge-base` | 1 | FAIL |
| Secciones de administración | `/admin/{metricas,feedback,faqs,configuracion,plantillas-email,representantes}` | 6 | PASS |
| Representante legal y verificación institucional | `/evaluacion, /admin/representantes` | 4 | PASS |
| Control de acceso por rol (UI y API) | `/admin, /orientador, /api/v1/admin` | 3 | PASS |
| Protección IDOR de resultados y reportes | `/api/v1/resultados, /api/v1/reportes` | 1 | PASS |
| CSRF y cookie HttpOnly | `/api/v1/auth` | 2 | PASS |
| Ciclo de sesión (cierre, revocación, cookie inválida) | `/auth/logout` | 3 | PASS |
| Escape de HTML en datos del usuario (XSS) | `/onboarding, /settings` | 3 | PASS |
| Diseño adaptable (móvil y tableta) | `390 px, 768 px` | 10 | FAIL |
| Navegación con teclado | `/sign-in` | 1 | PASS |
| Accesibilidad automática (axe-core) | `6 vistas` | 6 | FAIL |

## Cronología por escenario

### 01-publico — Visitante sin sesión (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | visitante | Abrir la portada | **PASS** | 12118 ms | Portada cargada: «¡Bienvenido a AmautaIA». Violaciones CSP en consola tras recargar: 2 (OBSERVACIÓN, p. ej. «Connecting to 'http://localhost:3300/sign-in' violates the following Content Security Policy directive: "connect-src 'self' https: http://127.0.0.1:8010". The a»). |
| 2 | 00:12 | visitante | Recorrer la portada hasta «Cómo funciona» | **PASS** | 2075 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:14 | visitante | CTA «Explorar carreras» sin sesión | **PASS** | 1298 ms | OBSERVACIÓN: el CTA público lleva a /sign-in (el catálogo exige sesión); destino conservado: no. |
| 4 | 00:16 | visitante | Ruta privada sin sesión | **FAIL** | 455 ms | No se cumplió la expectativa (ver error técnico). — Error: `host tras la redirección` |
| 5 | 00:17 | visitante | Rutas de prueba cerradas en producción | **PASS** | 433 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:17 | visitante | Aviso de términos sin enlace falso | **PASS** | 486 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:18 | visitante | Inicio de sesión con credenciales incorrectas | **PASS** | 1263 ms | Error mostrado: «Email o contraseña incorrectos». |
| 8 | 00:19 | visitante | Registro con contraseñas distintas | **PASS** | 2544 ms | Comportamiento conforme a lo esperado. |

### 02-estudiante — Estudiante de 5.º de secundaria (sintético) (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | estudiante | Registro por la interfaz | **PASS** | 2646 ms | Cuenta creada; cookie de sesión HttpOnly y SameSite=Lax. |
| 2 | 00:02 | estudiante | Onboarding de tres pasos | **PASS** | 5890 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:09 | estudiante | Panel del estudiante | **PASS** | 4 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:09 | estudiante | Consentimiento informado | **PASS** | 1326 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:10 | estudiante | Autoguardado del cuestionario | **PASS** | 12055 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:22 | estudiante | Completar y enviar el cuestionario | **PASS** | 8973 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:31 | estudiante | Resultados vocacionales | **PASS** | 2928 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:34 | estudiante | Descargar el reporte PDF | **PASS** | 422 ms | PDF descargado (82451 bytes, firma %PDF-), archivo sugerido «reporte-vocacional-e042c785-5233-4d92-a489-ef8d38bb0f85.pdf». |
| 9 | 00:35 | estudiante | Versión accesible (HTML) del reporte | **PASS** | 1423 ms | Reporte HTML «Reporte vocacional» con lang=es-PE y 2 tabla(s) semántica(s). |
| 10 | 00:36 | estudiante | Detalle de una carrera y opinión | **PASS** | 1680 ms | Comportamiento conforme a lo esperado. |
| 11 | 00:38 | estudiante | Ruta de crecimiento | **PASS** | 820 ms | Comportamiento conforme a lo esperado. |
| 12 | 00:39 | estudiante | Catálogo y búsqueda de carreras | **PASS** | 1580 ms | 12 carrera(s) tras filtrar; detalle abierto en /carreras/5fca94f0-78ce-4d49-9b1d-4f834ad4c699. |
| 13 | 00:40 | estudiante | Orientador IA sin proveedor configurado | **PASS** | 2641 ms | Sin proveedor de IA: se muestra «No se pudo completar el mensaje.» (error controlado, sin coste). |
| 14 | — | estudiante | Calidad de las respuestas del Orientador IA | **NOT_RUN** | 0 ms | Requiere proveedor de IA real (OPENAI_API_KEY vacío en E2E); la campaña no consume créditos de IA. |
| 15 | — | estudiante | Explorador de carreras con RAG real | **NOT_RUN** | 0 ms | Requiere embeddings y LLM reales; cubierto de forma determinista por tests/ai/test_rag_adversarial.py del backend. |
| 16 | 00:43 | estudiante | Preferencias de notificaciones | **PASS** | 708 ms | Vista /notificaciones/preferencias cargada sin respuestas 5xx; URL final /notificaciones/preferencias. |
| 17 | 00:44 | estudiante | Configuración de la cuenta | **PASS** | 693 ms | Vista /settings cargada sin respuestas 5xx; URL final /settings. |
| 18 | 00:45 | estudiante | Código de estudiante para orientadores | **PASS** | 452 ms | Comportamiento conforme a lo esperado. |

### 03-orientador — Orientador con autorización del estudiante (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | orientador | Alta y acceso del orientador | **PASS** | 2302 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | orientador | Lista vacía de estudiantes | **PASS** | 440 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:03 | orientador | Código con formato inválido | **PASS** | 831 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:03 | orientador | Solicitar acceso con el código real | **PASS** | 823 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:04 | orientador | Solicitud duplicada | **PASS** | 826 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:05 | orientador | Reporte cerrado sin aprobación | **PASS** | 11 ms | La API respondió 403 sin autorización del estudiante. |
| 7 | 00:05 | estudiante | El estudiante aprueba la solicitud | **PASS** | 3747 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:09 | orientador | Ver el reporte del estudiante | **PASS** | 886 ms | Comportamiento conforme a lo esperado. |
| 9 | 00:10 | orientador | Descargar el PDF del orientador | **PASS** | 418 ms | PDF descargado (82486 bytes, firma %PDF-), archivo sugerido «reporte_vocacional_Estudiante_QA_Visual.pdf». |
| 10 | 00:10 | orientador | Versión HTML para orientador | **PASS** | 1431 ms | Reporte HTML «Reporte para orientador» con lang=es-PE y 2 tabla(s) semántica(s). |
| 11 | 00:12 | orientador | Exportar analítica en CSV | **PASS** | 1721 ms | CSV descargado «reporte_orientacion_2026-10-26.csv» (214 bytes). |
| 12 | 00:14 | estudiante | El estudiante retira el acceso | **PASS** | 861 ms | Comportamiento conforme a lo esperado. |
| 13 | 00:15 | orientador | El orientador pierde el acceso | **PASS** | 456 ms | Comportamiento conforme a lo esperado. |

### 04-admin — Administrador institucional (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | admin | Alta y acceso del administrador | **PASS** | 2200 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:02 | admin | Panel de administración | **PASS** | 733 ms | Vista /admin cargada sin respuestas 5xx; URL final /admin. |
| 3 | 00:03 | admin | Registro de actividad | **PASS** | 428 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:03 | admin | Auditoría exploratoria (Fairness) | **PASS** | 1309 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:05 | admin | Resolver el caso HIL del estudiante | **PASS** | 2140 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:07 | admin | Catálogo de carreras: diálogo «Nueva carrera» | **PASS** | 2151 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:09 | admin | Base de conocimiento: subir material sintético | **FAIL** | 1735 ms | No se cumplió la expectativa (ver error técnico). — Error: `POST /api/v1/admin/materiales → sin respuesta legible (net::ERR_FAILED); mensaje visible: «Could not reach any API endpoint after 2 retries. Last error: Failed to fetch».` |
| 8 | 00:11 | admin | Sección Métricas | **PASS** | 588 ms | Vista /admin/metricas cargada sin respuestas 5xx; URL final /admin/metricas. |
| 9 | 00:11 | admin | Sección Opiniones | **PASS** | 583 ms | Vista /admin/feedback cargada sin respuestas 5xx; URL final /admin/feedback. |
| 10 | 00:12 | admin | Sección Preguntas frecuentes | **PASS** | 591 ms | Vista /admin/faqs cargada sin respuestas 5xx; URL final /admin/faqs. |
| 11 | 00:13 | admin | Sección Configuración | **PASS** | 595 ms | Vista /admin/configuracion cargada sin respuestas 5xx; URL final /admin/configuracion. |
| 12 | 00:13 | admin | Sección Plantillas de correo | **PASS** | 593 ms | Vista /admin/plantillas-email cargada sin respuestas 5xx; URL final /admin/plantillas-email. |
| 13 | 00:14 | admin | Sección Representantes | **PASS** | 588 ms | Vista /admin/representantes cargada sin respuestas 5xx; URL final /admin/representantes. |

### 05-representante — Estudiante menor con representante (modo institucional) (representante)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | menor | Registro y onboarding del menor | **PASS** | 8541 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:08 | menor | Consentimiento exige representante | **PASS** | 1303 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:10 | menor | Declarar al representante | **PASS** | 1662 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:12 | menor | El cuestionario sigue bloqueado | **PASS** | 445 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:12 | admin | Alta y acceso del administrador | **PASS** | 2147 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:14 | admin | Verificación requiere método | **PASS** | 445 ms | Comportamiento conforme a lo esperado. |
| 7 | 00:14 | admin | Registrar la verificación institucional | **PASS** | 840 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:16 | menor | El menor accede al cuestionario | **PASS** | 448 ms | Comportamiento conforme a lo esperado. |

### 06-seguridad — Controles de acceso y sesión (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | anonimo | API sin sesión | **PASS** | 517 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:01 | anonimo | Cookie de sesión inválida | **PASS** | 445 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:01 | estudiante2 | Registro con nombre que contiene HTML | **PASS** | 9229 ms | El nombre con HTML se trató como texto: no se creó <img> ni se ejecutó el manejador. |
| 4 | 00:10 | estudiante2 | Estudiante intenta entrar a áreas restringidas | **PASS** | 892 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:11 | estudiante2 | Estudiante llama a la API de administración | **PASS** | 8 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:11 | estudiante2 | IDOR sobre resultados de otro estudiante | **PASS** | 11 ms | Resultados ajenos → 404; reporte ajeno → 404. |
| 7 | 00:11 | estudiante2 | Petición con efectos sin token CSRF | **PASS** | 4 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:11 | estudiante2 | El token no es accesible desde JavaScript | **PASS** | 5 ms | Comportamiento conforme a lo esperado. |
| 9 | 00:11 | estudiante2 | Cierre de sesión desde el menú de cuenta | **PASS** | 1302 ms | Comportamiento conforme a lo esperado. |
| 10 | 00:13 | estudiante2 | Reutilizar la cookie tras cerrar sesión | **PASS** | 481 ms | Comportamiento conforme a lo esperado. |

### 07-responsive-a11y — Dispositivos y accesibilidad automática (principal)

| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |
|---|---|---|---|---|---|---|
| 1 | 00:00 | movil | Portada en móvil | **PASS** | 625 ms | Comportamiento conforme a lo esperado. |
| 2 | 00:01 | movil | Menú de navegación móvil | **PASS** | 1557 ms | Comportamiento conforme a lo esperado. |
| 3 | 00:02 | movil | Inicio de sesión en móvil | **PASS** | 2378 ms | Comportamiento conforme a lo esperado. |
| 4 | 00:05 | movil | Menú lateral móvil del estudiante | **PASS** | 1583 ms | Comportamiento conforme a lo esperado. |
| 5 | 00:06 | movil | Resultados en móvil | **PASS** | 848 ms | Comportamiento conforme a lo esperado. |
| 6 | 00:07 | tableta | Portada en tableta | **FAIL** | 8518 ms | No se cumplió la expectativa (ver error técnico). — Error: `desborde horizontal de 11px en /; elementos fuera del viewport: a.group.inline-flex.items-center.gap-1 (right=779px, «Administración»)` |
| 7 | 00:16 | tableta | Inicio de sesión en tableta | **PASS** | 549 ms | Comportamiento conforme a lo esperado. |
| 8 | 00:16 | escritorio | Navegación con teclado en /sign-in | **PASS** | 2158 ms | Orden de foco: AmautaIA → Correo electrónico → Contraseña → Ingresar a mi cuenta. |
| 9 | 00:18 | escritorio | axe-core: portada | **PASS** | 9345 ms | axe (WCAG 2.0–2.2 A/AA) en portada: 0 serias/críticas; menores: ninguna. |
| 10 | 00:28 | escritorio | axe-core: inicio de sesión | **PASS** | 1361 ms | axe (WCAG 2.0–2.2 A/AA) en inicio de sesión: 0 serias/críticas; menores: ninguna. |
| 11 | 00:29 | escritorio | axe-core: registro | **PASS** | 1361 ms | axe (WCAG 2.0–2.2 A/AA) en registro: 0 serias/críticas; menores: ninguna. |
| 12 | 00:31 | movil | axe-core (móvil): panel del estudiante | **FAIL** | 1518 ms | No se cumplió la expectativa (ver error técnico). — Error: `violaciones serias/críticas en panel del estudiante (móvil)` |
| 13 | 00:32 | movil | axe-core (móvil): catálogo de carreras | **PASS** | 1934 ms | axe (WCAG 2.0–2.2 A/AA) en catálogo de carreras (móvil): 0 serias/críticas; menores: ninguna. |
| 14 | 00:34 | movil | axe-core (móvil): orientadores | **PASS** | 1483 ms | axe (WCAG 2.0–2.2 A/AA) en orientadores (móvil): 0 serias/críticas; menores: ninguna. |

## Fichas de error

### BUG-L06-001 — La redirección del middleware cambia el host a localhost (127.0.0.1:3300 → localhost:3300)

- **Estado:** PENDIENTE DE REVISIÓN · **Severidad:** Media (potencialmente Alta en despliegue: no se ha verificado detrás del proxy real) · **Tipo:** Defecto del producto (frontend, middleware de Next.js)
- **Escenario / paso:** 01-publico / 4. Ruta privada sin sesión · **Vídeo:** videos/01-publico-visitante.webm en 00:16
- **Evidencia:** screenshots/01-publico/04-FALLO-ruta-privada-sin-sesion.png, logs/verificacion-host-redireccion.txt, logs/01-publico-visitante.jsonl, traces/01-publico-visitante.zip
- **Pasos para reproducir:** Sin sesión, abrir http://127.0.0.1:3300/dashboard (o `curl -sI http://127.0.0.1:3300/dashboard`).
- **Esperado:** 307 a http://127.0.0.1:3300/sign-in (middleware.ts/redirectTo declara conservar Host y X-Forwarded-Host).
- **Observado:** 307 a http://localhost:3300/sign-in, también con X-Forwarded-Host. En la portada, los prefetch RSC de rutas protegidas (/carreras, /evaluacion) siguen esa redirección y la CSP los bloquea: 2 errores de consola por carga («Connecting to 'http://localhost:3300/sign-in' violates ... connect-src»).
- **Causa probable (sin verificar en código salvo indicación):** No verificada. El Location que emite redirectTo no llega al cliente; hipótesis: Next.js 15.5 reescribe la URL de redirección del middleware con su origen interno. Se requiere prueba unitaria del middleware y revisión con el proxy del despliegue.
- **Recomendación:** Emitir una redirección relativa (Location: /sign-in) o construirla desde req.nextUrl.clone() y verificar con curl detrás del proxy; añadir prueba E2E que compruebe el host tras redirigir.

### BUG-L06-002 — Subir material a la base de conocimiento falla siempre: POST /api/v1/admin/materiales responde 500 (TypeError)

- **Estado:** PENDIENTE DE REVISIÓN · **Severidad:** Alta (la ingesta del corpus desde la interfaz de administración no funciona) · **Tipo:** Defecto del producto (backend) + mensaje de error inadecuado (frontend)
- **Escenario / paso:** 04-admin / 7. Base de conocimiento: subir material sintético · **Vídeo:** videos/04-admin-admin.webm en 00:09
- **Evidencia:** screenshots/04-admin/07-FALLO-base-de-conocimiento-subir-material-sintetico.png, logs/04-admin-admin.jsonl, logs/consola-principal.log, traces/04-admin-admin.zip
- **Pasos para reproducir:** Como admin, /admin/knowledge-base → título + archivo .txt sintético → «Subir material».
- **Esperado:** HTTP 2xx y el documento aparece en «Documentos cargados» (o un error comprensible en español).
- **Observado:** Backend: TypeError «KnowledgeBaseService.create_document() missing 1 required positional argument: 'file_bytes'» (app/routers/admin.py:98). La respuesta 500 sale sin cabeceras CORS y el navegador la bloquea (net::ERR_FAILED). La interfaz muestra «Could not reach any API endpoint after 2 retries. Last error: Failed to fetch»: en inglés, técnico e inexacto (lib/api.ts no reintenta POST). El recuadro del mensaje no tiene role=alert ni aria-live.
- **Causa probable (sin verificar en código salvo indicación):** Verificada en el código: admin.py llama a create_document sin file_bytes (tampoco llama a ensure_not_duplicate), a diferencia de app/routers/knowledge_base.py:66. Presente desde el commit inicial 1c69ba3; no es regresión de L05. Ninguna prueba cubre /admin/materiales.
- **Recomendación:** Pasar file_bytes (y comprobar duplicados) como en /kb; prueba de integración del endpoint; traducir y precisar el mensaje del cliente y anunciarlo con role=alert. No se corrigió en L06 (campaña solo de diagnóstico).

### BUG-L06-003 — Desbordamiento horizontal de 11 px en la portada a 768 px (pie de página)

- **Estado:** PENDIENTE DE REVISIÓN · **Severidad:** Baja · **Tipo:** Defecto visual responsive (frontend)
- **Escenario / paso:** 07-responsive-a11y / 6. Portada en tableta · **Vídeo:** videos/07-responsive-a11y-tableta.webm en 00:07
- **Evidencia:** screenshots/07-responsive-a11y/06-FALLO-portada-en-tableta.png, traces/07-responsive-a11y-tableta.zip
- **Pasos para reproducir:** Abrir / con viewport 768×1024 y desplazarse al pie.
- **Esperado:** scrollWidth ≤ ancho del viewport (sin desplazamiento horizontal).
- **Observado:** scrollWidth supera el viewport en 11 px; el elemento que sobresale es el enlace «Administración» (right = 779 px) de la columna «Más» del pie (components/layout/footer.tsx, cuadrícula sm:grid-cols-4). En la misma vista, la barra superior se ve apretada (el logotipo «AmautaIA» queda pegado a «Inicio»).
- **Causa probable (sin verificar en código salvo indicación):** Probable: cuatro columnas de enlaces con gap-8 dentro de md:grid-cols-[2fr_3fr] a 768 px. No verificada con DevTools.
- **Recomendación:** Revisar el punto de corte del pie y de la navegación entre 640 y 1024 px; añadir 768 px al barrido automático de desbordamiento.

### BUG-L06-004 — Contraste insuficiente (2,56:1) en las tareas completadas del panel del estudiante

- **Estado:** PENDIENTE DE REVISIÓN · **Severidad:** Media (WCAG 2.2 AA, criterio 1.4.3) · **Tipo:** Accesibilidad (frontend)
- **Escenario / paso:** 07-responsive-a11y / 12. axe-core (móvil): panel del estudiante · **Vídeo:** videos/07-responsive-a11y-movil.webm en 00:31
- **Evidencia:** screenshots/07-responsive-a11y/12-FALLO-axe-core-movil-panel-del-estudiante.png, traces/07-responsive-a11y-movil.zip
- **Pasos para reproducir:** Estudiante con evaluación completada → /dashboard a 390 px → axe-core (wcag2a/aa, 21a/aa, 22aa).
- **Esperado:** 0 violaciones serias o críticas.
- **Observado:** color-contrast (serious) en 2 nodos «.line-through»: #94a3b8 sobre #ffffff, 2,56:1 (mínimo 4,5:1). Origen: app/(dashboard)/dashboard/page.tsx:168 (text-slate-400 line-through en elementos completados).
- **Causa probable (sin verificar en código salvo indicación):** Verificada en el código: estilo text-slate-400 para ítems hechos. La auditoría PR-07 no cubrió el estado «con tareas completadas».
- **Recomendación:** Usar un tono con ≥ 4,5:1 (p. ej., slate-600) manteniendo el tachado y un indicador no cromático; incluir este estado en la auditoría axe.

## Observaciones

- **OBS-L06-01** Chat del Orientador IA sin clave de proveedor: el backend lanza ValueError no controlado (500 sin CORS) en app/services/ai/providers/openai_provider.py:52; la interfaz lo gestiona con «No se pudo completar el mensaje.». Conviene responder 503 controlado. Configuración de E2E, no de producción.
- **OBS-L06-02** El CTA «Explorar carreras» de la portada lleva a /sign-in porque /carreras exige sesión, y no conserva el destino para volver tras iniciar sesión. Decidir si el catálogo debe ser público o si el CTA debe indicarlo.
- **OBS-L06-03** El pie público enlaza a /admin y /orientador. Están protegidos (verificado en 06), pero son entradas innecesarias para visitantes.
- **OBS-L06-04** Los vídeos de las pestañas emergentes del reporte HTML (pasos 02-9 y 03-10) se grabaron aparte y se asignaron por hora de creación (metadata/videos-emergentes.json); el recorder ya los nombra automáticamente.

## Validación de evidencias

- Vídeos reproducibles: 14/14
- Trazas íntegras con acciones: 12/12
- Saneado: 19 valores secretos detectados, 11 archivos redactados, **0 apariciones restantes**.

## Limitaciones

- Campaña de diagnóstico con datos sintéticos sobre servidores aislados (8010/3300) y bases recreadas; no equivale a un piloto ni a una validación científica del instrumento ni de las recomendaciones.
- Sin proveedor de IA real: la calidad de respuesta del Orientador IA y del Explorador RAG quedó NOT_RUN (sin coste de créditos).
- axe-core detecta solo una parte de los criterios WCAG; no sustituye la revisión manual con lector de pantalla (docs/evidencias/GUION_ACCESIBILIDAD_MANUAL.md).
- La marca de vídeo es aproximada (±1 s): el vídeo empieza al crear el contexto y la primera imagen llega al abrir la página (desfase medido en metadata/escenarios.jsonl).
- Una sola ejecución por escenario (retries 0); no mide la intermitencia.
- No se verificó el comportamiento detrás del proxy del despliegue (BUG-L06-001) ni con datos o volumen reales.

## Conclusiones

- Los flujos centrales del estudiante (registro, consentimiento, cuestionario con autoguardado, resultados, PDF y HTML accesible), del orientador (solicitud, aprobación, reporte, exportación y revocación) y del representante legal funcionaron en esta ejecución.
- Los controles de seguridad observados (roles en interfaz y API, IDOR, CSRF, cookie HttpOnly, revocación al cerrar sesión y escape de HTML) se comportaron como se esperaba.
- Se registraron 4 defectos reproducibles del producto (BUG-L06-001 a 004); el más grave es la ingesta de material desde la administración, inoperante desde el commit inicial.
- Los resultados describen el comportamiento técnico observado; no constituyen validez del modelo vocacional y el piloto con estudiantes sigue bloqueado.

## Acciones sugeridas para L07

1. BUG-L06-002 (Alta): corregir POST /admin/materiales (pasar file_bytes y comprobar duplicados como /kb), añadir prueba de integración y mensaje de error en español con role=alert.
2. BUG-L06-001: reproducir con prueba unitaria del middleware y con el proxy del despliegue; usar redirección relativa y añadir la comprobación de host al E2E.
3. BUG-L06-004: corregir el contraste de los ítems completados e incluir ese estado en a11y.spec.ts.
4. BUG-L06-003: ajustar el pie y la barra de navegación a 768 px y añadir 768 px al barrido de desbordamiento.
5. OBS-L06-01: responder 503 controlado cuando falte la configuración del proveedor de IA.
6. Repetir esta campaña tras las correcciones (e2e/visual/run-visual.sh) y comparar resultados.json.
