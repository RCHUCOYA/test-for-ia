#!/usr/bin/env bash
# BUG-L06-001: comprueba el host del Location que emite el middleware en un build de producción.
# Uso: e2e/visual/verificar-redireccion.sh <salida.txt> [puerto]   (desde la raíz del frontend)
# Compila una copia temporal (no toca .next del usuario), arranca `next start` en un puerto libre
# y consulta con curl; deja el servidor detenido y la copia borrada al terminar.
set -euo pipefail
SALIDA="$1"
PUERTO="${2:-3311}"
FRONTEND_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
COPIA="$(mktemp -d /tmp/amautaia-redir.XXXXXX)"
trap 'detener; rm -rf "$COPIA"' EXIT

# `next start` crea un proceso hijo (next-server) que sobrevive al padre: se detiene también el que escucha.
detener() {
  if [ -n "${PID:-}" ]; then kill "$PID" 2>/dev/null || true; fi
  for p in $(lsof -nP -iTCP:"$PUERTO" -sTCP:LISTEN -t 2>/dev/null); do kill "$p" 2>/dev/null || true; done
  PID=""
}

rsync -a --exclude node_modules --exclude .next --exclude e2e "$FRONTEND_DIR/" "$COPIA/"
ln -s "$FRONTEND_DIR/node_modules" "$COPIA/node_modules"
(cd "$COPIA" && NEXT_PUBLIC_API_BASE_URL="http://127.0.0.1:8010/api/v1" NEXT_TELEMETRY_DISABLED=1 \
  node node_modules/next/dist/bin/next build > "$COPIA/build.log" 2>&1)

servir() {
  (cd "$COPIA" && exec env "$@" node node_modules/next/dist/bin/next start -H 127.0.0.1 -p "$PUERTO" > "$COPIA/start.log" 2>&1) &
  PID=$!
  for _ in $(seq 1 60); do curl -s -o /dev/null "http://127.0.0.1:$PUERTO/sign-in" && return 0; sleep 0.5; done
  echo "el servidor no respondió" >&2; return 1
}
consulta() {
  local titulo="$1"; shift
  echo "\$ curl -sI $* http://127.0.0.1:$PUERTO/dashboard   # $titulo"
  local cabeceras
  cabeceras="$(curl -sI -m 15 "$@" "http://127.0.0.1:$PUERTO/dashboard" || true)"
  printf '%s\n' "$cabeceras" | grep -iE "^(HTTP|location|x-nextjs-redirect)" | tr -d '\r' || echo "(sin respuesta)"
  echo
}
{
  echo "Frontend $(git -C "$FRONTEND_DIR" rev-parse --short HEAD) ($(git -C "$FRONTEND_DIR" rev-parse --abbrev-ref HEAD)) · $(date '+%Y-%m-%d %H:%M:%S %z')"
  echo "== Sin TRUST_PROXY_HEADERS"
  servir TRUST_PROXY_HEADERS=
  consulta "acceso por 127.0.0.1"
  consulta "Host: localhost" -H "Host: localhost:$PUERTO"
  consulta "X-Forwarded-Host de un cliente arbitrario" -H "X-Forwarded-Host: atacante.example"
  consulta "prefetch RSC" -H "RSC: 1" -H "Next-Router-Prefetch: 1"
  consulta "con cookie de sesión (no redirige al login)" -H "Cookie: amauta_session=valor-sintetico"
  detener; sleep 1
  echo "== Con TRUST_PROXY_HEADERS=true (proxy de confianza)"
  servir TRUST_PROXY_HEADERS=true
  consulta "proxy con X-Forwarded-Host/Proto" -H "X-Forwarded-Host: app.amautaia.example" -H "X-Forwarded-Proto: https"
  consulta "X-Forwarded-Host malformado" -H "X-Forwarded-Host: evil.example/ruta"
} | tee "$SALIDA"
