#!/usr/bin/env python3
"""Informe comparativo L06 → L07 de AmautaIA (antes y después de corregir BUG-L06-001…005).

Uso: <python con python-docx> e2e/visual/comparar_l06_l07.py <RUN_L06> <RUN_L07>

Lee <RUN>/reportes/resultados.json de ambas ejecuciones (generados por generar_informe.py) y
<RUN_L07>/metadata/correcciones.json (qué se corrigió, dónde y con qué pruebas). Escribe en
<RUN_L07>/reportes/comparativo/: REPORTE_COMPARATIVO_L06_L07.{md,html,docx} y resultados.json.

Reglas: un defecto solo es CORREGIDO si el paso equivalente de la campaña L07 y su regresión
específica se ejecutaron y pasaron. Los estados PASS/FAIL/BLOCKED/NOT_RUN no se modifican. Solo
se enlazan archivos que existen.
"""
from __future__ import annotations

import html
import json
import os
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ESTADOS = ("PASS", "FAIL", "BLOCKED", "NOT_RUN")
CAMPANA = ("principal", "representante")


def mmss(ms: float | None) -> str:
    if ms is None:
        return "—"
    total = max(0, int(ms // 1000))
    return f"{total // 60:02d}:{total % 60:02d}"


class Rutas:
    """Rutas relativas desde reportes/comparativo/ con comprobación de existencia."""

    def __init__(self, base: Path, l06: Path, l07: Path) -> None:
        self.base, self.l06, self.l07 = base, l06, l07
        self.rotas: list[str] = []

    def rel(self, run: Path, ruta: str | None) -> str | None:
        if not ruta:
            return None
        destino = run / ruta
        if not destino.exists():
            self.rotas.append(str(destino))
            return None
        return os.path.relpath(destino, self.base).replace(os.sep, "/")


def indice(datos: dict) -> dict[tuple[str, str, str], dict]:
    return {(p["pasada"], p["escenario"], p["paso"]): p for e in datos["escenarios"] for p in e["pasos"]}


def actor_video(datos: dict, pasada: str, escenario: str, actor: str) -> dict | None:
    for e in datos["escenarios"]:
        if e["pasada"] == pasada and e["escenario"] == escenario:
            return next((a for a in e["actores"] if a["actor"] == actor), None)
    return None


def totales(datos: dict, pasadas: tuple[str, ...]) -> dict:
    c = Counter(p["estado"] for e in datos["escenarios"] if e["pasada"] in pasadas for p in e["pasos"])
    return {s: c.get(s, 0) for s in ESTADOS} | {"pasos": sum(c.values())}


def construir(l06_dir: Path, l07_dir: Path) -> tuple[dict, Rutas]:
    l06 = json.loads((l06_dir / "reportes/resultados.json").read_text(encoding="utf-8"))
    l07 = json.loads((l07_dir / "reportes/resultados.json").read_text(encoding="utf-8"))
    corr = json.loads((l07_dir / "metadata/correcciones.json").read_text(encoding="utf-8"))
    base = l07_dir / "reportes" / "comparativo"
    base.mkdir(parents=True, exist_ok=True)
    rutas = Rutas(base, l06_dir, l07_dir)
    i06, i07 = indice(l06), indice(l07)
    bugs06 = {b["id"]: b for b in l06["bugs"]}

    comparacion = []
    for c in corr["bugs"]:
        b06 = bugs06[c["id"]]
        numero = int(b06["paso"].split(".")[0])
        p06 = next(p for p in i06.values() if p["escenario"] == b06["escenario"] and p["numero"] == numero)
        p07 = i07.get((p06["pasada"], p06["escenario"], p06["paso"]))
        regresion = [p for e in l07["escenarios"] if e["escenario"] == c["regresion"] for p in e["pasos"]]
        reg_estado = Counter(p["estado"] for p in regresion)
        reg_ok = bool(regresion) and set(reg_estado) == {"PASS"}
        if p07 is None and not regresion:
            estado = "NO VERIFICADO"
        elif p07 is not None and p07["estado"] == "PASS" and reg_ok:
            estado = "CORREGIDO"
        elif p07 is not None and p07["estado"] in ("BLOCKED", "NOT_RUN"):
            estado = "NO VERIFICADO"
        else:
            estado = "PERSISTE"
        v06 = actor_video(l06, p06["pasada"], p06["escenario"], p06["actor"])
        v07 = actor_video(l07, p07["pasada"], p07["escenario"], p07["actor"]) if p07 else None
        reg_primero = regresion[0] if regresion else None
        vreg = actor_video(l07, "regresiones", c["regresion"], reg_primero["actor"]) if reg_primero else None
        comparacion.append({
            **c,
            "titulo_l06": b06["titulo"], "severidad": b06["severidad"],
            "problema": b06["observado"], "causa_l06": b06.get("causa"),
            "paso": p06["paso"], "escenario": p06["escenario"],
            "l06": {"estado": p06["estado"], "marca": mmss(p06["t_video_ms"]), "t_s": (p06["t_video_ms"] or 0) / 1000,
                    "video": rutas.rel(l06_dir, v06 and v06["video"]), "traza": rutas.rel(l06_dir, v06 and v06["traza"]),
                    "captura": rutas.rel(l06_dir, p06.get("captura")), "error": p06.get("error"), "real": p06.get("real")},
            "l07": None if p07 is None else {
                "estado": p07["estado"], "marca": mmss(p07["t_video_ms"]), "t_s": (p07["t_video_ms"] or 0) / 1000,
                "video": rutas.rel(l07_dir, v07 and v07["video"]), "traza": rutas.rel(l07_dir, v07 and v07["traza"]),
                "captura": rutas.rel(l07_dir, p07.get("captura")), "error": p07.get("error"), "real": p07.get("real")},
            "regresion_resultado": {
                "pasos": len(regresion), **{s: reg_estado.get(s, 0) for s in ESTADOS},
                "video": rutas.rel(l07_dir, vreg and vreg["video"]), "traza": rutas.rel(l07_dir, vreg and vreg["traza"]),
                "pasos_detalle": [{"numero": p["numero"], "paso": p["paso"], "estado": p["estado"], "marca": mmss(p["t_video_ms"]),
                                   "t_s": (p["t_video_ms"] or 0) / 1000, "actor": p["actor"], "real": p["real"], "error": p.get("error"),
                                   "video": rutas.rel(l07_dir, (actor_video(l07, "regresiones", c["regresion"], p["actor"]) or {}).get("video")),
                                   "captura": rutas.rel(l07_dir, p.get("captura"))} for p in regresion],
            },
            "evidencias_adicionales": [{"ruta": r, "enlace": rutas.rel(l07_dir, r)} for r in c.get("evidencias", [])],
            "estado": estado,
        })

    # Cambios de estado entre campañas (mismo escenario y paso)
    cambios = []
    for clave, p07 in i07.items():
        if clave[0] not in CAMPANA:
            continue
        p06 = i06.get(clave)
        antes = p06["estado"] if p06 else "NUEVO"
        if antes != p07["estado"]:
            cambios.append({"pasada": clave[0], "escenario": clave[1], "paso": clave[2], "l06": antes, "l07": p07["estado"]})
    desaparecidos = [{"pasada": k[0], "escenario": k[1], "paso": k[2], "l06": v["estado"]} for k, v in i06.items() if k not in i07]

    cronologia = [{
        "pasada": p["pasada"], "escenario": p["escenario"], "rol": p["rol"], "actor": p["actor"],
        "tiempo_video": mmss(p["t_video_ms"]), "t_s": (p["t_video_ms"] or 0) / 1000 if p["t_video_ms"] is not None else None,
        "accion": p["accion"], "paso": p["paso"], "esperado": p["esperado"], "obtenido": p["real"], "error": p.get("error"),
        "estado": p["estado"], "estado_l06": (i06.get((p["pasada"], p["escenario"], p["paso"])) or {}).get("estado", "—"),
        "video": rutas.rel(l07_dir, (actor_video(l07, p["pasada"], p["escenario"], p["actor"]) or {}).get("video")),
        "captura": rutas.rel(l07_dir, p.get("captura")),
    } for e in l07["escenarios"] for p in e["pasos"]]

    escenarios = []
    claves = sorted({(e["pasada"], e["escenario"], e["nombre"]) for e in l06["escenarios"] + l07["escenarios"]}, key=lambda x: (x[0] != "regresiones", x[1]))
    for pasada, esc, nombre in claves:
        a = next((e for e in l06["escenarios"] if (e["pasada"], e["escenario"]) == (pasada, esc)), None)
        b = next((e for e in l07["escenarios"] if (e["pasada"], e["escenario"]) == (pasada, esc)), None)
        resumen = lambda e: None if e is None else {s: e[s.lower()] for s in ESTADOS} | {"duracion": mmss(e["duracion_ms"])}  # noqa: E731
        escenarios.append({"pasada": pasada, "escenario": esc, "nombre": nombre, "l06": resumen(a), "l07": resumen(b)})

    datos = {
        "generado": datetime.now().astimezone().isoformat(timespec="seconds"),
        "l06": {"run_id": l06["run_id"], "entorno": l06["entorno"], "periodo": l06["periodo"], "campana": totales(l06, CAMPANA)},
        "l07": {"run_id": l07["run_id"], "entorno": l07["entorno"], "periodo": l07["periodo"],
                "campana": totales(l07, CAMPANA), "regresiones": totales(l07, ("regresiones",)),
                "validacion": {k: v for k, v in l07["validacion"].items() if k != "trazas"}},
        "commits": corr.get("commits", {}),
        "bugs": comparacion,
        "cambios_de_estado": cambios,
        "pasos_l06_sin_equivalente": desaparecidos,
        "escenarios": escenarios,
        "cronologia": cronologia,
        "incidencias_nuevas": json.loads((l07_dir / "metadata/clasificacion.json").read_text(encoding="utf-8")).get("bugs", []),
        "observaciones_l06": corr.get("observaciones", []),
        "conclusiones": corr.get("conclusiones", {}),
        "limites": corr.get("limites", []),
        "recomendaciones_l08": corr.get("recomendaciones_l08", []),
    }
    datos["enlaces_rotos"] = rutas.rotas
    return datos, rutas


# ─── Markdown ──────────────────────────────────────────────────────────────────────────────
def md(d: dict) -> str:
    a, b = d["l06"], d["l07"]
    t6, t7, tr = a["campana"], b["campana"], b["regresiones"]
    out = ["# Informe comparativo L06 → L07 (AmautaIA)", "",
           "> Antes y después de corregir los cinco defectos de L06. Datos sintéticos; no es validación científica ni habilita el piloto.", "",
           "## A. Resumen ejecutivo", "",
           "| | L06 (antes) | L07 (después) |", "|---|---|---|",
           f"| Ejecución | `{a['run_id']}` | `{b['run_id']}` |",
           f"| Periodo | {a['periodo']['inicio']} → {a['periodo']['fin']} | {b['periodo']['inicio']} → {b['periodo']['fin']} |",
           f"| Duración (escenarios) | {mmss(a['periodo']['duracion_s'] * 1000)} | {mmss(b['periodo']['duracion_s'] * 1000)} |",
           f"| Frontend | `{a['entorno'].get('frontend_commit')}` ({a['entorno'].get('frontend_rama')}) | `{b['entorno'].get('frontend_commit')}` ({b['entorno'].get('frontend_rama')}) |",
           f"| Backend | `{a['entorno'].get('backend_commit')}` | `{b['entorno'].get('backend_commit')}` |",
           f"| Campaña: pasos | {t6['pasos']} | {t7['pasos']} |",
           f"| Campaña: PASS / FAIL / BLOCKED / NOT_RUN | {t6['PASS']} / {t6['FAIL']} / {t6['BLOCKED']} / {t6['NOT_RUN']} | {t7['PASS']} / {t7['FAIL']} / {t7['BLOCKED']} / {t7['NOT_RUN']} |",
           f"| Regresiones específicas | — | {tr['pasos']} pasos: {tr['PASS']} / {tr['FAIL']} / {tr['BLOCKED']} / {tr['NOT_RUN']} |",
           f"| Defectos corregidos | — | {sum(x['estado'] == 'CORREGIDO' for x in d['bugs'])} de {len(d['bugs'])} |",
           f"| Incidencias nuevas | — | {len(d['incidencias_nuevas'])} |", "",
           "## B. Comparación por defecto", "",
           "| Defecto | Severidad | L06 | L07 campaña | Regresión | Estado |", "|---|---|---|---|---|---|"]
    for x in d["bugs"]:
        r = x["regresion_resultado"]
        out.append(f"| {x['id']} | {x['severidad']} | {x['l06']['estado']} | {x['l07']['estado'] if x['l07'] else '—'} | "
                   f"{x['regresion']}: {r['PASS']}/{r['pasos']} PASS | **{x['estado']}** |")
    for x in d["bugs"]:
        r = x["regresion_resultado"]
        out += ["", f"### {x['id']} — {x['titulo_l06']}", "",
                f"- **Problema original:** {x['problema']}",
                f"- **Causa ({'confirmada' if x.get('causa_confirmada') else 'probable'}):** {x['causa']}",
                f"- **Archivos modificados:** {', '.join(f'`{f}`' for f in x['archivos'])}",
                f"- **Corrección:** {x['correccion']}",
                f"- **Pruebas específicas:** {'; '.join(x['pruebas'])}",
                f"- **L06:** {x['l06']['estado']} en «{x['paso']}» ({x['escenario']}), vídeo {x['l06']['video'] or '—'} en {x['l06']['marca']}; captura {x['l06']['captura'] or '—'}",
                f"- **L07 (campaña):** {x['l07']['estado'] if x['l07'] else 'no ejecutado'}"
                + (f", vídeo {x['l07']['video'] or '—'} en {x['l07']['marca']}; captura {x['l07']['captura'] or '—'}" if x["l07"] else ""),
                f"- **L07 (regresión {x['regresion']}):** {r['PASS']} PASS, {r['FAIL']} FAIL, {r['BLOCKED']} BLOCKED, {r['NOT_RUN']} NOT_RUN; vídeo {r['video'] or '—'}",
                f"- **Estado:** **{x['estado']}**"]
        if x.get("limite"):
            out.append(f"- **Límite:** {x['limite']}")
    out += ["", "## C. Tabla cronológica (L07)", "", "| Pasada | Escenario | Rol | Vídeo | Acción | Esperado | Obtenido | Estado | L06 |", "|---|---|---|---|---|---|---|---|---|"]
    for c in d["cronologia"]:
        obtenido = (c["obtenido"] or "").replace("|", "\\|").replace("\n", " ")
        if c.get("error"):
            obtenido += f" Error: `{c['error'].splitlines()[0][:160]}`"
        out.append(f"| {c['pasada']} | {c['escenario']} | {c['rol']} | {c['tiempo_video']} | {c['paso']}: {c['accion']} | {c['esperado']} | {obtenido} | **{c['estado']}** | {c['estado_l06']} |")
    out += ["", "### Cambios de estado entre campañas", ""]
    out += [f"- {c['escenario']} · {c['paso']}: {c['l06']} → **{c['l07']}**" for c in d["cambios_de_estado"]] or ["Ninguno."]
    out += ["", "## D. Incidencias nuevas", ""]
    if not d["incidencias_nuevas"]:
        out.append("No se registraron incidencias BUG-L07.")
    for n in d["incidencias_nuevas"]:
        out += [f"### {n['id']} — {n['titulo']}", "", f"- Severidad: {n['severidad']} · Estado: {n.get('estado', 'PENDIENTE DE REVISIÓN')}",
                f"- Observado: {n['observado']}", f"- Causa: {n.get('causa', '—')}", f"- Evidencias: {', '.join(n.get('evidencias', []))}", ""]
    c = d["conclusiones"]
    out += ["", "## E. Conclusiones", ""]
    for titulo, clave in [("Defectos solucionados", "solucionados"), ("Defectos pendientes", "pendientes"), ("Regresiones", "regresiones"), ("Observaciones de L06", "observaciones")]:
        out += [f"**{titulo}:**", ""] + [f"- {x}" for x in c.get(clave, [])] + [""]
    out += ["**Límites:**", ""] + [f"- {x}" for x in d["limites"]] + ["", "**Recomendaciones para L08:**", ""]
    out += [f"{i}. {x}" for i, x in enumerate(d["recomendaciones_l08"], 1)]
    return "\n".join(out) + "\n"


# ─── HTML ──────────────────────────────────────────────────────────────────────────────────
def html_informe(d: dict) -> str:
    e = html.escape
    a, b = d["l06"], d["l07"]
    t6, t7, tr = a["campana"], b["campana"], b["regresiones"]

    def video(id_: str, src: str | None, titulo: str) -> str:
        if not src:
            return f"<p>{e(titulo)}: vídeo no disponible.</p>"
        return (f'<figure><video id="{e(id_)}" controls preload="metadata" src="{e(src)}" width="640"></video>'
                f"<figcaption>{e(titulo)}</figcaption></figure>")

    def salto(id_: str, t: float, marca: str, etiqueta: str) -> str:
        return f'<button type="button" onclick="ir(\'{e(id_)}\',{t:.1f})" aria-label="{e(etiqueta)}">{e(marca)}</button>'

    def enlace(href: str | None, texto: str) -> str:
        return f'<a href="{e(href)}">{e(texto)}</a>' if href else "—"

    filas = "".join(
        f'<tr><th scope="row"><a href="#{e(x["id"])}">{e(x["id"])}</a></th><td>{e(x["titulo_l06"])}</td><td>{e(x["severidad"])}</td>'
        f'<td>{e(", ".join(x["archivos"]))}</td><td>{e(x["l06"]["estado"])}</td><td>{e(x["l07"]["estado"] if x["l07"] else "—")}</td>'
        f'<td>{x["regresion_resultado"]["PASS"]}/{x["regresion_resultado"]["pasos"]} PASS</td><td><strong class="e-{e(x["estado"].replace(" ", "-"))}">{e(x["estado"])}</strong></td></tr>'
        for x in d["bugs"])
    secciones = []
    for x in d["bugs"]:
        i6, i7, ir_ = f"v06-{x['id']}", f"v07-{x['id']}", f"vr-{x['id']}"
        r = x["regresion_resultado"]
        pasos_reg = "".join(
            f'<tr class="{e(p["estado"])}"><td>{p["numero"]}</td><td>{salto(ir_ if p["video"] == r["video"] else "", p["t_s"], p["marca"], "Ir al paso " + str(p["numero"]) + " de " + x["regresion"]) if p["video"] == r["video"] else e(p["marca"])}</td>'
            f'<td>{e(p["paso"])}</td><td>{e(p["real"] or "")}{"<pre>" + e(p["error"]) + "</pre>" if p.get("error") else ""}</td><td><span class="est">{e(p["estado"])}</span></td><td>{enlace(p["captura"], "captura")}</td></tr>'
            for p in r["pasos_detalle"])
        l7 = x["l07"] or {}
        secciones.append(f"""
<section id="{e(x['id'])}" aria-labelledby="h-{e(x['id'])}">
<h3 id="h-{e(x['id'])}">{e(x['id'])} — {e(x['titulo_l06'])} <span class="e-{e(x['estado'].replace(' ', '-'))}">{e(x['estado'])}</span></h3>
<dl>
<dt>Problema original</dt><dd>{e(x['problema'])}</dd>
<dt>Causa ({'confirmada' if x.get('causa_confirmada') else 'probable'})</dt><dd>{e(x['causa'])}</dd>
<dt>Archivos modificados</dt><dd>{e(', '.join(x['archivos']))}</dd>
<dt>Corrección</dt><dd>{e(x['correccion'])}</dd>
<dt>Pruebas específicas</dt><dd><ul>{''.join(f'<li>{e(t)}</li>' for t in x['pruebas'])}</ul></dd>
{f"<dt>Límite</dt><dd>{e(x['limite'])}</dd>" if x.get('limite') else ''}
<dt>Evidencias adicionales</dt><dd>{' · '.join(enlace(v['enlace'], v['ruta']) for v in x['evidencias_adicionales']) or '—'}</dd>
</dl>
<div class="lado">
<div><h4>ANTES (L06): {e(x['l06']['estado'])}</h4>{video(i6, x['l06']['video'], 'Vídeo L06')}
<p>Paso «{e(x['paso'])}» en {salto(i6, x['l06']['t_s'], x['l06']['marca'], 'Ir al paso en el vídeo L06 de ' + x['id'])} · {enlace(x['l06']['traza'], 'traza L06')}</p>
{f'<img src="{e(x["l06"]["captura"])}" alt="Captura L06 del paso {e(x["paso"])}" width="640">' if x['l06']['captura'] else ''}
{f'<details><summary>Error L06</summary><pre>{e(x["l06"]["error"])}</pre></details>' if x['l06'].get('error') else ''}</div>
<div><h4>DESPUÉS (L07): {e(l7.get('estado', 'no ejecutado'))}</h4>{video(i7, l7.get('video'), 'Vídeo L07 (campaña)')}
<p>Mismo paso en {salto(i7, l7.get('t_s', 0), l7.get('marca', '—'), 'Ir al paso en el vídeo L07 de ' + x['id']) if l7 else '—'} · {enlace(l7.get('traza'), 'traza L07')}</p>
{f'<img src="{e(l7["captura"])}" alt="Captura L07 del paso {e(x["paso"])}" width="640">' if l7.get('captura') else ''}
<p>{e(l7.get('real') or '')}</p>
{f'<details><summary>Error L07</summary><pre>{e(l7["error"])}</pre></details>' if l7.get('error') else ''}</div>
</div>
<h4>Regresión específica {e(x['regresion'])}: {r['PASS']}/{r['pasos']} PASS</h4>
{video(ir_, r['video'], 'Vídeo de la regresión ' + x['regresion'])}<p>{enlace(r['traza'], 'traza de la regresión')}</p>
<table><caption>Pasos de {e(x['regresion'])}</caption><thead><tr><th scope="col">#</th><th scope="col">Vídeo</th><th scope="col">Paso</th><th scope="col">Obtenido</th><th scope="col">Estado</th><th scope="col">Evidencia</th></tr></thead><tbody>{pasos_reg}</tbody></table>
</section>""")
    esc = "".join(
        f'<tr><td>{e(s["pasada"])}</td><td>{e(s["escenario"])} {e(s["nombre"])}</td>'
        + "".join(f'<td>{" / ".join(str(s[k][x]) for x in ESTADOS) if s[k] else "—"}</td>' for k in ("l06", "l07")) + "</tr>"
        for s in d["escenarios"])
    crono = "".join(
        f'<tr class="{e(c["estado"])}"><td>{e(c["pasada"])}</td><td>{e(c["escenario"])}</td><td>{e(c["rol"])}</td>'
        f'<td>{enlace(c["video"] + ("#t=" + format(c["t_s"], ".1f") if c["t_s"] is not None else ""), c["tiempo_video"]) if c["video"] else e(c["tiempo_video"])}</td>'
        f'<td>{e(c["paso"])}: {e(c["accion"])}</td><td>{e(c["esperado"])}</td><td>{e(c["obtenido"] or "")}{"<pre>" + e(c["error"][:400]) + "</pre>" if c.get("error") else ""}</td>'
        f'<td><span class="est">{e(c["estado"])}</span></td><td>{e(c["estado_l06"])}</td><td>{enlace(c["captura"], "captura")}</td></tr>'
        for c in d["cronologia"])
    nuevas = "".join(f"<li><strong>{e(n['id'])}</strong> ({e(n['severidad'])}): {e(n['titulo'])}. {e(n['observado'])}</li>" for n in d["incidencias_nuevas"]) or "<li>No se registraron incidencias BUG-L07.</li>"
    cambios = "".join(f"<li>{e(c['escenario'])} · {e(c['paso'])}: {e(c['l06'])} → <strong>{e(c['l07'])}</strong></li>" for c in d["cambios_de_estado"]) or "<li>Ninguno.</li>"
    con = d["conclusiones"]
    bloques = "".join(f"<h3>{e(t)}</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in con.get(k, []))}</ul>" for t, k in [("Defectos solucionados", "solucionados"), ("Defectos pendientes", "pendientes"), ("Regresiones", "regresiones"), ("Observaciones de L06", "observaciones")])
    return f"""<!doctype html>
<html lang="es-PE"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe comparativo L06 → L07 — AmautaIA</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0 auto;max-width:1400px;padding:1rem 1.5rem;color:#1a1a1a;line-height:1.5}}
table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.88rem}} th,td{{border:1px solid #9a9a9a;padding:.35rem .5rem;text-align:left;vertical-align:top}}
th{{background:#e8eef7}} caption{{text-align:left;font-weight:600}} pre{{white-space:pre-wrap;font-size:.78rem}}
.lado{{display:grid;grid-template-columns:repeat(auto-fit,minmax(560px,1fr));gap:1.5rem}} video,img{{max-width:100%;height:auto;border:1px solid #888}}
.e-CORREGIDO{{color:#0b4d1e}} .e-PERSISTE,.e-REGRESIÓN{{color:#7a0b0b}} .e-NO-VERIFICADO{{color:#6b3d00}}
.PASS .est{{background:#d9f2df;color:#0b4d1e}} .FAIL .est{{background:#fbd5d5;color:#7a0b0b}} .BLOCKED .est{{background:#ffe8c2;color:#6b3d00}} .NOT_RUN .est{{background:#e2e2e2}}
.est{{padding:.1rem .4rem;border-radius:.3rem;font-weight:700}} button{{font:inherit;padding:.1rem .5rem;cursor:pointer}}
button:focus-visible,a:focus-visible{{outline:3px solid #1d4ed8;outline-offset:2px}} .aviso{{border-left:4px solid #b45309;background:#fff7ed;padding:.5rem 1rem}}
.filtros{{position:sticky;top:0;background:#fff;padding:.4rem 0;border-bottom:1px solid #ccc}} .oculto{{display:none}} dt{{font-weight:700}} dd{{margin:0 0 .4rem 1rem}}
section{{border-top:2px solid #cbd5e1;padding-top:.5rem;margin-top:1.5rem}}
</style></head><body>
<header><h1>Informe comparativo L06 → L07 — AmautaIA</h1>
<p class="aviso">Antes y después de corregir los cinco defectos de L06, con datos sintéticos. No constituye validación científica ni habilita el piloto con estudiantes.</p></header>
<main>
<h2>A. Resumen ejecutivo</h2>
<table><caption>Ejecuciones comparadas</caption><thead><tr><th scope="col"></th><th scope="col">L06 (antes)</th><th scope="col">L07 (después)</th></tr></thead><tbody>
<tr><th scope="row">Ejecución</th><td>{e(a['run_id'])}</td><td>{e(b['run_id'])}</td></tr>
<tr><th scope="row">Periodo</th><td>{e(str(a['periodo']['inicio']))} → {e(str(a['periodo']['fin']))}</td><td>{e(str(b['periodo']['inicio']))} → {e(str(b['periodo']['fin']))}</td></tr>
<tr><th scope="row">Duración de los escenarios</th><td>{mmss(a['periodo']['duracion_s'] * 1000)}</td><td>{mmss(b['periodo']['duracion_s'] * 1000)}</td></tr>
<tr><th scope="row">Frontend</th><td>{e(str(a['entorno'].get('frontend_commit')))} ({e(str(a['entorno'].get('frontend_rama')))})</td><td>{e(str(b['entorno'].get('frontend_commit')))} ({e(str(b['entorno'].get('frontend_rama')))})</td></tr>
<tr><th scope="row">Backend</th><td>{e(str(a['entorno'].get('backend_commit')))}</td><td>{e(str(b['entorno'].get('backend_commit')))}</td></tr>
<tr><th scope="row">Campaña (PASS / FAIL / BLOCKED / NOT_RUN)</th><td>{t6['pasos']} pasos: {t6['PASS']} / {t6['FAIL']} / {t6['BLOCKED']} / {t6['NOT_RUN']}</td><td>{t7['pasos']} pasos: {t7['PASS']} / {t7['FAIL']} / {t7['BLOCKED']} / {t7['NOT_RUN']}</td></tr>
<tr><th scope="row">Regresiones específicas</th><td>—</td><td>{tr['pasos']} pasos: {tr['PASS']} / {tr['FAIL']} / {tr['BLOCKED']} / {tr['NOT_RUN']}</td></tr>
<tr><th scope="row">Incidencias nuevas</th><td>—</td><td>{len(d['incidencias_nuevas'])}</td></tr>
</tbody></table>
<h2>B. Las cinco correcciones</h2>
<table><caption>Estado de cada defecto de L06</caption><thead><tr><th scope="col">Defecto</th><th scope="col">Título</th><th scope="col">Severidad</th><th scope="col">Archivos</th><th scope="col">L06</th><th scope="col">L07 campaña</th><th scope="col">Regresión</th><th scope="col">Estado</th></tr></thead><tbody>{filas}</tbody></table>
{''.join(secciones)}
<h2>Estado por escenario</h2>
<table><caption>PASS / FAIL / BLOCKED / NOT_RUN por escenario</caption><thead><tr><th scope="col">Pasada</th><th scope="col">Escenario</th><th scope="col">L06</th><th scope="col">L07</th></tr></thead><tbody>{esc}</tbody></table>
<h2>C. Tabla cronológica (L07)</h2>
<div class="filtros" role="group" aria-label="Filtrar pasos por estado"><button type="button" aria-pressed="true" onclick="filtrar(this,'')">Todos</button>{''.join(f'<button type="button" aria-pressed="false" onclick="filtrar(this,{chr(39)}{s}{chr(39)})">{s}</button>' for s in ESTADOS)}</div>
<table id="crono"><caption>Pasos de L07 (la marca abre el vídeo en ese instante)</caption><thead><tr><th scope="col">Pasada</th><th scope="col">Escenario</th><th scope="col">Rol</th><th scope="col">Vídeo</th><th scope="col">Acción</th><th scope="col">Esperado</th><th scope="col">Obtenido</th><th scope="col">Estado</th><th scope="col">L06</th><th scope="col">Evidencia</th></tr></thead><tbody>{crono}</tbody></table>
<h3>Cambios de estado entre campañas</h3><ul>{cambios}</ul>
<h2>D. Incidencias nuevas</h2><ul>{nuevas}</ul>
<h2>E. Conclusiones</h2>{bloques}
<h3>Límites</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in d['limites'])}</ul>
<h3>Recomendaciones para L08</h3><ol>{''.join(f'<li>{e(x)}</li>' for x in d['recomendaciones_l08'])}</ol>
</main>
<script>
function ir(id,s){{const v=document.getElementById(id);if(!v)return;v.currentTime=s;v.scrollIntoView({{block:'center'}});v.play();v.focus();}}
function filtrar(b,s){{document.querySelectorAll('.filtros button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
document.querySelectorAll('#crono tbody tr').forEach(tr=>tr.classList.toggle('oculto',!!s&&!tr.classList.contains(s)));}}
</script></body></html>
"""


# ─── DOCX ──────────────────────────────────────────────────────────────────────────────────
def docx_informe(d: dict, base: Path, destino: Path) -> dict:
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt

    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(9.5)
    s = doc.sections[0]
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = s.page_height, s.page_width
    s.left_margin = s.right_margin = Cm(1.5)

    def tabla(cab: list[str], filas: list[list], anchos: list[float] | None = None):
        tb = doc.add_table(rows=1, cols=len(cab))
        tb.style = "Light Grid Accent 1"
        for c, t in zip(tb.rows[0].cells, cab):
            c.text = t
            c.paragraphs[0].runs[0].bold = True
        for f in filas:
            for c, t in zip(tb.add_row().cells, f):
                c.text = str(t)
        if anchos:
            for fila in tb.rows:
                for c, w in zip(fila.cells, anchos):
                    c.width = Cm(w)
        return tb

    def imagen(rel: str | None, pie: str, ancho: float = 12):
        if rel and (base / rel).exists():
            doc.add_picture(str((base / rel).resolve()), width=Cm(ancho))
            doc.add_paragraph(pie).alignment = WD_ALIGN_PARAGRAPH.CENTER

    a, b = d["l06"], d["l07"]
    t6, t7, tr = a["campana"], b["campana"], b["regresiones"]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("\nAmautaIA\nInforme comparativo de QA visual L06 → L07\n")
    r.bold = True
    r.font.size = Pt(22)
    doc.add_paragraph(f"Antes: {a['run_id']} · Después: {b['run_id']} · Generado {d['generado']}").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Datos sintéticos. No constituye validación científica ni habilita el piloto con estudiantes.").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    doc.add_heading("A. Resumen ejecutivo", 1)
    tabla(["", "L06 (antes)", "L07 (después)"], [
        ["Periodo", f"{a['periodo']['inicio']} → {a['periodo']['fin']}", f"{b['periodo']['inicio']} → {b['periodo']['fin']}"],
        ["Duración de los escenarios", mmss(a["periodo"]["duracion_s"] * 1000), mmss(b["periodo"]["duracion_s"] * 1000)],
        ["Frontend", f"{a['entorno'].get('frontend_commit')} ({a['entorno'].get('frontend_rama')})", f"{b['entorno'].get('frontend_commit')} ({b['entorno'].get('frontend_rama')})"],
        ["Backend", a["entorno"].get("backend_commit"), b["entorno"].get("backend_commit")],
        ["Campaña PASS/FAIL/BLOCKED/NOT_RUN", f"{t6['pasos']}: {t6['PASS']}/{t6['FAIL']}/{t6['BLOCKED']}/{t6['NOT_RUN']}", f"{t7['pasos']}: {t7['PASS']}/{t7['FAIL']}/{t7['BLOCKED']}/{t7['NOT_RUN']}"],
        ["Regresiones específicas", "—", f"{tr['pasos']}: {tr['PASS']}/{tr['FAIL']}/{tr['BLOCKED']}/{tr['NOT_RUN']}"],
        ["Defectos corregidos", "—", f"{sum(x['estado'] == 'CORREGIDO' for x in d['bugs'])} de {len(d['bugs'])}"],
        ["Incidencias nuevas", "—", str(len(d["incidencias_nuevas"]))],
    ], [7, 10, 10])
    doc.add_paragraph("")
    tabla(["Repositorio", "Rama", "Commits"], [[k, v["rama"], ", ".join(v["commits"])] for k, v in d["commits"].items()], [4, 6, 16])

    doc.add_heading("B. Comparación por defecto", 1)
    tabla(["Defecto", "Severidad", "L06", "L07 campaña", "Regresión", "Estado"],
          [[x["id"], x["severidad"], x["l06"]["estado"], x["l07"]["estado"] if x["l07"] else "—",
            f"{x['regresion']}: {x['regresion_resultado']['PASS']}/{x['regresion_resultado']['pasos']} PASS", x["estado"]] for x in d["bugs"]],
          [3, 6, 2, 3, 5, 3])
    for x in d["bugs"]:
        doc.add_heading(f"{x['id']} — {x['titulo_l06']}", 2)
        l7 = x["l07"] or {}
        rr = x["regresion_resultado"]
        tabla(["Campo", "Valor"], [
            ["Problema original", x["problema"]],
            [f"Causa ({'confirmada' if x.get('causa_confirmada') else 'probable'})", x["causa"]],
            ["Archivos modificados", ", ".join(x["archivos"])],
            ["Corrección aplicada", x["correccion"]],
            ["Pruebas específicas", "; ".join(x["pruebas"])],
            ["Resultado L06", f"{x['l06']['estado']} — {x['l06'].get('real') or ''}"],
            ["Resultado L07 (campaña)", f"{l7.get('estado', 'no ejecutado')} — {l7.get('real') or ''}"],
            ["Regresión " + x["regresion"], f"{rr['PASS']} PASS, {rr['FAIL']} FAIL, {rr['BLOCKED']} BLOCKED, {rr['NOT_RUN']} NOT_RUN"],
            ["Vídeo antes (marca)", f"{x['l06']['video'] or '—'} ({x['l06']['marca']})"],
            ["Vídeo después (marca)", f"{l7.get('video') or '—'} ({l7.get('marca', '—')}); regresión {rr['video'] or '—'}"],
            ["Trazas", f"{x['l06']['traza'] or '—'} · {l7.get('traza') or '—'} · {rr['traza'] or '—'}"],
            ["Estado", x["estado"]],
        ] + ([["Límite", x["limite"]]] if x.get("limite") else []), [5, 22])
        imagen(x["l06"]["captura"], f"Antes (L06): {x['paso']}")
        imagen(l7.get("captura"), f"Después (L07): {x['paso']}")

    doc.add_heading("C. Tabla cronológica (L07)", 1)
    tabla(["Pasada", "Escenario", "Rol", "Vídeo", "Acción", "Esperado", "Obtenido", "Estado", "L06"],
          [[c["pasada"], c["escenario"], c["rol"], c["tiempo_video"], f"{c['paso']}: {c['accion']}", c["esperado"],
            (c["obtenido"] or "") + (f" Error: {c['error'].splitlines()[0][:160]}" if c.get("error") else ""), c["estado"], c["estado_l06"]]
           for c in d["cronologia"]], [2, 2.6, 2, 1.3, 5, 4.5, 6, 1.6, 1.4])
    doc.add_heading("Cambios de estado entre campañas", 2)
    for c in d["cambios_de_estado"] or [{"escenario": "—", "paso": "Ninguno", "l06": "", "l07": ""}]:
        doc.add_paragraph(f"{c['escenario']} · {c['paso']}: {c['l06']} → {c['l07']}", style="List Bullet")

    doc.add_heading("D. Incidencias nuevas", 1)
    if not d["incidencias_nuevas"]:
        doc.add_paragraph("No se registraron incidencias BUG-L07.")
    for n in d["incidencias_nuevas"]:
        doc.add_heading(f"{n['id']} — {n['titulo']}", 2)
        tabla(["Campo", "Valor"], [[k, str(n.get(k, "—"))] for k in ("severidad", "estado", "escenario", "paso", "observado", "causa", "recomendacion")]
              + [["evidencias", ", ".join(n.get("evidencias", []))]], [5, 22])

    doc.add_heading("E. Conclusiones", 1)
    for titulo, clave in [("Defectos solucionados", "solucionados"), ("Defectos pendientes", "pendientes"), ("Regresiones", "regresiones"), ("Observaciones de L06", "observaciones")]:
        doc.add_heading(titulo, 2)
        for x in d["conclusiones"].get(clave, []) or ["Ninguno."]:
            doc.add_paragraph(x, style="List Bullet")
    doc.add_heading("Límites", 2)
    for x in d["limites"]:
        doc.add_paragraph(x, style="List Bullet")
    doc.add_heading("Recomendaciones para L08", 2)
    for x in d["recomendaciones_l08"]:
        doc.add_paragraph(x, style="List Number")
    doc.save(destino)
    reabierto = Document(destino)
    return {"docx": destino.name, "bytes": destino.stat().st_size, "tablas": len(reabierto.tables), "imagenes": len(reabierto.inline_shapes)}


def main() -> int:
    l06_dir, l07_dir = (Path(x).resolve() for x in sys.argv[1:3])
    datos, rutas = construir(l06_dir, l07_dir)
    base = rutas.base
    (base / "REPORTE_COMPARATIVO_L06_L07.md").write_text(md(datos), encoding="utf-8")
    (base / "REPORTE_COMPARATIVO_L06_L07.html").write_text(html_informe(datos), encoding="utf-8")
    datos["docx"] = docx_informe(datos, base, base / "REPORTE_COMPARATIVO_L06_L07.docx")
    (base / "resultados.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    json.loads((base / "resultados.json").read_text(encoding="utf-8"))
    for x in datos["bugs"]:
        print(f"{x['id']}: L06 {x['l06']['estado']} → L07 {x['l07']['estado'] if x['l07'] else '—'} · {x['regresion']} "
              f"{x['regresion_resultado']['PASS']}/{x['regresion_resultado']['pasos']} → {x['estado']}")
    print(f"Cambios de estado: {len(datos['cambios_de_estado'])} · enlaces rotos: {len(datos['enlaces_rotos'])} · DOCX {datos['docx']}")
    return 0 if not datos["enlaces_rotos"] else 1


if __name__ == "__main__":
    sys.exit(main())
