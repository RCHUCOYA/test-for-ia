/**
 * Campaña L06 — AMAUTAIA VISUAL QA RECORDER.
 * Escenarios independientes (un fallo no salta los siguientes) que comparten estado por disco.
 * Pasada «principal»: 01, 02, 03, 04, 06, 07. Pasada «representante» (GUARDIAN_CONSENT_REQUIRED): 05.
 * Datos 100 % sintéticos sobre la BD aislada de E2E. Sin proveedor de IA (OPENAI_API_KEY vacío).
 */
import { test, expect, type Page } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";
import { Escenario, PASS_ID, RUN_DIR } from "./recorder";
import {
  API, SESSION_COOKIE, abrirReporteHtml, axe, cerrarSesionUI, credenciales, descargarPdf, email,
  guardarEstado, iniciarSesion, leerEstado, onboarding, registrarConRol, registrarPorInterfaz, reposo, responder,
  tieneCookieSesion,
} from "./helpers";

const principal = PASS_ID === "principal";

async function desbordeHorizontal(page: Page): Promise<number> {
  return page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
}

/** Elementos visibles cuyo borde derecho supera el ancho del viewport (los más externos). */
async function elementosDesbordados(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const ancho = window.innerWidth;
    const recortado = (el: HTMLElement) => {
      for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
        const o = getComputedStyle(a).overflowX;
        if (o !== "visible" && a.getBoundingClientRect().right <= ancho + 1) return true;
      }
      return false;
    };
    const fuera = [...document.querySelectorAll<HTMLElement>("body *")].filter((el) => {
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.right > ancho + 1 && !recortado(el);
    });
    const raiz = fuera.filter((el) => !fuera.some((otro) => otro !== el && otro.contains(el)));
    return raiz.slice(0, 5).map((el) => {
      const clase = typeof el.className === "string" ? el.className.split(/\s+/).slice(0, 4).join(".") : "";
      return `${el.tagName.toLowerCase()}${clase ? "." + clase : ""} (right=${Math.round(el.getBoundingClientRect().right)}px, «${(el.textContent ?? "").trim().slice(0, 30)}»)`;
    });
  });
}

/** Navega y devuelve las respuestas 5xx observadas durante la carga. */
async function visitarSinErrores(page: Page, ruta: string): Promise<string> {
  const errores: string[] = [];
  const oyente = (r: { status(): number; url(): string }) => { if (r.status() >= 500) errores.push(`${r.status()} ${r.url().split("?")[0]}`); };
  page.on("response", oyente);
  await page.goto(ruta);
  await reposo(page);
  page.off("response", oyente);
  await expect(page.locator("main, [role=main], body").first()).toBeVisible();
  await expect(page.getByRole("heading").first()).toBeVisible();
  expect(errores, "respuestas 5xx").toEqual([]);
  return `Vista ${ruta} cargada sin respuestas 5xx; URL final ${new URL(page.url()).pathname}.`;
}

test.describe("Campaña visual L06", () => {
  test("01 Público: portada, navegación, rutas protegidas y formularios de acceso", async ({ browser }) => {
    test.skip(!principal, "Solo en la pasada principal");
    const e = new Escenario("01-publico", "Visitante sin sesión", browser);
    try {
      const page = await e.actor("visitante", "anónimo");
      const S = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "visitante", accion, esperado }, fn);

      await S("Abrir la portada", "goto /", "La portada carga con un título h1 y sin errores JavaScript", async () => {
        const errores: string[] = [];
        page.on("pageerror", (err) => errores.push(err.message));
        await page.goto("/");
        await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
        await reposo(page);
        expect(errores).toEqual([]);
        const csp: string[] = [];
        page.on("console", (m) => { if (/Content Security Policy/.test(m.text())) csp.push(m.text()); });
        await page.reload();
        await page.waitForTimeout(2500);
        const titulo = (await page.getByRole("heading", { level: 1 }).innerText()).replace(/\s+/g, " ");
        return `Portada cargada: «${titulo}». Violaciones CSP en consola tras recargar: ${csp.length}`
          + (csp.length ? ` (OBSERVACIÓN, p. ej. «${csp[0].slice(0, 160)}»).` : ".");
      });
      await S("Recorrer la portada hasta «Cómo funciona»", "clic en el enlace interno #how-it-works y desplazamiento", "La página se desplaza a la sección sin recargar", async () => {
        await page.getByRole("link", { name: /Cómo funciona|Ver cómo funciona/i }).first().click();
        await expect(page).toHaveURL(/#how-it-works/);
        await page.mouse.wheel(0, 1200);
        await page.waitForTimeout(800);
        await page.mouse.wheel(0, 1600);
      });
      await S("CTA «Explorar carreras» sin sesión", "clic en el enlace hacia /carreras desde la portada", "Se muestra el catálogo o se pide iniciar sesión conservando el destino", async () => {
        await page.goto("/");
        const cta = page.locator('a[href="/carreras"]').first();
        await cta.scrollIntoViewIfNeeded();
        await cta.click();
        await page.waitForURL(/\/carreras|\/sign-in/);
        const destino = new URL(page.url());
        return destino.pathname.startsWith("/sign-in")
          ? `OBSERVACIÓN: el CTA público lleva a /sign-in (el catálogo exige sesión); destino conservado: ${destino.search || "no"}.`
          : "El catálogo de carreras es público.";
      });
      e.grupo();
      await S("Ruta privada sin sesión", "goto /dashboard", "Redirige a /sign-in conservando el host 127.0.0.1:3300 (el middleware declara que conserva el host)", async () => {
        await page.goto("/dashboard");
        await page.waitForURL(/\/sign-in/);
        await expect(page.getByLabel("Correo electrónico")).toBeVisible();
        expect(new URL(page.url()).host, "host tras la redirección").toBe("127.0.0.1:3300");
      });
      e.grupo();
      await S("Rutas de prueba cerradas en producción", "GET /test-supabase y /test-integration", "Ambas responden 404", async () => {
        for (const ruta of ["/test-supabase", "/test-integration"]) {
          const r = await page.request.get(ruta, { maxRedirects: 0 });
          expect(r.status(), ruta).toBe(404);
        }
        await page.goto("/test-supabase");
      });
      e.grupo();
      await S("Aviso de términos sin enlace falso", "revisar el pie del formulario de inicio de sesión", "Se informa que términos y privacidad están pendientes de revisión, sin enlace ficticio", async () => {
        await page.goto("/sign-in");
        await expect(page.getByText(/pendientes de revisión institucional/)).toBeVisible();
        await expect(page.getByRole("link", { name: /Términos de uso/i })).toHaveCount(0);
      });
      e.grupo();
      await S("Inicio de sesión con credenciales incorrectas", "enviar correo inexistente", "Mensaje de error comprensible; sin sesión", async () => {
        await page.getByLabel("Correo electrónico").fill(`no-existe-${Date.now()}@example.com`);
        await page.getByLabel("Contraseña", { exact: true }).fill("contrasena-incorrecta");
        await page.getByRole("button", { name: "Ingresar a mi cuenta" }).click();
        const alerta = page.getByRole("alert").filter({ hasText: /.+/ }).first();
        await expect(alerta).toBeVisible();
        expect(await tieneCookieSesion(page)).toBe(false);
        return `Error mostrado: «${(await alerta.innerText()).trim().slice(0, 140)}».`;
      });
      e.grupo();
      await S("Registro con contraseñas distintas", "rellenar /sign-up con confirmación distinta", "Se muestra el error de validación y no se crea la cuenta", async () => {
        await page.goto("/sign-up");
        await page.getByLabel("Nombre completo").fill("Visitante QA");
        await page.getByLabel("Correo electrónico").fill(`visual-error-${Date.now()}@example.com`);
        await page.getByLabel("Contraseña", { exact: true }).fill("ClaveSintetica-123");
        await page.getByLabel("Confirmar contraseña").fill("ClaveSintetica-999");
        await page.getByRole("button", { name: "Crear mi cuenta" }).click();
        await expect(page).toHaveURL(/\/sign-up/);
        await expect(page.getByText(/no coinciden/i).first()).toBeVisible();
      });
    } finally {
      await e.cerrar();
    }
  });

  test("02 Estudiante: registro, consentimiento, cuestionario, resultados y asistentes", async ({ browser }) => {
    test.skip(!principal, "Solo en la pasada principal");
    const e = new Escenario("02-estudiante", "Estudiante de 5.º de secundaria (sintético)", browser);
    try {
      const page = await e.actor("estudiante", "estudiante");
      const S = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "estudiante", accion, esperado }, fn);
      const correo = email("estudiante");
      const comentario = `Comentario sintético QA visual ${credenciales().run}`;
      guardarEstado({ estudiante_email: correo, feedback: comentario });

      await S("Registro por la interfaz", "completar /sign-up", "Cuenta creada, cookie HttpOnly y paso a /onboarding", async () => {
        await registrarPorInterfaz(page, "Estudiante QA Visual", correo);
        const cookie = (await page.context().cookies()).find((c) => c.name === SESSION_COOKIE);
        expect(cookie?.httpOnly).toBe(true);
        return "Cuenta creada; cookie de sesión HttpOnly y SameSite=" + cookie?.sameSite + ".";
      });
      await S("Onboarding de tres pasos", "nombre, edad 16, grado 5.º, colegio, intereses y carrera", "Llega a /dashboard", async () => {
        await onboarding(page, "Estudiante QA Visual", "16");
      });
      await S("Panel del estudiante", "observar /dashboard", "Panel con encabezado y accesos", async () => {
        await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
        await reposo(page);
      });
      await S("Consentimiento informado", "abrir /evaluacion, marcar lectura y aceptar", "Borrador rotulado; botón habilitado solo tras marcar; aparecen 40 preguntas", async () => {
        await page.goto("/evaluacion");
        await expect(page.getByRole("heading", { name: "Consentimiento informado" })).toBeVisible();
        await expect(page.getByText(/Borrador pendiente de aprobación/)).toBeVisible();
        await expect(page.getByRole("button", { name: "Aceptar y continuar" })).toBeDisabled();
        await page.locator("#consentimiento-leido").check();
        await page.getByRole("button", { name: "Aceptar y continuar" }).click();
        await expect(page.locator("form fieldset")).toHaveCount(40);
      });
      await S("Autoguardado del cuestionario", "responder 20 preguntas, esperar y recargar", "Tras recargar se conserva «Progreso: 20 de 40»", async () => {
        await responder(page, 0, 20);
        await expect(page.locator("#progreso-label")).toHaveText("Progreso: 20 de 40");
        await page.waitForTimeout(3000);
        await page.reload();
        await expect(page.locator("form fieldset")).toHaveCount(40);
        await expect(page.locator("#progreso-label")).toHaveText("Progreso: 20 de 40");
      });
      await S("Completar y enviar el cuestionario", "responder 21–40 y enviar", "Redirige a /resultados?evaluation_id=…", async () => {
        await responder(page, 20, 40);
        await expect(page.locator("#progreso-label")).toHaveText("Progreso: 40 de 40");
        await page.locator("form button[type=submit]").click();
        await page.waitForURL(/\/resultados\?evaluation_id=/);
        guardarEstado({ evaluacion_id: new URL(page.url()).searchParams.get("evaluation_id") ?? "" });
      });
      await S("Resultados vocacionales", "observar la vista de resultados", "Título, aviso de alcance y 10 carreras con «Ver detalle»", async () => {
        await expect(page.getByRole("heading", { name: "Tus Resultados Vocacionales" })).toBeVisible();
        await expect(page.getByText("No es una probabilidad de éxito ni mide aptitudes.")).toBeVisible();
        await expect(page.getByRole("button", { name: "Ver detalle" })).toHaveCount(10);
        await page.mouse.wheel(0, 900);
        await page.waitForTimeout(800);
        await page.mouse.wheel(0, -900);
      });
      await S("Descargar el reporte PDF", "clic en «Descargar reporte PDF»", "Se descarga un PDF válido", async () =>
        descargarPdf(page, () => page.getByRole("button", { name: "Descargar reporte PDF" }).click(), "estudiante-reporte"));
      await S("Versión accesible (HTML) del reporte", "abrir el enlace HTML", "Nueva pestaña con h1, lang=es-PE y tablas", async () =>
        abrirReporteHtml(page, page.getByRole("link", { name: /Ver versión accesible \(HTML\)/ }), "Reporte vocacional"));
      await S("Detalle de una carrera y opinión", "«Ver detalle» → «Poco pertinente» + comentario", "Se explica «Por qué aparece» y se registra la opinión", async () => {
        await page.getByRole("button", { name: "Ver detalle" }).first().click();
        await expect(page.getByText("Por qué aparece:")).toBeVisible();
        await page.getByLabel("Poco pertinente").check();
        await page.getByLabel("Comentario (opcional)").fill(comentario);
        await page.getByRole("button", { name: "Enviar opinión" }).click();
        await expect(page.getByText(/Tu opinión quedó registrada/)).toBeVisible();
      });
      await S("Ruta de crecimiento", "«Ver ruta» desde resultados", "Abre /mi-ruta con la ruta personalizada", async () => {
        await page.keyboard.press("Escape");
        await page.getByRole("button", { name: "Ver ruta" }).first().click();
        await page.waitForURL(/\/mi-ruta\?/);
        await expect(page.getByText("Ruta de Crecimiento Personalizada")).toBeVisible();
      });
      await S("Catálogo y búsqueda de carreras", "buscar «Ingeniería» en /carreras y abrir la primera", "Filtra resultados y abre el detalle /carreras/{id}", async () => {
        await page.goto("/carreras");
        await page.getByLabel("Buscar carreras").fill("Ingeniería");
        const tarjeta = page.locator('a[href^="/carreras/"]').first();
        await expect(tarjeta).toBeVisible();
        const total = await page.locator('a[href^="/carreras/"]').count();
        await tarjeta.click();
        await page.waitForURL(/\/carreras\/[^/]+$/);
        await expect(page.getByRole("heading").first()).toBeVisible();
        return `${total} carrera(s) tras filtrar; detalle abierto en ${new URL(page.url()).pathname}.`;
      });
      await S("Orientador IA sin proveedor configurado", "enviar un mensaje en /orientador-ia", "La interfaz responde o informa un error controlado; no se cuelga ni muestra trazas técnicas", async () => {
        await page.goto("/orientador-ia");
        await page.getByLabel("Mensaje para el asistente").fill("Me gusta programar y resolver problemas de matemáticas.");
        await page.getByRole("button", { name: "Enviar mensaje" }).click();
        const error = page.getByText("No se pudo completar el mensaje.");
        const log = page.getByRole("log");
        await expect(error.or(log.getByText(/./).nth(1))).toBeVisible({ timeout: 45_000 });
        await page.waitForTimeout(1200);
        const texto = await page.locator("body").innerText();
        expect(texto).not.toMatch(/Traceback|Exception|stack trace/i);
        return (await error.isVisible())
          ? `Sin proveedor de IA: se muestra «${(await error.first().innerText()).trim()}» (error controlado, sin coste).`
          : "Se obtuvo una respuesta del asistente (verificar en el vídeo).";
      });
      e.noEjecutado("Calidad de las respuestas del Orientador IA", { actor: "estudiante", accion: "conversación real con LLM", esperado: "Respuestas pertinentes y seguras" },
        "Requiere proveedor de IA real (OPENAI_API_KEY vacío en E2E); la campaña no consume créditos de IA.");
      e.noEjecutado("Explorador de carreras con RAG real", { actor: "estudiante", accion: "pregunta con citas en /explorar-carreras", esperado: "Respuesta citada o abstención" },
        "Requiere embeddings y LLM reales; cubierto de forma determinista por tests/ai/test_rag_adversarial.py del backend.");
      await S("Preferencias de notificaciones", "abrir /notificaciones/preferencias", "La vista carga sin errores 5xx", async () =>
        visitarSinErrores(page, "/notificaciones/preferencias"));
      await S("Configuración de la cuenta", "abrir /settings", "La vista de perfil carga sin errores 5xx", async () =>
        visitarSinErrores(page, "/settings"));
      await S("Código de estudiante para orientadores", "abrir /orientadores", "Se muestra el código UUID y ninguna solicitud", async () => {
        await page.goto("/orientadores");
        const code = page.getByLabel("Código de estudiante");
        await expect(code).toHaveText(/^[0-9a-f-]{36}$/);
        guardarEstado({ codigo_estudiante: (await code.innerText()).trim() });
        await expect(page.getByText("No tienes solicitudes de orientadores.")).toBeVisible();
      });
    } finally {
      await e.cerrar();
    }
  });

  test("03 Orientador: solicitud, aprobación, reporte, exportación y revocación", async ({ browser }) => {
    test.skip(!principal, "Solo en la pasada principal");
    const e = new Escenario("03-orientador", "Orientador con autorización del estudiante", browser);
    try {
      const page = await e.actor("orientador", "orientador");
      const alumno = await e.actor("estudiante", "estudiante");
      const O = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "orientador", accion, esperado }, fn);
      const A = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "estudiante", accion, esperado }, fn);
      const estado = leerEstado();
      const correo = email("orientador");
      let htmlOrientador = "";

      if (!estado.codigo_estudiante) {
        e.noEjecutado("Recorrido del orientador", { actor: "orientador", accion: "—", esperado: "—" },
          "Depende del código de estudiante del escenario 02, que no se obtuvo.", "BLOCKED");
        return;
      }
      await O("Alta y acceso del orientador", "alta sintética con rol counselor e inicio de sesión", "Entra a su área", async () => {
        await registrarConRol(page, "Orientador QA Visual", correo, "counselor");
        await iniciarSesion(page, correo);
      });
      await O("Lista vacía de estudiantes", "abrir /orientador/estudiantes", "Mensaje de lista vacía", async () => {
        await page.goto("/orientador/estudiantes");
        await expect(page.getByText("Aún no tienes estudiantes con autorizaciones activas.")).toBeVisible();
      });
      await O("Código con formato inválido", "solicitar con «codigo-invalido»", "Error de validación", async () => {
        await page.getByLabel("Solicitar acceso a un estudiante").fill("codigo-invalido");
        await page.getByRole("button", { name: "Solicitar" }).click();
        await expect(page.getByText("El código no tiene el formato esperado.")).toBeVisible();
      });
      await O("Solicitar acceso con el código real", "solicitar con el código del estudiante", "«Solicitud enviada»", async () => {
        await page.getByLabel("Solicitar acceso a un estudiante").fill(estado.codigo_estudiante);
        await page.getByRole("button", { name: "Solicitar" }).click();
        await expect(page.getByText(/Solicitud enviada/)).toBeVisible();
      });
      await O("Solicitud duplicada", "repetir la solicitud", "Aviso de solicitud pendiente", async () => {
        await page.getByLabel("Solicitar acceso a un estudiante").fill(estado.codigo_estudiante);
        await page.getByRole("button", { name: "Solicitar" }).click();
        await expect(page.getByText(/Ya existe una solicitud pendiente/)).toBeVisible();
      });
      await O("Reporte cerrado sin aprobación", "GET /orientador/estudiantes/{código}/reporte", "HTTP 403", async () => {
        const r = await page.request.get(`${API}/orientador/estudiantes/${estado.codigo_estudiante}/reporte`);
        expect(r.status()).toBe(403);
        return "La API respondió 403 sin autorización del estudiante.";
      });
      await A("El estudiante aprueba la solicitud", "iniciar sesión y aprobar en /orientadores", "Estado «Con acceso a tus resultados»", async () => {
        await iniciarSesion(alumno, estado.estudiante_email);
        await alumno.goto("/orientadores");
        await expect(alumno.getByText(`Orientador QA Visual (${correo})`)).toBeVisible();
        await expect(alumno.getByText("Pendiente de tu respuesta")).toBeVisible();
        await alumno.getByRole("button", { name: "Aprobar acceso a mis resultados" }).click();
        await expect(alumno.getByText("Con acceso a tus resultados")).toBeVisible();
      });
      await O("Ver el reporte del estudiante", "«Ver Reporte» en /orientador/estudiantes", "Diálogo con autorización activa y carreras recomendadas", async () => {
        await page.goto("/orientador/estudiantes");
        await expect(page.getByText(estado.estudiante_email)).toBeVisible();
        await page.getByRole("button", { name: "Ver Reporte" }).click();
        const dialog = page.getByRole("dialog");
        await expect(dialog.getByText("Autorización activa")).toBeVisible();
        await expect(dialog.getByText("Carreras Recomendadas")).toBeVisible();
      });
      await O("Descargar el PDF del orientador", "«Descargar Reporte PDF» en el diálogo", "PDF válido", async () =>
        descargarPdf(page, () => page.getByRole("dialog").getByRole("button", { name: "Descargar Reporte PDF" }).click(), "orientador-reporte"));
      await O("Versión HTML para orientador", "abrir el enlace HTML del diálogo", "Reporte HTML semántico", async () => {
        const enlace = page.getByRole("dialog").getByRole("link", { name: /Ver versión accesible \(HTML\)/ });
        htmlOrientador = (await enlace.getAttribute("href")) ?? "";
        return abrirReporteHtml(page, enlace, "Reporte para orientador");
      });
      await O("Exportar analítica en CSV", "panel /orientador → Exportar → CSV", "Descarga y aviso de éxito", async () => {
        await page.keyboard.press("Escape");
        await page.goto("/orientador");
        await page.getByRole("button", { name: /Exportar/ }).click();
        const [descarga] = await Promise.all([
          page.waitForEvent("download", { timeout: 20_000 }),
          page.getByRole("menuitem", { name: "Exportar CSV" }).click(),
        ]);
        const destino = path.join(RUN_DIR, "descargas", `${PASS_ID}-orientador-analitica.csv`);
        await descarga.saveAs(destino);
        return `CSV descargado «${descarga.suggestedFilename()}» (${fs.statSync(destino).size} bytes).`;
      });
      await A("El estudiante retira el acceso", "«Retirar acceso» en /orientadores", "«Acceso retirado»", async () => {
        await alumno.goto("/orientadores");
        await alumno.getByRole("button", { name: "Retirar acceso" }).click();
        await expect(alumno.getByText("Acceso retirado")).toBeVisible();
      });
      await O("El orientador pierde el acceso", "recargar la lista y pedir reporte JSON y HTML", "Lista vacía; 403 en ambos formatos", async () => {
        await page.goto("/orientador/estudiantes");
        await expect(page.getByText("Aún no tienes estudiantes con autorizaciones activas.")).toBeVisible();
        expect((await page.request.get(`${API}/orientador/estudiantes/${estado.codigo_estudiante}/reporte`)).status()).toBe(403);
        expect((await page.request.get(htmlOrientador)).status()).toBe(403);
      });
    } finally {
      await e.cerrar();
    }
  });

  test("04 Administrador: auditoría, casos HIL, catálogo y base de conocimiento", async ({ browser }) => {
    test.skip(!principal, "Solo en la pasada principal");
    const e = new Escenario("04-admin", "Administrador institucional", browser);
    try {
      const page = await e.actor("admin", "admin");
      const S = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "admin", accion, esperado }, fn);
      const correo = email("admin");
      const estado = leerEstado();

      await S("Alta y acceso del administrador", "alta sintética con rol admin e inicio de sesión", "Entra al área privada", async () => {
        await registrarConRol(page, "Admin QA Visual", correo, "admin");
        await iniciarSesion(page, correo);
      });
      await S("Panel de administración", "abrir /admin", "Panel con métricas sin errores 5xx", async () => visitarSinErrores(page, "/admin"));
      await S("Registro de actividad", "abrir /admin/actividad", "La API de logs responde 200", async () => {
        const [r] = await Promise.all([
          page.waitForResponse((res) => res.url().includes("/admin/actividad/logs")),
          page.goto("/admin/actividad"),
        ]);
        expect(r.status()).toBe(200);
      });
      await S("Auditoría exploratoria (Fairness)", "pestaña Fairness → «Ejecutar auditoría»", "«Auditoría completada» con el método top1-category-distribution-v1", async () => {
        await page.goto("/admin/auditoria");
        await page.getByRole("tab", { name: "Fairness" }).click();
        await expect(page.getByText(/no mide equidad entre grupos de estudiantes/).first()).toBeVisible();
        await page.getByRole("button", { name: "Ejecutar auditoría" }).click();
        await expect(page.getByText("Auditoría completada")).toBeVisible();
        await expect(page.getByText("top1-category-distribution-v1").first()).toBeVisible();
      });
      e.grupo();
      if (estado.feedback) {
        await S("Resolver el caso HIL del estudiante", "pestaña «Casos HIL» → Resolver → Ajustar + notas", "El caso desaparece de la cola", async () => {
          await page.getByRole("tab", { name: "Casos HIL" }).click();
          const caso = page.locator("div.rounded-xl", { hasText: estado.feedback }).last();
          await expect(caso).toContainText("poco pertinente");
          await caso.getByRole("button", { name: "Resolver" }).click();
          const dialog = page.getByRole("dialog");
          await expect(dialog.getByRole("button", { name: "Registrar decisión" })).toBeDisabled();
          await dialog.getByLabel(/Ajustar/).check();
          await dialog.getByLabel("Notas de resolución").fill("Decisión sintética de la campaña visual L06.");
          await dialog.getByRole("button", { name: "Registrar decisión" }).click();
          await expect(dialog).toBeHidden();
          await expect(page.getByText(estado.feedback)).toHaveCount(0);
        });
      } else {
        e.noEjecutado("Resolver el caso HIL del estudiante", { actor: "admin", accion: "—", esperado: "—" },
          "Depende de la opinión registrada en el escenario 02.", "BLOCKED");
      }
      e.grupo();
      await S("Catálogo de carreras: diálogo «Nueva carrera»", "abrir el diálogo y cerrarlo con Escape", "Diálogo con campos etiquetados; Escape lo cierra sin crear nada", async () => {
        await page.goto("/admin/carreras");
        await page.getByRole("button", { name: "Nueva carrera" }).click();
        const dialog = page.getByRole("dialog");
        await expect(dialog).toBeVisible();
        await expect(dialog.locator("#create-name")).toBeVisible();
        await page.waitForTimeout(800);
        await page.keyboard.press("Escape");
        await expect(dialog).toBeHidden();
      });
      e.grupo();
      await S("Base de conocimiento: subir material sintético", "formulario «Subir material» con un .txt sintético", "El material se acepta (HTTP 2xx) y aparece en «Documentos cargados»", async () => {
        await page.goto("/admin/knowledge-base");
        // El formulario «Subir material» está integrado en la página (no es un diálogo)
        const form = page.locator("form").filter({ has: page.locator("#title") });
        await form.locator("#title").fill(`Material sintético QA ${credenciales().run}`);
        await form.locator("#file").setInputFiles({
          name: "material-sintetico-qa.txt", mimeType: "text/plain",
          buffer: Buffer.from("Documento sintético de la campaña visual L06. Ingeniería de Sistemas estudia software y datos.\n"),
        });
        const [peticion] = await Promise.all([
          page.waitForRequest((r) => r.method() === "POST" && /\/(admin\/materiales|kb)\b/.test(r.url()), { timeout: 30_000 }),
          form.locator("button[type=submit]").click(),
        ]);
        // response() es null si la petición no obtuvo respuesta legible (p. ej., bloqueo CORS)
        const respuesta = await peticion.response();
        const fallo = peticion.failure()?.errorText;
        // El cliente reintenta antes de mostrar el resultado en el recuadro del formulario
        const recuadro = form.locator("div.bg-red-50, div.bg-emerald-50").first();
        await recuadro.waitFor({ timeout: 25_000 }).catch(() => undefined);
        const mensajes = await page.locator("[data-sonner-toast]").or(recuadro).allInnerTexts();
        const visible = mensajes.map((m) => m.replace(/\s+/g, " ").trim()).filter(Boolean).join(" | ").slice(0, 300);
        const resumen = `POST ${new URL(peticion.url()).pathname} → ${respuesta ? `HTTP ${respuesta.status()}` : `sin respuesta legible (${fallo ?? "bloqueada"})`}; mensaje visible: «${visible || "ninguno"}».`;
        expect(respuesta?.ok(), resumen).toBe(true);
        await expect(page.getByText(`Material sintético QA ${credenciales().run}`).first()).toBeVisible();
        return resumen;
      });
      for (const [ruta, nombre] of [
        ["/admin/metricas", "Métricas"], ["/admin/feedback", "Opiniones"], ["/admin/faqs", "Preguntas frecuentes"],
        ["/admin/configuracion", "Configuración"], ["/admin/plantillas-email", "Plantillas de correo"], ["/admin/representantes", "Representantes"],
      ]) {
        e.grupo();
        await S(`Sección ${nombre}`, `abrir ${ruta}`, "La vista carga sin errores 5xx", async () => visitarSinErrores(page, ruta));
      }
    } finally {
      await e.cerrar();
    }
  });

  test("05 Representante legal: bloqueo del menor y verificación institucional", async ({ browser }) => {
    test.skip(principal, "Solo en la pasada «representante» (GUARDIAN_CONSENT_REQUIRED=true)");
    const e = new Escenario("05-representante", "Estudiante menor con representante (modo institucional)", browser);
    try {
      const menor = await e.actor("menor", "estudiante menor");
      const admin = await e.actor("admin", "admin");
      const M = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "menor", accion, esperado }, fn);
      const A = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "admin", accion, esperado }, fn);
      const representante = `Representante Sintético ${credenciales().run}`;

      await M("Registro y onboarding del menor", "registro por interfaz y onboarding con edad 15", "Llega a /dashboard", async () => {
        await registrarPorInterfaz(menor, "Estudiante Menor QA", email("menor"));
        await onboarding(menor, "Estudiante Menor QA", "15");
      });
      await M("Consentimiento exige representante", "aceptar consentimiento en /evaluacion", "Aparece «Autorización de tu representante legal» rotulada como borrador", async () => {
        await menor.goto("/evaluacion");
        await menor.locator("#consentimiento-leido").check();
        await menor.getByRole("button", { name: "Aceptar y continuar" }).click();
        await expect(menor.getByRole("heading", { name: "Autorización de tu representante legal" })).toBeVisible();
        await expect(menor.getByText(/borrador pendiente de aprobación institucional/)).toBeVisible();
      });
      await M("Declarar al representante", "nombre, relación tutor_legal, contacto sintético", "Estado pendiente de verificación institucional", async () => {
        await menor.getByLabel("Nombre completo del representante").fill(representante);
        await menor.getByLabel("Relación").selectOption("tutor_legal");
        await menor.getByLabel("Correo o teléfono del representante").fill("representante@example.com");
        await menor.getByRole("button", { name: "Enviar a la institución" }).click();
        await expect(menor.getByText(/Pendiente: la institución debe verificar/)).toBeVisible();
      });
      await M("El cuestionario sigue bloqueado", "recargar /evaluacion", "Sin preguntas visibles", async () => {
        await menor.reload();
        await expect(menor.getByRole("heading", { name: "Autorización de tu representante legal" })).toBeVisible();
        await expect(menor.locator("form fieldset")).toHaveCount(0);
      });
      await A("Alta y acceso del administrador", "alta sintética con rol admin", "Entra al área privada", async () => {
        await registrarConRol(admin, "Admin Representantes QA", email("admin-rep"), "admin");
        await iniciarSesion(admin, email("admin-rep"));
      });
      await A("Verificación requiere método", "abrir /admin/representantes", "El representante aparece y el botón está deshabilitado sin método", async () => {
        await admin.goto("/admin/representantes");
        const item = admin.getByRole("listitem").filter({ hasText: representante });
        await expect(item).toBeVisible();
        await expect(item.getByRole("button", { name: "Registrar verificación" })).toBeDisabled();
      });
      await A("Registrar la verificación institucional", "indicar método sintético y registrar", "El caso sale de la lista", async () => {
        const item = admin.getByRole("listitem").filter({ hasText: representante });
        await item.getByLabel("Método de verificación institucional").fill("Formulario firmado (dato sintético QA visual L06)");
        await item.getByRole("button", { name: "Registrar verificación" }).click();
        await expect(admin.getByText(representante)).toHaveCount(0);
      });
      await M("El menor accede al cuestionario", "volver a /evaluacion", "Se muestran las 40 preguntas", async () => {
        await menor.goto("/evaluacion");
        await expect(menor.locator("form fieldset")).toHaveCount(40);
      });
    } finally {
      await e.cerrar();
    }
  });

  test("06 Seguridad: roles, IDOR, CSRF, XSS reflejado en perfil y ciclo de sesión", async ({ browser }) => {
    test.skip(!principal, "Solo en la pasada principal");
    const e = new Escenario("06-seguridad", "Controles de acceso y sesión", browser);
    try {
      const anon = await e.actor("anonimo", "anónimo");
      const page = await e.actor("estudiante2", "estudiante (otro usuario)");
      const N = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "anonimo", accion, esperado }, fn);
      const S = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "estudiante2", accion, esperado }, fn);
      const estado = leerEstado();
      const payload = `<img src=x onerror="window.__xss=1">QA`;
      let dialogos = 0;
      page.on("dialog", (d) => { dialogos += 1; void d.dismiss(); });

      await N("API sin sesión", "GET /auth/me sin cookie", "HTTP 401", async () => {
        expect((await anon.request.get(`${API}/auth/me`)).status()).toBe(401);
        await anon.goto("/sign-in");
      });
      await N("Cookie de sesión inválida", "cookie amauta_session falsa → /dashboard", "Vuelve a /sign-in y la cookie se elimina", async () => {
        await anon.context().addCookies([{ name: SESSION_COOKIE, value: "token-invalido", domain: "127.0.0.1", path: "/", httpOnly: true, sameSite: "Lax" }]);
        await anon.goto("/dashboard");
        await anon.waitForURL(/\/sign-in/);
        await expect.poll(() => tieneCookieSesion(anon)).toBe(false);
      });
      e.grupo();
      await S("Registro con nombre que contiene HTML", "registrar y completar onboarding con un nombre con <img onerror>", "El texto se muestra literal; no se ejecuta script", async () => {
        await registrarPorInterfaz(page, payload, email("estudiante2"));
        await onboarding(page, payload, "17");
        await page.goto("/settings");
        await reposo(page);
        expect(await page.evaluate(() => (window as unknown as { __xss?: number }).__xss)).toBeUndefined();
        expect(dialogos).toBe(0);
        expect(await page.locator('img[src="x"]').count()).toBe(0);
        return "El nombre con HTML se trató como texto: no se creó <img> ni se ejecutó el manejador.";
      });
      await S("Estudiante intenta entrar a áreas restringidas", "goto /admin y /orientador/estudiantes", "Redirige a /dashboard en ambos casos", async () => {
        await page.goto("/admin");
        await expect(page).toHaveURL(/\/dashboard$/);
        await page.goto("/orientador/estudiantes");
        await expect(page).toHaveURL(/\/dashboard$/);
      });
      await S("Estudiante llama a la API de administración", "GET /admin/actividad/logs", "HTTP 403", async () => {
        const r = await page.request.get(`${API}/admin/actividad/logs`);
        expect(r.status()).toBe(403);
      });
      if (estado.evaluacion_id) {
        await S("IDOR sobre resultados de otro estudiante", "GET /resultados/{id ajeno} y /reportes/vocacional/{id ajeno}", "HTTP 403 o 404 sin datos", async () => {
          const a = await page.request.get(`${API}/resultados/${estado.evaluacion_id}`);
          const b = await page.request.get(`${API}/reportes/vocacional/${estado.evaluacion_id}`);
          expect([403, 404]).toContain(a.status());
          expect([403, 404]).toContain(b.status());
          return `Resultados ajenos → ${a.status()}; reporte ajeno → ${b.status()}.`;
        });
      } else {
        e.noEjecutado("IDOR sobre resultados de otro estudiante", { actor: "estudiante2", accion: "—", esperado: "—" },
          "Depende del identificador de evaluación del escenario 02.", "BLOCKED");
      }
      await S("Petición con efectos sin token CSRF", "POST /auth/consent con cookie y sin X-CSRF-Token", "HTTP 403", async () => {
        expect((await page.request.post(`${API}/auth/consent`, { data: { accepted: true } })).status()).toBe(403);
      });
      await S("El token no es accesible desde JavaScript", "inspeccionar document.cookie y almacenamiento", "Cookie HttpOnly ausente de document.cookie, localStorage y sessionStorage", async () => {
        const cookie = (await page.context().cookies()).find((c) => c.name === SESSION_COOKIE);
        expect(cookie?.httpOnly).toBe(true);
        const expuesto = await page.evaluate(() => document.cookie + JSON.stringify({ ...localStorage }) + JSON.stringify({ ...sessionStorage }));
        expect(expuesto).not.toContain(cookie!.value);
        expect(expuesto).not.toContain("access_token");
      });
      let cookiePrevia = "";
      await S("Cierre de sesión desde el menú de cuenta", "Menú de cuenta → «Cerrar sesión»", "Vuelve a /sign-in y la cookie desaparece", async () => {
        cookiePrevia = (await page.context().cookies()).find((c) => c.name === SESSION_COOKIE)?.value ?? "";
        await page.goto("/dashboard");
        await cerrarSesionUI(page);
        await expect.poll(() => tieneCookieSesion(page)).toBe(false);
      });
      await S("Reutilizar la cookie tras cerrar sesión", "GET /auth/me con la cookie anterior", "HTTP 401: la sesión quedó revocada en el servidor", async () => {
        const r = await page.request.get(`${API}/auth/me`, { headers: { Cookie: `${SESSION_COOKIE}=${cookiePrevia}` } });
        expect(r.status()).toBe(401);
        await page.goto("/dashboard");
        await page.waitForURL(/\/sign-in/);
      });
    } finally {
      await e.cerrar();
    }
  });

  test("07 Responsive y accesibilidad: móvil, tableta, teclado y axe-core", async ({ browser }) => {
    test.skip(!principal, "Solo en la pasada principal");
    const e = new Escenario("07-responsive-a11y", "Dispositivos y accesibilidad automática", browser);
    try {
      const movil = await e.actor("movil", "estudiante", { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, dispositivo: "móvil 390x844 (táctil)" });
      const tableta = await e.actor("tableta", "anónimo", { viewport: { width: 768, height: 1024 }, hasTouch: true, dispositivo: "tableta 768x1024" });
      const escritorio = await e.actor("escritorio", "anónimo");
      const M = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "movil", accion, esperado }, fn);
      const T = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "tableta", accion, esperado }, fn);
      const D = (nombre: string, accion: string, esperado: string, fn: () => Promise<string | void>) =>
        e.paso(nombre, { actor: "escritorio", accion, esperado }, fn);
      const estado = leerEstado();
      const sinDesborde = async (p: Page, ruta: string) => {
        const d = await desbordeHorizontal(p);
        const culpables = d > 1 ? await elementosDesbordados(p) : [];
        expect(d, `desborde horizontal de ${d}px en ${ruta}; elementos fuera del viewport: ${culpables.join(" | ")}`).toBeLessThanOrEqual(1);
      };
      const axeSinGraves = async (p: Page, vista: string) => {
        const r = await axe(p);
        expect(r.graves, `violaciones serias/críticas en ${vista}`).toEqual([]);
        return `axe (WCAG 2.0–2.2 A/AA) en ${vista}: 0 serias/críticas; menores: ${r.menores.length ? r.menores.join(", ") : "ninguna"}.`;
      };

      await M("Portada en móvil", "abrir / a 390 px", "Sin desplazamiento horizontal", async () => {
        await movil.goto("/");
        await reposo(movil);
        await sinDesborde(movil, "/");
      });
      await M("Menú de navegación móvil", "abrir «Menú de navegación» y cerrar con Escape", "El menú se abre y Escape lo cierra", async () => {
        const boton = movil.getByRole("button", { name: "Menú de navegación" });
        await boton.click();
        await expect(boton).toHaveAttribute("aria-expanded", "true");
        await movil.waitForTimeout(700);
        await movil.keyboard.press("Escape");
        await expect(boton).toHaveAttribute("aria-expanded", "false");
      });
      e.grupo();
      let logueado = false;
      if (estado.estudiante_email) {
        logueado = await M("Inicio de sesión en móvil", "iniciar sesión con el estudiante del escenario 02", "Entra al panel sin desborde", async () => {
          await iniciarSesion(movil, estado.estudiante_email);
          await movil.goto("/dashboard");
          await reposo(movil);
          await sinDesborde(movil, "/dashboard");
        });
        await M("Menú lateral móvil del estudiante", "«Abrir menú» → «Cerrar menú»", "El panel lateral se abre y se cierra", async () => {
          await movil.getByRole("button", { name: "Abrir menú" }).click();
          const cerrar = movil.getByRole("button", { name: "Cerrar menú" });
          await expect(cerrar).toBeVisible();
          await movil.waitForTimeout(700);
          await cerrar.click();
          await expect(cerrar).toBeHidden();
        });
        await M("Resultados en móvil", "abrir /resultados", "Resultados legibles sin desborde horizontal", async () => {
          await movil.goto("/resultados");
          await movil.waitForURL(/\/resultados\?evaluation_id=/);
          await expect(movil.getByRole("heading", { name: "Tus Resultados Vocacionales" })).toBeVisible();
          await movil.mouse.wheel(0, 1200);
          await sinDesborde(movil, "/resultados");
        });
      } else {
        e.noEjecutado("Recorrido autenticado en móvil", { actor: "movil", accion: "—", esperado: "—" },
          "Depende de la cuenta del escenario 02.", "BLOCKED");
      }
      e.grupo();
      await T("Portada en tableta", "abrir / a 768 px", "Sin desplazamiento horizontal", async () => {
        await tableta.goto("/");
        await reposo(tableta);
        await sinDesborde(tableta, "/");
      });
      e.grupo();
      await T("Inicio de sesión en tableta", "abrir /sign-in a 768 px", "Sin desplazamiento horizontal", async () => {
        await tableta.goto("/sign-in");
        await reposo(tableta);
        await sinDesborde(tableta, "/sign-in");
      });
      e.grupo();
      await D("Navegación con teclado en /sign-in", "Tab desde el inicio del documento", "El foco recorre correo → contraseña → botón en orden y es visible", async () => {
        await escritorio.goto("/sign-in");
        const orden: string[] = [];
        for (let i = 0; i < 12; i++) {
          await escritorio.keyboard.press("Tab");
          const nombre = await escritorio.evaluate(() => {
            const el = document.activeElement as HTMLElement | null;
            if (!el) return "";
            const id = el.getAttribute("id");
            const label = id ? document.querySelector(`label[for="${id}"]`)?.textContent : null;
            return (el.getAttribute("aria-label") || label || el.textContent || el.tagName).trim().slice(0, 40);
          });
          orden.push(nombre);
          if (/Ingresar a mi cuenta/.test(nombre)) break;
        }
        const iCorreo = orden.findIndex((n) => /Correo/.test(n));
        const iClave = orden.findIndex((n) => /^Contraseña/.test(n));
        const iBoton = orden.findIndex((n) => /Ingresar a mi cuenta/.test(n));
        expect(iCorreo).toBeGreaterThanOrEqual(0);
        expect(iClave).toBeGreaterThan(iCorreo);
        expect(iBoton).toBeGreaterThan(iClave);
        return `Orden de foco: ${orden.join(" → ")}.`;
      });
      for (const [ruta, vista] of [["/", "portada"], ["/sign-in", "inicio de sesión"], ["/sign-up", "registro"]]) {
        e.grupo();
        await D(`axe-core: ${vista}`, `axe sobre ${ruta}`, "0 violaciones serias o críticas", async () => {
          await escritorio.goto(ruta);
          await reposo(escritorio);
          return axeSinGraves(escritorio, vista);
        });
      }
      for (const [ruta, vista] of [["/dashboard", "panel del estudiante"], ["/carreras", "catálogo de carreras"], ["/orientadores", "orientadores"]]) {
        e.grupo();
        if (!logueado) {
          e.noEjecutado(`axe-core (móvil): ${vista}`, { actor: "movil", accion: `axe sobre ${ruta}`, esperado: "—" },
            "Requiere el inicio de sesión en móvil, que no se completó.", "BLOCKED");
          continue;
        }
        {
          await M(`axe-core (móvil): ${vista}`, `axe sobre ${ruta} a 390 px`, "0 violaciones serias o críticas", async () => {
            await movil.goto(ruta);
            await reposo(movil);
            return axeSinGraves(movil, `${vista} (móvil)`);
          });
        }
      }
    } finally {
      await e.cerrar();
    }
  });
});
