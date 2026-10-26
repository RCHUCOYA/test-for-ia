# test-for-ia — Campaña de QA visual L06 de AmautaIA

Evidencias de la campaña **Playwright Visual QA Recorder (L06)** del 26/10/2026 sobre AmautaIA, más el código de la herramienta que la generó. Es una campaña de **diagnóstico** con datos 100 % sintéticos: no corrige el producto, no valida científicamente el instrumento vocacional y no sustituye un piloto con estudiantes.

## Resultado de la ejecución oficial (`L06-20261026-164147`)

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

## Contenido

| Ruta | Qué es |
|---|---|
| `evidencias/L06-20261026-164147/reportes/INFORME_QA_VISUAL_L06.html` | Informe interactivo: vídeos, cronología, filtro por estado y salto a cada paso (abrir localmente tras clonar) |
| `evidencias/L06-20261026-164147/reportes/INFORME_QA_VISUAL_L06.docx` · `.md` · `resultados.json` | Informe en Word, Markdown y datos consolidados |
| `evidencias/L06-20261026-164147/reportes/playwright-html-*` | Reporte HTML nativo de Playwright |
| `evidencias/L06-20261026-164147/{videos,traces,screenshots,logs,metadata,descargas}` | Evidencias brutas; las trazas se abren con `npx playwright show-trace <zip>` |
| `evidencias/L06-20261026-163441/` | Primera ejecución, **descartada** por desfase de vídeo (ver su `LEEME.md`); solo metadatos e informes |
| `evidencias/LEEME.md` | Método, estados y límites de la campaña |
| `herramienta/e2e/` | Código del recorder (rama `prep/visual-qa-l06`, commit `4a7559c` del frontend). Depende de `e2e/playwright.config.ts` y `e2e/run-local.sh` del repositorio frontend; aquí se incluye como referencia |

## Notas

- Usuarios, correos y contraseñas son sintéticos y se generaron por ejecución; los valores de sesión, CSRF y contraseña se redactaron en logs, trazas y reportes.
- Los logs contienen rutas locales de la máquina donde se ejecutó.
