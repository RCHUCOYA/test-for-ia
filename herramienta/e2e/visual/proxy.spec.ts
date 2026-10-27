/**
 * Pasada «proxy» (L08): BUG-L06-001 detrás de un proxy inverso local y aislado (visual/proxy-local.cjs).
 * Host público simulado app.amautaia.test (TLD reservado), resuelto a 127.0.0.1 solo en Chromium.
 * Frontend con TRUST_PROXY_HEADERS=true y API servida por el proxy en el mismo origen.
 * Es una prueba local: la validación en la infraestructura real de despliegue sigue pendiente.
 */
import { test, expect } from "@playwright/test";
import { Escenario } from "./recorder";
import { credenciales, email, onboarding, registrarPorInterfaz, reposo } from "./helpers";

const PUBLICO = "http://app.amautaia.test:3400"; // proxy que reescribe Host y fija X-Forwarded-*
const CONSERVA = "http://app.amautaia.test:3401"; // proxy que conserva Host
const DIRECTO = "http://127.0.0.1:3300"; // frontend sin pasar por el proxy
// Las peticiones desde Node (page.request) no usan --host-resolver-rules: se envían al proxy con el Host público
const PROXY_NODO = "http://127.0.0.1:3400";
const HOST_PUBLICO = "app.amautaia.test:3400";

test.describe("Proxy local", () => {
  test("P1 BUG-L06-001 detrás de un proxy de confianza", async ({ browser }) => {
    const e = new Escenario("P1-proxy", "Redirecciones, destino y CSP detrás de un proxy local", browser);
    try {
      const page = await e.actor("visitante", "estudiante", { baseURL: PUBLICO, dispositivo: "escritorio 1366x768 vía proxy :3400" });
      const S = (n: string, a: string, x: string, f: () => Promise<string | void>) => e.paso(n, { actor: "visitante", accion: a, esperado: x }, f);
      const csp: string[] = [];
      page.on("console", (m) => { if (/Content Security Policy/.test(m.text())) csp.push(m.text()); });

      for (const [base, modo] of [[PUBLICO, "reescribe Host"], [CONSERVA, "conserva Host"]] as const) {
        e.grupo();
        await S(`Ruta privada vía proxy (${modo})`, `goto ${base}/dashboard sin sesión`, "Login en el host público con next=/dashboard", async () => {
          await page.goto(`${base}/dashboard`);
          await page.waitForURL(/\/sign-in/);
          const url = new URL(page.url());
          expect(url.origin).toBe(base);
          expect(url.searchParams.get("next")).toBe("/dashboard");
          return `URL final ${url.origin}${url.pathname}${url.search}.`;
        });
      }
      e.grupo();
      await S("Cabeceras forjadas por el cliente", "GET /dashboard vía proxy con X-Forwarded-Host/Proto falsos", "El proxy las sustituye: Location en el host público, nunca en el forjado", async () => {
        const r = await page.request.get(`${PROXY_NODO}/dashboard`, {
          maxRedirects: 0,
          headers: { Host: HOST_PUBLICO, "X-Forwarded-Host": "atacante.example", "X-Forwarded-Proto": "https" },
        });
        expect(r.status()).toBe(307);
        const destino = new URL(r.headers().location, PUBLICO);
        expect(destino.origin).toBe(PUBLICO);
        return `Location «${r.headers().location}».`;
      });
      e.grupo();
      await S("Portada vía proxy sin bloqueos CSP", "goto / y recargar (precargas de rutas protegidas)", "0 violaciones CSP; favicon 200", async () => {
        csp.length = 0;
        await page.goto(`${PUBLICO}/`);
        await reposo(page);
        await page.reload();
        await page.waitForTimeout(2500);
        expect(csp).toEqual([]);
        const icono = await page.evaluate(async () => (await fetch("/favicon.ico")).status);
        expect(icono).toBe(200);
      });
      e.grupo();
      await S("Registro y onboarding vía proxy", "registro por interfaz (cookie en el host público) y onboarding", "Llega a /dashboard en el host público", async () => {
        await registrarPorInterfaz(page, "Estudiante Proxy", email("proxy"));
        await onboarding(page, "Estudiante Proxy", "16");
        expect(new URL(page.url()).origin).toBe(PUBLICO);
        const cookie = (await page.context().cookies(PUBLICO)).find((c) => c.name === "amauta_session");
        expect(cookie?.domain).toBe("app.amautaia.test");
        return `Cookie de sesión en ${cookie?.domain} (HttpOnly=${cookie?.httpOnly}).`;
      });
      await S("Destino conservado tras iniciar sesión", "borrar cookies → /carreras → iniciar sesión", "Vuelve a /carreras en el host público", async () => {
        await page.context().clearCookies();
        await page.goto(`${PUBLICO}/carreras`);
        await page.waitForURL(/\/sign-in\?next=%2Fcarreras/);
        await page.getByLabel("Correo electrónico").fill(email("proxy"));
        await page.getByLabel("Contraseña", { exact: true }).fill(credenciales().password);
        await page.getByRole("button", { name: "Ingresar a mi cuenta" }).click();
        await page.waitForURL((u) => !u.pathname.startsWith("/sign-in"));
        expect(`${new URL(page.url()).origin}${new URL(page.url()).pathname}`).toBe(`${PUBLICO}/carreras`);
      });
      await S("Open redirect bloqueado", "/sign-in?next=//atacante.example e iniciar sesión", "Permanece en el host público", async () => {
        await page.context().clearCookies();
        await page.goto(`${PUBLICO}/sign-in?next=//atacante.example`);
        await page.getByLabel("Correo electrónico").fill(email("proxy"));
        await page.getByLabel("Contraseña", { exact: true }).fill(credenciales().password);
        await page.getByRole("button", { name: "Ingresar a mi cuenta" }).click();
        await page.waitForURL((u) => !u.pathname.startsWith("/sign-in"));
        expect(new URL(page.url()).origin).toBe(PUBLICO);
        return `Destino final ${new URL(page.url()).pathname}.`;
      });
      e.grupo();
      await S("Riesgo documentado: acceso directo sin proxy", "GET directo a 127.0.0.1:3300 con X-Forwarded-Host forjado (TRUST_PROXY_HEADERS=true)", "Se acepta la cabecera: el frontend no debe ser accesible sin pasar por el proxy", async () => {
        const r = await page.request.get(`${DIRECTO}/dashboard`, { maxRedirects: 0, headers: { "X-Forwarded-Host": "atacante.example" } });
        expect(r.status()).toBe(307);
        expect(r.headers().location).toContain("atacante.example");
        return `Location «${r.headers().location}»: con TRUST_PROXY_HEADERS=true el puerto del frontend debe quedar cerrado al exterior (requisito de despliegue).`;
      });
    } finally {
      await e.cerrar();
    }
  });
});
