// BUG-L06-003: mide el desplazamiento horizontal de las vistas públicas en varios anchos.
// Uso: node visual/medir-desborde.cjs <baseURL> <salida.json>   (desde frontend/e2e)
// Recorre la página completa (el contenido con animaciones de entrada también cuenta) y lista los
// elementos visibles que sobresalen del viewport sin estar recortados por un ancestro.
const { chromium } = require("@playwright/test");
const fs = require("node:fs");

const ANCHOS = [320, 360, 390, 640, 768, 820, 1024, 1280, 1366];
const RUTAS = ["/", "/sign-in", "/sign-up"];
// Tolerancia de 1 px: redondeo subpíxel de scrollWidth frente a innerWidth.
const TOLERANCIA = 1;

(async () => {
  const [base, salida] = process.argv.slice(2);
  const browser = await chromium.launch();
  const resultados = [];
  for (const ancho of ANCHOS) {
    const page = await browser.newPage({ viewport: { width: ancho, height: 900 } });
    for (const ruta of RUTAS) {
      await page.goto(base + ruta);
      await page.waitForLoadState("networkidle", { timeout: 8000 }).catch(() => undefined);
      const alto = await page.evaluate(() => document.documentElement.scrollHeight);
      for (let y = 0; y < alto; y += 600) {
        await page.evaluate((top) => window.scrollTo(0, top), y);
        await page.waitForTimeout(120);
      }
      const medida = await page.evaluate(() => {
        const vw = window.innerWidth;
        const recortado = (el) => {
          for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
            if (getComputedStyle(a).overflowX !== "visible" && a.getBoundingClientRect().right <= vw + 1) return true;
          }
          return false;
        };
        const fuera = [...document.querySelectorAll("body *")].filter((el) => {
          const r = el.getBoundingClientRect();
          return r.width > 0 && r.right > vw + 1 && !recortado(el);
        });
        const raiz = fuera.filter((el) => !fuera.some((o) => o !== el && o.contains(el)));
        return {
          scrollWidth: document.documentElement.scrollWidth,
          innerWidth: vw,
          culpables: raiz.slice(0, 5).map((el) => `${el.tagName.toLowerCase()} «${(el.textContent || "").trim().slice(0, 30)}» right=${Math.round(el.getBoundingClientRect().right)}`),
        };
      });
      const desborde = medida.scrollWidth - medida.innerWidth;
      resultados.push({ ancho, ruta, desborde_px: desborde, ok: desborde <= TOLERANCIA, culpables: medida.culpables });
      console.log(`${desborde <= TOLERANCIA ? "✔" : "✘"} ${String(ancho).padStart(4)} px ${ruta.padEnd(9)} desborde ${desborde} px ${medida.culpables.join(" | ")}`);
    }
    await page.close();
  }
  await browser.close();
  fs.writeFileSync(salida, JSON.stringify({ base, tolerancia_px: TOLERANCIA, resultados }, null, 2));
  process.exit(resultados.every((r) => r.ok) ? 0 : 1);
})();
