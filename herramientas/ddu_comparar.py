#!/usr/bin/env python3
"""Compara la pasada A de una circular DDU con su segunda fuente y lista las diferencias.

Segunda fuente, por página (según la columna `tipo` de _trabajo/ddu/lote.tsv):
  - páginas escaneadas -> pasada B (otra transcripción independiente desde imagen);
  - páginas nativas    -> capa de texto del PDF (pdftotext -layout; se guarda en _trabajo/ddu/capa/).
Una circular mixta produce filas de ambos tipos en el mismo TSV (columna `vs` = B | capa).

Algoritmo v2 (por defecto):
  - las marcas `<!-- pág. N -->` son anclas: cada diferencia queda en su página;
  - se ignoran las coordenadas `caja=` de los bloques FIGURA, el escape `\*`, <u>/<br>, º/°,
    comillas y guiones tipográficos y "…"/"...";
  - el tachado es un atributo de cada palabra (`~~a b~~` = `~~a~~ ~~b~~`);
  - AUTORRESUELVE (clase formato, final A, nota "auto: …") las diferencias de solo formato:
    mismas palabras y signos, distinto salto de línea/párrafo, negrita, tabla, comentario, etc.
    Las de formato contiguas dentro de un mismo párrafo se funden en una fila;
  - modo tablas: si A y B estructuran distinto una tabla (otro n.º de filas o columnas), todas
    sus diferencias se funden en UNA fila que abarca la tabla entera; si el contenido de las
    celdas coincide leído por filas o por columnas, se autorresuelve; si no, la columna
    `detalle` dice qué celdas difieren;
  - números de página sueltos (solos en su línea, primeros o últimos de la página, iguales al
    número de la página; también "-N-"): si quitándolos el contenido coincide, se autorresuelve;
  - timbres: si A y B tienen las mismas partes en otro orden, se autorresuelve; si no, todas las
    diferencias del timbre van en UNA fila cuyo `detalle` compara las partes sin importar el orden;
  - frente a la capa de texto se compara solo el contenido (sin marcas ni anotaciones [firma],
    [timbre], FIGURA…; los `<!-- pie: … -->` sí cuentan) y se autorresuelven: diferencias de
    espaciado, números de página sueltos y tramos de A confirmados literalmente por la capa
    leída sin -layout (orden de lectura de columnas/tablas);
  - frente a la capa, las diferencias de una misma tabla, de la zona de figuras de una página
    (con su título y los rótulos de los bloques FIGURA) o de una nota al margen y su párrafo
    vecino se funden en UNA fila y se comparan como bolsa de palabras: mismas palabras = orden de
    lectura (autorresuelta); si no, `detalle` lista lo que sobra en A y en la capa.
  Nunca se autorresuelve una diferencia de números, tildes o palabras.
El algoritmo v1 (el del piloto) queda con --v1 para los TSV ya resueltos con él.

Uso:
  python3 herramientas/ddu_comparar.py DDU-109                     # informe de pendientes
  python3 herramientas/ddu_comparar.py DDU-109 --tsv-dir _trabajo/ddu/final
  python3 herramientas/ddu_comparar.py --lote L07 --tsv-dir _trabajo/ddu/final --resumen
  python3 herramientas/ddu_comparar.py DDU-252 --capa 3-17         # fuerza páginas nativas
  python3 herramientas/ddu_comparar.py --a x/A.md --b x/B.md [--capa-texto x/capa.txt]

TSV: una fila por diferencia (columnas TSV_COLUMNAS). Quien resuelve llena `clase`, `final`
(A, B o =texto literal) y opcionalmente `tipo_error` y `nota` con herramientas/ddu_resolver.py.
Con `vs=capa`, `B` significa "lo que dice la capa de texto".

Clases: formato, contenido-A-correcto, contenido-B-correcto, ambos-errados, ilegible-real.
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
DIR_CAPA = RAIZ / "_trabajo/ddu/capa"
DIR_PDF = Path.home() / "import/ddu-pdf"
LOTE = RAIZ / "_trabajo/ddu/lote.tsv"

CLASES = ["formato", "contenido-A-correcto", "contenido-B-correcto", "ambos-errados", "ilegible-real"]
TSV_COLUMNAS_V1 = ["id", "n", "pagina", "linea_a", "linea_b", "pista", "a", "b", "contexto", "ocr",
                   "clase", "final", "tipo_error", "nota"]
TSV_COLUMNAS = ["id", "n", "vs", "pagina", "linea_a", "linea_b", "pista", "a", "b", "contexto", "detalle", "ocr",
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


# ===========================================================================
# Algoritmo v2
# ===========================================================================
# Reemplazos 1:1 (no cambian offsets): solo para tokenizar; el texto de salida conserva el original.
CANON_1A1 = str.maketrans({"º": "°", "“": '"', "”": '"', "„": '"', "«": '"', "»": '"', "‘": "'", "’": "'",
                           "–": "-", "—": "-", "‐": "-", "‑": "-", "−": "-", " ": " ", " ": " "})
RE_TOKEN2 = re.compile(
    r"(?P<pag><!--\s*p[áa]g(?:ina)?\.?\s*(?P<npag>\d+)\s*-->)"
    r"|(?P<com><!--.*?-->)"
    r"|(?P<fig>\[FIGURA\b[^\]\n]*\])"
    r"|(?P<figfin>\[/FIGURA\])"
    r"|(?P<par>[^\S\n]*\n(?:[^\S\n]*\n)+)"
    r"|(?P<nl>[^\S\n]*\n)"
    r"|(?P<html></?(?:u|br|sup|sub|b|i|em|strong)\s*/?>)"
    r"|(?P<esc>\\(?=[^\w\s]))"
    r"|(?P<pal>[^\W_]+(?:'[^\W_]+)*)"
    r"|(?P<tach>~~)"
    r"|(?P<md>\*\*|__|-{3,}|\.{3}|:?-{3,}:?)"
    r"|(?P<sp>[^\S\n]+)"
    r"|(?P<otro>\S)",
    re.S,
)
MARCAS2 = MARCAS | {"<html>", "\\", "·"}
# Frente a la capa de texto no cuentan las anotaciones nuestras ni los corchetes.
RE_OMITIR_CAPA = re.compile(
    r"\[FIGURA\b.*?\[/FIGURA\]"
    r"|\[(?:firma|timbre|logo|sello|rúbrica)\b[^\]\n]*\]"
    r"|\[Contenido no transcrito:[^\]\n]*\]"
    r"|\[Nota al margen:"
    r"|<!--(?!\s*p[áa]g)(?!\s*(?:pie|encabezado)\b).*?-->",
    re.S | re.I)
RE_PIE = re.compile(r"(<!--\s*(?:pie|encabezado)[^:\n]*:)(.*?)(-->)", re.S | re.I)
RE_PAG_MARCA = re.compile(r"<!--\s*p[áa]g(?:ina)?\.?\s*(\d+)\s*-->")


def es_marca2(t: str) -> bool:
    return t in MARCAS2 or t.startswith("<pág") or t.startswith("<!--")


def tokenizar2(texto: str, ruta: Path | None = None, modo: str = "ab", paginas=None) -> Doc:
    """modo: "ab" (transcripción, con marcas), "capa-a" (A para cotejar con la capa: solo contenido,
    sin anotaciones), "capa" (capa de texto). `paginas`: conjunto de páginas a conservar (None = todas).
    Cada token guarda su offset en el texto original."""
    texto = unicodedata.normalize("NFC", texto.replace("\r\n", "\n"))
    sombra = texto.translate(CANON_1A1)
    if modo == "capa-a":
        def blanco(m):
            return re.sub(r"[^\n]", " ", m.group())
        sombra = RE_PIE.sub(lambda m: " " * len(m.group(1)) + m.group(2) + " " * len(m.group(3)), sombra)
        sombra = RE_OMITIR_CAPA.sub(blanco, sombra)
    doc = Doc(ruta or Path("?"), texto)
    doc.tramos = []  # (pag, ini, fin) de cada página en el texto
    pag, linea, pos_linea, tachado = 1, 1, 0, False
    for m in RE_TOKEN2.finditer(sombra):
        linea += sombra.count("\n", pos_linea, m.start())
        pos_linea = m.start()
        tipo = m.lastgroup
        if tipo == "sp":
            continue
        if tipo == "pag":
            pag = int(m.group("npag"))
            if doc.tramos:
                doc.tramos[-1][2] = m.start()
            doc.tramos.append([pag, m.start(), len(texto)])
            t, tachado = f"<pág {pag}>", False
        elif tipo == "com":
            t = re.sub(r"\s+", " ", m.group())
        elif tipo == "fig":
            n = re.search(r"pág\.?\s*(\d+)", m.group())
            t = f"[FIGURA {n.group(1) if n else ''}]"
        elif tipo == "figfin":
            t = "[/FIGURA]"
        elif tipo == "par":
            t, tachado = "¶", False
        elif tipo == "nl":
            t = "↵"
        elif tipo == "html":
            t = "<html>"
        elif tipo == "esc":
            t = "\\"
        elif tipo == "tach":
            tachado = not tachado
            continue
        elif tipo == "md":
            t = "---" if set(m.group()) <= set("-:") else m.group()
        elif tipo == "otro" and m.group() == "…":
            t = "..."
        else:
            t = m.group()
        if tachado and modo == "ab" and not es_marca2(t):
            t = "~" + t
        if modo != "ab" and (es_marca2(t) and not t.startswith("<pág") or t in ("¶", "↵", "[", "]")):
            continue
        if paginas is not None and pag not in paginas:
            continue
        doc.toks.append(Tok(t, m.start(), m.end(), linea, pag))
    if not doc.tramos:
        doc.tramos.append([1, 0, len(texto)])
    return doc


def tramo(doc: Doc, pag: int):
    for p, i, f in doc.tramos:
        if p == pag:
            return i, f
    return 0, len(doc.texto)


def hueco_ini(doc: Doc, i: int) -> int:
    """Inicio del hueco que precede al token i: fin del token anterior, sin salir de la página de i."""
    if not doc.toks:
        return 0
    if i >= len(doc.toks):
        return doc.toks[-1].fin
    prev = doc.toks[i - 1].fin if i > 0 else 0
    return max(prev, tramo(doc, doc.toks[i].pag)[0])


def hueco_fin(doc: Doc, i: int) -> int:
    """Fin del hueco que sigue al token i-1: inicio del token i, sin salir de la página de i-1."""
    if not doc.toks:
        return len(doc.texto)
    if i >= len(doc.toks):
        return tramo(doc, doc.toks[-1].pag)[1]
    if i > 0 and doc.toks[i].pag != doc.toks[i - 1].pag:
        return min(doc.toks[i].ini, tramo(doc, doc.toks[i - 1].pag)[1])
    return doc.toks[i].ini


def contenido(ts) -> list:
    return [t for t in ts if not es_marca2(t) and t not in ("¶", "↵")]


def pista2(ta: list, tb: list) -> str:
    ca, cb = contenido(ta), contenido(tb)
    sa, sb = " ".join(ca), " ".join(cb)
    if any(t.startswith("[FIGURA") or t == "[/FIGURA]" for t in ta + tb):
        return "figura"
    if sa == sb:
        return "comentario" if any(t.startswith("<!--") for t in ta + tb) else "formato"
    if {"firma", "timbre", "logo", "sello"} & set(ca + cb):
        return "firma/timbre"
    if "margen" in ca + cb:
        return "nota-margen"
    if [t.lstrip("~") for t in ca] == [t.lstrip("~") for t in cb]:
        return "tachado"
    if "ilegible" in ca + cb or "¿" in ca + cb:
        return "ilegible"
    if sa.lower() == sb.lower():
        return "mayúsculas"
    if "".join(ca) == "".join(cb):
        return "espaciado"
    if sin_tilde(sa) == sin_tilde(sb):
        return "tilde"
    pa = [t for t in ca if re.match(r"~?\w", t)]
    pb = [t for t in cb if re.match(r"~?\w", t)]
    if pa == pb:
        return "puntuación"
    if any(re.search(r"\d", t) for t in pa + pb):
        return "número"
    if not pa or not pb:
        return "omisión"
    if sorted(pa) == sorted(pb):
        return "orden"
    if len(pa) == len(pb) == 1:
        r = difflib.SequenceMatcher(None, sin_tilde(pa[0].lower()), sin_tilde(pb[0].lower())).ratio()
        return "letra" if r >= 0.75 else "palabra"
    return "palabras"


# --- tablas ------------------------------------------------------------------
RE_TABLA = re.compile(r"(?m)^[ \t]*\|.*(?:\n[ \t]*\|.*)*")


def tablas(doc: Doc) -> list:
    return [(m.start(), m.end()) for m in RE_TABLA.finditer(doc.texto)]


def celdas(txt: str) -> list:
    """Filas de una tabla Markdown -> lista de filas, cada una lista de celdas (texto)."""
    filas_ = []
    for l in txt.split("\n"):
        l = l.strip()
        if not l.startswith("|"):
            continue
        partes = re.split(r"(?<!\\)\|", l.strip("|"))
        if all(re.fullmatch(r"\s*:?-{2,}:?\s*", c) or not c.strip() for c in partes) and any("-" in c for c in partes):
            continue  # fila separadora
        filas_.append([c.strip() for c in partes])
    return filas_


def items(grid: list, por_columnas: bool) -> list:
    """Secuencia de ítems de contenido (celdas partidas por <br>), por filas o por columnas."""
    if por_columnas:
        ncol = max((len(f) for f in grid), default=0)
        orden = [f[c] for c in range(ncol) for f in grid if c < len(f)]
    else:
        orden = [c for f in grid for c in f]
    out = []
    for c in orden:
        for it in re.split(r"<br\s*/?>", c):
            ks = tuple(contenido(t.t for t in tokenizar2(it).toks))
            if ks:
                out.append(ks)
    return out


def forma(grid: list) -> tuple:
    return tuple(len(f) for f in grid)


# --- diferencias v2 ----------------------------------------------------------
def _rango_chars(doc: Doc, i0: int, i1: int):
    if not doc.toks:
        return 0, 0
    if i1 > i0:
        return doc.toks[i0].ini, doc.toks[i1 - 1].fin
    k = min(i0, len(doc.toks) - 1)
    return doc.toks[k].ini, doc.toks[k].ini


def _tabla_de(tabs: list, r) -> set:
    return {k for k, (ti, tf) in enumerate(tabs) if r[0] <= tf and r[1] >= ti}


def _tok_en(doc: Doc, pos: int, desde_fin=False) -> int:
    """Índice del primer token que empieza en o después de pos (o del último que termina antes)."""
    if desde_fin:
        k = len(doc.toks)
        while k > 0 and doc.toks[k - 1].ini >= pos:
            k -= 1
        return k
    k = 0
    while k < len(doc.toks) and doc.toks[k].fin <= pos:
        k += 1
    return k


def diferencias2(a: Doc, b: Doc, modo: str = "ab", unir: int = 2, capa_alt: Doc | None = None,
                 ajustes_l00: bool = True) -> list:
    """`ajustes_l00=False` reproduce el algoritmo con que se resolvieron los TSV del lote L00 (sin
    números de página, timbres ni bloques frente a la capa); ddu_aplicar.py lo usa si el TSV no
    coincide con el algoritmo actual."""
    sa = [t.t for t in a.toks]
    sb = [t.t for t in b.toks]
    sm = difflib.SequenceMatcher(None, sa, sb, autojunk=False)
    blq = [[i1, i2, j1, j2] for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]

    def fundir(lista, cond):
        out = []
        for x in lista:
            if out and cond(out[-1], x):
                p = out[-1]
                out[-1] = [p[0], max(p[1], x[1]), p[2], max(p[3], x[3])] + p[4:]
            else:
                out.append(list(x))
        return out

    def sin_pag(p, x):
        return not any(sa[k].startswith("<pág") for k in range(p[1], x[0]))

    blq = fundir(blq, lambda p, x: x[0] - p[1] <= unir and sin_pag(p, x))

    # modo tablas: diferencias dentro de tablas que A y B estructuran distinto -> una fila por tabla
    tablas_info = {}
    if modo == "ab":
        ta, tb = tablas(a), tablas(b)
        grupos = []
        for k, x in enumerate(blq):
            ka = _tabla_de(ta, _rango_chars(a, x[0], x[1]))
            kb = _tabla_de(tb, _rango_chars(b, x[2], x[3]))
            if ka or kb:
                for g in grupos:
                    if g["a"] & ka or g["b"] & kb:
                        g["a"] |= ka
                        g["b"] |= kb
                        g["k"].append(k)
                        break
                else:
                    grupos.append({"a": set(ka), "b": set(kb), "k": [k]})
        nuevos, usados = [], set()
        for g in grupos:
            ga = [celdas(a.texto[ta[i][0]:ta[i][1]]) for i in sorted(g["a"])]
            gb = [celdas(b.texto[tb[i][0]:tb[i][1]]) for i in sorted(g["b"])]
            if len(ga) == len(gb) == 1 and forma(ga[0]) == forma(gb[0]):
                continue  # misma estructura: diferencias por celda, como texto normal
            # se extiende el tramo a las tablas completas (en A y en B)
            xa0 = min([blq[k][0] for k in g["k"]] + [_tok_en(a, ta[i][0]) for i in g["a"]])
            xa1 = max([blq[k][1] for k in g["k"]] + [_tok_en(a, ta[i][1], True) for i in g["a"]])
            xb0 = min([blq[k][2] for k in g["k"]] + [_tok_en(b, tb[i][0]) for i in g["b"]])
            xb1 = max([blq[k][3] for k in g["k"]] + [_tok_en(b, tb[i][1], True) for i in g["b"]])
            nuevos.append([xa0, xa1, xb0, xb1])
            usados |= set(g["k"])
            ia = [it for gr in ga for it in items(gr, False)]
            ib = [it for gr in gb for it in items(gr, False)]
            ca = [it for gr in ga for it in items(gr, True)]
            cb = [it for gr in gb for it in items(gr, True)]
            tablas_info[(xa0, xb0)] = (ia, ib, ia == ib or ca == cb)
        if nuevos:
            blq = [x for k, x in enumerate(blq) if k not in usados] + nuevos
            blq.sort()
            # un tramo extendido debe quedar alineado: se funden los que se traslapan en A o en B
            out = []
            for x in blq:
                if out and (x[0] < out[-1][1] or x[2] < out[-1][3]):
                    p = out[-1]
                    d0 = min(p[0], x[0]); e0 = min(p[2], x[2])
                    out[-1] = [d0, max(p[1], x[1]), e0, max(p[3], x[3])]
                    if (x[0], x[2]) in tablas_info:
                        tablas_info[(d0, e0)] = tablas_info.pop((x[0], x[2]))
                    elif (p[0], p[2]) in tablas_info and (d0, e0) != (p[0], p[2]):
                        tablas_info[(d0, e0)] = tablas_info.pop((p[0], p[2]))
                else:
                    out.append(x)
            blq = out

    difs = []
    for i1, i2, j1, j2 in blq:
        pag = a.toks[min(i1, len(a.toks) - 1)].pag if a.toks else 1
        d = Dif(0, pag, i1, i2, j1, j2, pista2(sa[i1:i2], sb[j1:j2]))
        d.auto, d.detalle = "", ""
        info = tablas_info.get((i1, j1))
        if info:
            ia, ib, igual = info
            d.pista = "tabla"
            if igual and contenido(_fuera_tablas(a, i1, i2)) == contenido(_fuera_tablas(b, j1, j2)):
                d.auto = "tabla con el mismo contenido y distinta estructura"
            else:
                d.detalle = detalle_tabla(ia, ib)
        elif contenido(sa[i1:i2]) == contenido(sb[j1:j2]):
            d.auto = "solo formato" if modo == "ab" else "solo espaciado"
        elif modo != "ab" and "".join(contenido(sa[i1:i2])) == "".join(contenido(sb[j1:j2])):
            d.auto = "solo espaciado"
        else:
            d.auto = auto_num_pagina(a, b, i1, i2, j1, j2, modo) if ajustes_l00 else ""
            if not d.auto and modo != "ab":
                d.auto = auto_capa(a, b, i1, i2, j1, j2, capa_alt)
        difs.append(d)

    if ajustes_l00 and modo == "ab":
        difs = auto_timbres(a, b, difs)
    elif ajustes_l00:
        difs = agrupar_bloques_capa(a, b, difs)

    # fundir diferencias autorresueltas contiguas dentro de un mismo párrafo
    out = []
    for d in difs:
        if out and out[-1].auto and d.auto and not out[-1].detalle:
            p = out[-1]
            gap_a, gap_b = sa[p.a1:d.a0], sb[p.b1:d.b0]
            if not any(t == "¶" or t.startswith("<pág") for t in gap_a + gap_b):
                p.a1, p.b1 = d.a1, d.b1
                p.auto = p.auto if d.auto in p.auto.split("; ") else f"{p.auto}; {d.auto}"
                p.pista = p.pista if p.pista == d.pista else "formato"
                continue
        out.append(d)
    for n, d in enumerate(out, 1):
        d.n = n
    return out


# --- números de página sueltos ---------------------------------------------------
NO_NUM_PAG_DESPUES = {".", ")", "°", "º", ",", ":", "%"}


def es_num_pagina(doc: Doc, k: int, modo: str = "ab") -> bool:
    """El token k es un número de página suelto: igual al número de su página (o "-N-"), solo en su
    línea (en modo "ab"; la capa no tiene saltos) y primero o último de la página (sin contar
    marcas, comentarios ni saltos)."""
    t = doc.toks[k]
    if not re.fullmatch(r"\d{1,3}", t.t) or int(t.t) != t.pag:
        return False
    salto = {"¶", "↵"}

    def vecino(paso):
        """(llega a una marca de página o al borde del documento, primer token de contenido)."""
        j, cruzo_salto = k + paso, False
        while 0 <= j < len(doc.toks):
            x = doc.toks[j].t
            if x.startswith("<pág"):
                return True, None, True
            if x in salto:
                cruzo_salto = True
            elif not es_marca2(x):
                return False, x, cruzo_salto
            j += paso
        return True, None, True

    borde_ant, cont_ant, salto_ant = vecino(-1)
    borde_sig, cont_sig, salto_sig = vecino(1)
    if cont_sig in NO_NUM_PAG_DESPUES:
        return False
    if modo == "ab" and not (salto_ant and salto_sig):
        return False  # no está solo en su línea
    return borde_ant or borde_sig


def auto_num_pagina(a: Doc, b: Doc, i1, i2, j1, j2, modo: str) -> str:
    """Autorresuelve si, quitando los números de página sueltos de ambos lados, el contenido coincide.
    Ninguna otra diferencia de números se autorresuelve."""
    qa = [k for k in range(i1, i2) if es_num_pagina(a, k, modo)]
    qb = [k for k in range(j1, j2) if es_num_pagina(b, k, modo)]
    if not qa and not qb:
        return ""
    ca = contenido(a.toks[k].t for k in range(i1, i2) if k not in qa)
    cb = contenido(b.toks[k].t for k in range(j1, j2) if k not in qb)
    if ca == cb:
        return "número de página suelto"
    if modo != "ab" and "".join(ca) == "".join(cb):
        return "número de página suelto y espaciado"
    return ""


# --- timbres: mismo contenido, partes en otro orden ----------------------------
RE_TIMBRE = re.compile(r"\[timbre:(?:[^\[\]\n]|\[[^\[\]\n]*\])*\]", re.I)


def _toca(doc: Doc, i0: int, i1: int, spans: list) -> tuple:
    """(índices de los spans que toca el tramo de tokens i0..i1, ¿queda entero dentro de uno solo?).
    Los saltos de línea/párrafo no cuentan; un tramo vacío (o solo saltos) es un punto de inserción."""
    toks = [t for t in doc.toks[i0:i1] if t.t not in ("¶", "↵")]
    if toks:
        tocados = {k for k, (si, sf) in enumerate(spans) if any(si <= t.ini < sf for t in toks)}
        dentro = len(tocados) == 1 and all(spans[next(iter(tocados))][0] <= t.ini < spans[next(iter(tocados))][1]
                                           for t in toks)
        return tocados, dentro
    pos = doc.toks[i0].ini if i0 < len(doc.toks) else len(doc.texto)
    tocados = {k for k, (si, sf) in enumerate(spans) if si < pos < sf}
    return tocados, len(tocados) == 1


def partes_timbre(txt: str) -> list:
    """Partes de un `[timbre: a · b · c]`, ordenadas: lista de (clave de contenido, texto)."""
    interior = txt[txt.index(":") + 1:-1]
    out = []
    for p in interior.split("·"):
        ks = tuple(x.lstrip("~") for x in contenido(t.t for t in tokenizar2(p).toks))
        if ks:
            out.append((ks, p.strip()))
    return sorted(out)


def auto_timbres(a: Doc, b: Doc, difs: list) -> list:
    """Diferencias dentro de un mismo timbre (en A y en B): si las partes son las mismas en otro
    orden, se autorresuelven; si no, se funden en una sola fila cuyo `detalle` compara las partes
    sin importar el orden."""
    ta = [(m.start(), m.end()) for m in RE_TIMBRE.finditer(a.texto)]
    tb = [(m.start(), m.end()) for m in RE_TIMBRE.finditer(b.texto)]
    if not ta or not tb:
        return difs
    por_timbre = {}
    for n, d in enumerate(difs):
        ka, dentro_a = _toca(a, d.a0, d.a1, ta)
        kb, dentro_b = _toca(b, d.b0, d.b1, tb)
        for k in ka:
            por_timbre.setdefault(k, []).append((n, dentro_a and dentro_b and len(kb) == 1, kb))
    fundir = {}
    for k, lista in por_timbre.items():
        kbs = {x for _, _, kb in lista for x in kb}
        if not all(ok for _, ok, _ in lista) or len(kbs) != 1:
            continue
        kb = kbs.pop()
        pa = partes_timbre(a.texto[ta[k][0]:ta[k][1]])
        pb = partes_timbre(b.texto[tb[kb][0]:tb[kb][1]])
        idx = [n for n, _, _ in lista]
        if [x for x, _ in pa] == [x for x, _ in pb]:
            for n in idx:
                if not difs[n].auto:
                    difs[n].auto = "orden de las partes del timbre (mismo contenido)"
        elif len(idx) > 1 and idx == list(range(idx[0], idx[-1] + 1)):
            def txt(ps):
                return " · ".join(t for _, t in ps)
            ka_, kb_ = [x for x, _ in pa], [x for x, _ in pb]
            solo_a = [p for p in pa if p[0] not in kb_]
            solo_b = [p for p in pb if p[0] not in ka_]
            fundir[idx[0]] = (idx[-1], f"timbre (partes sin importar el orden): solo en A: {txt(solo_a) or '∅'} ‖ "
                                       f"solo en B: {txt(solo_b) or '∅'}")
    if not fundir:
        return difs
    out, n = [], 0
    while n < len(difs):
        if n in fundir:
            fin, det = fundir[n]
            g = difs[n:fin + 1]
            d = Dif(0, g[0].pag, min(x.a0 for x in g), max(x.a1 for x in g), min(x.b0 for x in g),
                    max(x.b1 for x in g), "firma/timbre")
            d.auto, d.detalle = "", det
            out.append(d)
            n = fin + 1
        else:
            out.append(difs[n])
            n += 1
    return out


# --- capa: tablas y figuras como bolsa de palabras -----------------------------
RE_FIGURA = re.compile(r"\[FIGURA\b.*?\[/FIGURA\]", re.S)
RE_ROTULOS = re.compile(r"^R[óo]tulos literales:(.*)$", re.M)


def _hueco(doc: Doc, i0: int, i1: int) -> tuple:
    """Tramo de caracteres de los tokens i0..i1 o, si está vacío, el hueco entre los tokens vecinos."""
    if i1 > i0:
        return doc.toks[i0].ini, doc.toks[i1 - 1].fin
    ini = doc.toks[i0 - 1].fin if 0 < i0 <= len(doc.toks) else 0
    fin = doc.toks[i0].ini if i0 < len(doc.toks) else len(doc.texto)
    return ini, fin


def _pag_de(doc: Doc, pos: int) -> int:
    pag = doc.tramos[0][0] if doc.tramos else 1
    for p, i, _ in doc.tramos:
        if i <= pos:
            pag = p
    return pag


RE_NOTA_MARGEN = re.compile(r"^>[ \t]*\[Nota al margen:.*(?:\n>.*)*", re.M)


def _con_titulo(texto: str, ini: int) -> int:
    """Si la línea anterior a un bloque FIGURA (separada por líneas en blanco) es un título corto
    (no termina en punto ni dos puntos), el bloque empieza en ella."""
    antes = texto[:ini].rstrip()
    i = antes.rfind("\n") + 1
    linea = antes[i:].strip()
    if 0 < len(linea) <= 120 and not linea.endswith((".", ":", ";", ",")) and not linea.startswith(("<!--", "|", ">")):
        return i
    return ini


def bloques_capa(a: Doc) -> list:
    """Regiones de A que la capa lee en otro orden: cada tabla Markdown; por página, el tramo que va
    del primer al último bloque FIGURA (con el título que los precede); y cada nota al margen con
    el párrafo que la sigue. Lista de (ini, fin, tipo, palabras de los rótulos)."""
    out = [(i, f, "tabla", []) for i, f in tablas(a)]
    figs = {}
    for m in RE_FIGURA.finditer(a.texto):
        figs.setdefault(_pag_de(a, m.start()), []).append(m)
    for ms in figs.values():
        rot = []
        for m in ms:
            for r in RE_ROTULOS.finditer(m.group()):
                rot += contenido(t.t for t in tokenizar2(r.group(1), modo="capa").toks)
        out.append((_con_titulo(a.texto, ms[0].start()), ms[-1].end(), "figura", rot))
    for m in RE_NOTA_MARGEN.finditer(a.texto):
        sig = re.search(r"\S.*?(?=\n[ \t]*\n|\n<!--|\Z)", a.texto[m.end():], re.S)
        fin = m.end() + sig.end() if sig else m.end()
        out.append((m.start(), fin, "nota-margen", []))
    return sorted(out)


def agrupar_bloques_capa(a: Doc, b: Doc, difs: list) -> list:
    """Frente a la capa, funde en UNA fila las diferencias que caen en una misma tabla o en la zona
    de figuras de una página, y compara bolsas de palabras: si A (texto + rótulos de las figuras)
    y la capa tienen las mismas palabras, solo cambió el orden de lectura y se autorresuelve; si no,
    `detalle` dice qué palabras sobran o faltan. Nunca se autorresuelve una palabra distinta."""
    from collections import Counter
    regiones = bloques_capa(a)
    if not regiones or not difs:
        return difs
    toca = []
    for d in difs:
        h0, h1 = _hueco(a, d.a0, d.a1)
        toca.append({k for k, (ri, rf, _, _) in enumerate(regiones) if h0 <= rf and h1 >= ri})
    # grupos: rango contiguo de diferencias entre la primera y la última que tocan una región
    rangos = []
    for k in range(len(regiones)):
        idx = [n for n, t in enumerate(toca) if k in t]
        if idx:
            rangos.append([idx[0], idx[-1], {k}])
    rangos.sort()
    fundidos = []
    for r in rangos:
        if fundidos and r[0] <= fundidos[-1][1]:
            fundidos[-1][1] = max(fundidos[-1][1], r[1])
            fundidos[-1][2] |= r[2]
        else:
            fundidos.append(r)
    def balance(grupo, ks):
        a0, a1 = min(g.a0 for g in grupo), max(g.a1 for g in grupo)
        b0, b1 = min(g.b0 for g in grupo), max(g.b1 for g in grupo)
        ca = Counter(contenido(t.t for t in a.toks[a0:a1]))
        cb = Counter(contenido(t.t for t in b.toks[b0:b1]))
        rot = Counter(x for k in ks for x in regiones[k][3])
        return (a0, a1, b0, b1), ca - cb, cb - ca - rot  # texto de A que la capa no tiene, y viceversa

    # elementos: diferencias sueltas (ks=None) o grupos [diferencias, regiones]
    elems, n = [], 0
    for ini, fin, ks in fundidos:
        elems += [[[d], None] for d in difs[n:ini]]
        grupo = difs[ini:fin + 1]
        n = fin + 1
        if any(g.pag != grupo[0].pag for g in grupo):
            elems += [[[d], None] for d in grupo]  # no se funden diferencias de páginas distintas
        else:
            elems.append([grupo, ks])
    elems += [[[d], None] for d in difs[n:]]

    # un grupo que no cuadra absorbe hasta 3 diferencias pendientes vecinas de la misma página si con
    # ellas las bolsas cuadran (la capa intercala el texto del bloque en el párrafo de al lado)
    k = 0
    while k < len(elems):
        grupo, ks = elems[k]
        if ks is not None and (balance(grupo, ks)[1] or balance(grupo, ks)[2]):
            for paso in (1, -1):
                ext, j = list(grupo), k
                for _ in range(3):
                    j += paso
                    if not (0 <= j < len(elems)) or elems[j][1] is not None:
                        break
                    d = elems[j][0][0]
                    if d.auto or d.pag != grupo[0].pag:
                        break
                    ext = ext + [d] if paso == 1 else [d] + ext
                    _, sa_, sc_ = balance(ext, ks)
                    if not sa_ and not sc_:
                        lo, hi = sorted((k, j))
                        elems[lo:hi + 1] = [[ext, ks]]
                        k = lo
                        grupo = ext
                        break
                if grupo is ext:
                    break
        k += 1

    out = []
    for grupo, ks in elems:
        if ks is None:
            out += grupo
            continue
        (a0, a1, b0, b1), solo_a, solo_capa = balance(grupo, ks)
        tipos = {regiones[k][2] for k in ks}
        d = Dif(0, grupo[0].pag, a0, a1, b0, b1, next(t for t in ("tabla", "figura", "nota-margen") if t in tipos))
        d.auto, d.detalle = "", ""
        if not solo_a and not solo_capa:
            if len(grupo) == 1 and grupo[0].auto:
                d.auto, d.pista = grupo[0].auto, grupo[0].pista
            else:
                d.auto = ("mismas palabras que la capa en otro orden de lectura ("
                          + " y ".join(sorted(tipos)) + ")")
        else:
            def lista(c):
                return " ".join(sorted(c.elements()))[:200] or "∅"
            d.detalle = f"{', '.join(sorted(tipos))}: solo en A: {lista(solo_a)} ‖ solo en la capa: {lista(solo_capa)}"
        out.append(d)
    return out


def _fuera_tablas(doc: Doc, i0: int, i1: int) -> list:
    tabs = tablas(doc)
    return [t.t for t in doc.toks[i0:i1] if not any(ti <= t.ini < tf for ti, tf in tabs)]


def detalle_tabla(ia: list, ib: list, maximo: int = 8) -> str:
    sm = difflib.SequenceMatcher(None, ia, ib, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        fa = " / ".join(" ".join(x) for x in ia[i1:i2]) or "∅"
        fb = " / ".join(" ".join(x) for x in ib[j1:j2]) or "∅"
        out.append(f"A: {fa[:120]} ≠ B: {fb[:120]}")
    if not out:
        return "mismas celdas por filas, distinto orden por columnas" if ia == ib else ""
    extra = f" (+{len(out) - maximo} más)" if len(out) > maximo else ""
    return " ‖ ".join(out[:maximo]) + extra


# --- capa de texto -------------------------------------------------------------
LIGADURAS = str.maketrans({"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "­": ""})


def extraer_capa(pdf: Path, paginas: list, layout: bool = True) -> str:
    """Capa de texto de las páginas dadas, con marcas `<!-- pág. N -->` y guiones de corte unidos."""
    import subprocess
    partes = []
    for p in paginas:
        args = ["pdftotext", "-f", str(p), "-l", str(p)] + (["-layout"] if layout else []) + [str(pdf), "-"]
        t = subprocess.run(args, capture_output=True, text=True, errors="replace").stdout
        t = unicodedata.normalize("NFC", t.translate(LIGADURAS)).replace("\f", "")
        t = re.sub(r"(\w)-[ \t]*\n[ \t]*(?=[a-záéíóúñü])", r"\1", t)  # palabra cortada a fin de línea
        t = re.sub(r"[ \t]+", " ", t)
        partes.append(f"<!-- pág. {p} -->\n{t.strip()}\n")
    return "\n".join(partes)


RE_NUM_PAG = re.compile(r"^(?:\d{1,3}|-|página|pág|de|of|\.)$", re.I)


def auto_capa(a: Doc, b: Doc, i1, i2, j1, j2, alt: Doc | None) -> str:
    ta, tb = [t.t for t in a.toks[i1:i2]], [t.t for t in b.toks[j1:j2]]
    if not ta and tb and len(tb) <= 6 and all(RE_NUM_PAG.match(t) for t in tb):
        cerca = any(t.t.startswith("<pág") for t in b.toks[max(0, j1 - 4):j2 + 4])
        if cerca:
            return "número de página de la capa"
    if alt is not None and ta:
        k = 3
        seq = [t.t for t in a.toks[max(0, i1 - k):i2 + k] if not t.t.startswith("<pág")]
        pag = a.toks[i1].pag
        ref = [t.t for t in alt.toks if abs(t.pag - pag) <= 1]
        if len(seq) >= len(ta) + 2 and _contiene(ref, seq):
            return "A coincide con la capa leída en orden de lectura (sin -layout)"
    return ""


def _contiene(ref: list, seq: list) -> bool:
    n = len(seq)
    primero = seq[0]
    for k in range(len(ref) - n + 1):
        if ref[k] == primero and ref[k:k + n] == seq:
            return True
    return False


# --- tipos de página -----------------------------------------------------------
def rango_paginas(s: str) -> list:
    out = []
    for p in re.split(r"[,\s]+", (s or "").strip()):
        if not p:
            continue
        if "-" in p:
            x, y = p.split("-")
            out += list(range(int(x), int(y) + 1))
        else:
            out.append(int(p))
    return out


def leer_lote(ruta: Path = LOTE) -> list:
    if not ruta.exists():
        return []
    with ruta.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def tipos_paginas(cid: str, lote: Path = LOTE) -> dict:
    """{página: 'nativo'|'escaneado'} de las páginas a transcribir, según lote.tsv."""
    out = {}
    for f in leer_lote(lote):
        if f["id"] != cid:
            continue
        pags = rango_paginas(f["paginas_a_transcribir"])
        tipo = f["tipo"].strip()
        if tipo in ("nativo", "escaneado"):
            out.update({p: tipo for p in pags})
        else:  # mixto: nativo 3-17; escaneado 1-2
            for m in re.finditer(r"(nativo|escaneado)\s+([\d,\- ]+)", tipo):
                for p in rango_paginas(m.group(2)):
                    if p in pags:
                        out[p] = m.group(1)
    return out


def paginas_doc(texto: str) -> list:
    return sorted({int(m.group(1)) for m in RE_PAG_MARCA.finditer(texto)})


# --- comparación completa de una circular ---------------------------------------
@dataclass
class Comparacion:
    cid: str
    a: Doc | None = None          # A filtrada a páginas escaneadas (vs B)
    b: Doc | None = None
    ac: Doc | None = None         # A en modo capa (páginas nativas)
    capa: Doc | None = None
    difs_b: list = field(default_factory=list)
    difs_capa: list = field(default_factory=list)


def comparar2(cid: str, a_txt: str, b_txt: str | None, pags_capa: list, capa_txt: str | None = None,
              capa_alt_txt: str | None = None, unir: int = 2, ruta_a=None, ruta_b=None,
              ajustes_l00: bool = True) -> Comparacion:
    """pags_capa: páginas que se cotejan contra la capa de texto; el resto, contra B."""
    todas = paginas_doc(a_txt) or [1]
    pc = set(pags_capa) & set(todas) if pags_capa else set()
    pb = set(todas) - pc
    c = Comparacion(cid)
    if pb:
        if b_txt is None:
            raise SystemExit(f"{cid}: falta la pasada B (páginas escaneadas {sorted(pb)})")
        c.a = tokenizar2(a_txt, ruta_a, "ab", pb)
        c.b = tokenizar2(b_txt, ruta_b, "ab", pb)
        c.difs_b = diferencias2(c.a, c.b, "ab", unir, ajustes_l00=ajustes_l00)
    if pc:
        if capa_txt is None:
            raise SystemExit(f"{cid}: falta la capa de texto (páginas {sorted(pc)})")
        c.ac = tokenizar2(a_txt, ruta_a, "capa-a", pc)
        c.capa = tokenizar2(capa_txt, Path("capa"), "capa", pc)
        alt = tokenizar2(capa_alt_txt, Path("capa-alt"), "capa", pc) if capa_alt_txt else None
        c.difs_capa = diferencias2(c.ac, c.capa, "capa", unir, alt, ajustes_l00)
        for d in c.difs_capa:
            d.n += len(c.difs_b)
    return c


def filas2(c: Comparacion, ocr: Doc | None = None):
    for vs, a, b, difs in (("B", c.a, c.b, c.difs_b), ("capa", c.ac, c.capa, c.difs_capa)):
        mapa = MapaOCR(a, ocr) if (ocr is not None and vs == "B" and difs) else None
        for d in difs:
            antes, despues = contexto(a, d.a0, d.a1)
            yield {
                "id": c.cid, "n": str(d.n), "vs": vs, "pagina": str(d.pag),
                "linea_a": linea(a, d.a0, d.a1), "linea_b": linea(b, d.b0, d.b1),
                "pista": d.pista,
                "a": compactar(a.trozo(d.a0, d.a1)) or "∅",
                "b": compactar(b.trozo(d.b0, d.b1)) or "∅",
                "contexto": f"{antes} ‹…› {despues}", "detalle": d.detalle,
                "ocr": mapa.trozo(d.a0, d.a1) if mapa else "",
                "clase": "formato" if d.auto else "", "final": "A" if d.auto else "",
                "tipo_error": "", "nota": f"auto: {d.auto}" if d.auto else "",
            }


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
    pa = [t.t.lstrip("~") for t in a.toks if re.match(r"~?\w", t.t)]
    pb = [t.t.lstrip("~") for t in b.toks if re.match(r"~?\w", t.t)]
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
    """(v1) Quita saltos y marcas markdown y unifica º/°."""
    doc = tokenizar(doc.texto.replace("º", "°"), doc.ruta, saltar_cabecera_ocr=True)
    doc.toks = [t for t in doc.toks if not es_marca(t.t) or t.t.startswith("<pág")]
    return doc


def comparar(cid: str, ra: Path, rb: Path, rocr: Path | None, unir: int, contenido: bool = False):
    """(v1) Comparación del piloto."""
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
    """(v1)"""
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


def escribir_tsv(ruta: Path, filas_: list, columnas: list | None = None):
    filas_ = list(filas_)
    if columnas is None:
        columnas = TSV_COLUMNAS if (not filas_ or "vs" in filas_[0]) else TSV_COLUMNAS_V1
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, columnas, delimiter="\t", lineterminator="\n",
                           quoting=csv.QUOTE_MINIMAL, extrasaction="ignore")
        w.writeheader()
        for fl in filas_:
            w.writerow(fl)


def leer_tsv(ruta: Path) -> list:
    with ruta.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def informe(cid: str, a: Doc, b: Doc, difs: list, coinc: float, out=sys.stdout, pistas=None):
    """(v1)"""
    print(f"# {cid}: {len(difs)} diferencias · coincidencia por palabras {coinc:.1%}", file=out)
    print(f"A = {a.ruta}\nB = {b.ruta}\n", file=out)
    for fl in filas(cid, a, b, difs):
        if pistas and fl["pista"] not in pistas:
            continue
        imprimir_fila(fl, out)


def imprimir_fila(fl: dict, out=sys.stdout):
    vs = fl.get("vs", "B")
    print(f"[{fl['n']}] pág. {fl['pagina']} · A l.{fl['linea_a']} · {vs} l.{fl['linea_b']} · {fl['pista']}", file=out)
    print(f"    A: {fl['a']}", file=out)
    print(f"    {vs}: {fl['b']}", file=out)
    print(f"    contexto: {fl['contexto']}", file=out)
    if fl.get("detalle"):
        print(f"    detalle: {fl['detalle']}", file=out)
    if fl.get("ocr"):
        print(f"    OCR (pista, no fuente): {fl['ocr']}", file=out)
    print(file=out)


# ---------------------------------------------------------------------------
# Entradas de una circular (v2)
# ---------------------------------------------------------------------------
def preparar_capa(cid: str, pags: list, dir_capa: Path = DIR_CAPA, pdf: Path | None = None) -> tuple:
    """Devuelve (capa -layout, capa en orden de lectura); las guarda en dir_capa/<ID>.txt y .lectura.txt."""
    pdf = pdf or DIR_PDF / f"{cid}.pdf"
    if not pdf.exists():
        raise SystemExit(f"{cid}: no existe {pdf}")
    dir_capa.mkdir(parents=True, exist_ok=True)
    capa = extraer_capa(pdf, pags, True)
    alt = extraer_capa(pdf, pags, False)
    (dir_capa / f"{cid}.txt").write_text(capa, encoding="utf-8")
    (dir_capa / f"{cid}.lectura.txt").write_text(alt, encoding="utf-8")
    return capa, alt


def paginas_capa(cid: str, a_txt: str, forzar: str | None = None, lote: Path = LOTE) -> list:
    if forzar is not None:
        return rango_paginas(forzar) if forzar not in ("todas", "all") else paginas_doc(a_txt)
    tipos = tipos_paginas(cid, lote)
    return sorted(p for p, t in tipos.items() if t == "nativo")


def comparar_id(cid: str, dir_a: Path = DIR_A, dir_b: Path = DIR_B, capa: str | None = None,
                unir: int = 2, dir_capa: Path = DIR_CAPA, lote: Path = LOTE) -> Comparacion:
    ra, rb = dir_a / f"{cid}.md", dir_b / f"{cid}.md"
    a_txt = ra.read_text(encoding="utf-8")
    b_txt = rb.read_text(encoding="utf-8") if rb.exists() else None
    pc = paginas_capa(cid, a_txt, capa, lote)
    pc = [p for p in pc if p in set(paginas_doc(a_txt))]
    capa_txt = alt = None
    if pc:
        capa_txt, alt = preparar_capa(cid, pc, dir_capa)
    return comparar2(cid, a_txt, b_txt, pc, capa_txt, alt, unir, ra, rb)


def resumen_linea(c: Comparacion) -> str:
    difs = c.difs_b + c.difs_capa
    auto = sum(1 for d in difs if d.auto)
    cuenta = {}
    for d in difs:
        if not d.auto:
            cuenta[d.pista] = cuenta.get(d.pista, 0) + 1
    aviso = ""
    if c.a is not None and c.b is not None:
        pa, pb = sorted({t.pag for t in c.a.toks}), sorted({t.pag for t in c.b.toks})
        if pa != pb:
            aviso = f" ¡páginas A={pa} B={pb}!"
    det = ", ".join(f"{k} {v}" for k, v in sorted(cuenta.items(), key=lambda x: -x[1]))
    partes = []
    if c.a is not None:
        partes.append(f"vs B {len(c.difs_b)}")
    if c.ac is not None:
        partes.append(f"vs capa {len(c.difs_capa)}")
    return (f"{c.cid}: {len(difs)} dif. ({' + '.join(partes)}) · {auto} autorresueltas · "
            f"{len(difs) - auto} pendientes{aviso}{' · ' + det if det else ''}")


def ids_lote(lote_id: str, lote: Path = LOTE) -> list:
    vistos = []
    for f in leer_lote(lote):
        if f["lote"] == lote_id and f["id"] not in vistos:
            vistos.append(f["id"])
    return vistos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*", help="IDs (p. ej. DDU-109 DDU-ESP-03-08)")
    ap.add_argument("--lote", nargs="?", const="*", help="ID de lote (L07) o, sin valor, todo lo que esté en A")
    ap.add_argument("--a", type=Path, help="archivo A (si no se da ID)")
    ap.add_argument("--b", type=Path, help="archivo B (si no se da ID)")
    ap.add_argument("--capa-texto", type=Path, help="capa de texto ya extraída (con --a)")
    ap.add_argument("--capa", help="páginas a cotejar con la capa (p. ej. 3-17, o 'todas'); "
                                   "por defecto las nativas según lote.tsv")
    ap.add_argument("--ocr", type=Path, help="(v1) archivo OCR")
    ap.add_argument("--dir-a", type=Path, default=DIR_A)
    ap.add_argument("--dir-b", type=Path, default=DIR_B)
    ap.add_argument("--dir-ocr", type=Path, default=DIR_OCR)
    ap.add_argument("--unir", type=int, default=2, help="funde diferencias separadas por <= N tokens (defecto 2)")
    ap.add_argument("--tsv", type=Path, help="escribe el TSV (una circular)")
    ap.add_argument("--tsv-dir", type=Path, help="escribe <dir>/<ID>.diferencias.tsv por circular")
    ap.add_argument("--no-pisar", action="store_true", help="no sobrescribe TSV existentes (ya resueltos)")
    ap.add_argument("--resumen", action="store_true", help="solo una línea por circular")
    ap.add_argument("--todas", action="store_true", help="muestra también las autorresueltas")
    ap.add_argument("--pista", action="append", help="muestra solo estas pistas (repetible)")
    ap.add_argument("--v1", action="store_true", help="algoritmo del piloto (sin autorresolución)")
    ap.add_argument("--solo-contenido", action="store_true", help="(v1) ignora saltos y marcas")
    a = ap.parse_args(argv)

    trabajos = []
    if a.a:
        trabajos.append((a.a.stem, a.a, a.b, a.ocr))
    else:
        ids = list(a.ids)
        if a.lote == "*":
            ids += sorted(p.stem for p in a.dir_a.glob("*.md"))
        elif a.lote:
            ids += ids_lote(a.lote)
        if not ids:
            ap.error("indica IDs, --lote o --a")
        for cid in ids:
            trabajos.append((cid, a.dir_a / f"{cid}.md", a.dir_b / f"{cid}.md", buscar_ocr(cid, a.dir_ocr)))

    total = pend = 0
    for cid, ra, rb, rocr in trabajos:
        if not ra.exists():
            print(f"{cid}: falta A ({ra})", file=sys.stderr)
            continue
        destino = a.tsv if a.tsv else (a.tsv_dir / f"{cid}.diferencias.tsv" if a.tsv_dir else None)
        if a.v1:
            if not rb or not rb.exists():
                print(f"{cid}: falta B", file=sys.stderr)
                continue
            da, db, difs = comparar(cid, ra, rb, rocr, a.unir, a.solo_contenido)
            if destino and not (a.no_pisar and destino.exists()):
                escribir_tsv(destino, filas(cid, da, db, difs), TSV_COLUMNAS_V1)
            total += len(difs)
            if a.resumen:
                print(f"{cid}: {len(difs)} dif. · coincidencia {coincidencia_palabras(da, db):.1%}")
            else:
                informe(cid, da, db, difs, coincidencia_palabras(da, db),
                        pistas=set(a.pista) if a.pista else None)
            continue
        if a.a:
            a_txt = ra.read_text(encoding="utf-8")
            b_txt = rb.read_text(encoding="utf-8") if rb and rb.exists() else None
            capa_txt = a.capa_texto.read_text(encoding="utf-8") if a.capa_texto else None
            pc = rango_paginas(a.capa) if a.capa and a.capa != "todas" else (
                paginas_doc(a_txt) if a.capa == "todas" or (capa_txt and not b_txt) else [])
            c = comparar2(cid, a_txt, b_txt, pc, capa_txt, None, a.unir, ra, rb)
        else:
            c = comparar_id(cid, a.dir_a, a.dir_b, a.capa, a.unir)
        ocr = tokenizar(rocr.read_text(encoding="utf-8"), rocr, saltar_cabecera_ocr=True) \
            if rocr and rocr.exists() and c.a is not None else None
        fl = list(filas2(c, ocr))
        if destino and not (a.no_pisar and destino.exists()):
            escribir_tsv(destino, fl)
        total += len(fl)
        pend += sum(1 for f in fl if not f["clase"])
        print(resumen_linea(c))
        if not a.resumen:
            print()
            for f in fl:
                if (f["clase"] and not a.todas) or (a.pista and f["pista"] not in a.pista):
                    continue
                imprimir_fila(f)
    if len(trabajos) > 1:
        print(f"TOTAL: {total} diferencias, {pend} pendientes")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # salida cortada con head/less
        sys.stderr.close()
