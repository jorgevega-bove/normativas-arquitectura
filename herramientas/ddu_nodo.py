#!/usr/bin/env python3
"""Genera el nodo `circular` (y sus nodos `figura`) de una DDU a partir del texto final resuelto.

Entradas (por circular <ID>, p. ej. DDU-109 o DDU-ESP-03-08):
  _trabajo/ddu/final/<ID>.md               texto final (salida de ddu_aplicar.py)
  _trabajo/ddu/final/<ID>.diferencias.tsv  para contar discrepancias resueltas
  _trabajo/ddu/final/<ID>.meta.yaml        datos que no salen del índice (ver abajo)
  fuentes/indices/indice-circulares-ddu.md fecha, ord, materia, descriptores
  ~/import/ddu-urls.txt                    url_fuente
  ~/import/ddu-pdf/<ID>.pdf                para recortar figuras (--recortar)

Formato de <ID>.meta.yaml (todo opcional salvo vigencia):
  vigencia: vigente | modificado-parcialmente | derogado
  fecha_transcripcion: 2026-11-30
  relaciones: {interpreta: [...], cita: [...], modifica: [...], deroga: [...], cita_externa: [...]}
  quitar_lineas: ["regex", ...]      # pies/encabezados institucionales repetidos (ESQUEMA §6)
  notas: |                           # observaciones no oficiales -> sección ## Notas
  figuras:
    "2a": {descripcion: |, caja: [x0, y0, x1, y1], ilustra: [oguc-2.6.3]}
          # caja en píxeles de la página a 200 dpi; si falta, se usa la del bloque [FIGURA]

Salida: nodos/ddu/<id>.md, nodos/ddu/<id>-fig-<n>.md y (con --recortar) nodos/ddu/img/<id>-fig-<n>.png

Uso:
  python3 herramientas/ddu_nodo.py DDU-109 [--recortar] [--dpi 300]
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
DIR_FINAL = RAIZ / "_trabajo/ddu/final"
DIR_NODOS = RAIZ / "nodos/ddu"
INDICE = RAIZ / "fuentes/indices/indice-circulares-ddu.md"
URLS = Path.home() / "import/ddu-urls.txt"
DIR_PDF = Path.home() / "import/ddu-pdf"
DPI_PNG = 200

RE_FIG = re.compile(r"\[FIGURA pág\.\s*(\d+),\s*caja=\((\d+),\s*(\d+),\s*(\d+),\s*(\d+)\)\]\n(.*?)\n\[/FIGURA\]", re.S)
RE_PAG = re.compile(r"<!--\s*pág\.\s*(\d+)\s*-->")


# ---------------------------------------------------------------------------
def id_nodo(cid: str) -> str:
    """DDU-7 / DDU-007 -> ddu-007 ; DDU-ESP-3-08 -> ddu-esp-03-08."""
    m = re.fullmatch(r"DDU-ESP-(\d+)-(\d+)", cid, re.I)
    if m:
        return f"ddu-esp-{int(m.group(1)):02d}-{m.group(2)}"
    m = re.fullmatch(r"DDU-(\d+)", cid, re.I)
    if m:
        return f"ddu-{int(m.group(1)):03d}"
    raise SystemExit(f"ID no reconocido: {cid}")


def fecha_iso(s: str) -> str:
    m = re.fullmatch(r"(\d{1,2})[.\-/](\d{1,2})[.\-/](\d{2}|\d{4})", s.strip())
    if not m:
        return s
    d, mes, a = m.groups()
    if len(a) == 2:
        a = ("20" if int(a) <= 40 else "19") + a
    return f"{a}-{int(mes):02d}-{int(d):02d}"


def fila_indice(cid: str) -> dict:
    m = re.fullmatch(r"DDU-ESP-(\d+)-(\d+)", cid, re.I)
    clave = f"{int(m.group(1)):02d}-{m.group(2)}" if m else str(int(cid.split("-")[1]))
    seccion = "especificas" if m else "generales"
    actual = None
    for linea in INDICE.read_text(encoding="utf-8").splitlines():
        if linea.startswith("## "):
            low = linea.lower()
            actual = ("especificas" if "espec" in low else "generales" if "generales" in low
                      else "derogadas" if "derogad" in low else None)
            continue
        if actual == seccion and linea.startswith(clave + "|"):
            n, f, o, mat, desc = (linea.split("|") + [""] * 5)[:5]
            return {"numero": n, "fecha": fecha_iso(f), "ord": o.strip(), "materia": mat.strip(),
                    "descriptores": [d.strip() for d in desc.split(";") if d.strip()]}
    raise SystemExit(f"{cid}: no está en {INDICE.name} (sección {seccion})")


def url(cid: str) -> str:
    for linea in URLS.read_text(encoding="utf-8").splitlines():
        p = linea.split()
        if len(p) >= 2 and p[0] == cid:
            return p[1]
    return ""


def contar_tsv(cid: str) -> int:
    ruta = DIR_FINAL / f"{cid}.diferencias.tsv"
    if not ruta.exists():
        return 0
    with ruta.open(encoding="utf-8", newline="") as f:
        return sum(1 for r in csv.DictReader(f, delimiter="\t") if not r["n"].startswith("R"))


# ---------------------------------------------------------------------------
def limpiar(texto: str, quitar: list) -> str:
    """Quita números de página sueltos junto a un cambio de página y las líneas de `quitar`."""
    lineas = texto.split("\n")
    regs = [re.compile(r) for r in quitar]
    fuera = set()
    for i, l in enumerate(lineas):
        if any(r.search(l) for r in regs):
            fuera.add(i)
    marcas = [i for i, l in enumerate(lineas) if RE_PAG.fullmatch(l.strip())]
    for i in marcas:
        for paso in (1, -1):  # primeras / últimas líneas con texto junto a la marca
            j, vistos = i + paso, 0
            while 0 <= j < len(lineas) and vistos < 2:
                if lineas[j].strip() and j not in fuera:
                    vistos += 1
                    if re.fullmatch(r"\s*[-–]?\s*\d{1,3}\s*[-–]?\s*", lineas[j]):
                        fuera.add(j)
                j += paso
    # número de página suelto al final del documento (puede haber líneas vacías detrás)
    ult = next((i for i in range(len(lineas) - 1, -1, -1) if lineas[i].strip()), None)
    if ult is not None and re.fullmatch(r"\s*[-–]?\s*\d{1,3}\s*[-–]?\s*", lineas[ult]):
        fuera.add(ult)
    out = [l for i, l in enumerate(lineas) if i not in fuera]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def recortar(pdf: Path, pag: int, caja, destino: Path, dpi: int, margen: int = 12):
    from PIL import Image  # import local: solo hace falta con --recortar
    cache = Path("/tmp/ddu_pdf_render") / f"{pdf.stem}-{dpi}"
    cache.mkdir(parents=True, exist_ok=True)
    png = cache / f"p-{pag}.png"
    if not png.exists():
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(pag), "-l", str(pag), "-png",
                        "-singlefile", str(pdf), str(png.with_suffix(""))], check=True)
    im = Image.open(png)
    k = dpi / DPI_PNG
    x0, y0, x1, y1 = [int(round(v * k)) for v in caja]
    m = int(margen * k)
    im = im.crop((max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m)))
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im = im.convert("RGB")
    # si es prácticamente gris, se guarda en escala de grises (mucho más liviano)
    r, g, b = im.split()
    from PIL import ImageChops
    if max(ImageChops.difference(r, g).getextrema()[1], ImageChops.difference(g, b).getextrema()[1]) < 40:
        im = im.convert("L")
    destino.parent.mkdir(parents=True, exist_ok=True)
    im.save(destino, optimize=True)
    return im.size


def yaml_dump(d: dict) -> str:
    return yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=1000, default_flow_style=None)


def procesar_figuras(texto: str, nid: str, cid: str, meta: dict, base: dict, args) -> str:
    figs_meta = {str(k): v for k, v in (meta.get("figuras") or {}).items()}
    usados = set()
    cont = [0]

    def reemplazo(m):
        cont[0] += 1
        pag = int(m.group(1))
        caja = [int(m.group(i)) for i in range(2, 6)]
        cuerpo = m.group(6)
        tit = re.search(r"^Título o leyenda:\s*(.*)$", cuerpo, re.M)
        titulo = tit.group(1).strip() if tit else ""
        rot = re.search(r"^Rótulos literales:\s*(.*?)(?=^\w[^\n]*:\s|\Z)", cuerpo, re.M | re.S)
        rotulos = [r.strip() for r in (rot.group(1) if rot else "").replace("\n", " ").split(" · ") if r.strip()]
        mf = re.search(r"Figura\s*N?[°º]?\s*([0-9]+[a-z]?)", titulo, re.I)
        etiqueta = (mf.group(1).lower() if mf else str(cont[0]))
        while etiqueta in usados:
            etiqueta += "-b"
        usados.add(etiqueta)
        fid = f"{nid}-fig-{etiqueta}"
        fm = figs_meta.get(etiqueta, {})
        caja = fm.get("caja", caja)
        img_rel = f"img/{fid}.png"
        if args.recortar:
            tam = recortar(DIR_PDF / f"{cid}.pdf", pag, caja, DIR_NODOS / img_rel, args.dpi)
            print(f"  {fid}: {tam[0]}x{tam[1]} px")
        cab = {
            "id": fid, "tipo": "figura", "fuente": "DDU",
            "titulo": f"{base['titulo']}, {titulo or 'figura ' + etiqueta}",
            "circular": nid, "pagina": pag, "imagen": f"nodos/ddu/{img_rel}",  # relativa a la raíz (validar.py)
            "resumen": "", "palabras_clave": [],
            "relaciones": {"ilustra": [nid] + list(fm.get("ilustra", []))},
        }
        desc = (fm.get("descripcion") or "PENDIENTE").strip()
        # en código para que rótulos como "> a 100 mts" o "X = …" no se interpreten como Markdown
        rot_md = "\n".join(f"- `{r}`" for r in rotulos) or "(sin rótulos)"
        (DIR_NODOS / f"{fid}.md").write_text(
            f"---\n{yaml_dump(cab)}---\n\n![{titulo}]({img_rel})\n\n## Rótulos literales\n\n{rot_md}\n\n"
            f"## Descripción (GENERADA, no oficial)\n\n{desc}\n", encoding="utf-8")
        # en el texto: enlace + título (si el título ya está justo antes como texto literal, no se repite)
        previo = texto[:m.start()].rstrip().rsplit("\n", 1)[-1].strip()
        linea_tit = "" if (not titulo or previo == titulo) else f"\n{titulo}"
        return f"![[{fid}]]{linea_tit}"

    return RE_FIG.sub(reemplazo, texto)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--recortar", action="store_true", help="recorta las figuras desde el PDF")
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args(argv)
    for cid in args.ids:
        nid = id_nodo(cid)
        meta_p = DIR_FINAL / f"{cid}.meta.yaml"
        meta = yaml.safe_load(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        idx = fila_indice(cid)
        esp = re.fullmatch(r"DDU-ESP-(\d+)-(\d+)", cid)
        if esp:
            anio = fecha_iso("1-1-" + esp.group(2))[:4]
            titulo = f"Circular DDU-Específica N° {esp.group(1)}/{anio}"
            numero = f"{esp.group(1)}/{anio}"
        else:
            titulo = f"Circular DDU {int(idx['numero'])}"
            numero = int(idx["numero"])
        texto = (DIR_FINAL / f"{cid}.md").read_text(encoding="utf-8")
        texto = limpiar(texto, meta.get("quitar_lineas") or [])
        paginas = len(RE_PAG.findall(texto))
        base = {"titulo": titulo}
        texto = procesar_figuras(texto, nid, cid, meta, base, args)
        rel = {k: v for k, v in (meta.get("relaciones") or {}).items() if v}
        cab = {
            "id": nid, "tipo": "circular", "fuente": "DDU", "titulo": titulo,
            "numero": numero, "fecha": idx["fecha"], "ord": idx["ord"],
            "materia": idx["materia"], "descriptores": idx["descriptores"],
            "vigencia": meta.get("vigencia", "vigente"),
            "url_fuente": url(cid), "paginas": paginas,
            "transcripcion": {
                "metodo": "imagen, doble pasada A/B + resolución",
                "fecha": str(meta.get("fecha_transcripcion", date.today().isoformat())),
                "revisada": True,
                "discrepancias_resueltas": contar_tsv(cid),
            },
            "resumen": "", "palabras_clave": [],
            "relaciones": rel,
        }
        cuerpo = f"## Texto literal\n\n{texto}"
        if meta.get("notas"):
            cuerpo += f"\n## Notas\n\n{meta['notas'].strip()}\n"
        (DIR_NODOS / f"{nid}.md").write_text(f"---\n{yaml_dump(cab)}---\n\n{cuerpo}", encoding="utf-8")
        print(f"{cid} -> nodos/ddu/{nid}.md ({paginas} pág.)")


if __name__ == "__main__":
    sys.exit(main())
