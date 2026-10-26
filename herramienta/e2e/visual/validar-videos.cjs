// Valida los vídeos de la campaña reproduciéndolos en Chromium (sin ventana).
// Uso: node visual/validar-videos.cjs <RUN_DIR>  → escribe metadata/validacion-videos.json
const { chromium } = require("@playwright/test");
const fs = require("node:fs");
const path = require("node:path");

(async () => {
  const runDir = path.resolve(process.argv[2]);
  const videos = fs.readdirSync(path.join(runDir, "videos")).filter((f) => f.endsWith(".webm")).sort();
  const pagina = path.join(runDir, "metadata", "_validar-videos.html");
  fs.writeFileSync(pagina, "<!doctype html><meta charset=utf-8><video id=v muted playsinline></video>");
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + pagina);
  const resultados = [];
  for (const nombre of videos) {
    const archivo = path.join(runDir, "videos", nombre);
    const r = await page.evaluate(async (src) => {
      const v = document.getElementById("v");
      const evento = (tipo, ms = 15000) => new Promise((ok, ko) => {
        const t = setTimeout(() => ko(new Error(`sin evento ${tipo}`)), ms);
        v.addEventListener(tipo, () => { clearTimeout(t); ok(); }, { once: true });
      });
      try {
        const meta = evento("loadedmetadata");
        v.src = src;
        await meta;
        let duracion = v.duration;
        // Los WebM de Playwright no siempre declaran la duración: se obtiene buscando el final.
        if (!Number.isFinite(duracion)) {
          const cambio = evento("durationchange");
          v.currentTime = 1e9;
          await cambio;
          duracion = v.duration;
        }
        v.currentTime = 0;
        await evento("seeked").catch(() => undefined);
        const t0 = v.currentTime;
        await v.play();
        await new Promise((ok) => setTimeout(ok, 700));
        v.pause();
        return { ok: v.currentTime > t0, duracion_s: Math.round(duracion * 10) / 10, ancho: v.videoWidth, alto: v.videoHeight, avanza_s: Math.round((v.currentTime - t0) * 100) / 100, error: null };
      } catch (e) {
        return { ok: false, duracion_s: null, ancho: v.videoWidth, alto: v.videoHeight, avanza_s: 0, error: String(e && e.message || e) };
      }
    }, "file://" + archivo);
    resultados.push({ video: `videos/${nombre}`, bytes: fs.statSync(archivo).size, ...r });
    console.log(`${r.ok ? "✔" : "✘"} ${nombre} ${r.duracion_s ?? "?"} s ${r.ancho}x${r.alto}${r.error ? " " + r.error : ""}`);
  }
  await browser.close();
  fs.rmSync(pagina);
  fs.writeFileSync(path.join(runDir, "metadata", "validacion-videos.json"), JSON.stringify(resultados, null, 2));
  process.exit(resultados.every((r) => r.ok) ? 0 : 1);
})();
