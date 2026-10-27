#!/usr/bin/env python3
"""Informe de una campaña AMAUTAIA VISUAL QA RECORDER (L06, L07…; etapa = prefijo del run_id).

Uso: <python con python-docx> e2e/visual/generar_informe.py <RUN_DIR> [--node RUTA_NODE]

1. Sanea secretos sintéticos (contraseña, cookie de sesión, CSRF, JWT) en trazas, logs y reportes y
   verifica que no quede ninguna aparición.
2. Valida trazas (ZIP íntegro con trace.trace/trace.network) y vídeos (reproducción en Chromium).
3. Genera reportes/resultados.json, reportes/INFORME_QA_VISUAL_<etapa>.{md,html,docx}.

La clasificación de fallos y observaciones es manual: metadata/clasificacion.json (ver CLASIFICACION).
Este script no corrige el producto ni altera los resultados PASS/FAIL/BLOCKED/NOT_RUN.
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import json
import re
import subprocess
import sys
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

ESTADOS = ("PASS", "FAIL", "BLOCKED", "NOT_RUN")
TEXTO = {".json", ".jsonl", ".log", ".txt", ".md", ".html", ".trace", ".network", ".stacks", ".xml", ".csv"}
BINARIO = {".png", ".jpg", ".jpeg", ".webp", ".webm", ".woff", ".woff2", ".ttf", ".pdf", ".gif", ".ico", ".svg"}

# Inventario de funcionalidades observables (ruta o capacidad → patrón de pasos que la cubren).
INVENTARIO = [
    ("Portada pública y navegación interna", "/", r"portada"),
    ("Protección de rutas privadas (middleware)", "/dashboard sin sesión", r"Ruta privada sin sesión"),
    ("Rutas de desarrollo cerradas en producción", "/test-supabase, /test-integration", r"Rutas de prueba"),
    ("Aviso de términos y privacidad", "/sign-in", r"Aviso de términos"),
    ("Inicio de sesión y errores", "/sign-in", r"Inicio de sesión"),
    ("Registro y validación", "/sign-up", r"Registro"),
    ("Onboarding de tres pasos", "/onboarding", r"[Oo]nboarding"),
    ("Panel del estudiante", "/dashboard", r"Panel del estudiante"),
    ("Consentimiento informado", "/evaluacion", r"Consentimiento"),
    ("Cuestionario de 40 ítems y autoguardado", "/evaluacion", r"cuestionario|Autoguardado"),
    ("Resultados vocacionales", "/resultados", r"Resultados"),
    ("Reporte PDF (estudiante y orientador)", "/api/v1/reportes", r"PDF"),
    ("Reporte HTML accesible (PR-02)", "/api/v1/reportes?formato=html", r"HTML"),
    ("Explicación y opinión sobre recomendaciones", "/resultados (detalle)", r"opinión"),
    ("Ruta de crecimiento", "/mi-ruta", r"Ruta de crecimiento"),
    ("Catálogo y detalle de carreras", "/carreras, /carreras/[id]", r"Catálogo"),
    ("Orientador IA (interfaz sin proveedor)", "/orientador-ia", r"Orientador IA"),
    ("Explorador de carreras con RAG", "/explorar-carreras", r"Explorador"),
    ("Preferencias de notificaciones", "/notificaciones/preferencias", r"notificaciones"),
    ("Configuración de la cuenta", "/settings", r"Configuración de la cuenta"),
    ("Código y autorizaciones de orientadores", "/orientadores", r"Código de estudiante|aprueba|retira"),
    ("Solicitudes del orientador", "/orientador/estudiantes", r"Solicitar|Solicitud|Código con formato"),
    ("Exportación de analítica del orientador", "/orientador", r"Exportar"),
    ("Revocación de acceso del orientador", "/orientador/estudiantes", r"pierde el acceso"),
    ("Panel de administración", "/admin", r"Panel de administración"),
    ("Registro de actividad", "/admin/actividad", r"Registro de actividad"),
    ("Auditoría exploratoria y casos HIL", "/admin/auditoria", r"Auditoría|HIL"),
    ("Catálogo de carreras (admin)", "/admin/carreras", r"Nueva carrera"),
    ("Base de conocimiento (ingesta)", "/admin/knowledge-base", r"Base de conocimiento"),
    ("Secciones de administración", "/admin/{metricas,feedback,faqs,configuracion,plantillas-email,representantes}", r"^Sección "),
    ("Representante legal y verificación institucional", "/evaluacion, /admin/representantes", r"representante|Verificación|verificación"),
    ("Control de acceso por rol (UI y API)", "/admin, /orientador, /api/v1/admin", r"áreas restringidas|API de administración|API sin sesión"),
    ("Protección IDOR de resultados y reportes", "/api/v1/resultados, /api/v1/reportes", r"IDOR"),
    ("CSRF y cookie HttpOnly", "/api/v1/auth", r"CSRF|JavaScript"),
    ("Ciclo de sesión (cierre, revocación, cookie inválida)", "/auth/logout", r"[Cc]ierre de sesión|Reutilizar la cookie|Cookie de sesión inválida"),
    ("Escape de HTML en datos del usuario (XSS)", "/onboarding, /settings", r"HTML"),
    ("Diseño adaptable (móvil y tableta)", "390 px, 768 px", r"móvil|tableta"),
    ("Navegación con teclado", "/sign-in", r"teclado"),
    ("Accesibilidad automática (axe-core)", "6 vistas", r"axe-core"),
]


def leer_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def mmss(ms: float | None) -> str:
    if ms is None:
        return "—"
    total = max(0, int(ms // 1000))
    h, m, s = total // 3600, (total % 3600) // 60, total % 60
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


# ─── 1. Saneado ─────────────────────────────────────────────────────────────────────────────
PATRONES_RECOLECCION = [
    re.compile(rb"amauta_session=([^;\"\s\\]+)"),
    re.compile(rb"\"name\":\s*\"amauta_session\",\s*\"value\":\s*\"([^\"]+)\""),
    re.compile(rb"\"csrf_token\":\s*\"([^\"]+)\""),
    re.compile(rb"\"name\":\s*\"x-csrf-token\",\s*\"value\":\s*\"([^\"]+)\"", re.I),
    re.compile(rb"\"access_token\":\s*\"([^\"]+)\""),
    re.compile(rb"Bearer\s+([A-Za-z0-9._~+/=-]{16,})"),
]
JWT = re.compile(rb"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")


def archivos_saneables(run: Path):
    for f in sorted(run.rglob("*")):
        if f.is_file() and f.suffix.lower() not in BINARIO:
            yield f


def contenidos(f: Path):
    """Pares (nombre, bytes) del archivo; los ZIP se recorren entrada a entrada."""
    data = f.read_bytes()
    if f.suffix == ".zip":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for n in z.namelist():
                if Path(n).suffix.lower() not in BINARIO:
                    yield f"{f.name}:{n}", z.read(n)
    else:
        yield f.name, data
        # El reporte HTML nativo incrusta sus datos como ZIP en base64
        m = re.search(rb"data:application/zip;base64,([A-Za-z0-9+/=]+)", data)
        if m:
            with zipfile.ZipFile(io.BytesIO(base64.b64decode(m.group(1)))) as z:
                for n in z.namelist():
                    yield f"{f.name}#embebido:{n}", z.read(n)


def redactar(data: bytes, secretos: list[bytes]) -> bytes:
    for s in secretos:
        data = data.replace(s, b"[REDACTADO]")
    return JWT.sub(b"[JWT-REDACTADO]", data)


def redactar_html_embebido(data: bytes, secretos: list[bytes]) -> bytes:
    m = re.search(rb"data:application/zip;base64,([A-Za-z0-9+/=]+)", data)
    if not m:
        return redactar(data, secretos)
    entrada = zipfile.ZipFile(io.BytesIO(base64.b64decode(m.group(1))))
    salida = io.BytesIO()
    cambio = False
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for info in entrada.infolist():
            original = entrada.read(info.filename)
            nuevo = redactar(original, secretos)
            cambio |= nuevo != original
            z.writestr(info, nuevo)
    cuerpo = b"data:application/zip;base64," + base64.b64encode(salida.getvalue()) if cambio else data[m.start():m.end()]
    return redactar(data[: m.start()], secretos) + cuerpo + redactar(data[m.end():], secretos)


def sanear(run: Path) -> dict:
    secretos: set[bytes] = set()
    for estado in run.glob("metadata/estado-compartido-*.json"):
        datos = json.loads(estado.read_text(encoding="utf-8"))
        if datos.get("password") and datos["password"] != "[REDACTADO]":
            secretos.add(datos["password"].encode())
        datos["password"] = "[REDACTADO]"
        estado.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    for f in archivos_saneables(run):
        for _, data in contenidos(f):
            for p in PATRONES_RECOLECCION:
                for m in p.finditer(data):
                    valor = m.group(1)
                    if len(valor) >= 12 and b"REDACTADO" not in valor:
                        secretos.add(valor)
    lista = sorted(secretos, key=len, reverse=True)
    modificados = 0
    for f in archivos_saneables(run):
        data = f.read_bytes()
        if f.suffix == ".zip":
            entrada = zipfile.ZipFile(io.BytesIO(data))
            salida = io.BytesIO()
            cambio = False
            with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
                for info in entrada.infolist():
                    contenido = entrada.read(info.filename)
                    if Path(info.filename).suffix.lower() not in BINARIO:
                        nuevo = redactar(contenido, lista)
                        cambio |= nuevo != contenido
                        contenido = nuevo
                    z.writestr(info, contenido)
            if cambio:
                f.write_bytes(salida.getvalue())
                modificados += 1
        else:
            nuevo = redactar_html_embebido(data, lista) if f.suffix == ".html" else redactar(data, lista)
            if nuevo != data:
                f.write_bytes(nuevo)
                modificados += 1
    # Verificación independiente: ningún secreto ni JWT debe quedar
    restos = []
    for f in archivos_saneables(run):
        for nombre, data in contenidos(f):
            for s in lista:
                if s in data:
                    restos.append(nombre)
            if JWT.search(data):
                restos.append(nombre + " (JWT)")
    return {
        "valores_secretos_detectados": len(lista),
        "archivos_redactados": modificados,
        "apariciones_restantes": len(restos),
        "archivos_con_restos": sorted(set(restos))[:20],
        "metodo": "Se recolectan los valores reales de contraseña sintética, cookie amauta_session, CSRF, access_token "
                  "y Bearer en todos los archivos de texto y entradas de ZIP (trazas y reporte HTML embebido); se "
                  "sustituyen por [REDACTADO] y se vuelve a buscar cada valor.",
    }


# ─── 2. Validación de trazas y vídeos ──────────────────────────────────────────────────────
def validar_trazas(run: Path) -> list[dict]:
    salida = []
    for f in sorted((run / "traces").glob("*.zip")):
        r = {"traza": f"traces/{f.name}", "bytes": f.stat().st_size, "ok": False}
        try:
            with zipfile.ZipFile(f) as z:
                r["integro"] = z.testzip() is None
                nombres = z.namelist()
                trazas = [n for n in nombres if n.endswith(".trace")]
                eventos = [json.loads(line) for n in trazas for line in z.read(n).decode().splitlines() if line.strip()]
                r["acciones"] = sum(1 for e in eventos if e.get("type") == "before")
                r["capturas"] = sum(1 for e in eventos if e.get("type") == "screencast-frame")
                r["red"] = any(n.endswith(".network") for n in nombres)
                r["ok"] = r["integro"] and bool(trazas) and r["acciones"] > 0
        except Exception as exc:  # noqa: BLE001 - se informa cualquier traza ilegible
            r["error"] = str(exc)
        salida.append(r)
    return salida


def validar_videos(run: Path, node: str) -> list[dict]:
    script = Path(__file__).with_name("validar-videos.cjs")
    subprocess.run([node, str(script), str(run)], cwd=script.parent.parent, check=False)
    archivo = run / "metadata" / "validacion-videos.json"
    return json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else []


# ─── 3. Datos consolidados ─────────────────────────────────────────────────────────────────
def consolidar(run: Path, saneado: dict, trazas: list[dict], videos: list[dict]) -> dict:
    entorno = json.loads((run / "metadata/entorno.json").read_text(encoding="utf-8")) if (run / "metadata/entorno.json").exists() else {}
    pasos = leer_jsonl(run / "metadata/pasos.jsonl")
    eventos = leer_jsonl(run / "metadata/escenarios.jsonl")
    clasif_path = run / "metadata/clasificacion.json"
    clasificacion = json.loads(clasif_path.read_text(encoding="utf-8")) if clasif_path.exists() else {"bugs": [], "observaciones": []}
    videos_por_ruta = {v["video"]: v for v in videos}

    escenarios = []
    for fin in [e for e in eventos if e["evento"] == "fin"]:
        clave = (fin["pasada"], fin["escenario"])
        sus_pasos = [p for p in pasos if (p["pasada"], p["escenario"]) == clave]
        for a in fin["actores"]:
            v = videos_por_ruta.get(a["video"] or "")
            a["video_valido"] = bool(v and v["ok"])
            a["video_duracion_s"] = v["duracion_s"] if v else None
            esperado = a["duracion_esperada_video_ms"] / 1000
            a["diferencia_duracion_s"] = round(v["duracion_s"] - esperado, 1) if v and v["duracion_s"] else None
            # Tolerancia de sincronización: el vídeo debe cubrir la vida del contexto (±2 s)
            a["sincronizacion_ok"] = a["diferencia_duracion_s"] is not None and abs(a["diferencia_duracion_s"]) <= 2.0
        escenarios.append({**fin, "pasos": sus_pasos})
    escenarios.sort(key=lambda e: e["escenario"])

    # Marca y vídeo de cada ficha a partir del paso registrado («N. nombre»)
    for b in clasificacion.get("bugs", []):
        numero = int(b["paso"].split(".")[0]) if b.get("paso", "")[:1].isdigit() else None
        paso = next((p for p in pasos if p["escenario"] == b["escenario"] and p["numero"] == numero), None)
        if paso:
            b.setdefault("marca", mmss(paso["t_video_ms"]))
            b.setdefault("video", f"videos/{paso['escenario']}-{paso['actor']}.webm")
            if paso.get("captura") and paso["captura"] not in b.setdefault("evidencias", []):
                b["evidencias"].insert(0, paso["captura"])

    totales = Counter(p["estado"] for p in pasos)
    logs = []
    for f in sorted((run / "logs").glob("*.jsonl")):
        registros = leer_jsonl(f)
        logs.append({"archivo": f"logs/{f.name}", "total": len(registros), "por_tipo": dict(Counter(r.get("tipo", "proxy") for r in registros))})

    cobertura = []
    for funcion, ruta, patron in INVENTARIO:
        regex = re.compile(patron)
        hits = [p for p in pasos if regex.search(p["paso"])]
        estados = Counter(p["estado"] for p in hits)
        if not hits:
            estado = "SIN COBERTURA"
        elif estados.get("FAIL"):
            estado = "FAIL"
        elif estados.get("PASS") and not (estados.get("BLOCKED") or estados.get("NOT_RUN")):
            estado = "PASS"
        elif estados.get("PASS"):
            estado = "PARCIAL"
        else:
            estado = next(iter(estados))
        cobertura.append({"funcionalidad": funcion, "ruta": ruta, "pasos": len(hits), "estado": estado,
                          "detalle": dict(estados)})

    observaciones_auto = [
        {"escenario": p["escenario"], "paso": p["paso"], "texto": p["real"]}
        for p in pasos if "OBSERVACIÓN" in (p["real"] or "")
    ]
    inicio = min((e["fecha"] for e in eventos), default=None)
    fin = max((e["fecha"] for e in eventos), default=None)
    duracion = (datetime.fromisoformat(fin.replace("Z", "+00:00")) - datetime.fromisoformat(inicio.replace("Z", "+00:00"))).total_seconds() if inicio else 0
    return {
        "run_id": run.name,
        "etapa": run.name.split("-")[0],
        "generado": datetime.now().astimezone().isoformat(timespec="seconds"),
        "entorno": entorno,
        "periodo": {"inicio": inicio, "fin": fin, "duracion_s": round(duracion)},
        "totales": {e: totales.get(e, 0) for e in ESTADOS} | {"pasos": len(pasos), "escenarios": len(escenarios)},
        "escenarios": escenarios,
        "cobertura": cobertura,
        "bugs": clasificacion.get("bugs", []),
        "observaciones": clasificacion.get("observaciones", []),
        "observaciones_en_pasos": observaciones_auto,
        "logs": logs,
        "validacion": {"saneado": saneado, "trazas": trazas, "videos": videos},
        "limitaciones": clasificacion.get("limitaciones", []),
        "acciones_l07": clasificacion.get("acciones_l07", []),
        "conclusiones": clasificacion.get("conclusiones", []),
    }


# ─── 4. Informes ───────────────────────────────────────────────────────────────────────────
def informe_md(d: dict) -> str:
    t = d["totales"]
    out = [f"# Informe QA visual {d['etapa']} — {d['run_id']}", "",
           "> Campaña de **diagnóstico** con navegador visible y datos sintéticos. No corrige el producto ni valida "
           "científicamente el instrumento vocacional. El piloto con estudiantes sigue bloqueado.", "",
           "## Resumen", "",
           f"- Periodo: {d['periodo']['inicio']} → {d['periodo']['fin']} ({mmss(d['periodo']['duracion_s'] * 1000)})",
           f"- Escenarios: {t['escenarios']} · Pasos: {t['pasos']}",
           f"- **PASS {t['PASS']} · FAIL {t['FAIL']} · BLOCKED {t['BLOCKED']} · NOT_RUN {t['NOT_RUN']}**",
           f"- Frontend `{d['entorno'].get('frontend_commit')}` ({d['entorno'].get('frontend_rama')}) · Backend `{d['entorno'].get('backend_commit')}` · "
           f"Playwright {d['entorno'].get('playwright')} · Node {d['entorno'].get('node')} · slowMo {d['entorno'].get('slowmo_ms')} ms · "
           f"{'sin ventana' if d['entorno'].get('headless') == '1' else 'navegador visible'}", "",
           "## Escenarios", "", "| Escenario | Pasada | PASS | FAIL | BLOCKED | NOT_RUN | Duración | Vídeos |", "|---|---|---|---|---|---|---|---|"]
    for e in d["escenarios"]:
        vids = ", ".join(f"[{a['actor']}](../{a['video']})" for a in e["actores"] if a["video"])
        out.append(f"| {e['escenario']} {e['nombre']} | {e['pasada']} | {e['pass']} | {e['fail']} | {e['blocked']} | {e['not_run']} | {mmss(e['duracion_ms'])} | {vids} |")
    out += ["", "## Cobertura de funcionalidades", "", "| Funcionalidad | Ruta | Pasos | Estado |", "|---|---|---|---|"]
    out += [f"| {c['funcionalidad']} | `{c['ruta']}` | {c['pasos']} | {c['estado']} |" for c in d["cobertura"]]
    out += ["", "## Cronología por escenario", ""]
    for e in d["escenarios"]:
        out += [f"### {e['escenario']} — {e['nombre']} ({e['pasada']})", "",
                "| # | Vídeo | Actor | Paso | Estado | Duración | Resultado observado |", "|---|---|---|---|---|---|---|"]
        for p in e["pasos"]:
            real = (p["real"] or "").replace("|", "\\|").replace("\n", " ")
            if p.get("error"):
                real += f" — Error: `{p['error'].splitlines()[0][:180]}`"
            out.append(f"| {p['numero']} | {mmss(p['t_video_ms'])} | {p['actor']} | {p['paso']} | **{p['estado']}** | {p['duracion_ms']} ms | {real} |")
        out.append("")
    out += ["## Fichas de error", ""]
    if not d["bugs"]:
        out.append(f"No se registraron fichas BUG-{d['etapa']}.")
    for b in d["bugs"]:
        out += [f"### {b['id']} — {b['titulo']}", "",
                f"- **Estado:** {b.get('estado', 'PENDIENTE DE REVISIÓN')} · **Severidad:** {b['severidad']} · **Tipo:** {b['tipo']}",
                f"- **Escenario / paso:** {b['escenario']} / {b['paso']} · **Vídeo:** {b.get('video', '—')} en {b.get('marca', '—')}",
                f"- **Evidencia:** {', '.join(b.get('evidencias', []))}",
                f"- **Pasos para reproducir:** {b['reproducir']}",
                f"- **Esperado:** {b['esperado']}", f"- **Observado:** {b['observado']}",
                f"- **Causa probable (sin verificar en código salvo indicación):** {b.get('causa', '—')}",
                f"- **Recomendación:** {b.get('recomendacion', '—')}", ""]
    out += ["## Observaciones", ""]
    out += [f"- **{o['id']}** {o['texto']}" for o in d["observaciones"]] or ["Ninguna adicional."]
    v = d["validacion"]
    out += ["", "## Validación de evidencias", "",
            f"- Vídeos reproducibles: {sum(x['ok'] for x in v['videos'])}/{len(v['videos'])}",
            f"- Trazas íntegras con acciones: {sum(x['ok'] for x in v['trazas'])}/{len(v['trazas'])}",
            f"- Sincronización vídeo/contexto (|diferencia| ≤ 2 s): {sum(a['sincronizacion_ok'] for e in d['escenarios'] for a in e['actores'])}/"
            f"{sum(len(e['actores']) for e in d['escenarios'])} actores"
            + "".join(f"; {e['escenario']}/{a['actor']} {a['diferencia_duracion_s']} s" for e in d["escenarios"] for a in e["actores"] if not a["sincronizacion_ok"]),
            f"- Saneado: {v['saneado']['valores_secretos_detectados']} valores secretos detectados, "
            f"{v['saneado']['archivos_redactados']} archivos redactados, **{v['saneado']['apariciones_restantes']} apariciones restantes**.", "",
            "## Limitaciones", ""]
    out += [f"- {x}" for x in d["limitaciones"]]
    out += ["", "## Conclusiones", ""] + [f"- {x}" for x in d["conclusiones"]]
    out += ["", "## Acciones sugeridas para L07", ""] + [f"{i}. {x}" for i, x in enumerate(d["acciones_l07"], 1)]
    return "\n".join(out) + "\n"


def informe_html(d: dict) -> str:
    e_ = html.escape
    t = d["totales"]
    filas = []
    for e in d["escenarios"]:
        videos = "".join(
            f'<figure><video id="v-{e_(e["pasada"])}-{e_(e["escenario"])}-{e_(a["actor"])}" controls preload="metadata" src="../{e_(a["video"])}" width="560"></video>'
            f'<figcaption>{e_(a["actor"])} ({e_(a["rol"])}, {e_(a["dispositivo"])}) · vídeo {a.get("video_duracion_s")} s · '
            f'<a href="../{e_(a["traza"] or "")}">traza</a></figcaption></figure>'
            for a in e["actores"] if a["video"])
        pasos = []
        for p in e["pasos"]:
            vid = f'v-{e["pasada"]}-{e["escenario"]}-{p["actor"]}'
            salto = (f'<button type="button" onclick="ir(\'{e_(vid)}\',{(p["t_video_ms"] or 0) / 1000:.1f})" '
                     f'aria-label="Ir al paso {p["numero"]} de {e_(e["escenario"])} en el vídeo de {e_(p["actor"])}">{mmss(p["t_video_ms"])}</button>') if p["t_video_ms"] is not None else "—"
            captura = f'<a href="../{e_(p["captura"])}">captura</a>' if p.get("captura") else ""
            error = f'<details><summary>Error técnico</summary><pre>{e_(p["error"])}</pre></details>' if p.get("error") else ""
            pasos.append(f'<tr class="{p["estado"]}"><td>{p["numero"]}</td><td>{salto}</td><td>{e_(p["actor"])}</td><td>{e_(p["paso"])}</td>'
                         f'<td>{e_(p["esperado"])}</td><td>{e_(p["real"] or "")}{error}</td><td><span class="est">{p["estado"]}</span></td>'
                         f'<td>{p["duracion_ms"]} ms</td><td>{captura}</td></tr>')
        filas.append(
            f'<section aria-labelledby="h-{e_(e["pasada"])}-{e_(e["escenario"])}"><h3 id="h-{e_(e["pasada"])}-{e_(e["escenario"])}">{e_(e["escenario"])} — {e_(e["nombre"])} '
            f'<small>({e_(e["pasada"])}; PASS {e["pass"]}, FAIL {e["fail"]}, BLOCKED {e["blocked"]}, NOT_RUN {e["not_run"]})</small></h3>'
            f'<div class="videos">{videos}</div>'
            f'<table><caption>Cronología de {e_(e["escenario"])} (marca = tiempo en el vídeo del actor, ±1 s)</caption>'
            '<thead><tr><th scope="col">#</th><th scope="col">Vídeo</th><th scope="col">Actor</th><th scope="col">Paso</th>'
            '<th scope="col">Esperado</th><th scope="col">Observado</th><th scope="col">Estado</th><th scope="col">Duración</th><th scope="col">Evidencia</th></tr></thead>'
            f'<tbody>{"".join(pasos)}</tbody></table></section>')
    bugs = "".join(
        f'<article><h3>{e_(b["id"])} — {e_(b["titulo"])}</h3><dl>'
        + "".join(f"<dt>{k}</dt><dd>{e_(str(v))}</dd>" for k, v in [
            ("Estado", b.get("estado", "PENDIENTE DE REVISIÓN")), ("Severidad", b["severidad"]), ("Tipo", b["tipo"]),
            ("Escenario / paso", f'{b["escenario"]} / {b["paso"]}'), ("Vídeo", f'{b.get("video", "—")} en {b.get("marca", "—")}'),
            ("Reproducir", b["reproducir"]), ("Esperado", b["esperado"]), ("Observado", b["observado"]),
            ("Causa probable", b.get("causa", "—")), ("Recomendación", b.get("recomendacion", "—")),
            ("Evidencias", ", ".join(b.get("evidencias", [])))])
        + "</dl></article>" for b in d["bugs"]) or f"<p>No se registraron fichas BUG-{e_(d['etapa'])}.</p>"
    cobertura = "".join(
        f'<tr class="{e_(c["estado"])}"><td>{e_(c["funcionalidad"])}</td><td><code>{e_(c["ruta"])}</code></td>'
        f'<td>{c["pasos"]}</td><td>{e_(c["estado"])}</td></tr>' for c in d["cobertura"])
    v = d["validacion"]
    return f"""<!doctype html>
<html lang="es-PE"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe QA visual {e_(d['etapa'])} — {e_(d['run_id'])}</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0 auto;max-width:1400px;padding:1rem 1.5rem;color:#1a1a1a;line-height:1.5}}
h1{{font-size:1.8rem}} table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.9rem}}
th,td{{border:1px solid #9a9a9a;padding:.35rem .5rem;text-align:left;vertical-align:top}} th{{background:#e8eef7}}
caption{{text-align:left;font-weight:600;padding:.3rem 0}}
.PASS .est{{background:#d9f2df;color:#0b4d1e}} .FAIL .est{{background:#fbd5d5;color:#7a0b0b}}
.BLOCKED .est{{background:#ffe8c2;color:#6b3d00}} .NOT_RUN .est{{background:#e2e2e2;color:#2b2b2b}}
.est{{padding:.1rem .4rem;border-radius:.3rem;font-weight:700}}
.videos{{display:flex;flex-wrap:wrap;gap:1rem}} figure{{margin:0}} figcaption{{font-size:.85rem}}
button{{font:inherit;padding:.15rem .5rem;cursor:pointer}} button:focus-visible,a:focus-visible{{outline:3px solid #1d4ed8;outline-offset:2px}}
.filtros{{position:sticky;top:0;background:#fff;padding:.5rem 0;border-bottom:1px solid #ccc;z-index:1}}
.oculto{{display:none}} pre{{white-space:pre-wrap;font-size:.8rem}} dt{{font-weight:700}} dd{{margin:0 0 .4rem 1rem}}
.aviso{{border-left:4px solid #b45309;background:#fff7ed;padding:.5rem 1rem}}
</style></head><body>
<header><h1>Informe QA visual {e_(d['etapa'])} — {e_(d['run_id'])}</h1>
<p class="aviso">Campaña de diagnóstico con datos sintéticos. No corrige el producto ni constituye validación científica del instrumento; el piloto con estudiantes sigue bloqueado.</p></header>
<main>
<h2>Resumen</h2>
<p>Periodo {e_(str(d['periodo']['inicio']))} → {e_(str(d['periodo']['fin']))} ({mmss(d['periodo']['duracion_s'] * 1000)}).
Escenarios {t['escenarios']}, pasos {t['pasos']}: <strong>PASS {t['PASS']}, FAIL {t['FAIL']}, BLOCKED {t['BLOCKED']}, NOT_RUN {t['NOT_RUN']}</strong>.
Frontend <code>{e_(str(d['entorno'].get('frontend_commit')))}</code>, backend <code>{e_(str(d['entorno'].get('backend_commit')))}</code>, Playwright {e_(str(d['entorno'].get('playwright')))}.</p>
<p>Vídeos reproducibles {sum(x['ok'] for x in v['videos'])}/{len(v['videos'])}; trazas válidas {sum(x['ok'] for x in v['trazas'])}/{len(v['trazas'])};
sincronización vídeo/contexto ≤ 2 s en {sum(a['sincronizacion_ok'] for e in d['escenarios'] for a in e['actores'])}/{sum(len(e['actores']) for e in d['escenarios'])} actores;
secretos restantes tras el saneado: {v['saneado']['apariciones_restantes']}.</p>
<h2>Cobertura de funcionalidades</h2>
<table><caption>Inventario de funcionalidades y estado observado</caption><thead><tr><th scope="col">Funcionalidad</th>
<th scope="col">Ruta</th><th scope="col">Pasos</th><th scope="col">Estado</th></tr></thead><tbody>{cobertura}</tbody></table>
<h2>Cronología y vídeos</h2>
<div class="filtros" role="group" aria-label="Filtrar pasos por estado">
<button type="button" aria-pressed="true" onclick="filtrar(this,'')">Todos</button>
{''.join(f'<button type="button" aria-pressed="false" onclick="filtrar(this,{chr(39)}{s}{chr(39)})">{s}</button>' for s in ESTADOS)}
</div>
{''.join(filas)}
<h2>Fichas de error</h2>{bugs}
<h2>Observaciones</h2><ul>{''.join(f"<li><strong>{e_(o['id'])}</strong> {e_(o['texto'])}</li>" for o in d['observaciones']) or '<li>Ninguna adicional.</li>'}</ul>
<h2>Limitaciones</h2><ul>{''.join(f"<li>{e_(x)}</li>" for x in d['limitaciones'])}</ul>
<h2>Conclusiones</h2><ul>{''.join(f"<li>{e_(x)}</li>" for x in d['conclusiones'])}</ul>
<h2>Acciones sugeridas para L07</h2><ol>{''.join(f"<li>{e_(x)}</li>" for x in d['acciones_l07'])}</ol>
</main>
<script>
function ir(id,s){{const v=document.getElementById(id);if(!v)return;v.currentTime=s;v.scrollIntoView({{block:'center'}});v.play();v.focus();}}
function filtrar(b,e){{document.querySelectorAll('.filtros button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
document.querySelectorAll('tbody tr').forEach(tr=>{{if(!tr.closest('section'))return;tr.classList.toggle('oculto',!!e&&!tr.classList.contains(e));}});}}
</script></body></html>
"""


def informe_docx(d: dict, run: Path, destino: Path) -> dict:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt

    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Calibri"
    estilo.font.size = Pt(10)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.8)

    def tabla(cabecera: list[str], filas: list[list[str]], anchos: list[float] | None = None):
        tb = doc.add_table(rows=1, cols=len(cabecera))
        tb.style = "Light Grid Accent 1"
        for celda, texto in zip(tb.rows[0].cells, cabecera):
            celda.text = texto
            celda.paragraphs[0].runs[0].bold = True
        for fila in filas:
            cells = tb.add_row().cells
            for celda, texto in zip(cells, fila):
                celda.text = str(texto)
        if anchos:
            for fila in tb.rows:
                for celda, ancho in zip(fila.cells, anchos):
                    celda.width = Cm(ancho)
        return tb

    t = d["totales"]
    portada = doc.add_paragraph()
    portada.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = portada.add_run(f"\n\nAmautaIA\nInforme de QA visual funcional — {d['etapa']}\n")
    r.bold = True
    r.font.size = Pt(22)
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run(f"Playwright Visual QA Recorder · Ejecución {d['run_id']}\n"
                f"Frontend {d['entorno'].get('frontend_commit')} · Backend {d['entorno'].get('backend_commit')}\n"
                f"Generado {d['generado']}").font.size = Pt(11)
    doc.add_paragraph("Documento de diagnóstico técnico con datos sintéticos. No corrige el producto, no valida "
                      "científicamente el instrumento vocacional y no autoriza pilotos con estudiantes.").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    doc.add_heading("1. Resumen ejecutivo", 1)
    doc.add_paragraph(f"Se ejecutaron {t['escenarios']} escenarios con {t['pasos']} pasos entre {d['periodo']['inicio']} y "
                      f"{d['periodo']['fin']} ({mmss(d['periodo']['duracion_s'] * 1000)}). Resultado: PASS {t['PASS']}, FAIL {t['FAIL']}, "
                      f"BLOCKED {t['BLOCKED']}, NOT_RUN {t['NOT_RUN']}. Se registraron {len(d['bugs'])} fichas de error y "
                      f"{len(d['observaciones'])} observaciones.")
    for c in d["conclusiones"][:4]:
        doc.add_paragraph(c, style="List Bullet")

    doc.add_heading("2. Entorno y método", 1)
    tabla(["Elemento", "Valor"], [[k, str(v)] for k, v in d["entorno"].items()], [5, 12])
    doc.add_paragraph(
        "Cada actor usa un contexto de navegador propio con vídeo (1366×768 en escritorio) y traza de Playwright. "
        "La marca de vídeo de cada paso es el instante de inicio del paso menos la creación del contexto del actor; "
        "precisión aproximada de ±1 s. Los pasos posteriores a un fallo del mismo escenario se registran como BLOCKED; "
        "lo que el entorno no permite (proveedor de IA real) como NOT_RUN. Servidores aislados (8010/3300) sobre bases "
        "de datos de prueba recreadas; servidores del usuario no se tocan.")

    doc.add_heading("3. Resultados por escenario", 1)
    tabla(["Escenario", "Pasada", "PASS", "FAIL", "BLOCKED", "NOT_RUN", "Duración"],
          [[f"{e['escenario']} {e['nombre']}", e["pasada"], e["pass"], e["fail"], e["blocked"], e["not_run"], mmss(e["duracion_ms"])] for e in d["escenarios"]],
          [6.5, 2.2, 1.3, 1.3, 1.6, 1.6, 1.8])

    doc.add_heading("4. Cobertura de funcionalidades", 1)
    tabla(["Funcionalidad", "Ruta", "Pasos", "Estado"],
          [[c["funcionalidad"], c["ruta"], c["pasos"], c["estado"]] for c in d["cobertura"]], [6.5, 6.5, 1.3, 2.4])

    doc.add_heading("5. Cronología sincronizada con los vídeos", 1)
    for e in d["escenarios"]:
        doc.add_heading(f"{e['escenario']} — {e['nombre']} ({e['pasada']})", 2)
        for a in e["actores"]:
            doc.add_paragraph(f"Vídeo {a['actor']} ({a['dispositivo']}): {a['video']} · {a.get('video_duracion_s')} s · traza {a['traza']}", style="List Bullet")
        tabla(["#", "Vídeo", "Actor", "Paso", "Estado", "Resultado observado"],
              [[p["numero"], mmss(p["t_video_ms"]), p["actor"], p["paso"], p["estado"],
                (p["real"] or "") + (f" Error: {p['error'].splitlines()[0][:200]}" if p.get("error") else "")] for p in e["pasos"]],
              [0.8, 1.4, 2.2, 4.8, 1.6, 6.4])

    doc.add_heading("6. Fichas de error", 1)
    if not d["bugs"]:
        doc.add_paragraph(f"No se registraron fichas BUG-{d['etapa']}.")
    for b in d["bugs"]:
        doc.add_heading(f"{b['id']} — {b['titulo']}", 2)
        tabla(["Campo", "Valor"], [
            ["Estado", b.get("estado", "PENDIENTE DE REVISIÓN")], ["Severidad", b["severidad"]], ["Tipo", b["tipo"]],
            ["Escenario / paso", f"{b['escenario']} / {b['paso']}"], ["Vídeo y marca", f"{b.get('video', '—')} en {b.get('marca', '—')}"],
            ["Pasos para reproducir", b["reproducir"]], ["Esperado", b["esperado"]], ["Observado", b["observado"]],
            ["Causa probable", b.get("causa", "—")], ["Recomendación", b.get("recomendacion", "—")],
            ["Evidencias", ", ".join(b.get("evidencias", []))]], [4, 13])
        for ev in b.get("evidencias", []):
            ruta = run / ev
            if ruta.suffix == ".png" and ruta.exists():
                doc.add_picture(str(ruta), width=Cm(14))
                doc.add_paragraph(f"Figura: {ev}").alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("7. Observaciones", 1)
    for o in d["observaciones"] or [{"id": "—", "texto": "Ninguna adicional."}]:
        doc.add_paragraph(f"{o['id']}: {o['texto']}", style="List Bullet")

    doc.add_heading("8. Validación de evidencias", 1)
    v = d["validacion"]
    tabla(["Vídeo", "Bytes", "Duración (s)", "Resolución", "Reproduce"],
          [[x["video"], x["bytes"], x["duracion_s"], f"{x['ancho']}x{x['alto']}", "sí" if x["ok"] else f"no ({x.get('error')})"] for x in v["videos"]],
          [7, 2, 2, 2.5, 3])
    doc.add_paragraph("")
    tabla(["Traza", "Bytes", "Acciones", "Íntegra"],
          [[x["traza"], x["bytes"], x.get("acciones", "—"), "sí" if x["ok"] else f"no ({x.get('error', '')})"] for x in v["trazas"]], [8, 3, 2.5, 3])
    doc.add_paragraph("")
    tabla(["Escenario / actor", "Vida del contexto (s)", "Vídeo (s)", "Diferencia (s)", "Sincronización ≤ 2 s"],
          [[f"{e['escenario']} / {a['actor']}", round(a["duracion_esperada_video_ms"] / 1000, 1), a.get("video_duracion_s"),
            a.get("diferencia_duracion_s"), "sí" if a["sincronizacion_ok"] else "NO"] for e in d["escenarios"] for a in e["actores"]],
          [6, 3, 2.5, 2.5, 3])
    s = v["saneado"]
    doc.add_paragraph(f"Saneado de secretos: {s['valores_secretos_detectados']} valores detectados, {s['archivos_redactados']} archivos "
                      f"redactados y {s['apariciones_restantes']} apariciones restantes. {s['metodo']}")

    doc.add_heading("9. Limitaciones", 1)
    for x in d["limitaciones"]:
        doc.add_paragraph(x, style="List Bullet")
    doc.add_heading("10. Conclusiones", 1)
    for x in d["conclusiones"]:
        doc.add_paragraph(x, style="List Bullet")
    doc.add_heading("11. Acciones sugeridas para L07", 1)
    for x in d["acciones_l07"]:
        doc.add_paragraph(x, style="List Number")
    doc.save(destino)

    # Validación del DOCX: se reabre y se cuentan secciones y tablas
    comprobado = Document(destino)
    textos = "\n".join(p.text for p in comprobado.paragraphs)
    return {"docx": destino.name, "bytes": destino.stat().st_size, "tablas": len(comprobado.tables),
            "parrafos": len(comprobado.paragraphs), "imagenes": len(comprobado.inline_shapes),
            "tiene_cronologia": "Cronología sincronizada" in textos, "tiene_fichas": "Fichas de error" in textos}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--node", default="node")
    args = ap.parse_args()
    run = Path(args.run_dir).resolve()
    saneado = sanear(run)
    # Re-ejecutable: se conservan las cifras del primer saneado y se actualiza la verificación de restos
    registro = run / "metadata" / "saneado.json"
    if registro.exists():
        primero = json.loads(registro.read_text(encoding="utf-8"))
        primero["apariciones_restantes"] = saneado["apariciones_restantes"]
        primero["archivos_con_restos"] = saneado["archivos_con_restos"]
        primero["reverificado"] = datetime.now().astimezone().isoformat(timespec="seconds")
        saneado = primero
    registro.write_text(json.dumps(saneado, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saneado: {saneado['valores_secretos_detectados']} secretos, {saneado['archivos_redactados']} archivos, restos {saneado['apariciones_restantes']}")
    trazas = validar_trazas(run)
    videos = validar_videos(run, args.node)
    datos = consolidar(run, saneado, trazas, videos)
    rep = run / "reportes"
    nombre = f"INFORME_QA_VISUAL_{datos['etapa']}"
    (rep / f"{nombre}.md").write_text(informe_md(datos), encoding="utf-8")
    (rep / f"{nombre}.html").write_text(informe_html(datos), encoding="utf-8")
    datos["validacion"]["docx"] = informe_docx(datos, run, rep / f"{nombre}.docx")
    (rep / "resultados.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    json.loads((rep / "resultados.json").read_text(encoding="utf-8"))
    t = datos["totales"]
    print(f"PASS {t['PASS']} · FAIL {t['FAIL']} · BLOCKED {t['BLOCKED']} · NOT_RUN {t['NOT_RUN']} · pasos {t['pasos']}")
    print(f"Vídeos {sum(v['ok'] for v in videos)}/{len(videos)} · trazas {sum(x['ok'] for x in trazas)}/{len(trazas)} · DOCX {datos['validacion']['docx']}")
    return 0 if saneado["apariciones_restantes"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
