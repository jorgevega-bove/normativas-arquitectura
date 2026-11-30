#!/usr/bin/env python3
"""Arma el texto final de una circular a partir de A, B y el TSV de diferencias resuelto.

Toma A como base y, para cada fila del TSV (numerada como la produjo ddu_comparar.py):
  final = A          -> deja lo de A
  final = B          -> pone lo de B
  final = =texto     -> pone el texto literal (\\n = salto de línea)
Filas de revisión extra (n empieza con "R"): zonas donde A y B coincidían pero ambas estaban
mal. Se aplican después, como reemplazo exacto: el texto de la columna `a` (⏎ o \\n = salto)
debe aparecer UNA sola vez en la página `pagina` del texto ya fusionado y se reemplaza por
`final` (sin el "=" inicial).

Antes de aplicar, recalcula las diferencias y comprueba que el TSV corresponde a las A/B
actuales (mismas filas, mismo texto); si no, aborta.

Uso:
  python3 herramientas/ddu_aplicar.py DDU-109 [--salida _trabajo/ddu/final/DDU-109.md]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ddu_comparar import (CLASES, DIR_A, DIR_B, RAIZ, compactar, diferencias,  # noqa: E402
                          leer_tsv, tokenizar)

DIR_FINAL = RAIZ / "_trabajo/ddu/final"
RE_PAG = re.compile(r"<!--\s*pág\.\s*(\d+)\s*-->")


def literal(v: str) -> str:
    return v[1:].replace("\\n", "\n").replace("⏎", "\n")


def fusionar(a_txt: str, b_txt: str, filas: list, unir: int = 2) -> tuple:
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
        if f["clase"] not in CLASES:
            problemas.append(f"fila {f['n']}: clase '{f['clase']}' no válida")
        if not (f["final"] in ("A", "B") or f["final"].startswith("=")):
            problemas.append(f"fila {f['n']}: final '{f['final']}' no válido (A, B o =texto)")
    if problemas:
        raise SystemExit("TSV inconsistente:\n  " + "\n  ".join(problemas))

    def ini(doc, i):
        return doc.toks[i].ini if i < len(doc.toks) else len(doc.texto)

    def fin_prev(doc, i):  # fin del token anterior (inicio del hueco que precede al token i)
        return doc.toks[i - 1].fin if i > 0 else 0

    partes, pos = [], 0
    for f, d in zip(normales, difs):
        if f["final"] == "A":
            continue
        if f["final"] == "B":
            # se toma TODO lo que hay entre los tokens iguales vecinos, espacios incluidos,
            # para que el espaciado de B acompañe a su texto (p. ej. "EJE_DESLINDE" -> "EJE DESLINDE")
            a0, a1 = fin_prev(a, d.a0), ini(a, d.a1)
            nuevo = b.texto[fin_prev(b, d.b0):ini(b, d.b1)]
        elif d.a1 > d.a0:  # literal que reemplaza texto de A: se conservan los espacios de A
            a0, a1 = a.toks[d.a0].ini, a.toks[d.a1 - 1].fin
            nuevo = literal(f["final"])
        else:  # literal insertado: lleva delante el espacio que B tenía delante
            a0 = a1 = fin_prev(a, d.a0)
            lead = b.texto[fin_prev(b, d.b0):b.toks[d.b0].ini] if d.b1 > d.b0 else " "
            nuevo = lead + literal(f["final"])
        partes.append(a.texto[pos:a0])
        partes.append(nuevo)
        pos = a1
    partes.append(a.texto[pos:])
    texto = "".join(partes)

    # revisión extra: reemplazos exactos acotados a la página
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
    return texto, len(normales), len(filas) - len(normales)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--tsv", type=Path)
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--dir-a", type=Path, default=DIR_A)
    ap.add_argument("--dir-b", type=Path, default=DIR_B)
    ap.add_argument("--unir", type=int, default=2)
    a = ap.parse_args(argv)
    tsv = a.tsv or DIR_FINAL / f"{a.id}.diferencias.tsv"
    salida = a.salida or DIR_FINAL / f"{a.id}.md"
    texto, n, r = fusionar((a.dir_a / f"{a.id}.md").read_text(encoding="utf-8"),
                           (a.dir_b / f"{a.id}.md").read_text(encoding="utf-8"), leer_tsv(tsv), a.unir)
    salida.write_text(texto, encoding="utf-8")
    print(f"{a.id}: {n} diferencias + {r} correcciones de revisión extra -> {salida}")


if __name__ == "__main__":
    main()
