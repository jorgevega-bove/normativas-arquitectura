#!/usr/bin/env python3
"""Compara dos transcripciones independientes (A y B) de una circular DDU y lista las diferencias.

Alinea A y B por tokens sobre el documento completo; las marcas `<!-- pág. N -->` son
tokens únicos que hacen de ancla, de modo que cada diferencia queda asignada a su página
aunque una pasada haya puesto el salto de página unas palabras antes o después.
Cada diferencia sale con contexto, número de línea en A y en B, una pista automática de
su naturaleza y, si existe una transcripción OCR antigua, lo que dice el OCR en ese punto.

Uso:
  # una circular: informe legible + TSV para resolver
  python3 herramientas/ddu_comparar.py DDU-109 --tsv _trabajo/ddu/final/DDU-109.diferencias.tsv
  # lote: todas las circulares presentes en A y B; resumen por circular
  python3 herramientas/ddu_comparar.py --lote --tsv-dir _trabajo/ddu/final --resumen
  # rutas explícitas
  python3 herramientas/ddu_comparar.py --a x/A.md --b x/B.md [--ocr x/ocr.md]

El TSV tiene una fila por diferencia con las columnas de TSV_COLUMNAS. Las columnas
`clase`, `final` y `nota` se dejan vacías para quien resuelve; `final` admite `A`, `B` o
`=texto literal` (ver herramientas/ddu_aplicar.py, que arma el texto final con ellas).

Clases admitidas en `clase`: formato, contenido-A-correcto, contenido-B-correcto,
ambos-errados, ilegible-real.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_A = RAIZ / "_trabajo/ddu/A"
DIR_B = RAIZ / "_trabajo/ddu/B"
DIR_OCR = Path.home() / "import/orig/Circulares DDU/md"

CLASES = ["formato", "contenido-A-correcto", "contenido-B-correcto", "ambos-errados", "ilegible-real"]
TSV_COLUMNAS = ["id", "n", "pagina", "linea_a", "linea_b", "pista", "a", "b", "contexto", "ocr",
                "clase", "final", "tipo_error", "nota"]
# Tipos de error (columna tipo_error, para las clases de contenido): número, fecha, artículo, nombre,
# tilde, mayúsculas, puntuación, símbolo, omisión, palabra, alucinación, tabla, nota-margen, tachado,
# firma-timbre, figura, orden, otro. Varios separados por coma.

# ---------------------------------------------------------------------------
# Tokenización
# ---------------------------------------------------------------------------
# Orden importa: los patrones largos primero.
RE_TOKEN = re.compile(
    r"(?P<pag><!--\s*p[áa]g(?:ina)?\.?\s*(?P<npag>\d+)\s*-->)"
    r"|(?P<com><!--.*?-->)"
    r"|(?P<par>[ \t]*\n(?:[ \t]*\n)+)"          # línea en blanco = salto de párrafo
    r"|(?P<nl>[ \t]*\n)"                         # salto de línea simple
    r"|(?P<pal>[^\W_]+(?:[’'][^\W_]+)*)"         # palabra (letras y dígitos unicode)
    r"|(?P<md>\*\*|__|~~|-{3,}|\.{3}|:?-{3,}:?)"  # marcas markdown de varios caracteres
    r"|(?P<sp>[ \t]+)"
    r"|(?P<otro>\S)",
    re.S,
)
MARCAS = {"¶", "↵", "**", "__", "*", "_", "#", ">", "|", "---", "-", "`"}  # sin carga de contenido


@dataclass
class Tok:
    t: str          # forma canónica para comparar
    ini: int        # offset de inicio en el texto fuente
    fin: int        # offset de fin
    linea: int      # línea (1-based) en el archivo
    pag: int        # página en que está


@dataclass
class Doc:
    ruta: Path
    texto: str
    toks: list = field(default_factory=list)

    def trozo(self, i: int, j: int) -> str:
        """Texto fuente que abarcan los tokens i..j-1 (vacío si i == j)."""
        if i >= j:
            return ""
        return self.texto[self.toks[i].ini:self.toks[j - 1].fin]


def normalizar_texto(texto: str) -> str:
    texto = unicodedata.normalize("NFC", texto.replace("\r\n", "\n"))
    # comillas y guiones tipográficos -> forma simple (diferencia de tipografía, no de contenido)
    return (texto.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
            .replace("–", "-").replace("—", "-").replace(" ", " "))


def tokenizar(texto: str, ruta: Path | None = None, saltar_cabecera_ocr: bool = False) -> Doc:
    texto = normalizar_texto(texto)
    doc = Doc(ruta or Path("?"), texto)
    inicio = 0
    if saltar_cabecera_ocr:
        m = re.search(r"<!--\s*p[áa]g(?:ina)?\.?\s*\d+\s*-->", texto)
        inicio = m.start() if m else 0
    pag, linea, pos_linea = 1, 1, 0
    for m in RE_TOKEN.finditer(texto, inicio):
        linea += texto.count("\n", pos_linea, m.start())
        pos_linea = m.start()
        tipo = m.lastgroup
        if tipo == "sp":
            continue
        if tipo == "pag":
            pag = int(m.group("npag"))
            t = f"<pág {pag}>"
        elif tipo == "com":
            t = re.sub(r"\s+", " ", m.group())
        elif tipo == "par":
            t = "¶"
        elif tipo == "nl":
            t = "↵"
        elif tipo == "md" and set(m.group()) <= set("-:"):
            t = "---"
        else:
            t = m.group()
        doc.toks.append(Tok(t, m.start(), m.end(), linea, pag))
    return doc


def sin_tilde(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


# ---------------------------------------------------------------------------
# Diferencias
# ---------------------------------------------------------------------------
@dataclass
class Dif:
    n: int
    pag: int
    a0: int
    a1: int
    b0: int
    b1: int
    pista: str = ""
    ocr: str = ""


def es_marca(t: str) -> bool:
    return t in MARCAS or t.startswith("<pág")


def pista(ta: list, tb: list) -> str:
    """Clasificación automática tentativa (la decisión final la toma quien mira la imagen)."""
    ca = [t for t in ta if not es_marca(t)]
    cb = [t for t in tb if not es_marca(t)]
    sa, sb = " ".join(ca), " ".join(cb)
    junto = " ".join(ta + tb)
    if "[FIGURA" in junto or "FIGURA" in ca + cb:
        return "figura"
    if any(t.startswith("<!--") for t in ta + tb):
        return "comentario"
    if sa == sb:
        return "formato"
    if "firma" in ca + cb or "timbre" in ca + cb:
        return "firma/timbre"
    if "margen" in ca + cb:
        return "nota-margen"
    if "~~" in ca + cb:
        return "tachado"
    if "ilegible" in ca + cb or "¿" in ca + cb:
        return "ilegible"
    if sa.lower() == sb.lower():
        return "mayúsculas"
    def _sim(x):
        return "".join(x).replace("º", "°").replace("ª", "a").replace("o", "°")
    if _sim(ca) == _sim(cb) or "".join(ca) == "".join(cb):
        return "símbolo"
    if sin_tilde(sa) == sin_tilde(sb):
        return "tilde"
    pa = [t for t in ca if re.match(r"\w", t)]
    pb = [t for t in cb if re.match(r"\w", t)]
    if pa == pb:
        return "puntuación"
    if any(re.search(r"\d", t) for t in pa + pb):
        return "número"
    if not pa or not pb:
        return "omisión"
    if len(pa) == len(pb) == 1:
        r = difflib.SequenceMatcher(None, sin_tilde(pa[0].lower()), sin_tilde(pb[0].lower())).ratio()
        return "letra" if r >= 0.75 else "palabra"
    return "palabras"


def diferencias(a: Doc, b: Doc, unir: int = 2) -> list:
    """Lista de Dif. `unir`: dos diferencias separadas por <= `unir` tokens iguales se funden
    (salvo que entre ellas haya un cambio de página)."""
    sa = [t.t for t in a.toks]
    sb = [t.t for t in b.toks]
    sm = difflib.SequenceMatcher(None, sa, sb, autojunk=False)
    bloques = [(i1, i2, j1, j2) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    fundidos = []
    for blq in bloques:
        if fundidos:
            p = fundidos[-1]
            hueco = range(p[1], blq[0])
            if len(hueco) <= unir and not any(sa[k].startswith("<pág") for k in hueco):
                fundidos[-1] = (p[0], blq[1], p[2], blq[3])
                continue
        fundidos.append(blq)
    out = []
    for i1, i2, j1, j2 in fundidos:
        if i1 < len(a.toks):
            pag = a.toks[min(i1, len(a.toks) - 1)].pag
        else:
            pag = a.toks[-1].pag if a.toks else 1
        out.append(Dif(len(out) + 1, pag, i1, i2, j1, j2, pista(sa[i1:i2], sb[j1:j2])))
    return out


# ---------------------------------------------------------------------------
# Alineación con el OCR
# ---------------------------------------------------------------------------
def clave_ocr(t: str) -> str:
    return sin_tilde(t.lower()).replace("º", "°").replace("ª", "a")


class MapaOCR:
    """Alinea un Doc (A) con el OCR ignorando marcas y mayúsculas/tildes."""

    def __init__(self, base: Doc, ocr: Doc):
        self.ocr = ocr
        self.ib = [i for i, t in enumerate(base.toks) if not es_marca(t.t) or t.t.startswith("<pág")]
        self.io = [i for i, t in enumerate(ocr.toks) if not es_marca(t.t) or t.t.startswith("<pág")]
        kb = [clave_ocr(base.toks[i].t) for i in self.ib]
        ko = [clave_ocr(ocr.toks[i].t) for i in self.io]
        sm = difflib.SequenceMatcher(None, kb, ko, autojunk=False)
        self.par = {}  # índice en base.toks -> índice en ocr.toks
        for blq in sm.get_matching_blocks():
            for k in range(blq.size):
                self.par[self.ib[blq.a + k]] = self.io[blq.b + k]

    def trozo(self, i0: int, i1: int, maxtok: int = 60) -> str:
        """Texto OCR entre el último token emparejado antes de i0 y el primero desde i1."""
        antes = next((self.par[k] for k in range(i0 - 1, max(-1, i0 - 400), -1) if k in self.par), None)
        despues = next((self.par[k] for k in range(i1, i1 + 400) if k in self.par), None)
        if antes is None or despues is None or despues <= antes:
            return "(sin alinear)"
        if despues - antes - 1 > maxtok:
            return "(sin alinear: tramo OCR demasiado largo)"
        txt = self.ocr.trozo(antes + 1, despues)
        return compactar(txt) if txt else "(nada)"


# ---------------------------------------------------------------------------
# Salida
# ---------------------------------------------------------------------------
def compactar(s: str, maximo: int = 400) -> str:
    s = s.replace("\t", " ").replace("\n", "⏎")
    s = re.sub(r" {2,}", " ", s)
    return s if len(s) <= maximo else s[:maximo] + "…"


def contexto(doc: Doc, i0: int, i1: int, k: int = 8) -> tuple:
    antes = doc.trozo(max(0, i0 - k), i0)
    despues = doc.trozo(i1, min(len(doc.toks), i1 + k))
    return compactar(antes), compactar(despues)


def linea(doc: Doc, i0: int, i1: int) -> str:
    if not doc.toks:
        return ""
    if i0 < i1:
        l0, l1 = doc.toks[i0].linea, doc.toks[i1 - 1].linea
        return str(l0) if l0 == l1 else f"{l0}-{l1}"
    return str(doc.toks[min(i0, len(doc.toks) - 1)].linea)  # inserción: línea vecina


def coincidencia_palabras(a: Doc, b: Doc) -> float:
    pa = [t.t for t in a.toks if re.match(r"\w", t.t)]
    pb = [t.t for t in b.toks if re.match(r"\w", t.t)]
    sm = difflib.SequenceMatcher(None, pa, pb, autojunk=False)
    iguales = sum(blq.size for blq in sm.get_matching_blocks())
    return 2 * iguales / max(1, len(pa) + len(pb))


def buscar_ocr(cid: str, dir_ocr: Path) -> Path | None:
    for sub in ("generales", "especificas", ""):
        p = dir_ocr / sub / f"{cid}.md"
        if p.exists():
            return p
    return None


def solo_contenido(doc: Doc) -> Doc:
    """Quita saltos y marcas markdown y unifica º/° (para cotejar contra OCR o capa de texto)."""
    doc = tokenizar(doc.texto.replace("º", "°"), doc.ruta, saltar_cabecera_ocr=True)
    doc.toks = [t for t in doc.toks if not es_marca(t.t) or t.t.startswith("<pág")]
    return doc


def comparar(cid: str, ra: Path, rb: Path, rocr: Path | None, unir: int, contenido: bool = False):
    a = tokenizar(ra.read_text(encoding="utf-8"), ra)
    b = tokenizar(rb.read_text(encoding="utf-8"), rb, saltar_cabecera_ocr=contenido)
    if contenido:
        a, b = solo_contenido(a), solo_contenido(b)
    difs = diferencias(a, b, unir)
    if rocr and rocr.exists():
        ocr = tokenizar(rocr.read_text(encoding="utf-8"), rocr, saltar_cabecera_ocr=True)
        mapa = MapaOCR(a, ocr)
        for d in difs:
            d.ocr = mapa.trozo(d.a0, d.a1)
    return a, b, difs


def filas(cid: str, a: Doc, b: Doc, difs: list):
    for d in difs:
        antes, despues = contexto(a, d.a0, d.a1)
        yield {
            "id": cid, "n": d.n, "pagina": d.pag,
            "linea_a": linea(a, d.a0, d.a1), "linea_b": linea(b, d.b0, d.b1),
            "pista": d.pista,
            "a": compactar(a.trozo(d.a0, d.a1)) or "∅",
            "b": compactar(b.trozo(d.b0, d.b1)) or "∅",
            "contexto": f"{antes} ‹…› {despues}",
            "ocr": d.ocr, "clase": "", "final": "", "tipo_error": "", "nota": "",
        }


def escribir_tsv(ruta: Path, filas_: list):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, TSV_COLUMNAS, delimiter="\t", lineterminator="\n",
                           quoting=csv.QUOTE_MINIMAL, extrasaction="ignore")
        w.writeheader()
        for fl in filas_:
            w.writerow(fl)


def leer_tsv(ruta: Path) -> list:
    with ruta.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def informe(cid: str, a: Doc, b: Doc, difs: list, coinc: float, out=sys.stdout, pistas=None):
    print(f"# {cid}: {len(difs)} diferencias · coincidencia por palabras {coinc:.1%}", file=out)
    print(f"A = {a.ruta}\nB = {b.ruta}\n", file=out)
    for fl in filas(cid, a, b, difs):
        if pistas and fl["pista"] not in pistas:
            continue
        print(f"[{fl['n']}] pág. {fl['pagina']} · A l.{fl['linea_a']} · B l.{fl['linea_b']} · {fl['pista']}",
              file=out)
        print(f"    A: {fl['a']}", file=out)
        print(f"    B: {fl['b']}", file=out)
        print(f"    contexto: {fl['contexto']}", file=out)
        if fl["ocr"]:
            print(f"    OCR: {fl['ocr']}", file=out)
        print(file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*", help="IDs (p. ej. DDU-109 DDU-ESP-03-08)")
    ap.add_argument("--a", type=Path, help="archivo A (si no se da ID)")
    ap.add_argument("--b", type=Path, help="archivo B (si no se da ID)")
    ap.add_argument("--ocr", type=Path, help="archivo OCR (si no se da ID)")
    ap.add_argument("--dir-a", type=Path, default=DIR_A)
    ap.add_argument("--dir-b", type=Path, default=DIR_B)
    ap.add_argument("--dir-ocr", type=Path, default=DIR_OCR)
    ap.add_argument("--lote", action="store_true", help="todas las circulares presentes en A y en B")
    ap.add_argument("--unir", type=int, default=2, help="funde diferencias separadas por <= N tokens (defecto 2)")
    ap.add_argument("--tsv", type=Path, help="escribe el TSV (una circular)")
    ap.add_argument("--tsv-dir", type=Path, help="escribe <dir>/<ID>.diferencias.tsv por circular")
    ap.add_argument("--no-pisar", action="store_true", help="no sobrescribe TSV existentes (ya resueltos)")
    ap.add_argument("--resumen", action="store_true", help="solo una línea por circular")
    ap.add_argument("--pista", action="append", help="muestra solo estas pistas (repetible)")
    ap.add_argument("--solo-contenido", action="store_true",
                    help="ignora saltos, marcas markdown y º/°; salta la cabecera previa a la pág. 1 de B. "
                         "Útil para cotejar un texto contra el OCR o la capa de texto del PDF")
    a = ap.parse_args(argv)

    trabajos = []
    if a.a and a.b:
        trabajos.append((a.a.stem, a.a, a.b, a.ocr))
    else:
        ids = a.ids
        if a.lote:
            ids = sorted({p.stem for p in a.dir_a.glob("*.md")} & {p.stem for p in a.dir_b.glob("*.md")})
        if not ids:
            ap.error("indica IDs, --lote o --a/--b")
        for cid in ids:
            trabajos.append((cid, a.dir_a / f"{cid}.md", a.dir_b / f"{cid}.md", buscar_ocr(cid, a.dir_ocr)))

    total = 0
    for cid, ra, rb, rocr in trabajos:
        if not ra.exists() or not rb.exists():
            print(f"{cid}: falta {'A' if not ra.exists() else 'B'}", file=sys.stderr)
            continue
        da, db, difs = comparar(cid, ra, rb, rocr, a.unir, a.solo_contenido)
        coinc = coincidencia_palabras(da, db)
        total += len(difs)
        destino = a.tsv if a.tsv else (a.tsv_dir / f"{cid}.diferencias.tsv" if a.tsv_dir else None)
        if destino and not (a.no_pisar and destino.exists()):
            escribir_tsv(destino, list(filas(cid, da, db, difs)))
        if a.resumen:
            cuenta = {}
            for d in difs:
                cuenta[d.pista] = cuenta.get(d.pista, 0) + 1
            pags_a = sorted({t.pag for t in da.toks})
            pags_b = sorted({t.pag for t in db.toks})
            aviso = "" if pags_a == pags_b else f" ¡páginas A={len(pags_a)} B={len(pags_b)}!"
            det = ", ".join(f"{k} {v}" for k, v in sorted(cuenta.items(), key=lambda x: -x[1]))
            print(f"{cid}: {len(difs)} dif. · coincidencia {coinc:.1%}{aviso} · {det}")
        else:
            informe(cid, da, db, difs, coinc, pistas=set(a.pista) if a.pista else None)
    if a.resumen and len(trabajos) > 1:
        print(f"TOTAL: {total} diferencias")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # salida cortada con head/less
        sys.stderr.close()
