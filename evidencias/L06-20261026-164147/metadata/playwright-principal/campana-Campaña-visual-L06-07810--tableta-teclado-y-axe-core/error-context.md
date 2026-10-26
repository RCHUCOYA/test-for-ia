# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: campana.spec.ts >> Campaña visual L06 >> 07 Responsive y accesibilidad: móvil, tableta, teclado y axe-core
- Location: visual/campana.spec.ts:611:7

# Error details

```
Error: 07-responsive-a11y: 3 paso(s) FAIL; evidencia en /Users/rafael/Downloads/PT2 1/Amauta/docs/evidencias/playwright-visual/L06-20261026-164147
```

# Test source

```ts
  178 |       this.fallo = nombre;
  179 |     }
  180 |     const duracion = Math.round(performance.now() - p0);
  181 |     if (actor && !actor.page.isClosed()) {
  182 |       const file = path.join(
  183 |         RUN_DIR, "screenshots", this.id,
  184 |         `${String(numero).padStart(2, "0")}-${estado === "FAIL" ? "FALLO-" : ""}${slug(nombre)}.png`,
  185 |       );
  186 |       fs.mkdirSync(path.dirname(file), { recursive: true });
  187 |       await actor.page.screenshot({ path: file }).then(() => { captura = rel(file); }).catch(() => undefined);
  188 |     }
  189 |     this.registrar(numero, nombre, opciones, estado, real, inicio, duracion, error, captura);
  190 |     if (estado === "FAIL") console.log(`    ✘ FAIL: ${error?.split("\n")[0]}`);
  191 |     return estado === "PASS";
  192 |   }
  193 | 
  194 |   /** Paso que no puede ejecutarse en este entorno (p. ej., proveedor de IA real no disponible). */
  195 |   noEjecutado(nombre: string, opciones: PasoOpciones, motivo: string, estado: "NOT_RUN" | "BLOCKED" = "NOT_RUN"): void {
  196 |     this.numero += 1;
  197 |     console.log(`  [${mmss(Date.now() - this.inicio)}] ${this.numero}. ${nombre} → ${estado}: ${motivo}`);
  198 |     this.registrar(this.numero, nombre, opciones, estado, motivo, Date.now(), 0);
  199 |   }
  200 | 
  201 |   private registrar(
  202 |     numero: number, nombre: string, o: PasoOpciones, estado: Estado, real: string,
  203 |     inicio: number, duracion: number, error?: string, captura?: string,
  204 |   ): void {
  205 |     const actor = this.actores.get(o.actor);
  206 |     this.resultados.push({ estado, nombre });
  207 |     append("metadata/pasos.jsonl", {
  208 |       run_id: RUN_ID, pasada: PASS_ID, escenario: this.id, escenario_nombre: this.nombre,
  209 |       numero, paso: nombre, actor: o.actor, rol: actor?.rol ?? "—", dispositivo: actor?.dispositivo ?? "—",
  210 |       accion: o.accion, esperado: o.esperado, real: sanitize(real), estado,
  211 |       fecha: new Date(inicio).toISOString(),
  212 |       t_escenario_ms: inicio - this.inicio,
  213 |       t_video_ms: actor && estado !== "NOT_RUN" && estado !== "BLOCKED" ? inicio - actor.contextoCreado : null,
  214 |       duracion_ms: duracion,
  215 |       url: actor && !actor.page.isClosed() ? sanitize(actor.page.url().split("?")[0]) : null,
  216 |       error: error ?? null, captura: captura ?? null,
  217 |       datos: o.datos ? JSON.parse(sanitize(JSON.stringify(o.datos))) : null,
  218 |     });
  219 |   }
  220 | 
  221 |   /** Cierra los contextos (escribe vídeos y trazas) y deja el estado final del escenario. */
  222 |   async cerrar(): Promise<void> {
  223 |     const actores = [];
  224 |     for (const actor of this.actores.values()) {
  225 |       const base = `${this.id}-${actor.id}`;
  226 |       if (!actor.page.isClosed()) {
  227 |         const file = path.join(RUN_DIR, "screenshots", this.id, `zz-estado-final-${actor.id}.png`);
  228 |         fs.mkdirSync(path.dirname(file), { recursive: true });
  229 |         await actor.page.screenshot({ path: file }).catch(() => undefined);
  230 |       }
  231 |       const traza = path.join(RUN_DIR, "traces", `${base}.zip`);
  232 |       await actor.context.tracing.stop({ path: traza }).catch(() => undefined);
  233 |       const video = actor.page.video();
  234 |       const cierre = Date.now();
  235 |       await actor.context.close();
  236 |       let videoFinal: string | undefined;
  237 |       if (video) {
  238 |         const crudo = await video.path().catch(() => undefined);
  239 |         if (crudo && fs.existsSync(crudo)) {
  240 |           videoFinal = path.join(RUN_DIR, "videos", `${base}.webm`);
  241 |           fs.renameSync(crudo, videoFinal);
  242 |         }
  243 |       }
  244 |       const videosEmergentes: string[] = [];
  245 |       for (const [i, emergente] of actor.emergentes.entries()) {
  246 |         const crudo = await emergente.video()?.path().catch(() => undefined);
  247 |         if (crudo && fs.existsSync(crudo)) {
  248 |           const destino = path.join(RUN_DIR, "videos", `${base}-emergente-${i + 1}.webm`);
  249 |           fs.renameSync(crudo, destino);
  250 |           videosEmergentes.push(rel(destino));
  251 |         }
  252 |       }
  253 |       if (videoFinal || fs.existsSync(traza)) {
  254 |         await test.info().attach(`evidencia ${base}`, {
  255 |           contentType: "application/json",
  256 |           body: JSON.stringify({ video: videoFinal ? rel(videoFinal) : null, traza: rel(traza) }),
  257 |         }).catch(() => undefined);
  258 |       }
  259 |       actores.push({
  260 |         actor: actor.id, rol: actor.rol, dispositivo: actor.dispositivo,
  261 |         video: videoFinal ? rel(videoFinal) : null, traza: fs.existsSync(traza) ? rel(traza) : null,
  262 |         videos_emergentes: videosEmergentes,
  263 |         contexto_creado: new Date(actor.contextoCreado).toISOString(),
  264 |         desfase_creacion_contexto_ms: actor.contextoCreado - actor.antesDeCrearContexto,
  265 |         desfase_primera_pagina_ms: actor.paginaCreada - actor.contextoCreado,
  266 |         duracion_esperada_video_ms: cierre - actor.contextoCreado,
  267 |       });
  268 |     }
  269 |     const conteo = (e: Estado) => this.resultados.filter((r) => r.estado === e).length;
  270 |     append("metadata/escenarios.jsonl", {
  271 |       run_id: RUN_ID, pasada: PASS_ID, escenario: this.id, nombre: this.nombre, evento: "fin",
  272 |       fecha: new Date().toISOString(), duracion_ms: Date.now() - this.inicio, actores,
  273 |       pass: conteo("PASS"), fail: conteo("FAIL"), blocked: conteo("BLOCKED"), not_run: conteo("NOT_RUN"),
  274 |       sincronizacion: "El vídeo de cada actor empieza al crear su contexto; t_video = inicio del paso − creación del contexto. Precisión aproximada (±1 s): la primera imagen se graba al abrir la página.",
  275 |     });
  276 |     console.log(`  ⇒ ${this.id}: PASS ${conteo("PASS")} · FAIL ${conteo("FAIL")} · BLOCKED ${conteo("BLOCKED")} · NOT_RUN ${conteo("NOT_RUN")}`);
  277 |     if (conteo("FAIL")) {
> 278 |       throw new Error(`${this.id}: ${conteo("FAIL")} paso(s) FAIL; evidencia en ${RUN_DIR}`);
      |             ^ Error: 07-responsive-a11y: 3 paso(s) FAIL; evidencia en /Users/rafael/Downloads/PT2 1/Amauta/docs/evidencias/playwright-visual/L06-20261026-164147
  279 |     }
  280 |   }
  281 | }
  282 | 
```