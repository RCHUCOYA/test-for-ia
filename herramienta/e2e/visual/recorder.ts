/**
 * AMAUTAIA VISUAL QA RECORDER (L06)
 *
 * Cada escenario crea sus propios contextos («actores»): así se conoce el instante en que empieza
 * cada vídeo (el vídeo de Playwright comienza al crear el contexto) y la cronología de pasos se
 * expresa en tiempo del vídeo. Cada paso queda en metadata/pasos.jsonl con su estado
 * PASS / FAIL / BLOCKED / NOT_RUN, duración, URL y rutas de vídeo, traza y captura.
 *
 * Política: esta campaña OBSERVA. Un fallo se registra con evidencia y el escenario continúa
 * marcando como BLOCKED los pasos que dependían de él; no se corrige el producto.
 */
import { test, type Browser, type BrowserContext, type Page } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";
import { performance } from "node:perf_hooks";

export type Estado = "PASS" | "FAIL" | "BLOCKED" | "NOT_RUN";

export const RUN_DIR = process.env.VISUAL_RUN_DIR as string;
export const RUN_ID = path.basename(RUN_DIR ?? "sin-ejecucion");
export const PASS_ID = process.env.VISUAL_PASS ?? "principal";
const DIRS = ["videos", "traces", "screenshots", "logs", "reportes", "metadata", "descargas"];
for (const dir of DIRS) fs.mkdirSync(path.join(RUN_DIR, dir), { recursive: true });

// ─── Saneado: ningún secreto en logs, informes ni trazas ─────────────────────────────────
const secrets = new Set<string>();
export function registerSecret(value: string): void {
  if (value && value.length >= 6) secrets.add(value);
}
export function sanitize(text: string): string {
  let out = text;
  for (const secret of secrets) out = out.split(secret).join("[REDACTADO]");
  return out
    .replace(/eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}/g, "[JWT REDACTADO]")
    .replace(/(Bearer\s+)[A-Za-z0-9._~+/=-]+/gi, "$1[REDACTADO]")
    .replace(/(amauta_session=)[^;\s"]+/g, "$1[REDACTADO]")
    .replace(/("?(?:access_token|csrf_token|password|X-CSRF-Token)"?\s*[:=]\s*"?)[^",}\s]+/gi, "$1[REDACTADO]");
}

function rel(file: string): string {
  return path.relative(RUN_DIR, file).split(path.sep).join("/");
}
function slug(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase()
    .replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 48);
}
export function mmss(ms: number): string {
  const total = Math.max(0, Math.floor(ms / 1000));
  const h = Math.floor(total / 3600), m = Math.floor((total % 3600) / 60), s = total % 60;
  const pad = (n: number) => String(n).padStart(2, "0");
  return h ? `${pad(h)}:${pad(m)}:${pad(s)}` : `${pad(m)}:${pad(s)}`;
}
function append(file: string, data: unknown): void {
  fs.appendFileSync(path.join(RUN_DIR, file), JSON.stringify(data) + "\n");
}

interface Actor {
  id: string;
  rol: string;
  context: BrowserContext;
  page: Page;
  antesDeCrearContexto: number;
  contextoCreado: number;
  paginaCreada: number;
  dispositivo: string;
  emergentes: Page[];
}

export interface PasoOpciones {
  actor: string;
  accion: string;
  esperado: string;
  datos?: Record<string, unknown>;
}

export class Escenario {
  readonly inicio = Date.now();
  private readonly actores = new Map<string, Actor>();
  private numero = 0;
  private fallo: string | null = null;
  readonly resultados: { estado: Estado; nombre: string }[] = [];

  constructor(readonly id: string, readonly nombre: string, private readonly browser: Browser) {
    append("metadata/escenarios.jsonl", {
      run_id: RUN_ID, pasada: PASS_ID, escenario: id, nombre, evento: "inicio",
      fecha: new Date(this.inicio).toISOString(),
    });
    console.log(`\n══ ${id} · ${nombre} ══`);
  }

  /** Crea un contexto con vídeo y traza. Devuelve su página. */
  async actor(
    id: string, rol: string,
    opciones: {
      viewport?: { width: number; height: number }; isMobile?: boolean; hasTouch?: boolean; dispositivo?: string;
      reducedMotion?: "reduce" | "no-preference";
      baseURL?: string;
    } = {},
  ): Promise<Page> {
    const viewport = opciones.viewport ?? { width: 1366, height: 768 };
    const antesDeCrearContexto = Date.now();
    const context = await this.browser.newContext({
      baseURL: opciones.baseURL ?? "http://127.0.0.1:3300",
      viewport,
      isMobile: opciones.isMobile,
      hasTouch: opciones.hasTouch,
      reducedMotion: opciones.reducedMotion,
      acceptDownloads: true,
      locale: "es-PE",
      recordVideo: { dir: path.join(RUN_DIR, "videos", "_crudos"), size: viewport },
    });
    const contextoCreado = Date.now();
    await context.tracing.start({ screenshots: true, snapshots: true, sources: false, title: `${this.id} ${id}` });
    const page = await context.newPage();
    // Chromium no emite fotogramas de una página en blanco: sin este pintado inicial, el vídeo de un
    // actor que espera empezaría con su primera navegación y las marcas de tiempo quedarían desplazadas.
    await page.setContent(
      `<main style="font:600 22px system-ui;display:grid;place-items:center;height:100vh;margin:0;background:#f1f5f9;color:#0f172a">`
      + `<p>${this.id} · actor «${id}» (${rol}) — en espera</p></main>`,
    );
    const paginaCreada = Date.now();
    const log = `logs/${this.id}-${id}.jsonl`;
    const ahora = () => ({ fecha: new Date().toISOString(), escenario: this.id, actor: id });
    page.on("console", (m) => {
      if (["error", "warning"].includes(m.type())) {
        append(log, { ...ahora(), tipo: `consola.${m.type()}`, texto: sanitize(m.text()).slice(0, 600) });
      }
    });
    page.on("pageerror", (e) => append(log, { ...ahora(), tipo: "error_js", texto: sanitize(`${e.name}: ${e.message}`).slice(0, 600) }));
    page.on("requestfailed", (r) => append(log, {
      ...ahora(), tipo: "peticion_fallida", metodo: r.method(), url: sanitize(r.url().split("?")[0]),
      error: r.failure()?.errorText ?? "",
    }));
    page.on("response", (r) => {
      if (r.status() >= 400) {
        append(log, { ...ahora(), tipo: "http", estado: r.status(), metodo: r.request().method(), url: sanitize(r.url().split("?")[0]) });
      }
    });
    const emergentes: Page[] = [];
    context.on("page", (p) => { if (p !== page) emergentes.push(p); });
    this.actores.set(id, {
      id, rol, context, page, antesDeCrearContexto, contextoCreado, paginaCreada, emergentes,
      dispositivo: opciones.dispositivo ?? `escritorio ${viewport.width}x${viewport.height}`,
    });
    return page;
  }

  page(actor: string): Page {
    const found = this.actores.get(actor);
    if (!found) throw new Error(`Actor desconocido: ${actor}`);
    return found.page;
  }

  /** Abre un grupo de pasos independiente: un fallo anterior deja de bloquear los pasos siguientes. */
  grupo(): void {
    this.fallo = null;
  }

  /** Ejecuta un paso cronometrado. Si un paso anterior falló, este queda BLOCKED sin ejecutarse. */
  async paso(nombre: string, opciones: PasoOpciones, accion: () => Promise<string | void>): Promise<boolean> {
    const actor = this.actores.get(opciones.actor);
    this.numero += 1;
    const numero = this.numero;
    if (this.fallo) {
      this.registrar(numero, nombre, opciones, "BLOCKED", `No ejecutado: depende del paso fallido «${this.fallo}».`, Date.now(), 0);
      return false;
    }
    const inicio = Date.now();
    const p0 = performance.now();
    console.log(`  [${mmss(inicio - this.inicio)} | vídeo ${actor ? mmss(inicio - actor.contextoCreado) : "--:--"}] ${numero}. ${nombre}`);
    let estado: Estado = "PASS";
    let real = "";
    let error: string | undefined;
    let captura: string | undefined;
    try {
      await test.step(`${numero}. ${nombre}`, async () => {
        real = (await accion()) ?? "Comportamiento conforme a lo esperado.";
      });
    } catch (e) {
      estado = "FAIL";
      error = sanitize(e instanceof Error ? e.message : String(e)).slice(0, 1500);
      real = "No se cumplió la expectativa (ver error técnico).";
      this.fallo = nombre;
    }
    const duracion = Math.round(performance.now() - p0);
    if (actor && !actor.page.isClosed()) {
      const file = path.join(
        RUN_DIR, "screenshots", this.id,
        `${String(numero).padStart(2, "0")}-${estado === "FAIL" ? "FALLO-" : ""}${slug(nombre)}.png`,
      );
      fs.mkdirSync(path.dirname(file), { recursive: true });
      await actor.page.screenshot({ path: file }).then(() => { captura = rel(file); }).catch(() => undefined);
    }
    this.registrar(numero, nombre, opciones, estado, real, inicio, duracion, error, captura);
    if (estado === "FAIL") console.log(`    ✘ FAIL: ${error?.split("\n")[0]}`);
    return estado === "PASS";
  }

  /** Paso que no puede ejecutarse en este entorno (p. ej., proveedor de IA real no disponible). */
  noEjecutado(nombre: string, opciones: PasoOpciones, motivo: string, estado: "NOT_RUN" | "BLOCKED" = "NOT_RUN"): void {
    this.numero += 1;
    console.log(`  [${mmss(Date.now() - this.inicio)}] ${this.numero}. ${nombre} → ${estado}: ${motivo}`);
    this.registrar(this.numero, nombre, opciones, estado, motivo, Date.now(), 0);
  }

  private registrar(
    numero: number, nombre: string, o: PasoOpciones, estado: Estado, real: string,
    inicio: number, duracion: number, error?: string, captura?: string,
  ): void {
    const actor = this.actores.get(o.actor);
    this.resultados.push({ estado, nombre });
    append("metadata/pasos.jsonl", {
      run_id: RUN_ID, pasada: PASS_ID, escenario: this.id, escenario_nombre: this.nombre,
      numero, paso: nombre, actor: o.actor, rol: actor?.rol ?? "—", dispositivo: actor?.dispositivo ?? "—",
      accion: o.accion, esperado: o.esperado, real: sanitize(real), estado,
      fecha: new Date(inicio).toISOString(),
      t_escenario_ms: inicio - this.inicio,
      t_video_ms: actor && estado !== "NOT_RUN" && estado !== "BLOCKED" ? inicio - actor.contextoCreado : null,
      duracion_ms: duracion,
      url: actor && !actor.page.isClosed() ? sanitize(actor.page.url().split("?")[0]) : null,
      error: error ?? null, captura: captura ?? null,
      datos: o.datos ? JSON.parse(sanitize(JSON.stringify(o.datos))) : null,
    });
  }

  /** Cierra los contextos (escribe vídeos y trazas) y deja el estado final del escenario. */
  async cerrar(): Promise<void> {
    const actores = [];
    for (const actor of this.actores.values()) {
      const base = `${this.id}-${actor.id}`;
      if (!actor.page.isClosed()) {
        const file = path.join(RUN_DIR, "screenshots", this.id, `zz-estado-final-${actor.id}.png`);
        fs.mkdirSync(path.dirname(file), { recursive: true });
        await actor.page.screenshot({ path: file }).catch(() => undefined);
      }
      const traza = path.join(RUN_DIR, "traces", `${base}.zip`);
      await actor.context.tracing.stop({ path: traza }).catch(() => undefined);
      const video = actor.page.video();
      const cierre = Date.now();
      await actor.context.close();
      let videoFinal: string | undefined;
      if (video) {
        const crudo = await video.path().catch(() => undefined);
        if (crudo && fs.existsSync(crudo)) {
          videoFinal = path.join(RUN_DIR, "videos", `${base}.webm`);
          fs.renameSync(crudo, videoFinal);
        }
      }
      const videosEmergentes: string[] = [];
      for (const [i, emergente] of actor.emergentes.entries()) {
        const crudo = await emergente.video()?.path().catch(() => undefined);
        if (crudo && fs.existsSync(crudo)) {
          const destino = path.join(RUN_DIR, "videos", `${base}-emergente-${i + 1}.webm`);
          fs.renameSync(crudo, destino);
          videosEmergentes.push(rel(destino));
        }
      }
      if (videoFinal || fs.existsSync(traza)) {
        await test.info().attach(`evidencia ${base}`, {
          contentType: "application/json",
          body: JSON.stringify({ video: videoFinal ? rel(videoFinal) : null, traza: rel(traza) }),
        }).catch(() => undefined);
      }
      actores.push({
        actor: actor.id, rol: actor.rol, dispositivo: actor.dispositivo,
        video: videoFinal ? rel(videoFinal) : null, traza: fs.existsSync(traza) ? rel(traza) : null,
        videos_emergentes: videosEmergentes,
        contexto_creado: new Date(actor.contextoCreado).toISOString(),
        desfase_creacion_contexto_ms: actor.contextoCreado - actor.antesDeCrearContexto,
        desfase_primera_pagina_ms: actor.paginaCreada - actor.contextoCreado,
        duracion_esperada_video_ms: cierre - actor.contextoCreado,
      });
    }
    const conteo = (e: Estado) => this.resultados.filter((r) => r.estado === e).length;
    append("metadata/escenarios.jsonl", {
      run_id: RUN_ID, pasada: PASS_ID, escenario: this.id, nombre: this.nombre, evento: "fin",
      fecha: new Date().toISOString(), duracion_ms: Date.now() - this.inicio, actores,
      pass: conteo("PASS"), fail: conteo("FAIL"), blocked: conteo("BLOCKED"), not_run: conteo("NOT_RUN"),
      sincronizacion: "El vídeo de cada actor empieza al crear su contexto; t_video = inicio del paso − creación del contexto. Precisión aproximada (±1 s): la primera imagen se graba al abrir la página.",
    });
    console.log(`  ⇒ ${this.id}: PASS ${conteo("PASS")} · FAIL ${conteo("FAIL")} · BLOCKED ${conteo("BLOCKED")} · NOT_RUN ${conteo("NOT_RUN")}`);
    if (conteo("FAIL")) {
      throw new Error(`${this.id}: ${conteo("FAIL")} paso(s) FAIL; evidencia en ${RUN_DIR}`);
    }
  }
}
