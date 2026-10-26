import { expect, type Locator, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { backendDir, backendEnv, python } from "../playwright.config";
import { PASS_ID, RUN_DIR, registerSecret } from "./recorder";

export const API = "http://127.0.0.1:8010/api/v1";
export const SESSION_COOKIE = "amauta_session";

// ─── Estado compartido entre escenarios ──────────────────────────────────────────────────
// Se guarda en disco: tras un fallo Playwright reinicia el worker y la memoria del módulo se pierde.
const ESTADO = path.join(RUN_DIR, "metadata", `estado-compartido-${PASS_ID}.json`);
type Estado = Record<string, string>;
export function leerEstado(): Estado {
  return fs.existsSync(ESTADO) ? JSON.parse(fs.readFileSync(ESTADO, "utf8")) : {};
}
export function guardarEstado(cambios: Estado): void {
  fs.writeFileSync(ESTADO, JSON.stringify({ ...leerEstado(), ...cambios }, null, 2));
}

/** Contraseña sintética única por ejecución; se registra para redactarla de logs y trazas. */
export function credenciales(): { password: string; run: string } {
  const estado = leerEstado();
  if (!estado.password) {
    const run = Date.now().toString(36);
    guardarEstado({ run, password: `visual-${run}-Clave` });
  }
  const { run, password } = leerEstado();
  registerSecret(password);
  return { run, password };
}

export function email(rol: string): string {
  return `visual-${rol}-${credenciales().run}@example.com`;
}

// ─── Flujos ──────────────────────────────────────────────────────────────────────────────
export async function registrarPorInterfaz(page: Page, nombre: string, correo: string): Promise<void> {
  const { password } = credenciales();
  await page.goto("/sign-up");
  await page.getByLabel("Nombre completo").fill(nombre);
  await page.getByLabel("Correo electrónico").fill(correo);
  await page.getByLabel("Contraseña", { exact: true }).fill(password);
  await page.getByLabel("Confirmar contraseña").fill(password);
  await page.getByRole("button", { name: "Crear mi cuenta" }).click();
  await page.waitForURL(/\/onboarding/);
}

export async function onboarding(page: Page, nombre: string, edad: string): Promise<void> {
  await page.getByLabel("Tu nombre").fill(nombre);
  await page.getByLabel("Tu edad").fill(edad);
  await page.getByLabel("Género").click();
  await page.getByRole("option").first().click();
  await page.getByRole("button", { name: "Siguiente" }).click();
  await page.getByLabel("¿En qué grado estás?").click();
  await page.getByRole("option", { name: "5to de Secundaria" }).click();
  await page.getByLabel("Tu colegio o universidad").fill("Colegio sintético QA visual");
  await page.getByLabel("Ciudad").fill("Lima");
  await page.getByRole("button", { name: "Siguiente" }).click();
  await page.getByRole("button", { name: "Tecnología", exact: true }).click();
  const carreras = page.locator("button[aria-pressed]");
  await expect(carreras.first()).toBeVisible();
  await carreras.first().click();
  await page.getByRole("button", { name: /Descubrir mi vocación/ }).click();
  await page.getByRole("button", { name: "¡Empezar aventura!" }).click();
  await page.waitForURL(/\/dashboard/);
}

/** Alta por API con transporte Bearer y rol asignado con el script E2E del backend. */
export async function registrarConRol(page: Page, nombre: string, correo: string, rol: string): Promise<void> {
  const { password } = credenciales();
  const response = await page.request.post(`${API}/auth/register`, {
    data: { name: nombre, email: correo, password },
    headers: { "X-Auth-Transport": "bearer" },
  });
  expect(response.status(), "alta por API").toBe(201);
  execFileSync(python, ["scripts/e2e_set_role.py", "--email", correo, "--role", rol], {
    cwd: backendDir, env: { ...process.env, ...backendEnv }, stdio: "ignore",
  });
}

export async function iniciarSesion(page: Page, correo: string): Promise<void> {
  const { password } = credenciales();
  await page.goto("/sign-in");
  await page.getByLabel("Correo electrónico").fill(correo);
  await page.getByLabel("Contraseña", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Ingresar a mi cuenta" }).click();
  await page.waitForURL((url) => !url.pathname.startsWith("/sign-in"));
}

export async function tieneCookieSesion(page: Page): Promise<boolean> {
  return (await page.context().cookies()).some((c) => c.name === SESSION_COOKIE);
}

/** Espera acotada a que la red quede en reposo; devuelve false si no ocurre (no falla el paso). */
export async function reposo(page: Page, ms = 8000): Promise<boolean> {
  return page.waitForLoadState("networkidle", { timeout: ms }).then(() => true, () => false);
}

/** Responde las preguntas [desde, hasta) con un patrón determinista 1..5. */
export async function responder(page: Page, desde: number, hasta: number): Promise<void> {
  const preguntas = page.locator("form fieldset");
  for (let i = desde; i < hasta; i++) {
    await preguntas.nth(i).locator(`input[type=radio][value="${(i % 5) + 1}"]`).check();
  }
}

/** Descarga y valida la firma %PDF-; guarda una copia como evidencia. */
export async function descargarPdf(page: Page, disparar: () => Promise<void>, nombre: string): Promise<string> {
  const [download] = await Promise.all([page.waitForEvent("download"), disparar()]);
  const destino = path.join(RUN_DIR, "descargas", `${PASS_ID}-${nombre}.pdf`);
  await download.saveAs(destino);
  const bytes = fs.readFileSync(destino);
  expect(bytes.subarray(0, 5).toString(), "firma PDF").toBe("%PDF-");
  expect(download.suggestedFilename()).toMatch(/\.pdf$/);
  return `PDF descargado (${bytes.length} bytes, firma %PDF-), archivo sugerido «${download.suggestedFilename()}».`;
}

/** Abre la versión HTML accesible en otra pestaña y comprueba estructura semántica mínima. */
export async function abrirReporteHtml(page: Page, enlace: Locator, titulo: string): Promise<string> {
  const [popup] = await Promise.all([page.context().waitForEvent("page"), enlace.click()]);
  await popup.waitForLoadState();
  await expect(popup.getByRole("heading", { level: 1, name: titulo })).toBeVisible();
  await expect(popup.locator("html")).toHaveAttribute("lang", "es-PE");
  const tablas = await popup.getByRole("table").count();
  expect(tablas).toBeGreaterThan(0);
  await popup.waitForTimeout(800);
  await popup.close();
  return `Reporte HTML «${titulo}» con lang=es-PE y ${tablas} tabla(s) semántica(s).`;
}

/** Cierre de sesión mediante el menú de cuenta de la interfaz. */
export async function cerrarSesionUI(page: Page): Promise<void> {
  await page.getByRole("button", { name: "Menú de cuenta" }).click();
  await page.getByRole("menuitem", { name: /Cerrar sesión/ }).click();
  await page.waitForURL(/\/sign-in|\/$/);
}

// ─── Accesibilidad automática (axe-core) ─────────────────────────────────────────────────
function axeSource(): string {
  const store = path.resolve(__dirname, "../../node_modules/.pnpm");
  const dir = fs.readdirSync(store).find((name) => name.startsWith("axe-core@"));
  const file = dir ? path.join(store, dir, "node_modules/axe-core/axe.min.js") : "";
  if (!file || !fs.existsSync(file)) throw new Error("axe-core no está en node_modules/.pnpm del frontend");
  return file;
}
export interface ResultadoAxe { graves: string[]; menores: string[] }
export async function axe(page: Page): Promise<ResultadoAxe> {
  // Medición estable (como a11y-interactivos.spec.ts): sin hover del puntero ni animaciones en curso.
  await page.mouse.move(0, 0);
  await page.waitForFunction(
    () => document.getAnimations().every((a) => a.playState !== "running" || a.effect?.getTiming().iterations === Infinity),
    undefined, { timeout: 5000 },
  ).catch(() => undefined);
  await page.waitForTimeout(300);
  await page.addScriptTag({ path: axeSource() });
  type Violacion = { id: string; impact: string; n: number; nodos: string[] };
  const violaciones: Violacion[] = await page.evaluate(async () => {
    // @ts-expect-error axe se inyecta en tiempo de ejecución
    const r = await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] }, resultTypes: ["violations"] });
    type Nodo = { target: string[]; any: { data?: { fgColor?: string; bgColor?: string; contrastRatio?: number } }[] };
    return r.violations.map((v: { id: string; impact: string; nodes: Nodo[] }) => ({
      id: v.id, impact: v.impact, n: v.nodes.length,
      nodos: v.nodes.slice(0, 3).map((n) => {
        const d = n.any[0]?.data;
        return `${n.target.join(" ")}${d?.contrastRatio ? ` [${d.fgColor} sobre ${d.bgColor}, ${d.contrastRatio}:1]` : ""}`;
      }),
    }));
  });
  const fmt = (v: Violacion) => `${v.id} (${v.impact}, ${v.n} nodo/s: ${v.nodos.join("; ")})`;
  return {
    graves: violaciones.filter((v) => ["serious", "critical"].includes(v.impact)).map(fmt),
    menores: violaciones.filter((v) => !["serious", "critical"].includes(v.impact)).map(fmt),
  };
}
