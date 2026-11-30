#!/usr/bin/env python3
"""Arma el texto final de una circular a partir de A, su segunda fuente (B y/o capa de texto) y el
TSV de diferencias resuelto (ver ddu_comparar.py).

Toma A como base y, para cada fila del TSV (numerada como la produjo ddu_comparar.py):
  final = A          -> deja lo de A
  final = B          -> pone lo de B (o, en filas vs=capa, lo que dice la capa de texto)
  final = =texto     -> pone el texto literal (\\n o ⏎ = salto de línea)
Filas de revisión extra (n empieza con "R"): errores que A y la segunda fuente comparten. Se
aplican al final como reemplazo exacto: el texto de la columna `a` debe aparecer UNA sola vez en
la página `pagina` del texto ya fusionado y se reemplaza por `final` (sin el "=" inicial).

Antes de aplicar recalcula las diferencias y comprueba que el TSV corresponde a los archivos
actuales (mismas filas, mismo texto); si no, aborta. Detecta solo si el TSV es del algoritmo v1
(piloto) o v2. Si queda alguna fila sin resolver, aborta.

Uso:
  python3 herramientas/ddu_aplicar.py DDU-109 [--salida _trabajo/ddu/final/DDU-109.md]
  python3 herramientas/ddu_aplicar.py --lote L07
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ddu_comparar import (CLASES, DIR_A, DIR_B, DIR_CAPA, LOTE, RAIZ, RE_OMITIR_CAPA,  # noqa: E402
                          compactar, comparar2, diferencias, hueco_fin, hueco_ini, ids_lote,
                          leer_tsv, paginas_capa, paginas_doc, tokenizar)

DIR_FINAL = RAIZ / "_trabajo/ddu/final"
RE_PAG = re.compile(r"<!--\s*pág\.\s*(\d+)\s*-->")


def literal(v: str) -> str:
    return v[1:].replace("\\n", "\n").replace("⏎", "\n")


def validar_fila(f: dict, problemas: list):
    if f["clase"] not in CLASES:
        problemas.append(f"fila {f['n']}: clase '{f['clase']}' no válida o sin resolver")
    if not (f["final"] in ("A", "B") or f["final"].startswith("=")):
        problemas.append(f"fila {f['n']}: final '{f['final']}' no válido (A, B o =texto)")


# ---------------------------------------------------------------------------
# v1 (piloto): se conserva tal cual para reproducir los TSV ya resueltos
# ---------------------------------------------------------------------------
def fusionar_v1(a_txt: str, b_txt: str, filas: list, unir: int = 2, solo_verificar=False):
    a = tokenizar(a_txt)
    b = tokenizar(b_txt)
    difs = diferencias(a, b, unir)
    normales = [f for f in filas if not f["n"].startswith("R")]
    problemas = []
    if len(normales) != len(difs):
        problemas.append(f"el TSV tiene {len(normales)} filas y hay {len(difs)} diferencias")
    for f, d in zip(normales, difs):
        ta = compactar(a.trozo(d.a0, d.a1)) or "∅"
        tb = compactar(b.trozo(d.b0, d.b1)) or "∅"
        if f["n"] != str(d.n) or f["a"] != ta or f["b"] != tb:
            problemas.append(f"fila {f['n']}: no coincide con la diferencia {d.n} actual")
    if problemas or solo_verificar:
        return None, problemas
    for f in normales:
        validar_fila(f, problemas)
    if problemas:
        raise SystemExit("TSV inconsistente:\n  " + "\n  ".join(problemas))

    def ini(doc, i):
        return doc.toks[i].ini if i < len(doc.toks) else len(doc.texto)

    def fin_prev(doc, i):
        return doc.toks[i - 1].fin if i > 0 else 0

    partes, pos = [], 0
    for f, d in zip(normales, difs):
        if f["final"] == "A":
            continue
        if f["final"] == "B":
            a0, a1 = fin_prev(a, d.a0), ini(a, d.a1)
            nuevo = b.texto[fin_prev(b, d.b0):ini(b, d.b1)]
        elif d.a1 > d.a0:
            a0, a1 = a.toks[d.a0].ini, a.toks[d.a1 - 1].fin
            nuevo = literal(f["final"])
        else:
            a0 = a1 = fin_prev(a, d.a0)
            lead = b.texto[fin_prev(b, d.b0):b.toks[d.b0].ini] if d.b1 > d.b0 else " "
            nuevo = lead + literal(f["final"])
        partes.append(a.texto[pos:a0])
        partes.append(nuevo)
        pos = a1
    partes.append(a.texto[pos:])
    return "".join(partes), []


# ---------------------------------------------------------------------------
# v2
# ---------------------------------------------------------------------------
def reemplazos_v2(c, filas: list) -> tuple:
    """Lista de (ini, fin, texto nuevo) sobre el texto de A, y lista de problemas."""
    normales = [f for f in filas if not f["n"].startswith("R")]
    pares = [("B", c.a, c.b, d) for d in c.difs_b] + [("capa", c.ac, c.capa, d) for d in c.difs_capa]
    problemas = []
    if len(normales) != len(pares):
        problemas.append(f"el TSV tiene {len(normales)} filas y hay {len(pares)} diferencias")
    for f, (vs, a, b, d) in zip(normales, pares):
        ta = compactar(a.trozo(d.a0, d.a1)) or "∅"
        tb = compactar(b.trozo(d.b0, d.b1)) or "∅"
        if f["n"] != str(d.n) or f.get("vs", "B") != vs or f["a"] != ta or f["b"] != tb:
            problemas.append(f"fila {f['n']}: no coincide con la diferencia {d.n} actual")
    if problemas:
        return None, problemas
    for f in normales:
        validar_fila(f, problemas)
    if problemas:
        return None, problemas
    out = []
    for f, (vs, a, b, d) in zip(normales, pares):
        if f["final"] == "A":
            continue
        if vs == "B" and f["final"] == "B":
            # todo lo que hay entre los tokens iguales vecinos, espacios incluidos
            nuevo = b.texto[hueco_ini(b, d.b0):hueco_fin(b, d.b1)]
            out.append((hueco_ini(a, d.a0), hueco_fin(a, d.a1), nuevo))
            continue
        if f["final"] == "B":  # vs capa: palabras de la capa separadas por un espacio
            nuevo = " ".join(t.t for t in b.toks[d.b0:d.b1])
        else:
            nuevo = literal(f["final"])
        if d.a1 > d.a0:
            i0, i1 = a.toks[d.a0].ini, a.toks[d.a1 - 1].fin
            if vs == "capa" and any(i0 <= m.start() < i1 for m in RE_OMITIR_CAPA.finditer(a.texto)):
                problemas.append(f"fila {f['n']}: el tramo de A incluye anotaciones que la capa no tiene "
                                 "([firma], FIGURA, comentarios…); usa final=A y una corrección `extra`")
                continue
            out.append((i0, i1, nuevo))
        else:
            pos = hueco_ini(a, d.a0)
            if vs == "B" and d.b1 > d.b0:
                lead = b.texto[hueco_ini(b, d.b0):b.toks[d.b0].ini]
            else:
                lead = " "
            out.append((pos, pos, lead + nuevo))
    return out, problemas


def aplicar_reemplazos(texto: str, reemp: list) -> str:
    reemp = sorted(reemp)
    for (x0, x1, _), (y0, _, _) in zip(reemp, reemp[1:]):
        if y0 < x1:
            raise SystemExit(f"reemplazos superpuestos en {x0}-{x1} y {y0}")
    partes, pos = [], 0
    for i0, i1, nuevo in reemp:
        partes.append(texto[pos:i0])
        partes.append(nuevo)
        pos = i1
    partes.append(texto[pos:])
    return "".join(partes)


def aplicar_extra(texto: str, filas: list) -> str:
    for f in filas:
        if not f["n"].startswith("R"):
            continue
        if not f["final"].startswith("="):
            raise SystemExit(f"fila {f['n']}: en filas R, final debe ser =texto")
        viejo = f["a"].replace("\\n", "\n").replace("⏎", "\n")
        nuevo = literal(f["final"])
        marcas = list(RE_PAG.finditer(texto))
        pag = int(f["pagina"])
        m = next((m for m in marcas if int(m.group(1)) == pag), None)
        if m is None:
            raise SystemExit(f"fila {f['n']}: no existe la página {pag}")
        sig = next((x for x in marcas if x.start() > m.start()), None)
        ini_p, fin_p = m.end(), (sig.start() if sig else len(texto))
        trozo = texto[ini_p:fin_p]
        veces = trozo.count(viejo)
        if veces != 1:
            raise SystemExit(f"fila {f['n']}: '{viejo[:60]}' aparece {veces} veces en la pág. {pag}")
        texto = texto[:ini_p] + trozo.replace(viejo, nuevo) + texto[fin_p:]
    return texto


def fusionar(cid: str, a_txt: str, b_txt: str | None, filas: list, pags_capa: list,
             capa_txt: str | None = None, capa_alt: str | None = None, unir: int = 2) -> tuple:
    """Devuelve (texto final, algoritmo usado, n.º filas normales, n.º filas R)."""
    n_norm = sum(1 for f in filas if not f["n"].startswith("R"))
    n_r = len(filas) - n_norm
    es_v1 = filas and "vs" not in filas[0]
    if not es_v1:
        c = comparar2(cid, a_txt, b_txt, pags_capa, capa_txt, capa_alt, unir)
        reemp, problemas = reemplazos_v2(c, filas)
        if not problemas:
            return aplicar_extra(aplicar_reemplazos(c.a.texto if c.a else c.ac.texto, reemp), filas), "v2", n_norm, n_r
        raise SystemExit("TSV inconsistente con A/B/capa actuales:\n  " + "\n  ".join(problemas[:20]))
    texto, problemas = fusionar_v1(a_txt, b_txt, filas, unir)
    if problemas:
        raise SystemExit("TSV (v1) inconsistente:\n  " + "\n  ".join(problemas[:20]))
    return aplicar_extra(texto, filas), "v1", n_norm, n_r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--lote", help="todas las circulares del lote (p. ej. L07)")
    ap.add_argument("--tsv", type=Path)
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--dir-a", type=Path, default=DIR_A)
    ap.add_argument("--dir-b", type=Path, default=DIR_B)
    ap.add_argument("--dir-final", type=Path, default=DIR_FINAL)
    ap.add_argument("--capa", help="páginas cotejadas con la capa (como en ddu_comparar.py)")
    ap.add_argument("--unir", type=int, default=2)
    a = ap.parse_args(argv)
    ids = list(a.ids) + (ids_lote(a.lote) if a.lote else [])
    if not ids:
        ap.error("indica IDs o --lote")
    for cid in ids:
        tsv = a.tsv or a.dir_final / f"{cid}.diferencias.tsv"
        salida = a.salida or a.dir_final / f"{cid}.md"
        a_txt = (a.dir_a / f"{cid}.md").read_text(encoding="utf-8")
        rb = a.dir_b / f"{cid}.md"
        b_txt = rb.read_text(encoding="utf-8") if rb.exists() else None
        filas = leer_tsv(tsv)
        pc = [p for p in paginas_capa(cid, a_txt, a.capa, LOTE) if p in set(paginas_doc(a_txt))]
        capa_txt = capa_alt = None
        if pc:
            capa_txt = (DIR_CAPA / f"{cid}.txt").read_text(encoding="utf-8")
            capa_alt = (DIR_CAPA / f"{cid}.lectura.txt").read_text(encoding="utf-8")
        texto, alg, n, r = fusionar(cid, a_txt, b_txt, filas, pc, capa_txt, capa_alt, a.unir)
        salida.write_text(texto, encoding="utf-8")
        print(f"{cid}: {n} diferencias + {r} correcciones de revisión extra ({alg}) -> {salida}")


if __name__ == "__main__":
    main()
