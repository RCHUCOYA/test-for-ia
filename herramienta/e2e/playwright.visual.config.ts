import { defineConfig, devices } from "@playwright/test";
import path from "node:path";
// Reutiliza los mismos servidores aislados que el E2E (backend 8010 y frontend 3300 sobre BD de prueba).
import baseConfig from "./playwright.config";

// AMAUTAIA VISUAL QA RECORDER (L06): navegador visible, un escenario por vez, grabación y trazas.
// Lo lanza e2e/visual/run-visual.sh, que fija VISUAL_RUN_DIR (carpeta de evidencias de la ejecución).
const runDir = process.env.VISUAL_RUN_DIR;
if (!runDir) {
  throw new Error("Define VISUAL_RUN_DIR (lo hace e2e/visual/run-visual.sh).");
}
const slowMo = Number(process.env.VISUAL_SLOWMO ?? "400");
const headless = process.env.VISUAL_HEADLESS === "1";
const pass = process.env.VISUAL_PASS ?? "principal";
const proxy = process.env.VISUAL_PROXY === "1";

export default defineConfig({
  testDir: "./visual",
  // VISUAL_SPEC=regresiones.spec.ts ejecuta las regresiones específicas (L07) en lugar de la campaña
  testMatch: process.env.VISUAL_SPEC ?? "campana.spec.ts",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 15 * 60_000,
  expect: { timeout: 20_000 },
  outputDir: path.join(runDir, "metadata", `playwright-${pass}`),
  reporter: [
    ["list"],
    ["json", { outputFile: path.join(runDir, "reportes", `playwright-${pass}.json`) }],
    ["html", { open: "never", outputFolder: path.join(runDir, "reportes", `playwright-html-${pass}`) }],
  ],
  use: {
    ...devices["Desktop Chrome"],
    actionTimeout: 20_000,
    navigationTimeout: 45_000,
    baseURL: "http://127.0.0.1:3300",
    headless,
    viewport: { width: 1366, height: 768 },
    launchOptions: {
      slowMo,
      args: [
        "--window-size=1400,900", "--window-position=40,40",
        // Pasada «proxy»: el host público simulado se resuelve a loopback solo en este navegador
        ...(proxy ? ["--host-resolver-rules=MAP app.amautaia.test 127.0.0.1"] : []),
      ],
    },
    // El Recorder crea los contextos y graba vídeo y traza por actor (inicio exacto de cada vídeo);
    // los adjunta al reporte HTML nativo. Se desactiva la grabación del runner para no duplicarla.
    video: "off",
    trace: "off",
    screenshot: "off",
    acceptDownloads: true,
  },
  webServer: [
    ...(Array.isArray(baseConfig.webServer) ? baseConfig.webServer : baseConfig.webServer ? [baseConfig.webServer] : []),
    ...(proxy
      ? [{ command: "node visual/proxy-local.cjs", url: "http://127.0.0.1:3400/sign-in", timeout: 90_000, reuseExistingServer: false }]
      : []),
  ],
});
