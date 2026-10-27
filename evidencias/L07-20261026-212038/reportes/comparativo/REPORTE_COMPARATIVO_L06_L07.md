# Informe comparativo L06 → L07 (AmautaIA)

> Antes y después de corregir los cinco defectos de L06. Datos sintéticos; no es validación científica ni habilita el piloto.

## A. Resumen ejecutivo

| | L06 (antes) | L07 (después) |
|---|---|---|
| Ejecución | `L06-20261026-164147` | `L07-20261026-212038` |
| Periodo | 2026-10-26T21:42:07.530Z → 2026-10-26T21:45:19.464Z | 2026-10-27T02:21:00.521Z → 2026-10-27T02:26:01.028Z |
| Duración (escenarios) | 03:12 | 05:01 |
| Frontend | `af4e818` (prep/visual-qa-l06) | `1562f30` (prep/l07-correcciones) |
| Backend | `75a9e7a` | `ccdad78` |
| Campaña: pasos | 84 | 84 |
| Campaña: PASS / FAIL / BLOCKED / NOT_RUN | 77 / 5 / 0 / 2 | 82 / 0 / 0 / 2 |
| Regresiones específicas | — | 32 pasos: 32 / 0 / 0 / 0 |
| Defectos corregidos | — | 5 de 5 |
| Incidencias nuevas | — | 0 |

## B. Comparación por defecto

| Defecto | Severidad | L06 | L07 campaña | Regresión | Estado |
|---|---|---|---|---|---|
| BUG-L06-002 | Alta (la ingesta del corpus desde la interfaz de administración no funciona) | FAIL | PASS | R2-bug002: 6/6 PASS | **CORREGIDO** |
| BUG-L06-001 | Media (potencialmente Alta en despliegue: no se ha verificado detrás del proxy real) | FAIL | PASS | R1-bug001: 6/6 PASS | **CORREGIDO** |
| BUG-L06-003 | Baja | FAIL | PASS | R3-bug003: 11/11 PASS | **CORREGIDO** |
| BUG-L06-004 | Media (WCAG 2.2 AA, criterio 1.4.3) | FAIL | PASS | R4-bug004: 5/5 PASS | **CORREGIDO** |
| BUG-L06-005 | Media (WCAG 2.2 AA, criterio 1.4.3) | FAIL | PASS | R5-bug005: 4/4 PASS | **CORREGIDO** |

### BUG-L06-002 — Subir material a la base de conocimiento falla siempre: POST /api/v1/admin/materiales responde 500 (TypeError)

- **Problema original:** Backend: TypeError «KnowledgeBaseService.create_document() missing 1 required positional argument: 'file_bytes'» (app/routers/admin.py:98). La respuesta 500 sale sin cabeceras CORS y el navegador la bloquea (net::ERR_FAILED). La interfaz muestra «Could not reach any API endpoint after 2 retries. Last error: Failed to fetch»: en inglés, técnico e inexacto (lib/api.ts no reintenta POST). El recuadro del mensaje no tiene role=alert ni aria-live.
- **Causa (confirmada):** app/routers/admin.py llamaba a create_document() sin file_bytes (y sin comprobar duplicados), a diferencia de /kb/documentos: TypeError → 500. Además, Starlette atiende el manejador de Exception fuera de CORSMiddleware: el 500 salía sin cabeceras CORS ni de seguridad, el navegador lo bloqueaba y el cliente mostraba «Could not reach any API endpoint after 2 retries. Last error: Failed to fetch». El barrido de endpoints no lo detectaba porque solo prueba sin sesión y como estudiante.
- **Archivos modificados:** `backend/app/routers/admin.py`, `backend/app/routers/knowledge_base.py`, `backend/app/services/knowledge_base_service.py`, `backend/app/core/unhandled_errors.py`, `backend/main.py`, `backend/app/services/ai/rag_service.py`, `frontend/lib/api.ts`, `frontend/app/(admin)/admin/knowledge-base/page.tsx`
- **Corrección:** Ambos endpoints usan KnowledgeBaseService.create_from_upload (tipo, vacío, tamaño, duplicado, original). UnhandledErrorMiddleware por dentro de CORS: los 500 genéricos llevan CORS y cabeceras de seguridad sin detalles internos. Las tareas en segundo plano registran el fallo ya persistido en vez de relanzarlo. Frontend: error de conexión en español y exacto; mensajes de subida en regiones vivas (role=alert/status).
- **Pruebas específicas:** tests/integration/test_admin_materiales.py (8, PostgreSQL; antes de la corrección 3 de 7 fallaban con el TypeError); tests/test_http_hardening.py: 500 con CORS y nosniff (2; antes fallaban); frontend tests/api-retry.test.cjs: sin respuesta y 500 legible (2); regresión grabada R2 (subida, lista, estado, duplicado 409, tipo 422)
- **L06:** FAIL en «Base de conocimiento: subir material sintético» (04-admin), vídeo ../../../L06-20261026-164147/videos/04-admin-admin.webm en 00:09; captura ../../../L06-20261026-164147/screenshots/04-admin/07-FALLO-base-de-conocimiento-subir-material-sintetico.png
- **L07 (campaña):** PASS, vídeo ../../videos/04-admin-admin.webm en 00:09; captura ../../screenshots/04-admin/07-base-de-conocimiento-subir-material-sintetico.png
- **L07 (regresión R2-bug002):** 6 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_RUN; vídeo ../../videos/R2-bug002-admin.webm
- **Estado:** **CORREGIDO**
- **Límite:** En E2E no hay proveedor de embeddings: el documento se guarda y queda en ERROR con «No hay servicio de embeddings disponible…». El procesamiento completo (chunks y embeddings) se verifica con vectores deterministas en la prueba de integración, no con un proveedor real.

### BUG-L06-001 — La redirección del middleware cambia el host a localhost (127.0.0.1:3300 → localhost:3300)

- **Problema original:** 307 a http://localhost:3300/sign-in, también con X-Forwarded-Host. En la portada, los prefetch RSC de rutas protegidas (/carreras, /evaluacion) siguen esa redirección y la CSP los bloquea: 2 errores de consola por carga («Connecting to 'http://localhost:3300/sign-in' violates ... connect-src»).
- **Causa (confirmada):** Next.js 15.5 (server/web/next-url.js) normaliza a «localhost» los hosts de bucle local (127.x, [::1]); el adaptador de middleware reconstruye el Location con NextURL y, al ver el mismo host normalizado, lo reescribe a http://localhost:3300/sign-in. Nuestro middleware construía bien el destino. Hallazgo adicional: redirectTo aceptaba X-Forwarded-Host de cualquier cliente (Location: http://atacante.example/sign-in).
- **Archivos modificados:** `frontend/next.config.mjs`, `frontend/lib/redirect-origin.ts`, `frontend/middleware.ts`, `frontend/.env.example`
- **Corrección:** skipMiddlewareUrlNormalize: true (opción documentada; la app es App Router y no usa /_next/data). Host de la cabecera Host validado; X-Forwarded-Host/Proto solo con TRUST_PROXY_HEADERS=true (proxy de confianza). Resultado: Location relativo /sign-in en el mismo origen.
- **Pruebas específicas:** frontend tests/redirect-origin.test.cjs (4); e2e/visual/verificar-redireccion.sh: build de producción + curl, antes y después; regresión grabada R1 (host, CSP, cabeceras, destino conservado, open redirect)
- **L06:** FAIL en «Ruta privada sin sesión» (01-publico), vídeo ../../../L06-20261026-164147/videos/01-publico-visitante.webm en 00:15; captura ../../../L06-20261026-164147/screenshots/01-publico/04-FALLO-ruta-privada-sin-sesion.png
- **L07 (campaña):** PASS, vídeo ../../videos/01-publico-visitante.webm en 00:07; captura ../../screenshots/01-publico/04-ruta-privada-sin-sesion.png
- **L07 (regresión R1-bug001):** 6 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_RUN; vídeo ../../videos/R1-bug001-visitante.webm
- **Estado:** **CORREGIDO**
- **Límite:** Comprobado en local (127.0.0.1 y localhost) y simulando un proxy con cabeceras; no hay un proxy ni un entorno de despliegue reales en los que verificarlo.

### BUG-L06-003 — Desbordamiento horizontal de 11 px en la portada a 768 px (pie de página)

- **Problema original:** scrollWidth supera el viewport en 11 px; el elemento que sobresale es el enlace «Administración» (right = 779 px) de la columna «Más» del pie (components/layout/footer.tsx, cuadrícula sm:grid-cols-4). En la misma vista, la barra superior se ve apretada (el logotipo «AmautaIA» queda pegado a «Inicio»).
- **Causa (confirmada):** Entre 768 y 1023 px el pie repartía cuatro columnas de enlaces en 3/5 del ancho (~77 px a 768): «Administración» con su icono sobresalía 11 px (3 px a 820, dato nuevo de L07). La barra pública mostraba el menú de escritorio desde 768 px y partía los enlaces en dos líneas.
- **Archivos modificados:** `frontend/components/layout/footer.tsx`, `frontend/components/layout/navbar.tsx`
- **Corrección:** Pie: 2 columnas en md y 3 desde lg (tras OBS-L06-03, sin la sección «Más»). Barra pública: menú de escritorio desde lg y menú compacto por debajo. Sin ocultar overflow.
- **Pruebas específicas:** e2e/visual/medir-desborde.cjs: 9 anchos × 3 vistas (antes 25/27, después 27/27); regresión grabada R3 (9 anchos de la portada y acceso a 768 px)
- **L06:** FAIL en «Portada en tableta» (07-responsive-a11y), vídeo ../../../L06-20261026-164147/videos/07-responsive-a11y-tableta.webm en 00:07; captura ../../../L06-20261026-164147/screenshots/07-responsive-a11y/06-FALLO-portada-en-tableta.png
- **L07 (campaña):** PASS, vídeo ../../videos/07-responsive-a11y-tableta.webm en 00:07; captura ../../screenshots/07-responsive-a11y/06-portada-en-tableta.png
- **L07 (regresión R3-bug003):** 11 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_RUN; vídeo ../../videos/R3-bug003-visitante.webm
- **Estado:** **CORREGIDO**

### BUG-L06-004 — Contraste insuficiente (2,56:1) en las tareas completadas del panel del estudiante

- **Problema original:** color-contrast (serious) en 2 nodos «.line-through»: #94a3b8 sobre #ffffff, 2,56:1 (mínimo 4,5:1). Origen: app/(dashboard)/dashboard/page.tsx:168 (text-slate-400 line-through en elementos completados).
- **Causa (confirmada):** app/(dashboard)/dashboard/page.tsx usaba text-slate-400 (#94a3b8, 2,56:1 sobre blanco) para las tareas completadas; la auditoría PR-07 solo cubría un panel sin tareas completadas.
- **Archivos modificados:** `frontend/app/(dashboard)/dashboard/page.tsx`
- **Corrección:** text-slate-600 (7,58:1) conservando tachado y marca (no cromáticos); estado «Hecho/Pendiente» para lectores de pantalla y círculo decorativo con aria-hidden.
- **Pruebas específicas:** regresión grabada R4: estudiante con cuestionario completado; color calculado y axe a 390 y 1366 px
- **L06:** FAIL en «axe-core (móvil): panel del estudiante» (07-responsive-a11y), vídeo ../../../L06-20261026-164147/videos/07-responsive-a11y-movil.webm en 00:31; captura ../../../L06-20261026-164147/screenshots/07-responsive-a11y/12-FALLO-axe-core-movil-panel-del-estudiante.png
- **L07 (campaña):** PASS, vídeo ../../videos/07-responsive-a11y-movil.webm en 00:16; captura ../../screenshots/07-responsive-a11y/12-axe-core-movil-panel-del-estudiante.png
- **L07 (regresión R4-bug004):** 5 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_RUN; vídeo ../../videos/R4-bug004-estudiante.webm
- **Estado:** **CORREGIDO**

### BUG-L06-005 — Contraste insuficiente (3,04:1) en el antetítulo «Capacidades de la plataforma» de la portada

- **Problema original:** color-contrast (serious) en «.tracking-[0.2em]»: #047857 sobre #081f35, 3,04:1 (texto de 12 px en negrita; mínimo 4,5:1). Origen: app/page.tsx:193 (text-emerald-700 sobre la sección bg-[#081f35]). Detectado en 1 de 4 ejecuciones de la campaña.
- **Causa (confirmada):** app/page.tsx: text-emerald-700 sobre #081f35 (3,04:1). El bloque usa whileInView (opacidad 0 hasta entrar en pantalla): sin desplazarse, axe lo omitía, por eso se detectó en 1 de 4 ejecuciones de L06 y no en PR-07.
- **Archivos modificados:** `frontend/app/page.tsx`
- **Corrección:** text-emerald-400 (8,69:1), el tono que ya usa la portada. Se conserva la animación.
- **Pruebas específicas:** axe con desplazamiento completo y prefers-reduced-motion, escritorio y móvil: 0 violaciones; prueba de mutación con el color antiguo: detectado en 4/4; regresión grabada R5 (4 combinaciones)
- **L06:** FAIL en «axe-core: portada» (07-responsive-a11y), vídeo ../../../L06-20261026-164147/videos/07-responsive-a11y-escritorio.webm en 00:18; captura ../../../L06-20261026-164147/screenshots/07-responsive-a11y/09-FALLO-axe-core-portada.png
- **L07 (campaña):** PASS, vídeo ../../videos/07-responsive-a11y-escritorio.webm en 00:10; captura ../../screenshots/07-responsive-a11y/09-axe-core-portada.png
- **L07 (regresión R5-bug005):** 4 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_RUN; vídeo ../../videos/R5-bug005-escritorio.webm
- **Estado:** **CORREGIDO**

## C. Tabla cronológica (L07)

| Pasada | Escenario | Rol | Vídeo | Acción | Esperado | Obtenido | Estado | L06 |
|---|---|---|---|---|---|---|---|---|
| principal | 01-publico | anónimo | 00:00 | Abrir la portada: goto / | La portada carga con un título h1 y sin errores JavaScript | Portada cargada: «¡Bienvenido a AmautaIA». Violaciones CSP en consola tras recargar: 0. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:04 | Recorrer la portada hasta «Cómo funciona»: clic en el enlace interno #how-it-works y desplazamiento | La página se desplaza a la sección sin recargar | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:06 | CTA «Explorar carreras» sin sesión: clic en el enlace hacia /carreras desde la portada | Se muestra el catálogo o se pide iniciar sesión conservando el destino | OBSERVACIÓN: el CTA público lleva a /sign-in (el catálogo exige sesión); destino conservado: ?next=%2Fcarreras. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:07 | Ruta privada sin sesión: goto /dashboard | Redirige a /sign-in conservando el host 127.0.0.1:3300 (el middleware declara que conserva el host) | Comportamiento conforme a lo esperado. | **PASS** | FAIL |
| principal | 01-publico | anónimo | 00:08 | Rutas de prueba cerradas en producción: GET /test-supabase y /test-integration | Ambas responden 404 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:08 | Aviso de términos sin enlace falso: revisar el pie del formulario de inicio de sesión | Se informa que términos y privacidad están pendientes de revisión, sin enlace ficticio | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:09 | Inicio de sesión con credenciales incorrectas: enviar correo inexistente | Mensaje de error comprensible; sin sesión | Error mostrado: «Email o contraseña incorrectos». | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:10 | Registro con contraseñas distintas: rellenar /sign-up con confirmación distinta | Se muestra el error de validación y no se crea la cuenta | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:00 | Registro por la interfaz: completar /sign-up | Cuenta creada, cookie HttpOnly y paso a /onboarding | Cuenta creada; cookie de sesión HttpOnly y SameSite=Lax. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:02 | Onboarding de tres pasos: nombre, edad 16, grado 5.º, colegio, intereses y carrera | Llega a /dashboard | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:08 | Panel del estudiante: observar /dashboard | Panel con encabezado y accesos | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:08 | Consentimiento informado: abrir /evaluacion, marcar lectura y aceptar | Borrador rotulado; botón habilitado solo tras marcar; aparecen 40 preguntas | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:10 | Autoguardado del cuestionario: responder 20 preguntas, esperar y recargar | Tras recargar se conserva «Progreso: 20 de 40» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:22 | Completar y enviar el cuestionario: responder 21–40 y enviar | Redirige a /resultados?evaluation_id=… | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:31 | Resultados vocacionales: observar la vista de resultados | Título, aviso de alcance y 10 carreras con «Ver detalle» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:34 | Descargar el reporte PDF: clic en «Descargar reporte PDF» | Se descarga un PDF válido | PDF descargado (82450 bytes, firma %PDF-), archivo sugerido «reporte-vocacional-e739c1fa-ba0c-4f01-a842-ac37c6c7326a.pdf». | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:34 | Versión accesible (HTML) del reporte: abrir el enlace HTML | Nueva pestaña con h1, lang=es-PE y tablas | Reporte HTML «Reporte vocacional» con lang=es-PE y 2 tabla(s) semántica(s). | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:36 | Detalle de una carrera y opinión: «Ver detalle» → «Poco pertinente» + comentario | Se explica «Por qué aparece» y se registra la opinión | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:37 | Ruta de crecimiento: «Ver ruta» desde resultados | Abre /mi-ruta con la ruta personalizada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:38 | Catálogo y búsqueda de carreras: buscar «Ingeniería» en /carreras y abrir la primera | Filtra resultados y abre el detalle /carreras/{id} | 12 carrera(s) tras filtrar; detalle abierto en /carreras/3dff8129-0a86-43ac-bb2e-4a6d7b8eee8f. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:40 | Orientador IA sin proveedor configurado: enviar un mensaje en /orientador-ia | La interfaz responde o informa un error controlado; no se cuelga ni muestra trazas técnicas | Sin proveedor de IA: se muestra «No se pudo completar el mensaje. El servicio de IA no está disponible temporalmente.» (error controlado, sin coste). | **PASS** | PASS |
| principal | 02-estudiante | estudiante | — | Calidad de las respuestas del Orientador IA: conversación real con LLM | Respuestas pertinentes y seguras | Requiere proveedor de IA real (OPENAI_API_KEY vacío en E2E); la campaña no consume créditos de IA. | **NOT_RUN** | NOT_RUN |
| principal | 02-estudiante | estudiante | — | Explorador de carreras con RAG real: pregunta con citas en /explorar-carreras | Respuesta citada o abstención | Requiere embeddings y LLM reales; cubierto de forma determinista por tests/ai/test_rag_adversarial.py del backend. | **NOT_RUN** | NOT_RUN |
| principal | 02-estudiante | estudiante | 00:42 | Preferencias de notificaciones: abrir /notificaciones/preferencias | La vista carga sin errores 5xx | Vista /notificaciones/preferencias cargada sin respuestas 5xx; URL final /notificaciones/preferencias. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:43 | Configuración de la cuenta: abrir /settings | La vista de perfil carga sin errores 5xx | Vista /settings cargada sin respuestas 5xx; URL final /settings. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:44 | Código de estudiante para orientadores: abrir /orientadores | Se muestra el código UUID y ninguna solicitud | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:00 | Alta y acceso del orientador: alta sintética con rol counselor e inicio de sesión | Entra a su área | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:02 | Lista vacía de estudiantes: abrir /orientador/estudiantes | Mensaje de lista vacía | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:02 | Código con formato inválido: solicitar con «codigo-invalido» | Error de validación | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:03 | Solicitar acceso con el código real: solicitar con el código del estudiante | «Solicitud enviada» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:04 | Solicitud duplicada: repetir la solicitud | Aviso de solicitud pendiente | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:05 | Reporte cerrado sin aprobación: GET /orientador/estudiantes/{código}/reporte | HTTP 403 | La API respondió 403 sin autorización del estudiante. | **PASS** | PASS |
| principal | 03-orientador | estudiante | 00:05 | El estudiante aprueba la solicitud: iniciar sesión y aprobar en /orientadores | Estado «Con acceso a tus resultados» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:08 | Ver el reporte del estudiante: «Ver Reporte» en /orientador/estudiantes | Diálogo con autorización activa y carreras recomendadas | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:09 | Descargar el PDF del orientador: «Descargar Reporte PDF» en el diálogo | PDF válido | PDF descargado (82484 bytes, firma %PDF-), archivo sugerido «reporte_vocacional_Estudiante_QA_Visual.pdf». | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:09 | Versión HTML para orientador: abrir el enlace HTML del diálogo | Reporte HTML semántico | Reporte HTML «Reporte para orientador» con lang=es-PE y 2 tabla(s) semántica(s). | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:11 | Exportar analítica en CSV: panel /orientador → Exportar → CSV | Descarga y aviso de éxito | CSV descargado «reporte_orientacion_2026-10-27.csv» (214 bytes). | **PASS** | PASS |
| principal | 03-orientador | estudiante | 00:12 | El estudiante retira el acceso: «Retirar acceso» en /orientadores | «Acceso retirado» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:13 | El orientador pierde el acceso: recargar la lista y pedir reporte JSON y HTML | Lista vacía; 403 en ambos formatos | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:00 | Alta y acceso del administrador: alta sintética con rol admin e inicio de sesión | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:02 | Panel de administración: abrir /admin | Panel con métricas sin errores 5xx | Vista /admin cargada sin respuestas 5xx; URL final /admin. | **PASS** | PASS |
| principal | 04-admin | admin | 00:03 | Registro de actividad: abrir /admin/actividad | La API de logs responde 200 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:03 | Auditoría exploratoria (Fairness): pestaña Fairness → «Ejecutar auditoría» | «Auditoría completada» con el método top1-category-distribution-v1 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:04 | Resolver el caso HIL del estudiante: pestaña «Casos HIL» → Resolver → Ajustar + notas | El caso desaparece de la cola | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:07 | Catálogo de carreras: diálogo «Nueva carrera»: abrir el diálogo y cerrarlo con Escape | Diálogo con campos etiquetados; Escape lo cierra sin crear nada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:09 | Base de conocimiento: subir material sintético: formulario «Subir material» con un .txt sintético | El material se acepta (HTTP 2xx) y aparece en «Documentos cargados» | POST /api/v1/admin/materiales → HTTP 201; mensaje visible: «✓ "Material sintético QA mvq29zhs" subido. Procesando en segundo plano…». | **PASS** | FAIL |
| principal | 04-admin | admin | 00:11 | Sección Métricas: abrir /admin/metricas | La vista carga sin errores 5xx | Vista /admin/metricas cargada sin respuestas 5xx; URL final /admin/metricas. | **PASS** | PASS |
| principal | 04-admin | admin | 00:11 | Sección Opiniones: abrir /admin/feedback | La vista carga sin errores 5xx | Vista /admin/feedback cargada sin respuestas 5xx; URL final /admin/feedback. | **PASS** | PASS |
| principal | 04-admin | admin | 00:12 | Sección Preguntas frecuentes: abrir /admin/faqs | La vista carga sin errores 5xx | Vista /admin/faqs cargada sin respuestas 5xx; URL final /admin/faqs. | **PASS** | PASS |
| principal | 04-admin | admin | 00:12 | Sección Configuración: abrir /admin/configuracion | La vista carga sin errores 5xx | Vista /admin/configuracion cargada sin respuestas 5xx; URL final /admin/configuracion. | **PASS** | PASS |
| principal | 04-admin | admin | 00:13 | Sección Plantillas de correo: abrir /admin/plantillas-email | La vista carga sin errores 5xx | Vista /admin/plantillas-email cargada sin respuestas 5xx; URL final /admin/plantillas-email. | **PASS** | PASS |
| principal | 04-admin | admin | 00:14 | Sección Representantes: abrir /admin/representantes | La vista carga sin errores 5xx | Vista /admin/representantes cargada sin respuestas 5xx; URL final /admin/representantes. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:00 | Registro y onboarding del menor: registro por interfaz y onboarding con edad 15 | Llega a /dashboard | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:09 | Consentimiento exige representante: aceptar consentimiento en /evaluacion | Aparece «Autorización de tu representante legal» rotulada como borrador | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:10 | Declarar al representante: nombre, relación tutor_legal, contacto sintético | Estado pendiente de verificación institucional | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:12 | El cuestionario sigue bloqueado: recargar /evaluacion | Sin preguntas visibles | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | admin | 00:12 | Alta y acceso del administrador: alta sintética con rol admin | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | admin | 00:14 | Verificación requiere método: abrir /admin/representantes | El representante aparece y el botón está deshabilitado sin método | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | admin | 00:14 | Registrar la verificación institucional: indicar método sintético y registrar | El caso sale de la lista | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:16 | El menor accede al cuestionario: volver a /evaluacion | Se muestran las 40 preguntas | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | anónimo | 00:00 | API sin sesión: GET /auth/me sin cookie | HTTP 401 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | anónimo | 00:00 | Cookie de sesión inválida: cookie amauta_session falsa → /dashboard | Vuelve a /sign-in y la cookie se elimina | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:01 | Registro con nombre que contiene HTML: registrar y completar onboarding con un nombre con <img onerror> | El texto se muestra literal; no se ejecuta script | El nombre con HTML se trató como texto: no se creó <img> ni se ejecutó el manejador. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:10 | Estudiante intenta entrar a áreas restringidas: goto /admin y /orientador/estudiantes | Redirige a /dashboard en ambos casos | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | Estudiante llama a la API de administración: GET /admin/actividad/logs | HTTP 403 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | IDOR sobre resultados de otro estudiante: GET /resultados/{id ajeno} y /reportes/vocacional/{id ajeno} | HTTP 403 o 404 sin datos | Resultados ajenos → 404; reporte ajeno → 404. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | Petición con efectos sin token CSRF: POST /auth/consent con cookie y sin X-CSRF-Token | HTTP 403 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | El token no es accesible desde JavaScript: inspeccionar document.cookie y almacenamiento | Cookie HttpOnly ausente de document.cookie, localStorage y sessionStorage | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | Cierre de sesión desde el menú de cuenta: Menú de cuenta → «Cerrar sesión» | Vuelve a /sign-in y la cookie desaparece | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:13 | Reutilizar la cookie tras cerrar sesión: GET /auth/me con la cookie anterior | HTTP 401: la sesión quedó revocada en el servidor | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:00 | Portada en móvil: abrir / a 390 px | Sin desplazamiento horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:01 | Menú de navegación móvil: abrir «Menú de navegación» y cerrar con Escape | El menú se abre y Escape lo cierra | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:02 | Inicio de sesión en móvil: iniciar sesión con el estudiante del escenario 02 | Entra al panel sin desborde | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:05 | Menú lateral móvil del estudiante: «Abrir menú» → «Cerrar menú» | El panel lateral se abre y se cierra | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:06 | Resultados en móvil: abrir /resultados | Resultados legibles sin desborde horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:07 | Portada en tableta: abrir / a 768 px | Sin desplazamiento horizontal | Comportamiento conforme a lo esperado. | **PASS** | FAIL |
| principal | 07-responsive-a11y | anónimo | 00:08 | Inicio de sesión en tableta: abrir /sign-in a 768 px | Sin desplazamiento horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:08 | Navegación con teclado en /sign-in: Tab desde el inicio del documento | El foco recorre correo → contraseña → botón en orden y es visible | Orden de foco: AmautaIA → Correo electrónico → Contraseña → Ingresar a mi cuenta. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:10 | axe-core: portada: axe sobre / | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en portada: 0 serias/críticas; menores: ninguna. | **PASS** | FAIL |
| principal | 07-responsive-a11y | anónimo | 00:13 | axe-core: inicio de sesión: axe sobre /sign-in | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en inicio de sesión: 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:14 | axe-core: registro: axe sobre /sign-up | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en registro: 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:16 | axe-core (móvil): panel del estudiante: axe sobre /dashboard a 390 px | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en panel del estudiante (móvil): 0 serias/críticas; menores: ninguna. | **PASS** | FAIL |
| principal | 07-responsive-a11y | estudiante | 00:17 | axe-core (móvil): catálogo de carreras: axe sobre /carreras a 390 px | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en catálogo de carreras (móvil): 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:20 | axe-core (móvil): orientadores: axe sobre /orientadores a 390 px | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en orientadores (móvil): 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| regresiones | R1-bug001 | anónimo | 00:00 | Ruta privada sin sesión por 127.0.0.1: goto /dashboard | Redirige a 127.0.0.1:3300/sign-in (no a localhost) con next=/dashboard | URL final 127.0.0.1:3300/sign-in?next=%2Fdashboard. | **PASS** | — |
| regresiones | R1-bug001 | anónimo | 00:00 | Portada sin violaciones CSP: goto / y recargar (precargas de rutas protegidas) | 0 mensajes de CSP en consola | 0 violaciones de CSP en consola tras cargar y recargar la portada (L06: 2). | **PASS** | — |
| regresiones | R1-bug001 | anónimo | 00:04 | Cabeceras de redirección: GET /dashboard sin seguir redirecciones (normal y con X-Forwarded-Host arbitrario) | Location en el mismo origen; X-Forwarded-Host de un cliente ignorado | Location normal «/sign-in?next=%2Fdashboard»; con X-Forwarded-Host forjado «/sign-in?next=%2Fdashboard». | **PASS** | — |
| regresiones | R1-bug001 | anónimo | 00:04 | Estudiante con perfil completo: registro e onboarding; después se borran las cookies | Cuenta lista y sin sesión en el navegador | Comportamiento conforme a lo esperado. | **PASS** | — |
| regresiones | R1-bug001 | anónimo | 00:13 | Volver al destino tras iniciar sesión: sin sesión abre /carreras → inicia sesión | Vuelve a /carreras en 127.0.0.1:3300 | Tras iniciar sesión: 127.0.0.1:3300/carreras (L06: el destino no se conservaba). | **PASS** | — |
| regresiones | R1-bug001 | anónimo | 00:15 | Destino externo rechazado: abrir /sign-in?next=//atacante.example e iniciar sesión | Queda en la aplicación (sin open redirect) | Destino final /dashboard en http://127.0.0.1:3300. | **PASS** | — |
| regresiones | R2-bug002 | admin | 00:00 | Alta y acceso del administrador: alta sintética con rol admin | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | — |
| regresiones | R2-bug002 | admin | 00:02 | Subir un .txt sintético: formulario «Subir material» | HTTP 201 y aviso de éxito anunciado (role=status) | POST /admin/materiales → 201; aviso: «✓ "Material sintético R2 mvq26x4b" subido. Procesando en segundo plano…». | **PASS** | — |
| regresiones | R2-bug002 | admin | 00:04 | El documento aparece en la base de conocimiento: «Actualizar» y buscar el título | El título figura en «Documentos cargados» | Comportamiento conforme a lo esperado. | **PASS** | — |
| regresiones | R2-bug002 | admin | 00:04 | Estado de procesamiento sin proveedor de IA: consultar el documento (GET /kb/documentos) | Guardado; procesamiento en ERROR con motivo claro y reprocesable (entorno sin embeddings) | status=error; error_message «No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.». El éxito con embeddings se prueba en tests/integration/test_admin_materiales.py. | **PASS** | — |
| regresiones | R2-bug002 | admin | 00:04 | Archivo duplicado: subir el mismo contenido con otro título | HTTP 409 y mensaje preciso en español anunciado (role=alert) | POST → 409; alerta: «Ya existe un documento con el mismo contenido.». | **PASS** | — |
| regresiones | R2-bug002 | admin | 00:06 | Tipo no admitido: subir un .exe sintético | HTTP 422 con mensaje en español anunciado (role=alert) | Mensaje: «Tipo de archivo no soportado: application/x-msdownload. Permitidos: PDF, TXT, MD». | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:00 | Portada a 320 px: viewport 320x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 320 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:03 | Portada a 360 px: viewport 360x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 360 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:07 | Portada a 390 px: viewport 390x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 390 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:11 | Portada a 640 px: viewport 640x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 640 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:14 | Portada a 768 px: viewport 768x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 768 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:18 | Portada a 820 px: viewport 820x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 820 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:21 | Portada a 1024 px: viewport 1024x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 1024 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:24 | Portada a 1280 px: viewport 1280x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 1280 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:28 | Portada a 1366 px: viewport 1366x1024, recorrer / hasta el pie | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 1366 px (L06: 11 px a 768). | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:31 | /sign-in a 768 px: viewport 768x1024, /sign-in | Sin desborde horizontal | Comportamiento conforme a lo esperado. | **PASS** | — |
| regresiones | R3-bug003 | anónimo | 00:31 | /sign-up a 768 px: viewport 768x1024, /sign-up | Sin desborde horizontal | Comportamiento conforme a lo esperado. | **PASS** | — |
| regresiones | R4-bug004 | estudiante | 00:00 | Registro y onboarding: registro por interfaz, onboarding 5.º | Llega a /dashboard | Comportamiento conforme a lo esperado. | **PASS** | — |
| regresiones | R4-bug004 | estudiante | 00:08 | Completar el cuestionario: consentimiento y 40 respuestas | Resultados disponibles | Comportamiento conforme a lo esperado. | **PASS** | — |
| regresiones | R4-bug004 | estudiante | 00:27 | Tarea completada en el panel: abrir /dashboard | «Completar test vocacional» tachada, anunciada como «Hecho» y con contraste ≥ 4,5:1 | Color calculado rgb(71, 85, 105) (slate-600 ≈ 7,58:1 sobre blanco; L06: slate-400, 2,56:1). | **PASS** | — |
| regresiones | R4-bug004 | estudiante | 00:28 | axe-core: panel con tareas completadas (móvil 390 px): axe sobre /dashboard a 390 px | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (móvil 390 px): 0 serias/críticas; menores: ninguna. | **PASS** | — |
| regresiones | R4-bug004 | estudiante | 00:31 | axe-core: panel con tareas completadas (escritorio 1366 px): axe sobre /dashboard a 1366 px | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (escritorio 1366 px): 0 serias/críticas; menores: ninguna. | **PASS** | — |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (escritorio): recorrer / con desplazamiento y ejecutar axe | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | — |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (escritorio-reducido): recorrer / con desplazamiento y ejecutar axe | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | — |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (movil): recorrer / con desplazamiento y ejecutar axe | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (movil): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | — |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (movil-reducido): recorrer / con desplazamiento y ejecutar axe | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (movil-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | — |

### Cambios de estado entre campañas

- 01-publico · Ruta privada sin sesión: FAIL → **PASS**
- 04-admin · Base de conocimiento: subir material sintético: FAIL → **PASS**
- 07-responsive-a11y · Portada en tableta: FAIL → **PASS**
- 07-responsive-a11y · axe-core: portada: FAIL → **PASS**
- 07-responsive-a11y · axe-core (móvil): panel del estudiante: FAIL → **PASS**

## D. Incidencias nuevas

No se registraron incidencias BUG-L07.

## E. Conclusiones

**Defectos solucionados:**

- BUG-L06-001 (redirección en el mismo origen; además, X-Forwarded-Host solo con proxy de confianza)
- BUG-L06-002 (subida de material 201, duplicado 409, tipo 422; 500 con CORS y mensajes en español anunciados)
- BUG-L06-003 (sin desborde en 9 anchos)
- BUG-L06-004 (7,58:1)
- BUG-L06-005 (8,69:1, con animación)

**Defectos pendientes:**

- Verificar BUG-L06-001 detrás de un proxy y en el despliegue real.
- Ingesta con un proveedor de embeddings real (en E2E el documento queda en ERROR por falta de proveedor).
- Calidad del Orientador IA y del Explorador RAG (NOT_RUN, requiere proveedor autorizado).

**Regresiones:**

- Ninguna: ningún paso que pasaba en L06 falla en L07 y las suites E2E previas siguen verdes (roles 9/9, guardian 2/2, 36 vistas, 198/198).

**Observaciones de L06:**

- OBS-L06-01: get_provider convierte la falta de credenciales en 503 «El servicio de IA no está disponible temporalmente.» (antes ValueError → 500); el chat muestra ese motivo; la subida de material ya no depende del proveedor (backend ccdad78, frontend 00b3f61; tests/integration/test_chat_without_provider.py).
- OBS-L06-02: el middleware añade ?next=<ruta> y el inicio de sesión vuelve solo a rutas internas (lib/safe-redirect; tests/safe-redirect.test.cjs; R1 pasos 5–6). El onboarding pendiente tiene prioridad.
- OBS-L06-03: el pie público ya no enlaza a /admin ni /orientador; la protección por rol no cambia.
- OBS-L07-01: falta favicon (404 al abrir el sitio; ya ocurría en L06).

**Límites:**

- Correcciones en ramas locales prep/l07-correcciones (backend y frontend), sin merge, push ni despliegue.
- Datos sintéticos, servidores aislados (8010/3300) y bases de prueba recreadas; no es un piloto ni una validación del instrumento o de las recomendaciones.
- Sin proveedor de IA real: la calidad del Orientador IA y del Explorador RAG sigue NOT_RUN y la ingesta en E2E termina en ERROR por falta de embeddings.
- axe-core cubre parte de WCAG; falta la revisión manual con lector de pantalla.
- BUG-L06-001 no se ha verificado detrás de un proxy ni en un despliegue real.
- Una ejecución oficial por campaña (retries 0): no mide intermitencias.

**Recomendaciones para L08:**

1. Revisar e integrar prep/l07-correcciones (backend ccdad78, frontend 1562f30) con autorización y comprobar la CI de GitHub.
2. Definir el proxy del despliegue y probar TRUST_PROXY_HEADERS y la redirección con el host público.
3. Añadir una sesión de administrador con cuerpos válidos al barrido de endpoints (habría detectado BUG-L06-002).
4. Incluir en la auditoría axe los estados con datos (tareas completadas) y el recorrido completo de vistas con animaciones.
5. Añadir favicon y repetir la campaña visual tras integrar.
6. Mantener el piloto bloqueado hasta la revisión especializada y las autorizaciones.
