#!/usr/bin/env bash
# AMAUTAIA VISUAL QA RECORDER (L06): campaña con navegador visible, vídeo, trazas y cronología.
# Pasada «principal» (escenarios 01–04, 06, 07) y pasada «representante» (05, GUARDIAN_CONSENT_REQUIRED).
# Cada pasada recrea su BD de prueba con run-local.sh; nunca toca los servidores 8000/3000 del usuario.
#
# Uso: e2e/visual/run-visual.sh [--headless] [--slowmo MS] [--solo principal|representante|regresiones]
#        [--prefijo L07] [--con-regresiones]   (regresiones.spec.ts antes de la campaña)
#        [--con-proxy]   (proxy.spec.ts tras un proxy local aislado; build con la API en el host público)
# Evidencias: <repo-docs>/playwright-visual/L06-YYYYMMDD-HHMMSS/{videos,traces,screenshots,logs,reportes,metadata}
set -uo pipefail

VISUAL_DIR="$(cd "$(dirname "$0")" && pwd)"
E2E_DIR="$(cd "$VISUAL_DIR/.." && pwd)"
SOLO=""
PREFIJO="L06"
REGRESIONES=0
PROXY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --headless) export VISUAL_HEADLESS=1 ;;
    --slowmo) shift; export VISUAL_SLOWMO="$1" ;;
    --solo) shift; SOLO="$1" ;;
    --prefijo) shift; PREFIJO="$1" ;;
    --con-regresiones) REGRESIONES=1 ;;
    --con-proxy) PROXY=1 ;;
    *) echo "Opción desconocida: $1" >&2; exit 2 ;;
  esac
  shift
done

EVIDENCIAS="${VISUAL_EVIDENCE_ROOT:?Define VISUAL_EVIDENCE_ROOT (p. ej. Amauta/docs/evidencias/playwright-visual)}"
RUN_ID="$PREFIJO-$(date +%Y%m%d-%H%M%S)"
export VISUAL_RUN_DIR="$EVIDENCIAS/$RUN_ID"
mkdir -p "$VISUAL_RUN_DIR"/{videos,traces,screenshots,logs,reportes,metadata,descargas}
echo "Evidencias: $VISUAL_RUN_DIR"

{
  echo "{"
  echo "  \"run_id\": \"$RUN_ID\","
  echo "  \"inicio\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\","
  echo "  \"frontend_commit\": \"$(git -C "$E2E_DIR/.." rev-parse --short HEAD)\","
  echo "  \"frontend_rama\": \"$(git -C "$E2E_DIR/.." rev-parse --abbrev-ref HEAD)\","
  echo "  \"backend_commit\": \"$(git -C "${E2E_BACKEND_DIR:-$E2E_DIR/../../backend}" rev-parse --short HEAD)\","
  echo "  \"node\": \"$(node --version)\","
  echo "  \"playwright\": \"$("$E2E_DIR/node_modules/.bin/playwright" --version | awk '{print $2}')\","
  echo "  \"headless\": \"${VISUAL_HEADLESS:-0}\","
  echo "  \"slowmo_ms\": \"${VISUAL_SLOWMO:-400}\","
  echo "  \"so\": \"$(uname -sr)\""
  echo "}"
} > "$VISUAL_RUN_DIR/metadata/entorno.json"

estado=0
if [ "$REGRESIONES" = 1 ] || [ "$SOLO" = "regresiones" ]; then
  echo "── Pasada regresiones ──"
  VISUAL_PASS=regresiones VISUAL_SPEC=regresiones.spec.ts E2E_DB_NAME=amauta_e2e_visual_reg_test \
    "$E2E_DIR/run-local.sh" --config playwright.visual.config.ts 2>&1 | tee "$VISUAL_RUN_DIR/logs/consola-regresiones.log"
  [ "${PIPESTATUS[0]}" -eq 0 ] || estado=1
fi
if [ -z "$SOLO" ] || [ "$SOLO" = "principal" ]; then
  echo "── Pasada principal ──"
  VISUAL_PASS=principal E2E_DB_NAME=amauta_e2e_visual_test \
    "$E2E_DIR/run-local.sh" --config playwright.visual.config.ts 2>&1 | tee "$VISUAL_RUN_DIR/logs/consola-principal.log"
  [ "${PIPESTATUS[0]}" -eq 0 ] || estado=1
fi
if [ -z "$SOLO" ] || [ "$SOLO" = "representante" ]; then
  echo "── Pasada representante ──"
  VISUAL_PASS=representante E2E_GUARDIAN_CONSENT_REQUIRED=1 E2E_DB_NAME=amauta_e2e_visual_rep_test \
    "$E2E_DIR/run-local.sh" --config playwright.visual.config.ts 2>&1 | tee "$VISUAL_RUN_DIR/logs/consola-representante.log"
  [ "${PIPESTATUS[0]}" -eq 0 ] || estado=1
fi
if [ "$PROXY" = 1 ] || [ "$SOLO" = "proxy" ]; then
  echo "── Pasada proxy ──"
  VISUAL_PASS=proxy VISUAL_SPEC=proxy.spec.ts VISUAL_PROXY=1 E2E_DB_NAME=amauta_e2e_visual_proxy_test \
    E2E_API_BASE_URL=http://app.amautaia.test:3400/api/v1 E2E_TRUST_PROXY_HEADERS=1 \
    E2E_PROXY_ORIGINS=http://app.amautaia.test:3400,http://app.amautaia.test:3401 \
    "$E2E_DIR/run-local.sh" --config playwright.visual.config.ts 2>&1 | tee "$VISUAL_RUN_DIR/logs/consola-proxy.log"
  [ "${PIPESTATUS[0]}" -eq 0 ] || estado=1
fi
rmdir "$VISUAL_RUN_DIR/videos/_crudos" 2>/dev/null || true
echo "$VISUAL_RUN_DIR" > "$EVIDENCIAS/ULTIMA_EJECUCION.txt"
echo "Campaña terminada (estado Playwright: $estado). Informe: python e2e/visual/generar_informe.py \"$VISUAL_RUN_DIR\""
exit $estado
