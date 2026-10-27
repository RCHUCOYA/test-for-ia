// Proxy inverso local y aislado para probar BUG-L06-001 detrás de un proxy (L08). Sin dependencias.
// Solo escucha en 127.0.0.1. El host público simulado (app.amautaia.test, TLD reservado) lo resuelve
// Chromium a 127.0.0.1 con --host-resolver-rules; no se publica nada.
//   :3400  modo «reescribe»: Host → upstream y X-Forwarded-Host/Proto con el host público
//   :3401  modo «conserva»: Host original intacto (además fija X-Forwarded-*)
// En ambos modos las cabeceras X-Forwarded-* del cliente se sustituyen (proxy de confianza).
// Rutas: /api/v1/* → backend 127.0.0.1:8010; el resto → frontend 127.0.0.1:3300 (mismo origen).
// Registro (sin cookies ni cabeceras de autenticación): $VISUAL_RUN_DIR/logs/proxy.jsonl
const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");

const BACKEND = { host: "127.0.0.1", port: 8010 };
const FRONTEND = { host: "127.0.0.1", port: 3300 };
const HOP = ["connection", "keep-alive", "proxy-connection", "transfer-encoding", "upgrade", "te", "trailer"];
const registro = process.env.VISUAL_RUN_DIR ? path.join(process.env.VISUAL_RUN_DIR, "logs", "proxy.jsonl") : null;

function servir(puerto, modo) {
  http.createServer((req, res) => {
    const destino = req.url.startsWith("/api/v1") ? BACKEND : FRONTEND;
    const hostPublico = req.headers.host ?? "";
    const headers = { ...req.headers };
    for (const h of HOP) delete headers[h];
    for (const h of Object.keys(headers)) if (h.startsWith("x-forwarded-")) delete headers[h];
    headers["x-forwarded-host"] = hostPublico;
    headers["x-forwarded-proto"] = "http";
    headers["x-forwarded-for"] = req.socket.remoteAddress ?? "";
    if (modo === "reescribe") headers.host = `${destino.host}:${destino.port}`;
    const inicio = Date.now();
    const upstream = http.request({ ...destino, method: req.method, path: req.url, headers }, (r) => {
      res.writeHead(r.statusCode ?? 502, r.headers);
      r.pipe(res);
      if (registro) {
        fs.appendFile(registro, JSON.stringify({
          fecha: new Date().toISOString(), modo, puerto, metodo: req.method, ruta: req.url.split("?")[0],
          destino: `${destino.host}:${destino.port}`, estado: r.statusCode, location: r.headers.location ?? null,
          ms: Date.now() - inicio,
        }) + "\n", () => undefined);
      }
    });
    upstream.on("error", () => { if (!res.headersSent) res.writeHead(502); res.end("upstream no disponible"); });
    req.pipe(upstream);
  }).listen(puerto, "127.0.0.1", () => console.log(`proxy ${modo} en 127.0.0.1:${puerto}`));
}

servir(3400, "reescribe");
servir(3401, "conserva");
