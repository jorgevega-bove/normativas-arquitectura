#!/usr/bin/env python3
"""Organización del lote de transcripción de circulares DDU (ver _trabajo/ddu/RUNBOOK.md).

Subcomandos:
  censo                      analiza cada página de ~/import/ddu-pdf/*.pdf -> _trabajo/ddu/censo-paginas.tsv
                             (palabras de la capa de texto, cobertura de la imagen mayor, etc.)
                             y diagnóstico de la capa (columna capa: ok, ocr, sobre-escaneo, parcial…)
  clasificar                 censo + _trabajo/ddu/parciales.tsv -> _trabajo/ddu/lote.tsv
                             (tipo por página, alcance, páginas a transcribir, lote)
             [--solo-tipos]  solo actualiza tipo/n_escaneadas, sin reasignar lotes; los lotes de
                             --congelar (defecto L00) no se tocan
  renderizar [--lote L07]    PNG 200 dpi de las páginas a transcribir -> ~/import/ddu-png/<ID>/p-<n>.png
             [--ids …] [-j 4] (normaliza nombres p-01 -> p-1)
  tareas L07 --agente A|B|R  lista de trabajo de un agente para un lote (circulares, páginas, rutas)
  imagenes <ID> <pág>        extrae las imágenes incrustadas de una página (raster nativo, para leer
                             rótulos de figuras) -> /tmp/ddu-img/<ID>/
  unir <ID>                  une partes A/B (<ID>.parte1.md, <ID>.parte2.md…) en <ID>.md
  estado [L07]               avance por circular (A, B, capa, pendientes, final, nodo)
  registrar L07 <agente> <ID…> --minutos N [--tokens N] [--nota …]
                             agrega filas a _trabajo/ddu/registro.tsv (págs., palabras, diferencias)

Rutas: PNG en ~/import/ddu-png, PDF en ~/import/ddu-pdf, trabajo en _trabajo/ddu/{A,B,capa,final}.
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ddu_comparar import (DIR_A, DIR_B, DIR_CAPA, DIR_PDF, LOTE, RAIZ, leer_lote,  # noqa: E402
                          leer_tsv, paginas_doc, rango_paginas, tipos_paginas)

TRABAJO = RAIZ / "_trabajo/ddu"
CENSO = TRABAJO / "censo-paginas.tsv"
PARCIALES = TRABAJO / "parciales.tsv"
REGISTRO = TRABAJO / "registro.tsv"
DIR_FINAL = TRABAJO / "final"
DIR_PNG = Path.home() / "import/ddu-png"
DIR_NODOS = RAIZ / "nodos/ddu"
DPI = 200
HECHAS = {"DDU-007", "DDU-091", "DDU-109", "DDU-126", "DDU-155", "DDU-168", "DDU-270", "DDU-553",
          "DDU-ESP-03-08", "DDU-ESP-85-07"}
LOTE_COLS = ["id", "paginas", "tipo", "alcance", "paginas_a_transcribir", "motivo", "lote",
             "n_transcribir", "n_escaneadas", "parte"]
REG_COLS = ["fecha", "lote", "agente", "id", "paginas", "palabras", "dif_total", "dif_autorresueltas",
            "dif_pendientes", "correcciones_extra", "minutos", "tokens", "nota"]


def run(*a) -> str:
    return subprocess.run(a, capture_output=True, text=True, errors="replace").stdout


def comprimir(pags: list) -> str:
    """[1,2,3,5] -> '1-3,5'"""
    pags = sorted(set(pags))
    out, i = [], 0
    while i < len(pags):
        j = i
        while j + 1 < len(pags) and pags[j + 1] == pags[j] + 1:
            j += 1
        out.append(str(pags[i]) if i == j else f"{pags[i]}-{pags[j]}")
        i = j + 1
    return ",".join(out)


def ruta_png(cid: str, pag: int) -> Path:
    """Imagen de una página; acepta nombres antiguos con ceros (p-01.png)."""
    d = DIR_PNG / cid
    p = d / f"p-{pag}.png"
    if p.exists():
        return p
    for q in d.glob("p-*.png"):
        m = re.fullmatch(r"p-0*(\d+)", q.stem)
        if m and int(m.group(1)) == pag:
            return q
    return p


# ---------------------------------------------------------------------------
# censo
# ---------------------------------------------------------------------------
STOP = {"de", "la", "el", "que", "en", "los", "las", "del", "y", "a", "se", "por", "con", "para"}
# Fuentes que delatan una capa de texto OCR (invisible) sobre un escaneo.
RE_FUENTE_OCR = re.compile(r"GlyphLess|Hidden(?:Horz|Vert)OCR|OCR", re.I)
RE_PALABRA = re.compile(r"[A-Za-zÁÉÍÓÚÑÜáéíóúñü]{3,}")
# Umbrales de la clasificación de páginas (ver tipo_pagina)
COB_ESCANEO = 0.8        # una imagen cubre la página: escaneo
COB_CAPA_SOBRE = 0.6     # una imagen cubre casi toda la página y hay texto encima: OCR o capa parcial
COB_PARCIAL = 0.45       # imagen grande con poco texto (formularios, tablas raster): capa parcial
PAL_PARCIAL = 60
DESCONOCIDAS_MAX = 0.3   # fracción de palabras fuera del vocabulario: capa con errores


def fuentes_ocr_por_pagina(pdf: Path, n: int) -> dict:
    """{página: 1 si usa una fuente de OCR}. Solo consulta página a página si el PDF tiene alguna."""
    out = {i: 0 for i in range(1, n + 1)}
    def ocr(salida):
        return any(RE_FUENTE_OCR.search(l.split()[0]) for l in salida.splitlines()[2:] if l.split())
    if not ocr(run("pdffonts", str(pdf))):
        return out
    for i in range(1, n + 1):
        out[i] = int(ocr(run("pdffonts", "-f", str(i), "-l", str(i), str(pdf))))
    return out


def censo_pdf(pdf: Path) -> list:
    info = run("pdfinfo", "-f", "1", "-l", "9999", str(pdf))
    n = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    prod = (re.search(r"Producer:\s*(.*)", info) or [None, ""])
    prod = prod[1] if isinstance(prod, list) else prod.group(1)
    tam = {int(m.group(1)): (float(m.group(2)), float(m.group(3)))
           for m in re.finditer(r"Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+)", info)}
    rot = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r"Page\s+(\d+) rot:\s+(\d+)", info)}
    cob = {i: 0.0 for i in range(1, n + 1)}
    cob_total = {i: 0.0 for i in range(1, n + 1)}
    nimg = {i: 0 for i in range(1, n + 1)}
    for l in run("pdfimages", "-list", str(pdf)).splitlines()[2:]:
        p = l.split()
        if len(p) < 14 or p[2] not in ("image", "stencil"):
            continue
        try:
            pg, w, h, xp, yp = int(p[0]), int(p[3]), int(p[4]), float(p[12]), float(p[13])
        except ValueError:
            continue
        if xp <= 0 or yp <= 0 or w < 50 or h < 50:
            continue
        pw, ph = tam.get(pg, (612, 792))
        nimg[pg] += 1
        area = (w / xp * 72) * (h / yp * 72) / (pw * ph)
        cob[pg] = max(cob[pg], area)
        cob_total[pg] += area
    txt = run("pdftotext", "-layout", str(pdf), "-").split("\f")
    focr = fuentes_ocr_por_pagina(pdf, n)
    out = []
    for i in range(1, n + 1):
        t = txt[i - 1] if i - 1 < len(txt) else ""
        toks = re.findall(r"\S+", t)
        pal = [w for w in toks if re.fullmatch(r"[A-Za-zÁÉÍÓÚÑÜáéíóúñü]{2,}[.,;:]?", w)]
        stop = sum(1 for w in toks if w.lower() in STOP)
        out.append({"id": pdf.stem, "pag": i, "palabras": len(toks),
                    "calidad": round(len(pal) / len(toks), 2) if toks else 0,
                    "stop": round(stop / len(toks), 2) if toks else 0,
                    "cobertura": round(min(cob[i], 9.99), 2), "nimg": nimg[i], "rot": rot.get(i, 0),
                    "productor": prod.strip()[:40],
                    "cobertura_total": round(min(cob_total[i], 9.99), 2), "fuente_ocr": focr[i],
                    "_voc": [w.lower() for w in RE_PALABRA.findall(t)]})
    return out


def capa_pagina(r: dict) -> str:
    """Diagnóstico de la capa de texto de una página:
    sin-texto | escaneo (imagen de página completa) | ocr (fuente de OCR) |
    sobre-escaneo (imagen que cubre casi toda la página + texto: OCR sin fuente delatora, como
    DDU-ESP-16-08 p. 1, o solo los recuadros agregados, como DDU-ESP-95-07) |
    parcial (imagen grande con poco texto: formulario o tabla raster) |
    errores (muchas palabras fuera del vocabulario: capa rota) | ilegible (calidad baja) | ok."""
    pal, cal, stop, cob = int(r["palabras"]), float(r["calidad"]), float(r["stop"]), float(r["cobertura"])
    desc = float(r.get("desconocidas") or 0)
    if pal < 15:
        return "sin-texto"
    if cob >= COB_ESCANEO:
        return "escaneo"
    if int(r.get("fuente_ocr") or 0):
        return "ocr"
    if cob >= COB_CAPA_SOBRE:
        return "sobre-escaneo"
    if cob >= COB_PARCIAL and pal < PAL_PARCIAL:
        return "parcial"
    if pal >= 30 and desc >= DESCONOCIDAS_MAX:
        return "errores"
    if cal < 0.5 or (pal >= 40 and stop < 0.04):
        return "ilegible"
    return "ok"


def tipo_pagina(r: dict) -> str:
    """nativo = capa de texto confiable (ver capa_pagina); lo demás va a la pasada B."""
    return "nativo" if capa_pagina(r) == "ok" else "escaneado"


def vocabulario(res: list) -> set:
    """Palabras (≥3 letras, en minúsculas) que aparecen ≥2 veces en páginas sin imágenes: capa nativa segura."""
    from collections import Counter
    c = Counter()
    for r in res:
        if float(r["cobertura_total"]) == 0:
            c.update(r["_voc"])
    return {w for w, k in c.items() if k >= 2}


def cmd_censo(a):
    pdfs = sorted(DIR_PDF.glob("*.pdf"))
    with ProcessPoolExecutor(a.j) as ex:
        res = [r for lst in ex.map(censo_pdf, pdfs) for r in lst]
    voc = vocabulario(res)
    for r in res:
        ws = r.pop("_voc")
        r["desconocidas"] = round(sum(1 for w in ws if w not in voc) / len(ws), 3) if ws else 0
    cols = list(res[0].keys()) + ["capa", "tipo"]
    with CENSO.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for r in res:
            r["capa"] = capa_pagina(r)
            r["tipo"] = tipo_pagina(r)
            w.writerow(r)
    print(f"{len(pdfs)} PDF, {len(res)} páginas -> {CENSO}")


# ---------------------------------------------------------------------------
# clasificar
# ---------------------------------------------------------------------------
def describir_tipo(tipos: dict) -> str:
    vals = set(tipos.values())
    if len(vals) == 1:
        return vals.pop()
    partes = []
    for t in ("nativo", "escaneado"):
        ps = [p for p, x in tipos.items() if x == t]
        if ps:
            partes.append(f"{t} {comprimir(ps)}")
    return "mixto: " + "; ".join(partes)


def orden_id(cid: str):
    m = re.fullmatch(r"DDU-ESP-(\d+)-(\d+)", cid)
    if m:
        return (1, int(m.group(2)), int(m.group(1)))
    return (0, int(cid.split("-")[1]), 0)


def reclasificar_tipos(por_id: dict, congelar: set, lote: Path = LOTE) -> tuple:
    """Actualiza solo `tipo` y `n_escaneadas` de lote.tsv con el censo actual, sin tocar la asignación
    de lotes, partes ni alcance; las filas de los lotes `congelar` (ya hechos) quedan intactas.
    Devuelve (filas, [(id, parte, lote, páginas que pasan a escaneadas, páginas que pasan a nativas)])."""
    filas = leer_lote(lote)
    cambios = []
    for f in filas:
        if f["lote"] in congelar or f["id"] not in por_id:
            continue
        antes = tipos_paginas_fila(f)
        trans = rango_paginas(f["paginas_a_transcribir"])
        tt = {p: t for p, t in tipos_paginas_censo(por_id[f["id"]]).items() if p in trans}
        a_esc = [p for p in trans if antes.get(p) == "nativo" and tt.get(p) == "escaneado"]
        a_nat = [p for p in trans if antes.get(p) == "escaneado" and tt.get(p) == "nativo"]
        f["tipo"] = describir_tipo(tt)
        f["n_escaneadas"] = str(sum(1 for t in tt.values() if t == "escaneado"))
        if a_esc or a_nat:
            cambios.append((f["id"], f.get("parte", ""), f["lote"], a_esc, a_nat))
    return filas, cambios


def tipos_paginas_fila(f: dict) -> dict:
    """{página: tipo} de una fila de lote.tsv (como tipos_paginas, pero por fila/parte)."""
    pags = rango_paginas(f["paginas_a_transcribir"])
    tipo = f["tipo"].strip()
    if tipo in ("nativo", "escaneado"):
        return {p: tipo for p in pags}
    out = {}
    for m in re.finditer(r"(nativo|escaneado)\s+([\d,\- ]+)", tipo):
        out.update({p: m.group(1) for p in rango_paginas(m.group(2)) if p in pags})
    return out


def cmd_clasificar(a):
    censo = list(csv.DictReader(CENSO.open(encoding="utf-8"), delimiter="\t"))
    por_id = {}
    for r in censo:
        por_id.setdefault(r["id"], []).append(r)
    if a.solo_tipos:
        congelar = {x.strip() for x in a.congelar.split(",") if x.strip()}
        filas, cambios = reclasificar_tipos(por_id, congelar)
        with LOTE.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, LOTE_COLS, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(filas)
        n_esc = sum(len(c[3]) for c in cambios)
        n_nat = sum(len(c[4]) for c in cambios)
        print(f"tipos actualizados en {LOTE} (lotes congelados: {', '.join(sorted(congelar)) or 'ninguno'})")
        print(f"  {n_esc} págs. pasan de nativas a escaneadas, {n_nat} de escaneadas a nativas")
        for cid, parte, lote, esc, nat in cambios:
            print(f"  {lote} {cid}{' parte ' + parte if parte else ''}: "
                  f"{'-> escaneadas ' + comprimir(esc) if esc else ''}{' ' if esc and nat else ''}"
                  f"{'-> nativas ' + comprimir(nat) if nat else ''}")
        return
    parciales = {f["id"]: f for f in csv.DictReader(PARCIALES.open(encoding="utf-8"), delimiter="\t")} \
        if PARCIALES.exists() else {}
    calibracion = [x.strip() for x in a.calibracion.split(",")] if a.calibracion else []
    filas = []
    for cid in sorted(por_id, key=orden_id):
        if cid in HECHAS:
            continue
        pags = por_id[cid]
        tipos_todas = {int(r["pag"]): tipo_pagina(r) for r in pags}
        par = parciales.get(cid)
        if par and (par["alcance"] == "parcial" or par["paginas_a_transcribir"].strip() not in ("", f"1-{len(pags)}")):
            trans = rango_paginas(par["paginas_a_transcribir"])
            motivo = par["motivo"]
            alcance = par["alcance"]
        else:
            trans = sorted(tipos_todas)
            alcance = "completa"
            motivo = par["motivo"] if par else ""
        tipos = {p: tipos_todas[p] for p in trans}
        filas.append({"id": cid, "paginas": len(pags), "tipo": describir_tipo(tipos), "alcance": alcance,
                      "paginas_a_transcribir": comprimir(trans), "motivo": motivo, "lote": "",
                      "n_transcribir": len(trans),
                      "n_escaneadas": sum(1 for t in tipos.values() if t == "escaneado"), "parte": ""})
    # partir las que superan el máximo
    final = []
    for f in filas:
        if f["n_transcribir"] <= a.max:
            final.append(f)
            continue
        trans = rango_paginas(f["paginas_a_transcribir"])
        trozos = [trans[i:i + a.objetivo] for i in range(0, len(trans), a.objetivo)]
        for k, tr in enumerate(trozos, 1):
            g = dict(f)
            tt = {p: t for p, t in tipos_paginas_censo(por_id[f["id"]]).items() if p in tr}
            g.update(paginas_a_transcribir=comprimir(tr), n_transcribir=len(tr), parte=str(k),
                     tipo=describir_tipo(tt), n_escaneadas=sum(1 for t in tt.values() if t == "escaneado"))
            final.append(g)
    # lote de calibración
    for f in final:
        if f["id"] in calibracion:
            f["lote"] = "L00"
    # lotes de `objetivo` páginas (máx. `max`), en orden de id, rellenando con las siguientes que quepan;
    # las partes de una misma circular van en lotes consecutivos
    resto = [f for f in final if not f["lote"]]
    n = 0
    while resto:
        n += 1
        acum, k = 0, 0
        while k < len(resto) and acum < a.objetivo:
            f = resto[k]
            if acum == 0 or acum + f["n_transcribir"] <= a.max:
                f["lote"] = f"L{n:02d}"
                acum += f["n_transcribir"]
                resto.pop(k)
            else:
                k += 1
    final.sort(key=lambda f: (f["lote"], orden_id(f["id"]), f["parte"]))
    with LOTE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, LOTE_COLS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(final)
    lotes = {}
    for f in final:
        lotes.setdefault(f["lote"], [0, 0])
        lotes[f["lote"]][0] += 1
        lotes[f["lote"]][1] += f["n_transcribir"]
    print(f"{len(final)} filas, {len(lotes)} lotes -> {LOTE}")
    for k, (nc, np_) in sorted(lotes.items()):
        print(f"  {k}: {nc} circulares, {np_} págs.")


def tipos_paginas_censo(pags: list) -> dict:
    return {int(r["pag"]): tipo_pagina(r) for r in pags}


# ---------------------------------------------------------------------------
# renderizar
# ---------------------------------------------------------------------------
def _render(args):
    cid, pag = args
    d = DIR_PNG / cid
    d.mkdir(parents=True, exist_ok=True)
    viejo = ruta_png(cid, pag)
    nuevo = d / f"p-{pag}.png"
    if viejo.exists() and viejo != nuevo:
        viejo.rename(nuevo)
    if nuevo.exists() and nuevo.stat().st_size > 0:
        return 0
    subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(pag), "-l", str(pag), "-png", "-singlefile",
                    str(DIR_PDF / f"{cid}.pdf"), str(nuevo.with_suffix(""))], check=True)
    return 1


def cmd_renderizar(a):
    filas = leer_lote()
    if a.lote:
        filas = [f for f in filas if f["lote"] in a.lote]
    if a.ids:
        filas = [f for f in filas if f["id"] in a.ids]
    trabajos = [(f["id"], p) for f in filas for p in rango_paginas(f["paginas_a_transcribir"])]
    for cid in a.ids or []:  # circulares fuera de lote.tsv (p. ej. las del piloto): solo renombrar
        if not any(f["id"] == cid for f in filas):
            n = int(re.search(r"Pages:\s+(\d+)", run("pdfinfo", str(DIR_PDF / f"{cid}.pdf"))).group(1))
            trabajos += [(cid, p) for p in range(1, n + 1)]
    with ProcessPoolExecutor(a.j) as ex:
        hechos = sum(ex.map(_render, trabajos, chunksize=8))
    print(f"{len(trabajos)} páginas ({hechos} renderizadas ahora) en {DIR_PNG}")


# ---------------------------------------------------------------------------
# tareas
# ---------------------------------------------------------------------------
def leer_parciales() -> dict:
    if not PARCIALES.exists():
        return {}
    return {f["id"]: f for f in csv.DictReader(PARCIALES.open(encoding="utf-8"), delimiter="\t")}


def cmd_tareas(a):
    filas = [f for f in leer_lote() if f["lote"] == a.lote]
    if not filas:
        raise SystemExit(f"no hay circulares en el lote {a.lote}")
    par = leer_parciales()
    print(f"# Lote {a.lote} · agente {a.agente}\n")
    total = 0
    for f in filas:
        cid = f["id"]
        pags = rango_paginas(f["paginas_a_transcribir"])
        tipos = tipos_paginas(cid)
        esc = [p for p in pags if tipos.get(p) == "escaneado"]
        parte = f".parte{f['parte']}" if f["parte"] else ""
        if a.agente == "A":
            mis = pags
            salida = DIR_A / f"{cid}{parte}.md"
        elif a.agente == "B":
            mis = esc
            salida = DIR_B / f"{cid}{parte}.md"
        else:
            mis = pags
            salida = DIR_FINAL / f"{cid}.md"
        if not mis:
            print(f"- {cid}: nada que hacer para B (todas sus páginas son nativas)\n")
            continue
        total += len(mis)
        print(f"- {cid}{' parte ' + f['parte'] if f['parte'] else ''}: págs. {comprimir(mis)} "
              f"({len(mis)}) · {f['tipo']} · {f['alcance']}")
        print(f"  imágenes: {DIR_PNG / cid}/p-<n>.png")
        print(f"  salida:   {salida}")
        if f["alcance"] == "parcial" and cid in par:
            print(f"  PARCIAL: transcribe solo esas páginas. Lo omitido (lo agrega ddu_nodo.py): "
                  f"{par[cid].get('no_transcrito', '')}")
        if a.agente == "B" and len(esc) < len(pags):
            print(f"  (las págs. {comprimir([p for p in pags if p not in esc])} son nativas: no las transcribas)")
        print()
    print(f"Total: {total} páginas")


# ---------------------------------------------------------------------------
# imagenes
# ---------------------------------------------------------------------------
def listar_imagenes(cid: str, pag: int) -> list:
    """Imágenes incrustadas (no máscaras) de una página: dicts con num, w, h, xppi, yppi."""
    out = []
    for l in run("pdfimages", "-list", "-f", str(pag), "-l", str(pag), str(DIR_PDF / f"{cid}.pdf")).splitlines()[2:]:
        p = l.split()
        if len(p) >= 14 and p[2] in ("image", "stencil"):
            try:
                out.append({"num": int(p[1]), "tipo": p[2], "w": int(p[3]), "h": int(p[4]),
                            "xppi": float(p[12]), "yppi": float(p[13])})
            except ValueError:
                pass
    return out


def extraer_imagenes(cid: str, pag: int, destino: Path) -> list:
    destino.mkdir(parents=True, exist_ok=True)
    pref = destino / f"p{pag}"
    subprocess.run(["pdfimages", "-png", "-f", str(pag), "-l", str(pag), str(DIR_PDF / f"{cid}.pdf"), str(pref)],
                   check=True)
    return sorted(destino.glob(f"p{pag}-*.png"))


def cmd_imagenes(a):
    dest = Path("/tmp/ddu-img") / a.id
    archivos = extraer_imagenes(a.id, a.pag, dest)
    info = {i["num"]: i for i in listar_imagenes(a.id, a.pag)}
    for p in archivos:
        num = int(p.stem.split("-")[-1])
        i = info.get(num)
        if i:
            print(f"{p}  num={num} {i['w']}x{i['h']} px, {i['xppi']:.0f} ppi ({i['tipo']})")
    if not archivos:
        print("la página no tiene imágenes incrustadas: usa el PNG renderizado (amplía con PIL)")


# ---------------------------------------------------------------------------
# unir
# ---------------------------------------------------------------------------
def cmd_unir(a):
    for d in (DIR_A, DIR_B):
        partes = sorted(d.glob(f"{a.id}.parte*.md"), key=lambda p: int(re.search(r"parte(\d+)", p.name).group(1)))
        if not partes:
            continue
        esperadas = [f for f in leer_lote() if f["id"] == a.id]
        if esperadas and len(partes) != len(esperadas) and d == DIR_A:
            raise SystemExit(f"{a.id}: hay {len(partes)} partes en {d}, lote.tsv dice {len(esperadas)}")
        texto = "\n".join(p.read_text(encoding="utf-8").rstrip("\n") for p in partes) + "\n"
        pags = paginas_doc(texto)
        if pags != sorted(set(pags)) or len(pags) != len(re.findall(r"<!--\s*pág\.", texto)):
            raise SystemExit(f"{a.id}: páginas repetidas o desordenadas al unir {d}")
        (d / f"{a.id}.md").write_text(texto, encoding="utf-8")
        print(f"{d / (a.id + '.md')}: {len(partes)} partes, {len(pags)} páginas")


# ---------------------------------------------------------------------------
# estado y registro
# ---------------------------------------------------------------------------
def palabras(texto: str) -> int:
    return len(re.findall(r"\w+", re.sub(r"<!--.*?-->", " ", texto, flags=re.S)))


def contar_tsv(cid: str) -> dict:
    ruta = DIR_FINAL / f"{cid}.diferencias.tsv"
    if not ruta.exists():
        return {}
    filas = leer_tsv(ruta)
    norm = [f for f in filas if not f["n"].startswith("R")]
    return {"total": len(norm), "auto": sum(1 for f in norm if f.get("nota", "").startswith("auto:")),
            "pend": sum(1 for f in norm if not f["clase"]),
            "extra": len(filas) - len(norm)}


def nid(cid: str) -> str:
    m = re.fullmatch(r"DDU-ESP-(\d+)-(\d+)", cid)
    return f"ddu-esp-{int(m.group(1)):02d}-{m.group(2)}" if m else f"ddu-{int(cid.split('-')[1]):03d}"


def cmd_estado(a):
    filas = leer_lote()
    if a.lote:
        filas = [f for f in filas if f["lote"] == a.lote]
    vistos = set()
    print("id\tlote\tpágs\tA\tB\tdif(auto/pend)\tfinal\tnodo")
    for f in filas:
        cid = f["id"]
        if cid in vistos:
            continue
        vistos.add(cid)
        pags = rango_paginas(f["paginas_a_transcribir"]) if not f["parte"] else \
            [p for g in filas if g["id"] == cid for p in rango_paginas(g["paginas_a_transcribir"])]
        nesc = sum(1 for t in tipos_paginas(cid).values() if t == "escaneado")
        ra, rb = DIR_A / f"{cid}.md", DIR_B / f"{cid}.md"
        ea = "sí" if ra.exists() and paginas_doc(ra.read_text(encoding="utf-8")) == pags else (
            "incompleta" if ra.exists() else "-")
        eb = "n/a" if nesc == 0 else ("sí" if rb.exists() else "-")
        t = contar_tsv(cid)
        ed = f"{t['total']} ({t['auto']}/{t['pend']})" if t else "-"
        ef = "sí" if (DIR_FINAL / f"{cid}.md").exists() else "-"
        en = "sí" if (DIR_NODOS / f"{nid(cid)}.md").exists() else "-"
        print(f"{cid}\t{f['lote']}\t{len(pags)}\t{ea}\t{eb}\t{ed}\t{ef}\t{en}")


def cmd_registrar(a):
    nuevo = not REGISTRO.exists()
    with REGISTRO.open("a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, REG_COLS, delimiter="\t", lineterminator="\n")
        if nuevo:
            w.writeheader()
        for cid in a.ids:
            ruta = {"A": DIR_A, "B": DIR_B}.get(a.agente, DIR_FINAL) / f"{cid}.md"
            texto = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
            t = contar_tsv(cid) if a.agente == "R" else {}
            w.writerow({"fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "lote": a.lote, "agente": a.agente,
                        "id": cid, "paginas": len(paginas_doc(texto)), "palabras": palabras(texto),
                        "dif_total": t.get("total", ""), "dif_autorresueltas": t.get("auto", ""),
                        "dif_pendientes": t.get("pend", ""), "correcciones_extra": t.get("extra", ""),
                        "minutos": round(a.minutos / len(a.ids), 1) if a.minutos else "",
                        "tokens": round(a.tokens / len(a.ids)) if a.tokens else "", "nota": a.nota})
    print(f"{len(a.ids)} fila(s) -> {REGISTRO}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("censo")
    s.add_argument("-j", type=int, default=4)
    s = sub.add_parser("clasificar")
    s.add_argument("--objetivo", type=int, default=40, help="páginas por lote (defecto 40)")
    s.add_argument("--max", type=int, default=45, help="máximo de páginas por lote (defecto 45)")
    s.add_argument("--calibracion", help="IDs del lote L00, separados por coma")
    s.add_argument("--solo-tipos", action="store_true",
                   help="solo actualiza tipo y n_escaneadas de lote.tsv con el censo (no reasigna lotes)")
    s.add_argument("--congelar", default="L00", help="con --solo-tipos: lotes que no se tocan (defecto L00)")
    s = sub.add_parser("renderizar")
    s.add_argument("--lote", nargs="*")
    s.add_argument("--ids", nargs="*")
    s.add_argument("-j", type=int, default=4)
    s = sub.add_parser("tareas")
    s.add_argument("lote")
    s.add_argument("--agente", choices=["A", "B", "R"], required=True)
    s = sub.add_parser("imagenes")
    s.add_argument("id")
    s.add_argument("pag", type=int)
    s = sub.add_parser("unir")
    s.add_argument("id")
    s = sub.add_parser("estado")
    s.add_argument("lote", nargs="?")
    s = sub.add_parser("registrar")
    s.add_argument("lote")
    s.add_argument("agente", choices=["A", "B", "R"])
    s.add_argument("ids", nargs="+")
    s.add_argument("--minutos", type=float, default=0, help="tiempo total del agente en estas circulares")
    s.add_argument("--tokens", type=float, default=0, help="tokens totales (si se conocen)")
    s.add_argument("--nota", default="")
    a = ap.parse_args(argv)
    {"censo": cmd_censo, "clasificar": cmd_clasificar, "renderizar": cmd_renderizar, "tareas": cmd_tareas,
     "imagenes": cmd_imagenes, "unir": cmd_unir, "estado": cmd_estado, "registrar": cmd_registrar}[a.cmd](a)


if __name__ == "__main__":
    main()
