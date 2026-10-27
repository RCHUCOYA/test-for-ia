# test-for-ia — Campañas de QA visual de AmautaIA (L06, L07, L08)

Evidencias de las campañas **Playwright Visual QA Recorder (L06, L07 y L08)** del 26/10/2026 sobre AmautaIA, más el código de la herramienta que las generó. Son campañas con datos 100 % sintéticos: L06 es el diagnóstico y L07 y L08 verifican las correcciones. No validan científicamente el instrumento vocacional ni sustituyen un piloto con estudiantes.

## L06 — diagnóstico (`L06-20261026-164147`)

- Versiones probadas: frontend `af4e818`, backend `75a9e7a`; Playwright 1.63.0, Chromium visible, 1366×768, slowMo 400 ms.
- 7 escenarios, 84 pasos: **PASS 77 · FAIL 5 · BLOCKED 0 · NOT_RUN 2**.
- Vídeos reproducibles 14/14; trazas válidas 12/12; sincronía vídeo/cronología ≤ 2 s en 12/12 actores; 0 secretos tras el saneado.

| Ficha | Severidad | Hallazgo (pendiente de revisión) |
|---|---|---|
| BUG-L06-002 | Alta | `POST /api/v1/admin/materiales` responde siempre 500 (`create_document` sin `file_bytes`) |
| BUG-L06-001 | Media | La redirección del middleware cambia el host de `127.0.0.1` a `localhost` |
| BUG-L06-004 | Media | Contraste 2,56:1 en las tareas completadas del panel del estudiante |
| BUG-L06-005 | Media | Contraste 3,04:1 en un antetítulo de la portada (contenido animado) |
| BUG-L06-003 | Baja | Desborde horizontal de 11 px a 768 px |

NOT_RUN: calidad de respuestas del Orientador IA y del RAG real (sin proveedor de IA; no se consumieron créditos).

## L07 — corrección de los defectos de L06 (`L07-20261026-212038`)

- Versiones probadas: frontend `1562f30` (rama `prep/l07-correcciones`), backend `ccdad78`; Playwright 1.63.0, Chromium visible, slowMo 400 ms.
- 12 escenarios (campaña repetida + regresiones R1–R5), 116 pasos: **PASS 114 · FAIL 0 · BLOCKED 0 · NOT_RUN 2**. Regresiones R1–R5: 32/32.
- Vídeos 22; trazas 20; 0 secretos tras el saneado.
- Los cinco defectos de L06 (BUG-L06-001…005) quedan corregidos; comparativo en `evidencias/L07-20261026-212038/reportes/comparativo/REPORTE_COMPARATIVO_L06_L07.{html,docx,md}`.
- NOT_RUN: los mismos dos pasos que en L06 (sin proveedor de IA).

## L08 — auditoría administrativa, proxy local y regresión visual (`L08-20261026-232410`)

- Versiones probadas: frontend `ec3a86b` (rama `prep/l08`), backend `c7a6db6`; Playwright 1.63.0, Chromium visible, slowMo 400 ms.
- 16 escenarios (regresiones R1–R8, campaña principal, representante y pasada `proxy`), 139 pasos: **PASS 137 · FAIL 0 · BLOCKED 0 · NOT_RUN 2**. Regresiones 47/47; proxy local 8/8.
- Vídeos 26; trazas 24; 0 secretos tras el saneado.
- Comparativo L07 → L08 en `evidencias/L08-20261026-232410/reportes/comparativo/REPORTE_COMPARATIVO_L07_L08.{html,docx,md}`: 0 regresiones, 23 pasos nuevos en PASS.
- Defectos nuevos de L08, todos corregidos y ya integrados en `main` de ambos repositorios (backend `c7a6db6`, frontend `9daf194`; CI de GitHub en verde):

| Ficha | Severidad | Hallazgo |
|---|---|---|
| BUG-L08-001 | Alta | Crear o editar una carrera respondía 500 |
| BUG-L08-004 | Alta | Borrar un documento procesado respondía 500 (verificado con pruebas automáticas; no reproducible en el navegador sin embeddings) |
| BUG-L08-002 | Media | El salario de una carrera se devolvía sin `id` |
| BUG-L08-003 | Media | Borrar una carrera con salarios, recursos o empleadores respondía 500 |
| BUG-L08-005 | Media | Botones de solo icono sin nombre accesible |

- El proxy es **local y aislado**: la validación con el proxy y el dominio reales sigue pendiente. NOT_RUN: los dos pasos que requieren proveedor de IA.

## Contenido

| Ruta | Qué es |
|---|---|
| `evidencias/L06-20261026-164147/reportes/INFORME_QA_VISUAL_L06.html` | Informe interactivo: vídeos, cronología, filtro por estado y salto a cada paso (abrir localmente tras clonar) |
| `evidencias/L06-20261026-164147/reportes/INFORME_QA_VISUAL_L06.docx` · `.md` · `resultados.json` | Informe en Word, Markdown y datos consolidados |
| `evidencias/L06-20261026-164147/reportes/playwright-html-*` | Reporte HTML nativo de Playwright |
| `evidencias/L06-20261026-164147/{videos,traces,screenshots,logs,metadata,descargas}` | Evidencias brutas; las trazas se abren con `npx playwright show-trace <zip>` |
| `evidencias/L06-20261026-163441/` | Primera ejecución, **descartada** por desfase de vídeo (ver su `LEEME.md`); solo metadatos e informes |
| `evidencias/LEEME.md` | Método, estados y límites de la campaña |
| `evidencias/L07-20261026-212038/` | Ejecución L07: misma estructura; informe `reportes/INFORME_QA_VISUAL_L07.html` y comparativo L06 → L07 en `reportes/comparativo/` |
| `evidencias/L08-20261026-232410/` | Ejecución L08: misma estructura; informe `reportes/INFORME_QA_VISUAL_L08.html`, comparativo L07 → L08 en `reportes/comparativo/` y auditoría de API en `metadata/verificacion-l08/` |
| `herramienta/e2e/` | Código del recorder en el commit `9daf194` del frontend (`main`; L06 se grabó con `4a7559c` y L07 con `1562f30`). Depende de `e2e/playwright.config.ts` y `e2e/run-local.sh` del repositorio frontend; aquí se incluye como referencia |

## Notas

- Usuarios, correos y contraseñas son sintéticos y se generaron por ejecución; los valores de sesión, CSRF y contraseña se redactaron en logs, trazas y reportes.
- Los logs contienen rutas locales de la máquina donde se ejecutó.
