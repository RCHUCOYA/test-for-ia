/**
 * Regresiones específicas L07 de los defectos BUG-L06-001…005, con el recorder de L06.
 * Cada escenario se graba por separado (vídeo, traza y cronología propios) antes de repetir la
 * campaña integral. Datos 100 % sintéticos sobre la BD aislada del E2E; sin proveedor de IA.
 */
import { test, expect, type Page } from "@playwright/test";
import { Escenario } from "./recorder";
import {
  API, axe, credenciales, email, iniciarSesion, onboarding, registrarConRol, registrarPorInterfaz, reposo, responder,
} from "./helpers";

const ORIGEN = "http://127.0.0.1:3300";
const ANCHOS = [320, 360, 390, 640, 768, 820, 1024, 1280, 1366];

/** Recorre la página completa para que el contenido con animación de entrada (whileInView) aparezca. */
async function recorrer(page: Page): Promise<void> {
  const alto = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < alto; y += 400) {
    await page.evaluate((top) => window.scrollTo(0, top), y);
    await page.waitForTimeout(150);
  }
}

async function axeSinGraves(page: Page, vista: string): Promise<string> {
  const r = await axe(page);
  expect(r.graves, `violaciones serias/críticas en ${vista}`).toEqual([]);
  return `axe (WCAG 2.0–2.2 A/AA) en ${vista}: 0 serias/críticas; menores: ${r.menores.length ? r.menores.join(", ") : "ninguna"}.`;
}

test.describe("Regresiones L07", () => {
  test("R1 BUG-L06-001: redirección en el mismo origen, sin bloqueos CSP y destino conservado", async ({ browser }) => {
    const e = new Escenario("R1-bug001", "Redirección del middleware, host y CSP", browser);
    try {
      const page = await e.actor("visitante", "anónimo");
      const S = (n: string, a: string, x: string, f: () => Promise<string | void>) => e.paso(n, { actor: "visitante", accion: a, esperado: x }, f);
      const csp: string[] = [];
      page.on("console", (m) => { if (/Content Security Policy/.test(m.text())) csp.push(m.text()); });

      await S("Ruta privada sin sesión por 127.0.0.1", "goto /dashboard", "Redirige a 127.0.0.1:3300/sign-in (no a localhost) con next=/dashboard", async () => {
        await page.goto("/dashboard");
        await page.waitForURL(/\/sign-in/);
        const url = new URL(page.url());
        expect(url.host).toBe("127.0.0.1:3300");
        expect(url.searchParams.get("next")).toBe("/dashboard");
        return `URL final ${url.host}${url.pathname}${url.search}.`;
      });
      e.grupo();
      await S("Portada sin violaciones CSP", "goto / y recargar (precargas de rutas protegidas)", "0 mensajes de CSP en consola", async () => {
        csp.length = 0;
        await page.goto("/");
        await reposo(page);
        await page.reload();
        await page.waitForTimeout(2500);
        expect(csp, "violaciones CSP").toEqual([]);
        return "0 violaciones de CSP en consola tras cargar y recargar la portada (L06: 2).";
      });
      e.grupo();
      await S("Cabeceras de redirección", "GET /dashboard sin seguir redirecciones (normal y con X-Forwarded-Host arbitrario)", "Location en el mismo origen; X-Forwarded-Host de un cliente ignorado", async () => {
        const normal = await page.request.get(`${ORIGEN}/dashboard`, { maxRedirects: 0 });
        const forjado = await page.request.get(`${ORIGEN}/dashboard`, { maxRedirects: 0, headers: { "X-Forwarded-Host": "atacante.example" } });
        for (const r of [normal, forjado]) {
          expect(r.status()).toBe(307);
          expect(new URL(r.headers().location, ORIGEN).origin).toBe(ORIGEN);
        }
        return `Location normal «${normal.headers().location}»; con X-Forwarded-Host forjado «${forjado.headers().location}».`;
      });
      e.grupo();
      await S("Estudiante con perfil completo", "registro e onboarding; después se borran las cookies", "Cuenta lista y sin sesión en el navegador", async () => {
        await registrarPorInterfaz(page, "Estudiante R1", email("r1"));
        await onboarding(page, "Estudiante R1", "16");
        await page.context().clearCookies();
      });
      await S("Volver al destino tras iniciar sesión", "sin sesión abre /carreras → inicia sesión", "Vuelve a /carreras en 127.0.0.1:3300", async () => {
        await page.goto("/carreras");
        await page.waitForURL(/\/sign-in\?next=%2Fcarreras/);
        await page.getByLabel("Correo electrónico").fill(email("r1"));
        await page.getByLabel("Contraseña", { exact: true }).fill(credenciales().password);
        await page.getByRole("button", { name: "Ingresar a mi cuenta" }).click();
        await page.waitForURL((url) => !url.pathname.startsWith("/sign-in"));
        const url = new URL(page.url());
        expect(url.pathname).toBe("/carreras");
        expect(url.host).toBe("127.0.0.1:3300");
        return `Tras iniciar sesión: ${url.host}${url.pathname} (L06: el destino no se conservaba).`;
      });
      e.grupo();
      await S("Destino externo rechazado", "abrir /sign-in?next=//atacante.example e iniciar sesión", "Queda en la aplicación (sin open redirect)", async () => {
        await page.context().clearCookies();
        await page.goto("/sign-in?next=//atacante.example");
        await page.getByLabel("Correo electrónico").fill(email("r1"));
        await page.getByLabel("Contraseña", { exact: true }).fill(credenciales().password);
        await page.getByRole("button", { name: "Ingresar a mi cuenta" }).click();
        await page.waitForURL((url) => !url.pathname.startsWith("/sign-in"));
        expect(new URL(page.url()).origin).toBe(ORIGEN);
        return `Destino final ${new URL(page.url()).pathname} en ${ORIGEN}.`;
      });
    } finally {
      await e.cerrar();
    }
  });

  test("R2 BUG-L06-002: subida de material desde la administración", async ({ browser }) => {
    const e = new Escenario("R2-bug002", "Subida de material a la base de conocimiento", browser);
    try {
      const page = await e.actor("admin", "admin");
      const S = (n: string, a: string, x: string, f: () => Promise<string | void>) => e.paso(n, { actor: "admin", accion: a, esperado: x }, f);
      const titulo = `Material sintético R2 ${credenciales().run}`;
      const contenido = `Documento sintético de la regresión L07 (${credenciales().run}). Ingeniería de Sistemas estudia software.\n`;
      const archivo = { name: "material-r2.txt", mimeType: "text/plain", buffer: Buffer.from(contenido) };
      const form = page.locator("form").filter({ has: page.locator("#title") });

      await S("Alta y acceso del administrador", "alta sintética con rol admin", "Entra al área privada", async () => {
        await registrarConRol(page, "Admin R2", email("admin-r2"), "admin");
        await iniciarSesion(page, email("admin-r2"));
      });
      await S("Subir un .txt sintético", "formulario «Subir material»", "HTTP 201 y aviso de éxito anunciado (role=status)", async () => {
        await page.goto("/admin/knowledge-base");
        await form.locator("#title").fill(titulo);
        await form.locator("#file").setInputFiles(archivo);
        const [respuesta] = await Promise.all([
          page.waitForResponse((r) => r.url().includes("/admin/materiales") && r.request().method() === "POST"),
          form.locator("button[type=submit]").click(),
        ]);
        expect(respuesta.status()).toBe(201);
        const estado = form.getByRole("status").filter({ hasText: "subido" });
        await expect(estado).toBeVisible();
        return `POST /admin/materiales → ${respuesta.status()}; aviso: «${(await estado.innerText()).trim()}».`;
      });
      await S("El documento aparece en la base de conocimiento", "«Actualizar» y buscar el título", "El título figura en «Documentos cargados»", async () => {
        await page.getByRole("button", { name: "Actualizar" }).click();
        await expect(page.getByText(titulo).first()).toBeVisible();
      });
      await S("Estado de procesamiento sin proveedor de IA", "consultar el documento (GET /kb/documentos)", "Guardado; procesamiento en ERROR con motivo claro y reprocesable (entorno sin embeddings)", async () => {
        await expect.poll(async () => {
          const docs = await (await page.request.get(`${API}/kb/documentos`)).json();
          return docs.find((d: { title: string }) => d.title === titulo)?.status;
        }, { timeout: 20_000 }).toBe("error");
        const docs = await (await page.request.get(`${API}/kb/documentos`)).json();
        const doc = docs.find((d: { title: string }) => d.title === titulo);
        expect(doc.error_message).toBe("No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.");
        return `status=${doc.status}; error_message «${doc.error_message}». El éxito con embeddings se prueba en tests/integration/test_admin_materiales.py.`;
      });
      e.grupo();
      await S("Archivo duplicado", "subir el mismo contenido con otro título", "HTTP 409 y mensaje preciso en español anunciado (role=alert)", async () => {
        await form.locator("#title").fill(`${titulo} (copia)`);
        await form.locator("#file").setInputFiles(archivo);
        const [respuesta] = await Promise.all([
          page.waitForResponse((r) => r.url().includes("/admin/materiales") && r.request().method() === "POST"),
          form.locator("button[type=submit]").click(),
        ]);
        expect(respuesta.status()).toBe(409);
        const alerta = form.getByRole("alert").filter({ hasText: "Ya existe un documento con el mismo contenido." });
        await expect(alerta).toBeVisible();
        await expect(page.getByText(/Failed to fetch|Could not reach/)).toHaveCount(0);
        return `POST → 409; alerta: «${(await alerta.innerText()).trim()}».`;
      });
      e.grupo();
      await S("Tipo no admitido", "subir un .exe sintético", "HTTP 422 con mensaje en español anunciado (role=alert)", async () => {
        await form.locator("#title").fill(`${titulo} exe`);
        await form.locator("#file").setInputFiles({ name: "programa.exe", mimeType: "application/x-msdownload", buffer: Buffer.from("MZ") });
        await form.locator("button[type=submit]").click();
        const alerta = form.getByRole("alert").filter({ hasText: "Tipo de archivo no soportado" });
        await expect(alerta).toBeVisible();
        const texto = (await alerta.innerText()).trim();
        expect(texto).not.toMatch(/Failed to fetch|Could not reach|Error interno/);
        return `Mensaje: «${texto}».`;
      });
    } finally {
      await e.cerrar();
    }
  });

  test("R3 BUG-L06-003: sin desborde horizontal en nueve anchos", async ({ browser }) => {
    const e = new Escenario("R3-bug003", "Diseño adaptable de la portada y el acceso", browser);
    try {
      const page = await e.actor("visitante", "anónimo", { viewport: { width: 1366, height: 1024 }, dispositivo: "anchos 320–1366 px (viewport variable)" });
      for (const ancho of ANCHOS) {
        e.grupo();
        await e.paso(`Portada a ${ancho} px`, { actor: "visitante", accion: `viewport ${ancho}x1024, recorrer / hasta el pie`, esperado: "scrollWidth ≤ innerWidth + 1 px" }, async () => {
          await page.setViewportSize({ width: ancho, height: 1024 });
          await page.goto("/");
          await reposo(page);
          await recorrer(page);
          await page.locator("footer").scrollIntoViewIfNeeded();
          await page.waitForTimeout(500);
          const d = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
          expect(d, `desborde a ${ancho} px`).toBeLessThanOrEqual(1);
          return `Desborde ${d} px a ${ancho} px (L06: 11 px a 768).`;
        });
      }
      for (const ruta of ["/sign-in", "/sign-up"]) {
        e.grupo();
        await e.paso(`${ruta} a 768 px`, { actor: "visitante", accion: `viewport 768x1024, ${ruta}`, esperado: "Sin desborde horizontal" }, async () => {
          await page.setViewportSize({ width: 768, height: 1024 });
          await page.goto(ruta);
          await reposo(page);
          const d = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
          expect(d).toBeLessThanOrEqual(1);
        });
      }
    } finally {
      await e.cerrar();
    }
  });

  test("R4 BUG-L06-004: panel con tareas completadas (contraste)", async ({ browser }) => {
    const e = new Escenario("R4-bug004", "Panel del estudiante con tareas completadas", browser);
    try {
      const page = await e.actor("estudiante", "estudiante", { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, dispositivo: "móvil 390x844 (táctil)" });
      const S = (n: string, a: string, x: string, f: () => Promise<string | void>) => e.paso(n, { actor: "estudiante", accion: a, esperado: x }, f);
      await S("Registro y onboarding", "registro por interfaz, onboarding 5.º", "Llega a /dashboard", async () => {
        await registrarPorInterfaz(page, "Estudiante R4", email("r4"));
        await onboarding(page, "Estudiante R4", "16");
      });
      await S("Completar el cuestionario", "consentimiento y 40 respuestas", "Resultados disponibles", async () => {
        await page.goto("/evaluacion");
        await page.locator("#consentimiento-leido").check();
        await page.getByRole("button", { name: "Aceptar y continuar" }).click();
        await expect(page.locator("form fieldset")).toHaveCount(40);
        await responder(page, 0, 40);
        await page.locator("form button[type=submit]").click();
        await page.waitForURL(/\/resultados\?evaluation_id=/);
      });
      await S("Tarea completada en el panel", "abrir /dashboard", "«Completar test vocacional» tachada, anunciada como «Hecho» y con contraste ≥ 4,5:1", async () => {
        await page.goto("/dashboard");
        await reposo(page);
        const item = page.locator("span.line-through", { hasText: "Completar test vocacional" });
        await expect(item).toBeVisible();
        await item.scrollIntoViewIfNeeded();
        await expect(item).toContainText("Hecho:");
        const color = await item.evaluate((el) => getComputedStyle(el).color);
        return `Color calculado ${color} (slate-600 ≈ 7,58:1 sobre blanco; L06: slate-400, 2,56:1).`;
      });
      for (const [vista, viewport] of [["móvil 390 px", { width: 390, height: 844 }], ["escritorio 1366 px", { width: 1366, height: 768 }]] as const) {
        e.grupo();
        await S(`axe-core: panel con tareas completadas (${vista})`, `axe sobre /dashboard a ${viewport.width} px`, "0 violaciones serias o críticas", async () => {
          await page.setViewportSize(viewport);
          await page.goto("/dashboard");
          await reposo(page);
          await recorrer(page);
          return axeSinGraves(page, `panel con tareas completadas (${vista})`);
        });
      }
    } finally {
      await e.cerrar();
    }
  });

  test("R5 BUG-L06-005: contraste de la portada con animaciones", async ({ browser }) => {
    const e = new Escenario("R5-bug005", "Portada recorrida completa (whileInView) con y sin movimiento reducido", browser);
    try {
      const combinaciones = [
        ["escritorio", { width: 1366, height: 768 }, "no-preference"],
        ["escritorio-reducido", { width: 1366, height: 768 }, "reduce"],
        ["movil", { width: 390, height: 844 }, "no-preference"],
        ["movil-reducido", { width: 390, height: 844 }, "reduce"],
      ] as const;
      for (const [id, viewport, reducedMotion] of combinaciones) {
        const page = await e.actor(id, "anónimo", {
          viewport, reducedMotion, isMobile: viewport.width < 500, hasTouch: viewport.width < 500,
          dispositivo: `${viewport.width}x${viewport.height}, prefers-reduced-motion: ${reducedMotion}`,
        });
        e.grupo();
        await e.paso(`axe-core: portada completa (${id})`, { actor: id, accion: "recorrer / con desplazamiento y ejecutar axe", esperado: "0 violaciones serias o críticas; antetítulo con contraste suficiente" }, async () => {
          await page.goto("/");
          await reposo(page);
          await recorrer(page);
          const antetitulo = page.getByText("Capacidades de la plataforma");
          await antetitulo.scrollIntoViewIfNeeded();
          await expect(antetitulo).toBeVisible();
          const color = await antetitulo.evaluate((el) => getComputedStyle(el).color);
          const detalle = await axeSinGraves(page, `portada (${id})`);
          return `${detalle} Antetítulo: ${color} (emerald-400, 8,69:1; L06: 3,04:1).`;
        });
      }
    } finally {
      await e.cerrar();
    }
  });

  test("R6 OBS-L07-01: favicon y metadatos de iconos", async ({ browser }) => {
    const e = new Escenario("R6-favicon", "Favicon con la marca actual", browser);
    try {
      const page = await e.actor("visitante", "anónimo");
      const S = (n: string, a: string, x: string, f: () => Promise<string | void>) => e.paso(n, { actor: "visitante", accion: a, esperado: x }, f);
      const errores: string[] = [];
      // Solo recursos del frontend: el 401 de /auth/me en la API sin sesión es el comportamiento esperado
      page.on("response", (r) => { if (r.status() >= 400 && r.url().startsWith(ORIGEN)) errores.push(`${r.status()} ${r.url()}`); });
      await S("Portada sin respuestas 4xx del frontend", "abrir / y esperar la carga", "Ninguna respuesta 4xx del frontend (L07: 404 de /favicon.ico en cada carga)", async () => {
        await page.goto("/");
        await reposo(page);
        await page.waitForTimeout(1500);
        expect(errores).toEqual([]);
      });
      await S("Metadatos de iconos", "leer <link rel=icon> y apple-touch-icon", "favicon.ico, icon.svg y apple-icon.png declarados", async () => {
        const enlaces = await page.locator('link[rel="icon"], link[rel="apple-touch-icon"]').evaluateAll((ls) =>
          ls.map((l) => `${l.getAttribute("rel")} ${l.getAttribute("type")} ${(l.getAttribute("href") ?? "").split("?")[0]}`));
        expect(enlaces.join(" | ")).toContain("/favicon.ico");
        expect(enlaces.join(" | ")).toContain("/icon.svg");
        expect(enlaces.join(" | ")).toContain("/apple-icon.png");
        return enlaces.join(" | ");
      });
      await S("Archivos de icono", "GET /favicon.ico, /icon.svg y /apple-icon.png", "HTTP 200 con tipo de imagen", async () => {
        const res = [];
        for (const [ruta, tipo] of [["/favicon.ico", "image/x-icon"], ["/icon.svg", "image/svg+xml"], ["/apple-icon.png", "image/png"]]) {
          const r = await page.request.get(ruta);
          expect(r.status(), ruta).toBe(200);
          expect(r.headers()["content-type"]).toContain(tipo);
          res.push(`${ruta} ${r.status()} ${r.headers()["content-type"]}`);
        }
        await page.goto("/icon.svg");
        await page.waitForTimeout(1200);
        return res.join(" · ");
      });
    } finally {
      await e.cerrar();
    }
  });

  test("R7 Ingesta: estados de error y recuperación en la base de conocimiento", async ({ browser }) => {
    const e = new Escenario("R7-ingesta", "Estado de error visible, reproceso y borrado", browser);
    try {
      const page = await e.actor("admin", "admin");
      const S = (n: string, a: string, x: string, f: () => Promise<string | void>) => e.paso(n, { actor: "admin", accion: a, esperado: x }, f);
      const titulo = `Material sintético R7 ${credenciales().run}`;
      const fila = () => page.locator("div", { has: page.getByText(titulo, { exact: true }) }).filter({ has: page.getByRole("button", { name: /Eliminar/ }) }).last();
      await S("Alta y acceso del administrador", "alta sintética con rol admin", "Entra al área privada", async () => {
        await registrarConRol(page, "Admin R7", email("admin-r7"), "admin");
        await iniciarSesion(page, email("admin-r7"));
      });
      await S("Subir material", "formulario «Subir material» con .txt sintético", "HTTP 201 y aviso «subido»", async () => {
        await page.goto("/admin/knowledge-base");
        const form = page.locator("form").filter({ has: page.locator("#title") });
        await form.locator("#title").fill(titulo);
        await form.locator("#file").setInputFiles({ name: "r7.txt", mimeType: "text/plain", buffer: Buffer.from(`Texto sintético R7 ${credenciales().run}.\n`) });
        const [r] = await Promise.all([
          page.waitForResponse((x) => x.url().includes("/admin/materiales") && x.request().method() === "POST"),
          form.locator("button[type=submit]").click(),
        ]);
        expect(r.status()).toBe(201);
        await expect(form.getByRole("status").filter({ hasText: "subido" })).toBeVisible();
      });
      await S("Estado de error visible", "«Actualizar» y abrir «Ver detalle»", "Estado «Error» y «Detalle del error» con el motivo (entorno sin embeddings)", async () => {
        await expect.poll(async () => {
          await page.getByRole("button", { name: "Actualizar" }).click();
          await page.waitForTimeout(800);
          return fila().getByText("Error", { exact: true }).count();
        }, { timeout: 20_000 }).toBeGreaterThan(0);
        await fila().getByRole("button", { name: /Ver detalle/ }).click();
        const detalle = page.getByText("No hay servicio de embeddings disponible; reprocesa el documento cuando lo esté.");
        await expect(detalle).toBeVisible();
        return `Motivo mostrado: «${(await detalle.innerText()).trim()}».`;
      });
      await S("Reprocesar", "«Reprocesar» en el documento", "Petición aceptada (202); sin proveedor vuelve a ERROR con el mismo motivo", async () => {
        const [r] = await Promise.all([
          page.waitForResponse((x) => /\/kb\/documentos\/[^/]+\/procesar/.test(x.url())),
          fila().getByRole("button", { name: /Reprocesar/ }).click(),
        ]);
        expect(r.status()).toBe(202);
        await page.waitForTimeout(1500);
        await page.getByRole("button", { name: "Actualizar" }).click();
        await expect(fila().getByText("Error", { exact: true })).toBeVisible();
        return `POST …/procesar → ${r.status()}; estado final Error (recuperación completa verificada con embeddings deterministas en test_admin_materiales.py).`;
      });
      await S("Eliminar el documento", "«Eliminar» → confirmar", "HTTP 204 y el documento desaparece", async () => {
        await fila().getByRole("button", { name: /Eliminar/ }).click();
        const dialog = page.getByRole("dialog");
        const [r] = await Promise.all([
          page.waitForResponse((x) => x.url().includes("/kb/documentos/") && x.request().method() === "DELETE"),
          dialog.getByRole("button", { name: /Eliminar documento/ }).click(),
        ]);
        expect(r.status()).toBe(204);
        await expect(page.getByText(titulo, { exact: true })).toHaveCount(0);
      });
    } finally {
      await e.cerrar();
    }
  });

  test("R8 BUG-L08-001/002/003: catálogo de carreras desde la administración", async ({ browser }) => {
    const e = new Escenario("R8-carreras", "Crear carrera, gestionar salario y borrar", browser);
    try {
      const page = await e.actor("admin", "admin");
      const S = (n: string, a: string, x: string, f: () => Promise<string | void>) => e.paso(n, { actor: "admin", accion: a, esperado: x }, f);
      const nombre = `Carrera sintética R8 ${credenciales().run}`;
      const fila = () => page.locator("div.rounded-2xl", { has: page.getByText(nombre, { exact: true }) });
      const salarios = () => page.getByRole("dialog").filter({ hasText: `Salarios de ${nombre}` });
      const icono = (nombreIcono: string) => salarios().locator("button").filter({ has: page.locator(`svg.lucide-${nombreIcono}`) }).first();
      await S("Alta y acceso del administrador", "alta sintética con rol admin", "Entra al área privada", async () => {
        await registrarConRol(page, "Admin R8", email("admin-r8"), "admin");
        await iniciarSesion(page, email("admin-r8"));
      });
      await S("Crear carrera", "«Nueva carrera» con nombre, categoría y 30 parámetros (D01–D10)", "«Carrera creada.» y la carrera aparece (L07: POST /admin/carreras → 500)", async () => {
        await page.goto("/admin/carreras");
        await page.getByRole("button", { name: "Nueva carrera" }).click();
        const d = page.getByRole("dialog");
        await d.locator("#create-name").fill(nombre);
        await d.locator("#create-category").click();
        await page.getByRole("option").first().click();
        for (let i = 1; i <= 10; i++) {
          const dim = `D${String(i).padStart(2, "0")}`;
          await d.getByLabel(`Importancia de ${dim}`).fill("0.1");
          await d.getByLabel(`Nivel ideal de ${dim}`).fill("0.6");
          await d.getByLabel(`Tolerancia de ${dim}`).fill("0.25");
        }
        const [r] = await Promise.all([
          page.waitForResponse((x) => x.url().endsWith("/admin/carreras") && x.request().method() === "POST"),
          d.getByRole("button", { name: "Crear carrera" }).click(),
        ]);
        expect(r.status()).toBe(201);
        await expect(page.getByText("Carrera creada.")).toBeVisible();
        await page.getByLabel("Buscar carreras").fill(nombre);
        await expect(fila()).toBeVisible();
        return `POST /admin/carreras → ${r.status()}.`;
      });
      await S("Agregar salario", "«Salarios» → «Agregar salario» (Lima, junior, 1500–2500)", "Registro creado y listado", async () => {
        await fila().getByRole("button", { name: "Salarios" }).click();
        await salarios().getByRole("button", { name: "Agregar salario" }).click();
        const f = page.getByRole("dialog").last();
        await f.locator("#salary-region").fill("Lima");
        await f.locator("#salary-experience").click();
        await page.getByRole("option").first().click();
        await f.locator("#salary-min").fill("1500");
        await f.locator("#salary-max").fill("2500");
        const [r] = await Promise.all([
          page.waitForResponse((x) => /\/admin\/carreras\/[^/]+\/salarios$/.test(x.url()) && x.request().method() === "POST"),
          f.getByRole("button", { name: /Crear registro/ }).click(),
        ]);
        expect(r.status()).toBe(201);
        await expect(salarios().getByText("1 registros salariales")).toBeVisible();
        return `POST …/salarios → ${r.status()}; id devuelto: ${Boolean((await r.json()).id)}.`;
      });
      await S("axe: diálogo de salarios con un registro", "axe con el diálogo abierto", "0 violaciones serias o críticas (botones de icono con nombre accesible)", async () => {
        const r = await axe(page);
        expect(r.graves, "violaciones serias/críticas en el diálogo de salarios").toEqual([]);
        return `axe: 0 serias/críticas; menores: ${r.menores.length ? r.menores.join(", ") : "ninguna"}.`;
      });
      e.grupo();
      await S("Editar salario", "botón de lápiz → máximo 3000 → «Actualizar registro»", "PUT /admin/carreras/salarios/{id} → 200 (L07: …/salarios/undefined → 422)", async () => {
        await icono("pencil").click();
        const f = page.getByRole("dialog").last();
        await f.locator("#salary-max").fill("3000");
        const [r] = await Promise.all([
          page.waitForResponse((x) => /\/admin\/carreras\/salarios\//.test(x.url()) && x.request().method() === "PUT"),
          f.getByRole("button", { name: /Actualizar registro/ }).click(),
        ]);
        const url = new URL(r.url()).pathname;
        expect(url).not.toContain("undefined");
        expect(r.status()).toBe(200);
        return `PUT ${url} → ${r.status()}.`;
      });
      await S("Eliminar salario", "botón de papelera → confirmar", "DELETE → 2xx y el listado queda vacío", async () => {
        await icono("trash2").click();
        const confirmar = page.getByRole("dialog").last();
        const [r] = await Promise.all([
          page.waitForResponse((x) => /\/admin\/carreras\/salarios\//.test(x.url()) && x.request().method() === "DELETE"),
          confirmar.getByRole("button", { name: /^Eliminar/ }).click(),
        ]);
        expect(new URL(r.url()).pathname).not.toContain("undefined");
        expect(r.status()).toBeLessThan(300);
        await expect(salarios().getByText("0 registros salariales")).toBeVisible();
      });
      e.grupo();
      await S("Eliminar la carrera", "cerrar el diálogo → «Eliminar» → confirmar", "DELETE /admin/carreras/{id} → 2xx y desaparece (L07: 500 con salarios)", async () => {
        await page.keyboard.press("Escape");
        await expect(page.getByRole("dialog")).toHaveCount(0);
        await fila().getByRole("button", { name: "Eliminar" }).click();
        const [r] = await Promise.all([
          page.waitForResponse((x) => /\/admin\/carreras\/[^/]+$/.test(x.url()) && x.request().method() === "DELETE"),
          page.getByRole("dialog").getByRole("button", { name: /^Eliminar/ }).click(),
        ]);
        expect(r.status()).toBeLessThan(300);
        await expect(fila()).toHaveCount(0);
        return `DELETE /admin/carreras/{id} → ${r.status()}.`;
      });
    } finally {
      await e.cerrar();
    }
  });
});
