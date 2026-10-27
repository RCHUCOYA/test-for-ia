#!/usr/bin/env python3
"""Informe comparativo entre dos ejecuciones del Visual QA Recorder (p. ej., L07 → L08).

Uso: <python con python-docx> e2e/visual/comparar_ejecuciones.py <RUN_A> <RUN_B>

Lee <RUN>/reportes/resultados.json de ambas (generar_informe.py) y <RUN_B>/metadata/correcciones.json:
  defectos: [{id, titulo, severidad, causa, causa_confirmada, archivos, correccion, pruebas, limite?,
              antes: {descripcion, video?, marca_s?, captura?, evidencias?},   # rutas relativas a RUN_B
              despues: {escenario, paso_contiene}}]                           # paso de RUN_B
  integracion: {estado, detalle: [...], comandos: [...]}, observaciones, limites, conclusiones{}, recomendaciones
Escribe en <RUN_B>/reportes/comparativo/: REPORTE_COMPARATIVO_<A>_<B>.{md,html,docx} y resultados.json.
No modifica estados PASS/FAIL/BLOCKED/NOT_RUN y solo enlaza archivos existentes.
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


def mmss(ms: float | None) -> str:
    if ms is None:
        return "—"
    t = max(0, int(ms // 1000))
    return f"{t // 60:02d}:{t % 60:02d}"


class Enlaces:
    def __init__(self, base: Path) -> None:
        self.base, self.rotos = base, []

    def rel(self, run: Path, ruta: str | None) -> str | None:
        if not ruta:
            return None
        destino = run / ruta
        if not destino.exists():
            self.rotos.append(str(destino))
            return None
        return os.path.relpath(destino, self.base).replace(os.sep, "/")


def video_de(datos: dict, pasada: str, escenario: str, actor: str) -> dict:
    for e in datos["escenarios"]:
        if (e["pasada"], e["escenario"]) == (pasada, escenario):
            return next((a for a in e["actores"] if a["actor"] == actor), {})
    return {}


def totales(datos: dict, pasadas: set[str] | None = None) -> dict:
    c = Counter(p["estado"] for e in datos["escenarios"] if pasadas is None or e["pasada"] in pasadas for p in e["pasos"])
    return {s: c.get(s, 0) for s in ESTADOS} | {"pasos": sum(c.values())}


def construir(run_a: Path, run_b: Path) -> tuple[dict, Path]:
    a = json.loads((run_a / "reportes/resultados.json").read_text(encoding="utf-8"))
    b = json.loads((run_b / "reportes/resultados.json").read_text(encoding="utf-8"))
    corr = json.loads((run_b / "metadata/correcciones.json").read_text(encoding="utf-8"))
    base = run_b / "reportes" / "comparativo"
    base.mkdir(parents=True, exist_ok=True)
    enl = Enlaces(base)
    ia = {(p["pasada"], p["escenario"], p["paso"]): p for e in a["escenarios"] for p in e["pasos"]}
    ib = {(p["pasada"], p["escenario"], p["paso"]): p for e in b["escenarios"] for p in e["pasos"]}

    pasadas = sorted({e["pasada"] for e in a["escenarios"]} | {e["pasada"] for e in b["escenarios"]})
    por_pasada = [{"pasada": p, "A": totales(a, {p}), "B": totales(b, {p})} for p in pasadas]
    escenarios = []
    for pasada, esc in sorted({(e["pasada"], e["escenario"]) for e in a["escenarios"] + b["escenarios"]}):
        ea = next((e for e in a["escenarios"] if (e["pasada"], e["escenario"]) == (pasada, esc)), None)
        eb = next((e for e in b["escenarios"] if (e["pasada"], e["escenario"]) == (pasada, esc)), None)
        resumen = (lambda e: None if e is None else {s: e[s.lower()] for s in ESTADOS} | {"duracion": mmss(e["duracion_ms"])})
        escenarios.append({"pasada": pasada, "escenario": esc, "nombre": (eb or ea)["nombre"], "A": resumen(ea), "B": resumen(eb)})

    cambios = []
    for clave, pb in ib.items():
        pa = ia.get(clave)
        if pa is None or pa["estado"] != pb["estado"]:
            cambios.append({"pasada": clave[0], "escenario": clave[1], "paso": clave[2], "A": pa["estado"] if pa else "NUEVO", "B": pb["estado"]})
    eliminados = [{"pasada": k[0], "escenario": k[1], "paso": k[2], "A": v["estado"]} for k, v in ia.items() if k not in ib]
    regresiones = [c for c in cambios if c["A"] == "PASS" and c["B"] != "PASS"]

    defectos = []
    for d in corr.get("defectos", []):
        despues = d.get("despues", {})
        pasos = [p for p in ib.values() if p["escenario"] == despues.get("escenario") and despues.get("paso_contiene", "") in p["paso"]]
        p = pasos[0] if pasos else None
        estado = "NO VERIFICADO" if p is None else ("CORREGIDO" if all(x["estado"] == "PASS" for x in pasos) else "PERSISTE")
        if d.get("solo_pruebas_automatizadas") and estado == "NO VERIFICADO":
            estado = "CORREGIDO (pruebas automatizadas)"
        vb = video_de(b, p["pasada"], p["escenario"], p["actor"]) if p else {}
        antes = d.get("antes", {})
        defectos.append({
            **{k: v for k, v in d.items() if k not in ("antes", "despues")},
            "estado": estado,
            "antes": {**antes, "video": enl.rel(run_b, antes.get("video")), "captura": enl.rel(run_b, antes.get("captura")),
                      "evidencias": [{"ruta": r, "enlace": enl.rel(run_b, r)} for r in antes.get("evidencias", [])]},
            "despues": None if p is None else {
                "escenario": p["escenario"], "paso": p["paso"], "estado": p["estado"], "real": p["real"], "error": p.get("error"),
                "marca": mmss(p["t_video_ms"]), "t_s": (p["t_video_ms"] or 0) / 1000,
                "video": enl.rel(run_b, vb.get("video")), "traza": enl.rel(run_b, vb.get("traza")), "captura": enl.rel(run_b, p.get("captura")),
            },
        })

    cronologia = [{
        "pasada": p["pasada"], "escenario": p["escenario"], "rol": p["rol"], "actor": p["actor"], "paso": p["paso"],
        "accion": p["accion"], "esperado": p["esperado"], "obtenido": p["real"], "error": p.get("error"), "estado": p["estado"],
        "estado_A": (ia.get((p["pasada"], p["escenario"], p["paso"])) or {}).get("estado", "NUEVO"),
        "tiempo_video": mmss(p["t_video_ms"]), "t_s": (p["t_video_ms"] or 0) / 1000 if p["t_video_ms"] is not None else None,
        "duracion_ms": p["duracion_ms"],
        "video": enl.rel(run_b, video_de(b, p["pasada"], p["escenario"], p["actor"]).get("video")),
        "captura": enl.rel(run_b, p.get("captura")),
    } for e in b["escenarios"] for p in e["pasos"]]

    datos = {
        "generado": datetime.now().astimezone().isoformat(timespec="seconds"),
        "A": {"run_id": a["run_id"], "etapa": a.get("etapa", a["run_id"].split("-")[0]), "entorno": a["entorno"], "periodo": a["periodo"], "totales": totales(a)},
        "B": {"run_id": b["run_id"], "etapa": b.get("etapa", b["run_id"].split("-")[0]), "entorno": b["entorno"], "periodo": b["periodo"], "totales": totales(b),
              "validacion": {k: v for k, v in b["validacion"].items() if k != "trazas"}, "cobertura": b["cobertura"]},
        "commits": corr.get("commits", {}), "integracion": corr.get("integracion", {}),
        "por_pasada": por_pasada, "escenarios": escenarios, "cambios_de_estado": cambios, "pasos_eliminados": eliminados,
        "regresiones": regresiones, "defectos": defectos, "cronologia": cronologia,
        "incidencias_abiertas": json.loads((run_b / "metadata/clasificacion.json").read_text(encoding="utf-8")).get("bugs", []),
        "observaciones": corr.get("observaciones", []), "limites": corr.get("limites", []),
        "conclusiones": corr.get("conclusiones", {}), "recomendaciones": corr.get("recomendaciones", []),
        "reproduccion": corr.get("reproduccion", []),
    }
    datos["enlaces_rotos"] = enl.rotos
    return datos, base


def md(d: dict) -> str:
    A, B = d["A"], d["B"]
    out = [f"# Informe comparativo {A['etapa']} → {B['etapa']} (AmautaIA)", "",
           "> Datos sintéticos y servidores aislados. No es validación científica ni habilita el piloto.", "",
           "## 1. Versiones y ejecuciones", "", f"| | {A['etapa']} | {B['etapa']} |", "|---|---|---|",
           f"| Ejecución | `{A['run_id']}` | `{B['run_id']}` |",
           f"| Periodo | {A['periodo']['inicio']} → {A['periodo']['fin']} | {B['periodo']['inicio']} → {B['periodo']['fin']} |",
           f"| Frontend | `{A['entorno'].get('frontend_commit')}` ({A['entorno'].get('frontend_rama')}) | `{B['entorno'].get('frontend_commit')}` ({B['entorno'].get('frontend_rama')}) |",
           f"| Backend | `{A['entorno'].get('backend_commit')}` | `{B['entorno'].get('backend_commit')}` |",
           f"| Total PASS/FAIL/BLOCKED/NOT_RUN | {A['totales']['pasos']}: {A['totales']['PASS']}/{A['totales']['FAIL']}/{A['totales']['BLOCKED']}/{A['totales']['NOT_RUN']} | {B['totales']['pasos']}: {B['totales']['PASS']}/{B['totales']['FAIL']}/{B['totales']['BLOCKED']}/{B['totales']['NOT_RUN']} |", "",
           "## 2. Commits y ramas", ""]
    out += [f"- **{k}:** {v['rama']} — {', '.join(v['commits'])}" for k, v in d["commits"].items()]
    out += ["", "## 3. Resultados por pasada", "", f"| Pasada | {A['etapa']} | {B['etapa']} |", "|---|---|---|"]
    fmt = (lambda t: f"{t['pasos']}: {t['PASS']}/{t['FAIL']}/{t['BLOCKED']}/{t['NOT_RUN']}" if t["pasos"] else "—")
    out += [f"| {p['pasada']} | {fmt(p['A'])} | {fmt(p['B'])} |" for p in d["por_pasada"]]
    out += ["", "## 4. Estado por escenario", "", f"| Pasada | Escenario | {A['etapa']} | {B['etapa']} |", "|---|---|---|---|"]
    fe = (lambda r: "—" if r is None else f"{r['PASS']}/{r['FAIL']}/{r['BLOCKED']}/{r['NOT_RUN']} ({r['duracion']})")
    out += [f"| {s['pasada']} | {s['escenario']} {s['nombre']} | {fe(s['A'])} | {fe(s['B'])} |" for s in d["escenarios"]]
    out += ["", "## 5. Cobertura funcional (" + B["etapa"] + ")", "", "| Funcionalidad | Pasos | Estado |", "|---|---|---|"]
    out += [f"| {c['funcionalidad']} | {c['pasos']} | {c['estado']} |" for c in B["cobertura"]]
    out += ["", f"## 6. Diferencias con {A['etapa']}", ""]
    out += [f"- {c['pasada']} · {c['escenario']} · {c['paso']}: {c['A']} → **{c['B']}**" for c in d["cambios_de_estado"]] or ["Sin cambios de estado."]
    out += ["", f"Regresiones (PASS → otro estado): {len(d['regresiones'])}."]
    out += ["", f"## 7. Defectos nuevos de {B['etapa']} (encontrados y corregidos)", ""]
    for x in d["defectos"]:
        dp = x["despues"] or {}
        out += [f"### {x['id']} — {x['titulo']} · **{x['estado']}**", "",
                f"- Severidad: {x['severidad']}", f"- Causa ({'confirmada' if x.get('causa_confirmada') else 'hipótesis'}): {x['causa']}",
                f"- Archivos: {', '.join(f'`{f}`' for f in x['archivos'])}", f"- Corrección: {x['correccion']}",
                f"- Pruebas: {'; '.join(x['pruebas'])}", f"- Antes: {x['antes'].get('descripcion', '—')}",
                f"- Después: {dp.get('estado', '—')} en «{dp.get('paso', '—')}» ({dp.get('escenario', '—')}), vídeo {dp.get('video') or '—'} en {dp.get('marca', '—')}", ""]
    out += ["## Incidencias abiertas", ""] + ([f"- {n['id']}: {n['titulo']} ({n['severidad']})" for n in d["incidencias_abiertas"]] or ["Ninguna."])
    out += ["", "## 8. Instrucciones de reproducción", ""] + [f"```bash\n{c}\n```" for c in d["reproduccion"]]
    i = d["integracion"]
    out += ["", "## 9. Estado de integración y CI", "", f"**{i.get('estado', '—')}**", ""] + [f"- {x}" for x in i.get("detalle", [])]
    out += ["", "Comandos preparados (no ejecutados sin autorización):", ""] + [f"```bash\n{c}\n```" for c in i.get("comandos", [])]
    c = d["conclusiones"]
    out += ["", "## 10. Conclusiones", ""]
    for t, k in [("Implementado", "implementado"), ("Verificado", "verificado"), ("Pendiente de autorización", "pendiente_autorizacion"),
                 ("Bloqueado por servicios externos", "bloqueado_externo"), ("Validaciones científicas e institucionales pendientes", "validaciones_pendientes")]:
        out += [f"**{t}:**", ""] + [f"- {x}" for x in c.get(k, [])] + [""]
    out += ["**Observaciones:**", ""] + [f"- {x}" for x in d["observaciones"]] + ["", "**Límites:**", ""] + [f"- {x}" for x in d["limites"]]
    out += ["", "**Recomendaciones:**", ""] + [f"{n}. {x}" for n, x in enumerate(d["recomendaciones"], 1)]
    out += ["", f"## Anexo: cronología completa ({B['etapa']})", "", "| Pasada | Escenario | Rol | Vídeo | Paso | Esperado | Obtenido | Estado | Antes |", "|---|---|---|---|---|---|---|---|---|"]
    for r in d["cronologia"]:
        ob = (r["obtenido"] or "").replace("|", "\\|").replace("\n", " ") + (f" Error: `{r['error'].splitlines()[0][:160]}`" if r.get("error") else "")
        out.append(f"| {r['pasada']} | {r['escenario']} | {r['rol']} | {r['tiempo_video']} | {r['paso']} | {r['esperado']} | {ob} | **{r['estado']}** | {r['estado_A']} |")
    return "\n".join(out) + "\n"


def html_doc(d: dict) -> str:
    e = html.escape
    A, B = d["A"], d["B"]
    fmt = (lambda t: f"{t['pasos']}: {t['PASS']} / {t['FAIL']} / {t['BLOCKED']} / {t['NOT_RUN']}" if t["pasos"] else "—")
    fe = (lambda r: "—" if r is None else f"{r['PASS']} / {r['FAIL']} / {r['BLOCKED']} / {r['NOT_RUN']} ({r['duracion']})")

    def a(href, txt):
        return f'<a href="{e(href)}">{e(txt)}</a>' if href else "—"

    def video(i, src, cap):
        return (f'<figure><video id="{e(i)}" controls preload="metadata" src="{e(src)}" width="620"></video><figcaption>{e(cap)}</figcaption></figure>'
                if src else f"<p>{e(cap)}: no disponible.</p>")

    def salto(i, t, marca, et):
        return f'<button type="button" onclick="ir(\'{e(i)}\',{t:.1f})" aria-label="{e(et)}">{e(marca)}</button>'

    defectos = []
    for x in d["defectos"]:
        dp, an = x["despues"] or {}, x["antes"]
        va, vb = f"va-{x['id']}", f"vb-{x['id']}"
        defectos.append(f"""<section id="{e(x['id'])}" aria-labelledby="h-{e(x['id'])}"><h3 id="h-{e(x['id'])}">{e(x['id'])} — {e(x['titulo'])} <span class="est-{e(x['estado'].split()[0])}">{e(x['estado'])}</span></h3>
<dl><dt>Severidad</dt><dd>{e(x['severidad'])}</dd><dt>Causa ({'confirmada' if x.get('causa_confirmada') else 'hipótesis'})</dt><dd>{e(x['causa'])}</dd>
<dt>Archivos</dt><dd>{e(', '.join(x['archivos']))}</dd><dt>Corrección</dt><dd>{e(x['correccion'])}</dd>
<dt>Pruebas</dt><dd><ul>{''.join(f'<li>{e(t)}</li>' for t in x['pruebas'])}</ul></dd>
{f"<dt>Límite</dt><dd>{e(x['limite'])}</dd>" if x.get('limite') else ''}</dl>
<div class="lado"><div><h4>ANTES</h4><p>{e(an.get('descripcion', '—'))}</p>{video(va, an.get('video'), 'Vídeo antes') if an.get('video') else ''}
{salto(va, an.get('marca_s', 0), mmss(an.get('marca_s', 0) * 1000), 'Ir al momento del fallo en el vídeo anterior de ' + x['id']) if an.get('video') else ''}
{f'<img src="{e(an["captura"])}" alt="Captura antes de {e(x["id"])}" width="620">' if an.get('captura') else ''}
<p>{' · '.join(a(v['enlace'], v['ruta']) for v in an.get('evidencias', [])) or ''}</p></div>
<div><h4>DESPUÉS: {e(dp.get('estado', 'no verificado en navegador'))}</h4>{video(vb, dp.get('video'), 'Vídeo después') if dp else ''}
{f"<p>Paso «{e(dp['paso'])}» en {salto(vb, dp['t_s'], dp['marca'], 'Ir al paso en el vídeo nuevo de ' + x['id'])} · {a(dp.get('traza'), 'traza')}</p>" if dp else ''}
{f'<img src="{e(dp["captura"])}" alt="Captura después de {e(x["id"])}" width="620">' if dp.get('captura') else ''}<p>{e(dp.get('real') or '')}</p></div></div></section>""")
    crono = "".join(
        f'<tr class="{e(r["estado"])}"><td>{e(r["pasada"])}</td><td>{e(r["escenario"])}</td><td>{e(r["rol"])}</td>'
        f'<td>{a(r["video"] + ("#t=" + format(r["t_s"], ".1f") if r["t_s"] is not None else ""), r["tiempo_video"]) if r["video"] else e(r["tiempo_video"])}</td>'
        f'<td>{e(r["paso"])}</td><td>{e(r["esperado"])}</td><td>{e(r["obtenido"] or "")}{"<pre>" + e(r["error"][:400]) + "</pre>" if r.get("error") else ""}</td>'
        f'<td><span class="est">{e(r["estado"])}</span></td><td>{e(r["estado_A"])}</td><td>{r["duracion_ms"]} ms</td><td>{a(r["captura"], "captura")}</td></tr>'
        for r in d["cronologia"])
    i = d["integracion"]
    c = d["conclusiones"]
    bloques = "".join(f"<h3>{e(t)}</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in c.get(k, []))}</ul>" for t, k in [
        ("Implementado", "implementado"), ("Verificado", "verificado"), ("Pendiente de autorización", "pendiente_autorizacion"),
        ("Bloqueado por servicios externos", "bloqueado_externo"), ("Validaciones científicas e institucionales pendientes", "validaciones_pendientes")])
    return f"""<!doctype html><html lang="es-PE"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe comparativo {e(A['etapa'])} → {e(B['etapa'])} — AmautaIA</title><style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0 auto;max-width:1400px;padding:1rem 1.5rem;color:#1a1a1a;line-height:1.5}}
table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.88rem}} th,td{{border:1px solid #9a9a9a;padding:.35rem .5rem;text-align:left;vertical-align:top}}
th{{background:#e8eef7}} caption{{text-align:left;font-weight:600}} pre{{white-space:pre-wrap;font-size:.78rem}} code{{font-size:.85rem}}
.lado{{display:grid;grid-template-columns:repeat(auto-fit,minmax(560px,1fr));gap:1.5rem}} video,img{{max-width:100%;height:auto;border:1px solid #888}}
.PASS .est{{background:#d9f2df;color:#0b4d1e}} .FAIL .est{{background:#fbd5d5;color:#7a0b0b}} .BLOCKED .est{{background:#ffe8c2;color:#6b3d00}} .NOT_RUN .est{{background:#e2e2e2}}
.est{{padding:.1rem .4rem;border-radius:.3rem;font-weight:700}} .est-CORREGIDO{{color:#0b4d1e}} .est-PERSISTE{{color:#7a0b0b}} .est-NO{{color:#6b3d00}}
button{{font:inherit;padding:.1rem .5rem;cursor:pointer}} button:focus-visible,a:focus-visible{{outline:3px solid #1d4ed8;outline-offset:2px}}
.aviso{{border-left:4px solid #b45309;background:#fff7ed;padding:.5rem 1rem}} .filtros{{position:sticky;top:0;background:#fff;padding:.4rem 0;border-bottom:1px solid #ccc}}
.oculto{{display:none}} dt{{font-weight:700}} dd{{margin:0 0 .4rem 1rem}} section{{border-top:2px solid #cbd5e1;padding-top:.5rem;margin-top:1.5rem}}
</style></head><body><header><h1>Informe comparativo {e(A['etapa'])} → {e(B['etapa'])} — AmautaIA</h1>
<p class="aviso">Datos sintéticos y servidores aislados. No constituye validación científica ni habilita el piloto con estudiantes.</p></header><main>
<h2>1. Versiones y ejecuciones</h2><table><caption>Ejecuciones comparadas</caption><thead><tr><th scope="col"></th><th scope="col">{e(A['etapa'])}</th><th scope="col">{e(B['etapa'])}</th></tr></thead><tbody>
<tr><th scope="row">Ejecución</th><td>{e(A['run_id'])}</td><td>{e(B['run_id'])}</td></tr>
<tr><th scope="row">Periodo</th><td>{e(str(A['periodo']['inicio']))} → {e(str(A['periodo']['fin']))}</td><td>{e(str(B['periodo']['inicio']))} → {e(str(B['periodo']['fin']))}</td></tr>
<tr><th scope="row">Frontend</th><td>{e(str(A['entorno'].get('frontend_commit')))} ({e(str(A['entorno'].get('frontend_rama')))})</td><td>{e(str(B['entorno'].get('frontend_commit')))} ({e(str(B['entorno'].get('frontend_rama')))})</td></tr>
<tr><th scope="row">Backend</th><td>{e(str(A['entorno'].get('backend_commit')))}</td><td>{e(str(B['entorno'].get('backend_commit')))}</td></tr>
<tr><th scope="row">Total PASS / FAIL / BLOCKED / NOT_RUN</th><td>{fmt(A['totales'])}</td><td>{fmt(B['totales'])}</td></tr></tbody></table>
<h2>2. Commits y ramas</h2><ul>{''.join(f"<li><strong>{e(k)}</strong>: {e(v['rama'])} — {e(', '.join(v['commits']))}</li>" for k, v in d['commits'].items())}</ul>
<h2>3. Resultados por pasada</h2><table><caption>PASS / FAIL / BLOCKED / NOT_RUN</caption><thead><tr><th scope="col">Pasada</th><th scope="col">{e(A['etapa'])}</th><th scope="col">{e(B['etapa'])}</th></tr></thead><tbody>
{''.join(f"<tr><th scope='row'>{e(p['pasada'])}</th><td>{fmt(p['A'])}</td><td>{fmt(p['B'])}</td></tr>" for p in d['por_pasada'])}</tbody></table>
<h2>4. Estado por escenario</h2><table><caption>Escenarios</caption><thead><tr><th scope="col">Pasada</th><th scope="col">Escenario</th><th scope="col">{e(A['etapa'])}</th><th scope="col">{e(B['etapa'])}</th></tr></thead><tbody>
{''.join(f"<tr><td>{e(s['pasada'])}</td><td>{e(s['escenario'])} {e(s['nombre'])}</td><td>{fe(s['A'])}</td><td>{fe(s['B'])}</td></tr>" for s in d['escenarios'])}</tbody></table>
<h2>5. Cobertura funcional</h2><table><caption>Inventario de funcionalidades ({e(B['etapa'])})</caption><thead><tr><th scope="col">Funcionalidad</th><th scope="col">Pasos</th><th scope="col">Estado</th></tr></thead><tbody>
{''.join(f"<tr><td>{e(c['funcionalidad'])}</td><td>{c['pasos']}</td><td>{e(c['estado'])}</td></tr>" for c in B['cobertura'])}</tbody></table>
<h2>6. Diferencias con {e(A['etapa'])}</h2><ul>{''.join(f"<li>{e(c['pasada'])} · {e(c['escenario'])} · {e(c['paso'])}: {e(c['A'])} → <strong>{e(c['B'])}</strong></li>" for c in d['cambios_de_estado']) or '<li>Sin cambios.</li>'}</ul>
<p>Regresiones (PASS → otro estado): {len(d['regresiones'])}.</p>
<h2>7. Defectos nuevos de {e(B['etapa'])}</h2>{''.join(defectos)}
<h3>Incidencias abiertas</h3><ul>{''.join(f"<li>{e(n['id'])}: {e(n['titulo'])} ({e(n['severidad'])})</li>" for n in d['incidencias_abiertas']) or '<li>Ninguna.</li>'}</ul>
<h2>8. Instrucciones de reproducción</h2>{''.join(f'<pre><code>{e(c)}</code></pre>' for c in d['reproduccion'])}
<h2>9. Estado de integración y CI</h2><p><strong>{e(i.get('estado', '—'))}</strong></p><ul>{''.join(f'<li>{e(x)}</li>' for x in i.get('detalle', []))}</ul>
<p>Comandos preparados (no ejecutados sin autorización):</p>{''.join(f'<pre><code>{e(c)}</code></pre>' for c in i.get('comandos', []))}
<h2>10. Conclusiones</h2>{bloques}<h3>Observaciones</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in d['observaciones'])}</ul>
<h3>Límites</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in d['limites'])}</ul><h3>Recomendaciones</h3><ol>{''.join(f'<li>{e(x)}</li>' for x in d['recomendaciones'])}</ol>
<h2>Anexo: cronología ({e(B['etapa'])})</h2>
<div class="filtros" role="group" aria-label="Filtrar pasos por estado"><button type="button" aria-pressed="true" onclick="filtrar(this,'')">Todos</button>{''.join(f'<button type="button" aria-pressed="false" onclick="filtrar(this,{chr(39)}{s}{chr(39)})">{s}</button>' for s in ESTADOS)}</div>
<table id="crono"><caption>Pasos (la marca abre el vídeo en ese instante)</caption><thead><tr><th scope="col">Pasada</th><th scope="col">Escenario</th><th scope="col">Rol</th><th scope="col">Vídeo</th><th scope="col">Paso</th><th scope="col">Esperado</th><th scope="col">Obtenido</th><th scope="col">Estado</th><th scope="col">Antes</th><th scope="col">Duración</th><th scope="col">Evidencia</th></tr></thead><tbody>{crono}</tbody></table>
</main><script>
function ir(id,s){{const v=document.getElementById(id);if(!v)return;v.currentTime=s;v.scrollIntoView({{block:'center'}});v.play();v.focus();}}
function filtrar(b,s){{document.querySelectorAll('.filtros button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
document.querySelectorAll('#crono tbody tr').forEach(tr=>tr.classList.toggle('oculto',!!s&&!tr.classList.contains(s)));}}
</script></body></html>
"""


def docx_doc(d: dict, base: Path, destino: Path) -> dict:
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

    def tabla(cab, filas, anchos=None):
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

    def imagen(rel, pie):
        if rel and (base / rel).exists():
            doc.add_picture(str((base / rel).resolve()), width=Cm(12))
            doc.add_paragraph(pie).alignment = WD_ALIGN_PARAGRAPH.CENTER

    A, B = d["A"], d["B"]
    fmt = (lambda t: f"{t['pasos']}: {t['PASS']}/{t['FAIL']}/{t['BLOCKED']}/{t['NOT_RUN']}" if t["pasos"] else "—")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"\nAmautaIA\nInforme comparativo de QA visual {A['etapa']} → {B['etapa']}\n")
    r.bold = True
    r.font.size = Pt(22)
    doc.add_paragraph(f"{A['run_id']} → {B['run_id']} · Generado {d['generado']}").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Datos sintéticos. No constituye validación científica ni habilita el piloto con estudiantes.").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()
    doc.add_heading("1. Versiones y ejecuciones", 1)
    tabla(["", A["etapa"], B["etapa"]], [
        ["Periodo", f"{A['periodo']['inicio']} → {A['periodo']['fin']}", f"{B['periodo']['inicio']} → {B['periodo']['fin']}"],
        ["Frontend", f"{A['entorno'].get('frontend_commit')} ({A['entorno'].get('frontend_rama')})", f"{B['entorno'].get('frontend_commit')} ({B['entorno'].get('frontend_rama')})"],
        ["Backend", A["entorno"].get("backend_commit"), B["entorno"].get("backend_commit")],
        ["Total PASS/FAIL/BLOCKED/NOT_RUN", fmt(A["totales"]), fmt(B["totales"])]], [6, 10, 10])
    doc.add_heading("2. Commits y ramas", 1)
    tabla(["Repositorio", "Rama", "Commits"], [[k, v["rama"], ", ".join(v["commits"])] for k, v in d["commits"].items()], [4, 7, 15])
    doc.add_heading("3. Resultados por pasada", 1)
    tabla(["Pasada", A["etapa"], B["etapa"]], [[x["pasada"], fmt(x["A"]), fmt(x["B"])] for x in d["por_pasada"]], [6, 10, 10])
    doc.add_heading("4. Estado por escenario", 1)
    fe = (lambda r: "—" if r is None else f"{r['PASS']}/{r['FAIL']}/{r['BLOCKED']}/{r['NOT_RUN']} ({r['duracion']})")
    tabla(["Pasada", "Escenario", A["etapa"], B["etapa"]], [[x["pasada"], f"{x['escenario']} {x['nombre']}", fe(x["A"]), fe(x["B"])] for x in d["escenarios"]], [3, 12, 5, 5])
    doc.add_heading("5. Cobertura funcional", 1)
    tabla(["Funcionalidad", "Pasos", "Estado"], [[c["funcionalidad"], c["pasos"], c["estado"]] for c in B["cobertura"]], [16, 3, 4])
    doc.add_heading(f"6. Diferencias con {A['etapa']}", 1)
    tabla(["Pasada", "Escenario", "Paso", A["etapa"], B["etapa"]], [[c["pasada"], c["escenario"], c["paso"], c["A"], c["B"]] for c in d["cambios_de_estado"]] or [["—", "—", "Sin cambios", "", ""]], [3, 4, 12, 3, 3])
    doc.add_paragraph(f"Regresiones (PASS → otro estado): {len(d['regresiones'])}.")
    doc.add_heading(f"7. Defectos nuevos de {B['etapa']}", 1)
    for x in d["defectos"]:
        dp = x["despues"] or {}
        doc.add_heading(f"{x['id']} — {x['titulo']} ({x['estado']})", 2)
        tabla(["Campo", "Valor"], [["Severidad", x["severidad"]], [f"Causa ({'confirmada' if x.get('causa_confirmada') else 'hipótesis'})", x["causa"]],
                                   ["Archivos", ", ".join(x["archivos"])], ["Corrección", x["correccion"]], ["Pruebas", "; ".join(x["pruebas"])],
                                   ["Antes", x["antes"].get("descripcion", "—")],
                                   ["Después", f"{dp.get('estado', 'no verificado en navegador')} — {dp.get('paso', '')} ({dp.get('escenario', '')}) vídeo {dp.get('video') or '—'} {dp.get('marca', '')}"]]
              + ([["Límite", x["limite"]]] if x.get("limite") else []), [5, 21])
        imagen(x["antes"].get("captura"), f"Antes: {x['id']}")
        imagen(dp.get("captura"), f"Después: {x['id']}")
    doc.add_heading("8. Instrucciones de reproducción", 1)
    for c in d["reproduccion"]:
        doc.add_paragraph(c, style="No Spacing")
    doc.add_heading("9. Estado de integración y CI", 1)
    i = d["integracion"]
    doc.add_paragraph(i.get("estado", "—")).runs[0].bold = True
    for x in i.get("detalle", []):
        doc.add_paragraph(x, style="List Bullet")
    doc.add_paragraph("Comandos preparados (no ejecutados sin autorización):")
    for c in i.get("comandos", []):
        doc.add_paragraph(c, style="No Spacing")
    doc.add_heading("10. Conclusiones", 1)
    for t, k in [("Implementado", "implementado"), ("Verificado", "verificado"), ("Pendiente de autorización", "pendiente_autorizacion"),
                 ("Bloqueado por servicios externos", "bloqueado_externo"), ("Validaciones científicas e institucionales pendientes", "validaciones_pendientes")]:
        doc.add_heading(t, 2)
        for x in d["conclusiones"].get(k, []) or ["—"]:
            doc.add_paragraph(x, style="List Bullet")
    for t, items in [("Observaciones", d["observaciones"]), ("Límites", d["limites"]), ("Recomendaciones", d["recomendaciones"])]:
        doc.add_heading(t, 2)
        for x in items:
            doc.add_paragraph(x, style="List Bullet")
    doc.add_heading(f"Anexo: cronología ({B['etapa']})", 1)
    tabla(["Pasada", "Escenario", "Rol", "Vídeo", "Paso", "Esperado", "Obtenido", "Estado", "Antes"],
          [[r["pasada"], r["escenario"], r["rol"], r["tiempo_video"], r["paso"], r["esperado"],
            (r["obtenido"] or "") + (f" Error: {r['error'].splitlines()[0][:160]}" if r.get("error") else ""), r["estado"], r["estado_A"]] for r in d["cronologia"]],
          [2, 2.6, 2, 1.3, 4.5, 4.5, 6, 1.6, 1.4])
    doc.save(destino)
    re_ = Document(destino)
    return {"docx": destino.name, "bytes": destino.stat().st_size, "tablas": len(re_.tables), "imagenes": len(re_.inline_shapes)}


def main() -> int:
    run_a, run_b = (Path(x).resolve() for x in sys.argv[1:3])
    datos, base = construir(run_a, run_b)
    nombre = f"REPORTE_COMPARATIVO_{datos['A']['etapa']}_{datos['B']['etapa']}"
    (base / f"{nombre}.md").write_text(md(datos), encoding="utf-8")
    (base / f"{nombre}.html").write_text(html_doc(datos), encoding="utf-8")
    datos["docx"] = docx_doc(datos, base, base / f"{nombre}.docx")
    (base / "resultados.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    json.loads((base / "resultados.json").read_text(encoding="utf-8"))
    for x in datos["defectos"]:
        print(f"{x['id']}: {x['estado']}")
    print(f"Cambios: {len(datos['cambios_de_estado'])} · regresiones: {len(datos['regresiones'])} · enlaces rotos: {len(datos['enlaces_rotos'])} · DOCX {datos['docx']}")
    return 0 if not datos["enlaces_rotos"] else 1


if __name__ == "__main__":
    sys.exit(main())
