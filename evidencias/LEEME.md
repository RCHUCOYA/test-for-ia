# AmautaIA Visual QA Recorder (L06)

Campaña funcional con **navegador visible**, vídeo y traza por actor, cronología sincronizada con los vídeos e
informes MD/HTML/DOCX/JSON. Es una herramienta de **diagnóstico**: registra fallos con evidencia y no corrige el
producto. Usa solo datos sintéticos sobre los servidores aislados del E2E (backend 8010, frontend 3300) y bases de
prueba recreadas; no toca los servidores de desarrollo (8000/3000) ni consume proveedores de IA.

## Ejecutar

Requisitos: los del E2E (`e2e/run-local.sh`): PostgreSQL 17 + pgvector en `127.0.0.1:55432`, `backend/.venv`,
Node 24, pnpm 11 y las dependencias instaladas en `frontend/` y `frontend/e2e/`.

```bash
cd frontend/e2e
VISUAL_EVIDENCE_ROOT=../../docs/evidencias/playwright-visual ./visual/run-visual.sh   # visible, slowMo 400 ms
# Opciones: --headless  --slowmo 0  --solo principal|representante|regresiones|proxy  --prefijo L08  --con-regresiones  --con-proxy
../../backend/.venv/bin/python visual/generar_informe.py "$(cat ../../docs/evidencias/playwright-visual/ULTIMA_EJECUCION.txt)"
# Comparativo entre dos ejecuciones (requiere <RUN_NUEVO>/metadata/correcciones.json):
../../backend/.venv/bin/python visual/comparar_l06_l07.py <RUN_L06> <RUN_L07>      # L06 → L07 (defectos de L06)
../../backend/.venv/bin/python visual/comparar_ejecuciones.py <RUN_A> <RUN_B>       # genérico (L07 → L08)
```

Ejecuciones: `L06-20261026-164147` (oficial L06), `L06-20261026-163441` (descartada) y `L07-20261026-212038`
(correcciones de L07: regresiones R1–R5 más la campaña repetida; comparativo en `reportes/comparativo/`) y
`L08-20261026-232410` (regresiones R1–R8, campaña, representante y pasada `proxy` con `visual/proxy-local.cjs`;
comparativo L07 → L08 en `reportes/comparativo/`).

`run-visual.sh` ejecuta dos pasadas en serie, cada una con su BD (`run-local.sh` la recrea):

| Pasada | Escenarios | Configuración |
|---|---|---|
| `principal` | 01 público, 02 estudiante, 03 orientador, 04 admin, 06 seguridad, 07 responsive/accesibilidad | `amauta_e2e_visual_test` |
| `representante` | 05 representante legal | `GUARDIAN_CONSENT_REQUIRED=true`, `amauta_e2e_visual_rep_test` |

## Evidencias (`L06-YYYYMMDD-HHMMSS/`)

`videos/` (un WebM por actor y por pestaña emergente), `traces/` (ZIP de Playwright), `screenshots/` (una por paso,
`FALLO-` si falla), `logs/` (consola, errores JS, peticiones fallidas y HTTP ≥ 400, saneados), `metadata/`
(`pasos.jsonl`, `escenarios.jsonl`, `entorno.json`, `clasificacion.json`), `descargas/` y `reportes/`.

## Método

- **Actores:** cada escenario crea un contexto por actor con vídeo y traza. El actor pinta una pantalla de espera al
  crearse para que su vídeo empiece con el contexto; la marca de cada paso es `inicio del paso − creación del contexto`
  (±1 s). `generar_informe.py` comprueba que |duración del vídeo − vida del contexto| ≤ 2 s.
- **Estados:** `PASS`, `FAIL`, `BLOCKED` (depende de un paso fallido del mismo grupo, `Escenario.grupo()`) y
  `NOT_RUN` (el entorno no lo permite, p. ej. un LLM real). Un FAIL no detiene los escenarios siguientes.
- **Clasificación:** manual, en `metadata/clasificacion.json` (fichas `BUG-L06-NNN`, observaciones, limitaciones,
  conclusiones y acciones). El generador completa la marca, el vídeo y la captura de cada ficha.
- **Saneado:** el generador recoge los valores reales de contraseña sintética, cookie de sesión, CSRF y tokens en
  todos los archivos de texto y en las entradas de los ZIP (trazas y reporte HTML nativo), los sustituye por
  `[REDACTADO]` y verifica que no quede ninguno. Es re-ejecutable.
- **Validación:** vídeos reproducidos en Chromium (`validar-videos.cjs`), trazas íntegras con acciones, JSON y DOCX
  reabiertos tras generarse.

## Límites

axe-core cubre solo parte de WCAG y no revisa el contenido oculto por animaciones de entrada que no se han mostrado.
No sustituye la revisión manual con lector de pantalla ni constituye validación científica del instrumento vocacional.
