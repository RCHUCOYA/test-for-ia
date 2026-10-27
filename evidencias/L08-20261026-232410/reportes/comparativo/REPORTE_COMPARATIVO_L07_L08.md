# Informe comparativo L07 → L08 (AmautaIA)

> Datos sintéticos y servidores aislados. No es validación científica ni habilita el piloto.

## 1. Versiones y ejecuciones

| | L07 | L08 |
|---|---|---|
| Ejecución | `L07-20261026-212038` | `L08-20261026-232410` |
| Periodo | 2026-10-27T02:21:00.521Z → 2026-10-27T02:26:01.028Z | 2026-10-27T04:24:33.002Z → 2026-10-27T04:30:54.764Z |
| Frontend | `1562f30` (prep/l07-correcciones) | `ec3a86b` (prep/l08) |
| Backend | `ccdad78` | `c7a6db6` |
| Total PASS/FAIL/BLOCKED/NOT_RUN | 116: 114/0/0/2 | 139: 137/0/0/2 |

## 2. Commits y ramas

- **backend:** prep/l08 (sobre prep/l07-correcciones ccdad78) — afccb22 BUG-L08-001/002/003, aba6c48 BUG-L08-004, d5c4d12 auditoría API admin, c7a6db6 estados de ingesta
- **frontend:** prep/l08 (sobre prep/l07-correcciones 62dc8f3) — a446d43 OBS-L07-01 favicon, e6a82dd BUG-L08-005, ec3a86b proxy local, R6–R8, comparativo
- **integracion:** int/l08-integracion (backend ccdad78, frontend 62dc8f3) — main + merge --ff-only prep/l07-correcciones (worktrees /tmp, sin tocar main)

## 3. Resultados por pasada

| Pasada | L07 | L08 |
|---|---|---|
| principal | 76: 74/0/0/2 | 76: 74/0/0/2 |
| proxy | — | 8: 8/0/0/0 |
| regresiones | 32: 32/0/0/0 | 47: 47/0/0/0 |
| representante | 8: 8/0/0/0 | 8: 8/0/0/0 |

## 4. Estado por escenario

| Pasada | Escenario | L07 | L08 |
|---|---|---|---|
| principal | 01-publico Visitante sin sesión | 8/0/0/0 (00:14) | 8/0/0/0 (00:14) |
| principal | 02-estudiante Estudiante de 5.º de secundaria (sintético) | 16/0/0/2 (00:46) | 16/0/0/2 (00:46) |
| principal | 03-orientador Orientador con autorización del estudiante | 13/0/0/0 (00:15) | 13/0/0/0 (00:15) |
| principal | 04-admin Administrador institucional | 13/0/0/0 (00:15) | 13/0/0/0 (00:15) |
| principal | 06-seguridad Controles de acceso y sesión | 10/0/0/0 (00:15) | 10/0/0/0 (00:15) |
| principal | 07-responsive-a11y Dispositivos y accesibilidad automática | 14/0/0/0 (00:23) | 14/0/0/0 (00:22) |
| proxy | P1-proxy Redirecciones, destino y CSP detrás de un proxy local | — | 8/0/0/0 (00:18) |
| regresiones | R1-bug001 Redirección del middleware, host y CSP | 6/0/0/0 (00:17) | 6/0/0/0 (00:17) |
| regresiones | R2-bug002 Subida de material a la base de conocimiento | 6/0/0/0 (00:07) | 6/0/0/0 (00:07) |
| regresiones | R3-bug003 Diseño adaptable de la portada y el acceso | 11/0/0/0 (00:34) | 11/0/0/0 (00:34) |
| regresiones | R4-bug004 Panel del estudiante con tareas completadas | 5/0/0/0 (00:34) | 5/0/0/0 (00:34) |
| regresiones | R5-bug005 Portada recorrida completa (whileInView) con y sin movimiento reducido | 4/0/0/0 (00:18) | 4/0/0/0 (00:17) |
| regresiones | R6-favicon Favicon con la marca actual | — | 3/0/0/0 (00:04) |
| regresiones | R7-ingesta Estado de error visible, reproceso y borrado | — | 5/0/0/0 (00:09) |
| regresiones | R8-carreras Crear carrera, gestionar salario y borrar | — | 7/0/0/0 (00:26) |
| representante | 05-representante Estudiante menor con representante (modo institucional) | 8/0/0/0 (00:17) | 8/0/0/0 (00:17) |

## 5. Cobertura funcional (L08)

| Funcionalidad | Pasos | Estado |
|---|---|---|
| Portada pública y navegación interna | 7 | PASS |
| Protección de rutas privadas (middleware) | 2 | PASS |
| Rutas de desarrollo cerradas en producción | 1 | PASS |
| Aviso de términos y privacidad | 1 | PASS |
| Inicio de sesión y errores | 3 | PASS |
| Registro y validación | 7 | PASS |
| Onboarding de tres pasos | 4 | PASS |
| Panel del estudiante | 1 | PASS |
| Consentimiento informado | 2 | PASS |
| Cuestionario de 40 ítems y autoguardado | 5 | PASS |
| Resultados vocacionales | 2 | PASS |
| Reporte PDF (estudiante y orientador) | 2 | PASS |
| Reporte HTML accesible (PR-02) | 3 | PASS |
| Explicación y opinión sobre recomendaciones | 1 | PASS |
| Ruta de crecimiento | 1 | PASS |
| Catálogo y detalle de carreras | 2 | PASS |
| Orientador IA (interfaz sin proveedor) | 2 | PARCIAL |
| Explorador de carreras con RAG | 1 | NOT_RUN |
| Preferencias de notificaciones | 1 | PASS |
| Configuración de la cuenta | 1 | PASS |
| Código y autorizaciones de orientadores | 3 | PASS |
| Solicitudes del orientador | 3 | PASS |
| Exportación de analítica del orientador | 1 | PASS |
| Revocación de acceso del orientador | 1 | PASS |
| Panel de administración | 1 | PASS |
| Registro de actividad | 1 | PASS |
| Auditoría exploratoria y casos HIL | 2 | PASS |
| Catálogo de carreras (admin) | 1 | PASS |
| Base de conocimiento (ingesta) | 1 | PASS |
| Secciones de administración | 6 | PASS |
| Representante legal y verificación institucional | 4 | PASS |
| Control de acceso por rol (UI y API) | 3 | PASS |
| Protección IDOR de resultados y reportes | 1 | PASS |
| CSRF y cookie HttpOnly | 2 | PASS |
| Ciclo de sesión (cierre, revocación, cookie inválida) | 3 | PASS |
| Escape de HTML en datos del usuario (XSS) | 3 | PASS |
| Diseño adaptable (móvil y tableta) | 11 | PASS |
| Navegación con teclado | 1 | PASS |
| Accesibilidad automática (axe-core) | 12 | PASS |

## 6. Diferencias con L07

- proxy · P1-proxy · Ruta privada vía proxy (reescribe Host): NUEVO → **PASS**
- proxy · P1-proxy · Ruta privada vía proxy (conserva Host): NUEVO → **PASS**
- proxy · P1-proxy · Cabeceras forjadas por el cliente: NUEVO → **PASS**
- proxy · P1-proxy · Portada vía proxy sin bloqueos CSP: NUEVO → **PASS**
- proxy · P1-proxy · Registro y onboarding vía proxy: NUEVO → **PASS**
- proxy · P1-proxy · Destino conservado tras iniciar sesión: NUEVO → **PASS**
- proxy · P1-proxy · Open redirect bloqueado: NUEVO → **PASS**
- proxy · P1-proxy · Riesgo documentado: acceso directo sin proxy: NUEVO → **PASS**
- regresiones · R6-favicon · Portada sin respuestas 4xx del frontend: NUEVO → **PASS**
- regresiones · R6-favicon · Metadatos de iconos: NUEVO → **PASS**
- regresiones · R6-favicon · Archivos de icono: NUEVO → **PASS**
- regresiones · R7-ingesta · Alta y acceso del administrador: NUEVO → **PASS**
- regresiones · R7-ingesta · Subir material: NUEVO → **PASS**
- regresiones · R7-ingesta · Estado de error visible: NUEVO → **PASS**
- regresiones · R7-ingesta · Reprocesar: NUEVO → **PASS**
- regresiones · R7-ingesta · Eliminar el documento: NUEVO → **PASS**
- regresiones · R8-carreras · Alta y acceso del administrador: NUEVO → **PASS**
- regresiones · R8-carreras · Crear carrera: NUEVO → **PASS**
- regresiones · R8-carreras · Agregar salario: NUEVO → **PASS**
- regresiones · R8-carreras · axe: diálogo de salarios con un registro: NUEVO → **PASS**
- regresiones · R8-carreras · Editar salario: NUEVO → **PASS**
- regresiones · R8-carreras · Eliminar salario: NUEVO → **PASS**
- regresiones · R8-carreras · Eliminar la carrera: NUEVO → **PASS**

Regresiones (PASS → otro estado): 0.

## 7. Defectos nuevos de L08 (encontrados y corregidos)

### BUG-L08-001 — Crear o editar una carrera desde la administración respondía 500 · **CORREGIDO**

- Severidad: Alta
- Causa (confirmada): create_career/update_career devolvían la carrera tras refresh(), que no recarga la relación `category` (lazy=select); al serializarla en el contexto asíncrono se lanzaba MissingGreenlet. Presente desde 1c69ba3; ninguna prueba creaba carreras (L06/L07 solo abrían el diálogo).
- Archivos: `backend/app/services/career_catalog.py`
- Corrección: Recarga con get_career (selectinload, populate_existing) tras el commit.
- Pruebas: tests/integration/test_admin_carreras.py (antes 500 → después 201/200); auditoría de API como administrador; R8 «Crear carrera»
- Antes: POST /admin/carreras con datos válidos → 500 (MissingGreenlet).
- Después: PASS en «Crear carrera» (R8-carreras), vídeo ../../videos/R8-carreras-admin.webm en 00:02

### BUG-L08-002 — El salario de una carrera no devolvía su id: no se podía editar ni borrar · **CORREGIDO**

- Severidad: Media
- Causa (confirmada): CareerSalaryPublic no declaraba id (recursos y empleadores sí); la interfaz llamaba a PUT/DELETE /admin/carreras/salarios/undefined → 422.
- Archivos: `backend/app/schemas/career.py`, `backend/docs/openapi.json`
- Corrección: id en CareerSalaryPublic (cambio aditivo del contrato).
- Pruebas: tests/integration/test_admin_carreras.py (ciclo del salario); auditoría de API como administrador; R8 «Editar salario»
- Antes: Salario creado sin id; edición y borrado imposibles desde la API y la interfaz.
- Después: PASS en «Editar salario» (R8-carreras), vídeo ../../videos/R8-carreras-admin.webm en 00:22

### BUG-L08-003 — Borrar una carrera con salarios, recursos o empleadores respondía 500 · **CORREGIDO**

- Severidad: Media
- Causa (confirmada): Las relaciones de Career con tablas operativas no tenían passive_deletes: SQLAlchemy anulaba career_id (NOT NULL) en lugar de dejar el ON DELETE CASCADE de la BD (migración 012).
- Archivos: `backend/app/models/career.py`
- Corrección: passive_deletes="all" en salaries, resources, employers, analytics y feedback_summaries.
- Pruebas: tests/integration/test_admin_carreras.py; auditoría de API como administrador; R8 «Eliminar la carrera»
- Antes: DELETE /admin/carreras/{id} → 500 (NotNullViolationError en career_salaries.career_id).
- Después: PASS en «Eliminar la carrera» (R8-carreras), vídeo ../../videos/R8-carreras-admin.webm en 00:24

### BUG-L08-004 — Borrar un documento procesado de la base de conocimiento respondía 500 · **CORREGIDO (pruebas automatizadas)**

- Severidad: Alta
- Causa (confirmada): Al borrar los chunks, SQLAlchemy anulaba chunk_embeddings.chunk_id y message_sources.chunk_id (NOT NULL). Solo ocurre con embeddings: invisible en E2E (sin proveedor) y en pruebas con dobles.
- Archivos: `backend/app/models/chunk.py`
- Corrección: passive_deletes="all" en Chunk.embedding y Chunk.message_sources (la BD tiene ON DELETE CASCADE).
- Pruebas: tests/integration/test_admin_materiales.py::test_processed_document_can_be_deleted_with_its_chunks_and_embeddings (antes 500); auditoría de API como administrador (DELETE /kb/documentos con documento procesado)
- Antes: DELETE /kb/documentos/{id} de un documento procesado → 500 (NotNullViolationError en chunk_embeddings.chunk_id).
- Después: — en «—» (—), vídeo — en —

### BUG-L08-005 — Botones de icono sin nombre accesible en recursos, salarios y empleadores · **CORREGIDO**

- Severidad: Media (WCAG 4.1.2)
- Causa (confirmada): Editar/Eliminar de cada registro eran botones de solo icono sin aria-label (axe button-name, crítica). PR-07 no los veía: ninguna carrera tenía registros.
- Archivos: `frontend/app/(admin)/admin/carreras/page.tsx`
- Corrección: aria-label con el registro (p. ej., «Editar salario de Lima (junior)»).
- Pruebas: R8 «axe: diálogo de salarios con un registro» (antes: button-name crítica en 2 nodos)
- Antes: Ejecución de prueba sin la corrección (sin ventana): axe button-name (critical, 2 nodos) en el diálogo de salarios.
- Después: PASS en «axe: diálogo de salarios con un registro» (R8-carreras), vídeo ../../videos/R8-carreras-admin.webm en 00:21

### OBS-L07-01 — Favicon ausente (404 en cada carga) · **CORREGIDO**

- Severidad: Baja
- Causa (confirmada): No existía app/icon ni favicon.ico.
- Archivos: `frontend/app/icon.svg`, `frontend/app/favicon.ico`, `frontend/app/apple-icon.png`
- Corrección: Iconos con la marca de la barra pública (cuadrado #03ef62 con Sparkles de lucide, ISC); Next.js genera los metadatos.
- Pruebas: build de producción: 200 image/x-icon, image/svg+xml, image/png; R6 favicon
- Antes: L07: un 404 al abrir el sitio por cada actor (OBS-L07-01).
- Después: PASS en «Archivos de icono» (R6-favicon), vídeo ../../videos/R6-favicon-visitante.webm en 00:02

## Incidencias abiertas

Ninguna.

## 8. Instrucciones de reproducción

```bash
docs/scripts/ci_local_integracion.sh <worktree_backend> <worktree_frontend> <carpeta>   # CI local equivalente
```
```bash
cd frontend/e2e && E2E_BACKEND_DIR=<backend> VISUAL_EVIDENCE_ROOT=../../docs/evidencias/playwright-visual ./visual/run-visual.sh --prefijo L08 --con-regresiones --con-proxy
```
```bash
backend/.venv/bin/python e2e/visual/generar_informe.py <RUN_L08> && backend/.venv/bin/python e2e/visual/comparar_ejecuciones.py <RUN_L07> <RUN_L08>
```
```bash
AMAUTA_INTEGRATION_DATABASE_URL=<bd_test> AMAUTA_ADMIN_AUDIT_REPORT=<json> backend/.venv/bin/python -m pytest tests/integration/test_admin_api_audit.py
```

## 9. Estado de integración y CI

**PREPARADA Y VERIFICADA EN LOCAL — NO fusionada en main ni publicada (sin autorización explícita).**

- main = origin/main en ambos repositorios (backend 75a9e7a, frontend af4e818) tras git fetch; las ramas L07 y L08 se integran por avance rápido (sin conflictos).
- L07 sin cambios de dependencias, migraciones ni flujos de CI; L08 cambia el contrato OpenAPI de forma aditiva (id en CareerSalaryPublic) y añade passive_deletes (sin migración: la BD ya tenía ON DELETE CASCADE).
- CI local equivalente sobre int/l08-integracion (L07): 20/20 pasos (backend 542 + 33 integración, OpenAPI sin deriva, verify_database; frontend 255/255, build, bundle, smoke; E2E 9/9, 2/2, 36 vistas, 198/198). docs/evidencias/L08-integracion/ci-local/
- CI local equivalente sobre prep/l08: 17/17 pasos (backend 542 + 38 integración = 580; frontend 255/255; E2E 9/9, 2/2, 36 vistas, 198/198). docs/evidencias/L08-integracion/ci-local-prep-l08/
- CI de GitHub NO ejecutada: requiere push, que no está autorizado.

Comandos preparados (no ejecutados sin autorización):

```bash
git -C backend merge --ff-only prep/l08 && git -C backend push origin main      # backend: L07 + L08
```
```bash
git -C frontend merge --ff-only prep/l08 && git -C frontend push origin main    # frontend: L06 recorder + L07 + L08
```
```bash
gh run list -R RCHUCOYA/amautaia-backend -L 1 && gh run list -R RCHUCOYA/amautaia-frontend -L 1
```

## 10. Conclusiones

**Implementado:**

- Integración L07 preparada (int/l08-integracion) con CI local
- Auditoría de API como administrador e inventario anti-vacío
- Correcciones BUG-L08-001 a 005 y favicon
- Proxy local y pasada visual con proxy
- Prueba de estados de ingesta y recuperación
- Comparativo genérico entre ejecuciones

**Verificado:**

- CI local 20/20 (integración L07) y 17/17 (prep/l08)
- Auditoría 45/45 operaciones, 158 llamadas, 0 fallos; mutación detectada
- Campaña visual L08 (ver totales)
- Favicon en producción local

**Pendiente de autorización:**

- Merge --ff-only en main y push de backend y frontend (prep/l08)
- Ejecución de la CI de GitHub tras el push

**Bloqueado por servicios externos:**

- Proxy y dominio reales del despliegue
- Proveedor de IA autorizado (embeddings y LLM)

**Validaciones científicas e institucionales pendientes:**

- Revisión especializada del instrumento y de D05/D06/D07/D09/D10
- Aprobación institucional de consentimiento y términos
- Revisión manual con lector de pantalla
- Piloto con estudiantes (bloqueado)

**Observaciones:**

- La auditoría de API como administrador (45 operaciones, 158 llamadas) encontró BUG-L08-001 a 004; la mutación que reintroduce BUG-L06-002 la hace fallar.
- Proxy local: con TRUST_PROXY_HEADERS=true el frontend acepta X-Forwarded-Host de cualquiera que llegue directamente (paso P1 «Riesgo documentado»): en despliegue el puerto del frontend debe quedar accesible solo desde el proxy.
- Handler de reproceso en la base de conocimiento sin manejo de errores: corregido (mensaje anunciado).

**Límites:**

- Ramas locales prep/l08 (sobre prep/l07-correcciones) sin merge, push ni despliegue; CI de GitHub no ejecutada.
- Proxy local en loopback con dominio .test simulado: la validación con el proxy y el dominio reales del despliegue sigue pendiente.
- Sin proveedor de IA: embeddings deterministas en integración; en E2E la ingesta termina en ERROR; calidad del Orientador IA y del RAG NOT_RUN.
- axe-core no sustituye la revisión manual con lector de pantalla.
- Datos sintéticos; no es piloto ni validación científica.

**Recomendaciones:**

1. Autorizar la integración de prep/l08 en ambos repositorios y comprobar la CI de GitHub.
2. Definir el proxy del despliegue: cerrar el puerto del frontend al exterior antes de activar TRUST_PROXY_HEADERS.
3. Probar la ingesta y el RAG con el proveedor de IA autorizado y documentos aprobados (IA-01).
4. Extender la auditoría por rol a orientador y estudiante con datos válidos.

## Anexo: cronología completa (L08)

| Pasada | Escenario | Rol | Vídeo | Paso | Esperado | Obtenido | Estado | Antes |
|---|---|---|---|---|---|---|---|---|
| principal | 01-publico | anónimo | 00:00 | Abrir la portada | La portada carga con un título h1 y sin errores JavaScript | Portada cargada: «¡Bienvenido a AmautaIA». Violaciones CSP en consola tras recargar: 0. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:04 | Recorrer la portada hasta «Cómo funciona» | La página se desplaza a la sección sin recargar | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:06 | CTA «Explorar carreras» sin sesión | Se muestra el catálogo o se pide iniciar sesión conservando el destino | OBSERVACIÓN: el CTA público lleva a /sign-in (el catálogo exige sesión); destino conservado: ?next=%2Fcarreras. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:07 | Ruta privada sin sesión | Redirige a /sign-in conservando el host 127.0.0.1:3300 (el middleware declara que conserva el host) | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:08 | Rutas de prueba cerradas en producción | Ambas responden 404 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:08 | Aviso de términos sin enlace falso | Se informa que términos y privacidad están pendientes de revisión, sin enlace ficticio | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:09 | Inicio de sesión con credenciales incorrectas | Mensaje de error comprensible; sin sesión | Error mostrado: «Email o contraseña incorrectos». | **PASS** | PASS |
| principal | 01-publico | anónimo | 00:10 | Registro con contraseñas distintas | Se muestra el error de validación y no se crea la cuenta | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:00 | Registro por la interfaz | Cuenta creada, cookie HttpOnly y paso a /onboarding | Cuenta creada; cookie de sesión HttpOnly y SameSite=Lax. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:02 | Onboarding de tres pasos | Llega a /dashboard | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:08 | Panel del estudiante | Panel con encabezado y accesos | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:08 | Consentimiento informado | Borrador rotulado; botón habilitado solo tras marcar; aparecen 40 preguntas | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:10 | Autoguardado del cuestionario | Tras recargar se conserva «Progreso: 20 de 40» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:22 | Completar y enviar el cuestionario | Redirige a /resultados?evaluation_id=… | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:31 | Resultados vocacionales | Título, aviso de alcance y 10 carreras con «Ver detalle» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:34 | Descargar el reporte PDF | Se descarga un PDF válido | PDF descargado (82448 bytes, firma %PDF-), archivo sugerido «reporte-vocacional-34ed03fd-97f3-4581-a293-5e7489c2a67b.pdf». | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:34 | Versión accesible (HTML) del reporte | Nueva pestaña con h1, lang=es-PE y tablas | Reporte HTML «Reporte vocacional» con lang=es-PE y 2 tabla(s) semántica(s). | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:35 | Detalle de una carrera y opinión | Se explica «Por qué aparece» y se registra la opinión | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:37 | Ruta de crecimiento | Abre /mi-ruta con la ruta personalizada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:38 | Catálogo y búsqueda de carreras | Filtra resultados y abre el detalle /carreras/{id} | 12 carrera(s) tras filtrar; detalle abierto en /carreras/2d124d3b-c2b9-438c-a1e6-5b1a6177d8f4. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:40 | Orientador IA sin proveedor configurado | La interfaz responde o informa un error controlado; no se cuelga ni muestra trazas técnicas | Sin proveedor de IA: se muestra «No se pudo completar el mensaje. El servicio de IA no está disponible temporalmente.» (error controlado, sin coste). | **PASS** | PASS |
| principal | 02-estudiante | estudiante | — | Calidad de las respuestas del Orientador IA | Respuestas pertinentes y seguras | Requiere proveedor de IA real (OPENAI_API_KEY vacío en E2E); la campaña no consume créditos de IA. | **NOT_RUN** | NOT_RUN |
| principal | 02-estudiante | estudiante | — | Explorador de carreras con RAG real | Respuesta citada o abstención | Requiere embeddings y LLM reales; cubierto de forma determinista por tests/ai/test_rag_adversarial.py del backend. | **NOT_RUN** | NOT_RUN |
| principal | 02-estudiante | estudiante | 00:42 | Preferencias de notificaciones | La vista carga sin errores 5xx | Vista /notificaciones/preferencias cargada sin respuestas 5xx; URL final /notificaciones/preferencias. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:43 | Configuración de la cuenta | La vista de perfil carga sin errores 5xx | Vista /settings cargada sin respuestas 5xx; URL final /settings. | **PASS** | PASS |
| principal | 02-estudiante | estudiante | 00:44 | Código de estudiante para orientadores | Se muestra el código UUID y ninguna solicitud | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:00 | Alta y acceso del orientador | Entra a su área | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:02 | Lista vacía de estudiantes | Mensaje de lista vacía | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:02 | Código con formato inválido | Error de validación | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:03 | Solicitar acceso con el código real | «Solicitud enviada» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:04 | Solicitud duplicada | Aviso de solicitud pendiente | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:05 | Reporte cerrado sin aprobación | HTTP 403 | La API respondió 403 sin autorización del estudiante. | **PASS** | PASS |
| principal | 03-orientador | estudiante | 00:05 | El estudiante aprueba la solicitud | Estado «Con acceso a tus resultados» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:08 | Ver el reporte del estudiante | Diálogo con autorización activa y carreras recomendadas | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:09 | Descargar el PDF del orientador | PDF válido | PDF descargado (82483 bytes, firma %PDF-), archivo sugerido «reporte_vocacional_Estudiante_QA_Visual.pdf». | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:09 | Versión HTML para orientador | Reporte HTML semántico | Reporte HTML «Reporte para orientador» con lang=es-PE y 2 tabla(s) semántica(s). | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:11 | Exportar analítica en CSV | Descarga y aviso de éxito | CSV descargado «reporte_orientacion_2026-10-27.csv» (214 bytes). | **PASS** | PASS |
| principal | 03-orientador | estudiante | 00:12 | El estudiante retira el acceso | «Acceso retirado» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 03-orientador | orientador | 00:13 | El orientador pierde el acceso | Lista vacía; 403 en ambos formatos | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:00 | Alta y acceso del administrador | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:02 | Panel de administración | Panel con métricas sin errores 5xx | Vista /admin cargada sin respuestas 5xx; URL final /admin. | **PASS** | PASS |
| principal | 04-admin | admin | 00:03 | Registro de actividad | La API de logs responde 200 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:03 | Auditoría exploratoria (Fairness) | «Auditoría completada» con el método top1-category-distribution-v1 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:04 | Resolver el caso HIL del estudiante | El caso desaparece de la cola | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:07 | Catálogo de carreras: diálogo «Nueva carrera» | Diálogo con campos etiquetados; Escape lo cierra sin crear nada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 04-admin | admin | 00:09 | Base de conocimiento: subir material sintético | El material se acepta (HTTP 2xx) y aparece en «Documentos cargados» | POST /api/v1/admin/materiales → HTTP 201; mensaje visible: «✓ "Material sintético QA mvq6pq7y" subido. Procesando en segundo plano…». | **PASS** | PASS |
| principal | 04-admin | admin | 00:11 | Sección Métricas | La vista carga sin errores 5xx | Vista /admin/metricas cargada sin respuestas 5xx; URL final /admin/metricas. | **PASS** | PASS |
| principal | 04-admin | admin | 00:11 | Sección Opiniones | La vista carga sin errores 5xx | Vista /admin/feedback cargada sin respuestas 5xx; URL final /admin/feedback. | **PASS** | PASS |
| principal | 04-admin | admin | 00:12 | Sección Preguntas frecuentes | La vista carga sin errores 5xx | Vista /admin/faqs cargada sin respuestas 5xx; URL final /admin/faqs. | **PASS** | PASS |
| principal | 04-admin | admin | 00:12 | Sección Configuración | La vista carga sin errores 5xx | Vista /admin/configuracion cargada sin respuestas 5xx; URL final /admin/configuracion. | **PASS** | PASS |
| principal | 04-admin | admin | 00:13 | Sección Plantillas de correo | La vista carga sin errores 5xx | Vista /admin/plantillas-email cargada sin respuestas 5xx; URL final /admin/plantillas-email. | **PASS** | PASS |
| principal | 04-admin | admin | 00:14 | Sección Representantes | La vista carga sin errores 5xx | Vista /admin/representantes cargada sin respuestas 5xx; URL final /admin/representantes. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:00 | Registro y onboarding del menor | Llega a /dashboard | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:08 | Consentimiento exige representante | Aparece «Autorización de tu representante legal» rotulada como borrador | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:10 | Declarar al representante | Estado pendiente de verificación institucional | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:12 | El cuestionario sigue bloqueado | Sin preguntas visibles | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | admin | 00:12 | Alta y acceso del administrador | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | admin | 00:14 | Verificación requiere método | El representante aparece y el botón está deshabilitado sin método | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | admin | 00:14 | Registrar la verificación institucional | El caso sale de la lista | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| representante | 05-representante | estudiante menor | 00:16 | El menor accede al cuestionario | Se muestran las 40 preguntas | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | anónimo | 00:00 | API sin sesión | HTTP 401 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | anónimo | 00:00 | Cookie de sesión inválida | Vuelve a /sign-in y la cookie se elimina | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:01 | Registro con nombre que contiene HTML | El texto se muestra literal; no se ejecuta script | El nombre con HTML se trató como texto: no se creó <img> ni se ejecutó el manejador. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:10 | Estudiante intenta entrar a áreas restringidas | Redirige a /dashboard en ambos casos | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | Estudiante llama a la API de administración | HTTP 403 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | IDOR sobre resultados de otro estudiante | HTTP 403 o 404 sin datos | Resultados ajenos → 404; reporte ajeno → 404. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | Petición con efectos sin token CSRF | HTTP 403 | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | El token no es accesible desde JavaScript | Cookie HttpOnly ausente de document.cookie, localStorage y sessionStorage | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:11 | Cierre de sesión desde el menú de cuenta | Vuelve a /sign-in y la cookie desaparece | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 06-seguridad | estudiante (otro usuario) | 00:13 | Reutilizar la cookie tras cerrar sesión | HTTP 401: la sesión quedó revocada en el servidor | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:00 | Portada en móvil | Sin desplazamiento horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:01 | Menú de navegación móvil | El menú se abre y Escape lo cierra | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:02 | Inicio de sesión en móvil | Entra al panel sin desborde | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:05 | Menú lateral móvil del estudiante | El panel lateral se abre y se cierra | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:06 | Resultados en móvil | Resultados legibles sin desborde horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:07 | Portada en tableta | Sin desplazamiento horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:08 | Inicio de sesión en tableta | Sin desplazamiento horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:08 | Navegación con teclado en /sign-in | El foco recorre correo → contraseña → botón en orden y es visible | Orden de foco: AmautaIA → Correo electrónico → Contraseña → Ingresar a mi cuenta. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:10 | axe-core: portada | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en portada: 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:12 | axe-core: inicio de sesión | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en inicio de sesión: 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | anónimo | 00:14 | axe-core: registro | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en registro: 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:16 | axe-core (móvil): panel del estudiante | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en panel del estudiante (móvil): 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:17 | axe-core (móvil): catálogo de carreras | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en catálogo de carreras (móvil): 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| principal | 07-responsive-a11y | estudiante | 00:19 | axe-core (móvil): orientadores | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en orientadores (móvil): 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| proxy | P1-proxy | estudiante | 00:00 | Ruta privada vía proxy (reescribe Host) | Login en el host público con next=/dashboard | URL final http://app.amautaia.test:3400/sign-in?next=%2Fdashboard. | **PASS** | NUEVO |
| proxy | P1-proxy | estudiante | 00:01 | Ruta privada vía proxy (conserva Host) | Login en el host público con next=/dashboard | URL final http://app.amautaia.test:3401/sign-in?next=%2Fdashboard. | **PASS** | NUEVO |
| proxy | P1-proxy | estudiante | 00:01 | Cabeceras forjadas por el cliente | El proxy las sustituye: Location en el host público, nunca en el forjado | Location «http://app.amautaia.test:3400/sign-in?next=%2Fdashboard». | **PASS** | NUEVO |
| proxy | P1-proxy | estudiante | 00:01 | Portada vía proxy sin bloqueos CSP | 0 violaciones CSP; favicon 200 | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| proxy | P1-proxy | estudiante | 00:05 | Registro y onboarding vía proxy | Llega a /dashboard en el host público | Cookie de sesión en app.amautaia.test (HttpOnly=true). | **PASS** | NUEVO |
| proxy | P1-proxy | estudiante | 00:13 | Destino conservado tras iniciar sesión | Vuelve a /carreras en el host público | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| proxy | P1-proxy | estudiante | 00:15 | Open redirect bloqueado | Permanece en el host público | Destino final /dashboard. | **PASS** | NUEVO |
| proxy | P1-proxy | estudiante | 00:17 | Riesgo documentado: acceso directo sin proxy | Se acepta la cabecera: el frontend no debe ser accesible sin pasar por el proxy | Location «http://atacante.example/sign-in?next=%2Fdashboard»: con TRUST_PROXY_HEADERS=true el puerto del frontend debe quedar cerrado al exterior (requisito de despliegue). | **PASS** | NUEVO |
| regresiones | R1-bug001 | anónimo | 00:00 | Ruta privada sin sesión por 127.0.0.1 | Redirige a 127.0.0.1:3300/sign-in (no a localhost) con next=/dashboard | URL final 127.0.0.1:3300/sign-in?next=%2Fdashboard. | **PASS** | PASS |
| regresiones | R1-bug001 | anónimo | 00:00 | Portada sin violaciones CSP | 0 mensajes de CSP en consola | 0 violaciones de CSP en consola tras cargar y recargar la portada (L06: 2). | **PASS** | PASS |
| regresiones | R1-bug001 | anónimo | 00:04 | Cabeceras de redirección | Location en el mismo origen; X-Forwarded-Host de un cliente ignorado | Location normal «/sign-in?next=%2Fdashboard»; con X-Forwarded-Host forjado «/sign-in?next=%2Fdashboard». | **PASS** | PASS |
| regresiones | R1-bug001 | anónimo | 00:04 | Estudiante con perfil completo | Cuenta lista y sin sesión en el navegador | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| regresiones | R1-bug001 | anónimo | 00:13 | Volver al destino tras iniciar sesión | Vuelve a /carreras en 127.0.0.1:3300 | Tras iniciar sesión: 127.0.0.1:3300/carreras (L06: el destino no se conservaba). | **PASS** | PASS |
| regresiones | R1-bug001 | anónimo | 00:15 | Destino externo rechazado | Queda en la aplicación (sin open redirect) | Destino final /dashboard en http://127.0.0.1:3300. | **PASS** | PASS |
| regresiones | R2-bug002 | admin | 00:00 | Alta y acceso del administrador | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| regresiones | R2-bug002 | admin | 00:02 | Subir un .txt sintético | HTTP 201 y aviso de éxito anunciado (role=status) | POST /admin/materiales → 201; aviso: «✓ "Material sintético R2 mvq6lsll" subido. Procesando en segundo plano…». | **PASS** | PASS |
| regresiones | R2-bug002 | admin | 00:04 | El documento aparece en la base de conocimiento | El título figura en «Documentos cargados» | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| regresiones | R2-bug002 | admin | 00:04 | Estado de procesamiento sin proveedor de IA | Guardado; procesamiento en ERROR con motivo claro y reprocesable (entorno sin embeddings) | status=error; error_message «No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.». El éxito con embeddings se prueba en tests/integration/test_admin_materiales.py. | **PASS** | PASS |
| regresiones | R2-bug002 | admin | 00:04 | Archivo duplicado | HTTP 409 y mensaje preciso en español anunciado (role=alert) | POST → 409; alerta: «Ya existe un documento con el mismo contenido.». | **PASS** | PASS |
| regresiones | R2-bug002 | admin | 00:05 | Tipo no admitido | HTTP 422 con mensaje en español anunciado (role=alert) | Mensaje: «Tipo de archivo no soportado: application/x-msdownload. Permitidos: PDF, TXT, MD». | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:00 | Portada a 320 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 320 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:03 | Portada a 360 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 360 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:07 | Portada a 390 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 390 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:11 | Portada a 640 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 640 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:14 | Portada a 768 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 768 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:17 | Portada a 820 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 820 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:21 | Portada a 1024 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 1024 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:24 | Portada a 1280 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 1280 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:27 | Portada a 1366 px | scrollWidth ≤ innerWidth + 1 px | Desborde 0 px a 1366 px (L06: 11 px a 768). | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:30 | /sign-in a 768 px | Sin desborde horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| regresiones | R3-bug003 | anónimo | 00:31 | /sign-up a 768 px | Sin desborde horizontal | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| regresiones | R4-bug004 | estudiante | 00:00 | Registro y onboarding | Llega a /dashboard | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| regresiones | R4-bug004 | estudiante | 00:08 | Completar el cuestionario | Resultados disponibles | Comportamiento conforme a lo esperado. | **PASS** | PASS |
| regresiones | R4-bug004 | estudiante | 00:27 | Tarea completada en el panel | «Completar test vocacional» tachada, anunciada como «Hecho» y con contraste ≥ 4,5:1 | Color calculado rgb(71, 85, 105) (slate-600 ≈ 7,58:1 sobre blanco; L06: slate-400, 2,56:1). | **PASS** | PASS |
| regresiones | R4-bug004 | estudiante | 00:28 | axe-core: panel con tareas completadas (móvil 390 px) | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (móvil 390 px): 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| regresiones | R4-bug004 | estudiante | 00:31 | axe-core: panel con tareas completadas (escritorio 1366 px) | 0 violaciones serias o críticas | axe (WCAG 2.0–2.2 A/AA) en panel con tareas completadas (escritorio 1366 px): 0 serias/críticas; menores: ninguna. | **PASS** | PASS |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (escritorio) | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | PASS |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (escritorio-reducido) | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (escritorio-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | PASS |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (movil) | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (movil): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | PASS |
| regresiones | R5-bug005 | anónimo | 00:00 | axe-core: portada completa (movil-reducido) | 0 violaciones serias o críticas; antetítulo con contraste suficiente | axe (WCAG 2.0–2.2 A/AA) en portada (movil-reducido): 0 serias/críticas; menores: ninguna. Antetítulo: rgb(52, 211, 153) (emerald-400, 8,69:1; L06: 3,04:1). | **PASS** | PASS |
| regresiones | R6-favicon | anónimo | 00:00 | Portada sin respuestas 4xx del frontend | Ninguna respuesta 4xx del frontend (L07: 404 de /favicon.ico en cada carga) | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| regresiones | R6-favicon | anónimo | 00:02 | Metadatos de iconos | favicon.ico, icon.svg y apple-icon.png declarados | icon image/x-icon /favicon.ico \| icon image/svg+xml /icon.svg \| apple-touch-icon image/png /apple-icon.png | **PASS** | NUEVO |
| regresiones | R6-favicon | anónimo | 00:02 | Archivos de icono | HTTP 200 con tipo de imagen | /favicon.ico 200 image/x-icon · /icon.svg 200 image/svg+xml · /apple-icon.png 200 image/png | **PASS** | NUEVO |
| regresiones | R7-ingesta | admin | 00:00 | Alta y acceso del administrador | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| regresiones | R7-ingesta | admin | 00:02 | Subir material | HTTP 201 y aviso «subido» | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| regresiones | R7-ingesta | admin | 00:04 | Estado de error visible | Estado «Error» y «Detalle del error» con el motivo (entorno sin embeddings) | Motivo mostrado: «No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.». | **PASS** | NUEVO |
| regresiones | R7-ingesta | admin | 00:05 | Reprocesar | Petición aceptada (202); sin proveedor vuelve a ERROR con el mismo motivo | POST …/procesar → 202; estado final Error (recuperación completa verificada con embeddings deterministas en test_admin_materiales.py). | **PASS** | NUEVO |
| regresiones | R7-ingesta | admin | 00:08 | Eliminar el documento | HTTP 204 y el documento desaparece | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| regresiones | R8-carreras | admin | 00:00 | Alta y acceso del administrador | Entra al área privada | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| regresiones | R8-carreras | admin | 00:02 | Crear carrera | «Carrera creada.» y la carrera aparece (L07: POST /admin/carreras → 500) | POST /admin/carreras → 201. | **PASS** | NUEVO |
| regresiones | R8-carreras | admin | 00:18 | Agregar salario | Registro creado y listado | POST …/salarios → 201; id devuelto: true. | **PASS** | NUEVO |
| regresiones | R8-carreras | admin | 00:21 | axe: diálogo de salarios con un registro | 0 violaciones serias o críticas (botones de icono con nombre accesible) | axe: 0 serias/críticas; menores: ninguna. | **PASS** | NUEVO |
| regresiones | R8-carreras | admin | 00:22 | Editar salario | PUT /admin/carreras/salarios/{id} → 200 (L07: …/salarios/undefined → 422) | PUT /api/v1/admin/carreras/salarios/ca0d3daa-befe-4683-aacf-97bab2b8fa3a → 200. | **PASS** | NUEVO |
| regresiones | R8-carreras | admin | 00:23 | Eliminar salario | DELETE → 2xx y el listado queda vacío | Comportamiento conforme a lo esperado. | **PASS** | NUEVO |
| regresiones | R8-carreras | admin | 00:24 | Eliminar la carrera | DELETE /admin/carreras/{id} → 2xx y desaparece (L07: 500 con salarios) | DELETE /admin/carreras/{id} → 204. | **PASS** | NUEVO |
