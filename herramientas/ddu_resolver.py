#!/usr/bin/env python3
"""Anota decisiones en el TSV de diferencias de una circular (ver ddu_comparar.py).

  # resolver una o varias filas (n puede ser lista o rango: 3,5,7-9)
  python3 herramientas/ddu_resolver.py poner DDU-109 4-6 formato A
  python3 herramientas/ddu_resolver.py poner DDU-109 12 contenido-B-correcto B --tipo número --nota "cota 3,5"
  python3 herramientas/ddu_resolver.py poner DDU-109 20 ambos-errados "=texto correcto" --tipo palabra
  # error que A y B cometieron igual (revisión extra): reemplazo exacto dentro de la página
  python3 herramientas/ddu_resolver.py extra DDU-109 3 "texto común errado" "texto correcto" --tipo número --nota "…"
  # ver qué falta
  python3 herramientas/ddu_resolver.py estado DDU-109

En `extra`, la clase es `ambos-errados` por defecto; ⏎ o \\n representan saltos de línea.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ddu_comparar import CLASES, RAIZ, TSV_COLUMNAS, escribir_tsv, leer_tsv  # noqa: E402

DIR_FINAL = RAIZ / "_trabajo/ddu/final"


def rango(s: str) -> list:
    out = []
    for p in s.split(","):
        if "-" in p:
            a, b = p.split("-")
            out += [str(i) for i in range(int(a), int(b) + 1)]
        else:
            out.append(p.strip())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("poner")
    p.add_argument("id")
    p.add_argument("filas")
    p.add_argument("clase", choices=CLASES)
    p.add_argument("final", help="A | B | =texto")
    p.add_argument("--tipo", default="")
    p.add_argument("--nota", default="")
    e = sub.add_parser("extra")
    e.add_argument("id")
    e.add_argument("pagina")
    e.add_argument("errado")
    e.add_argument("correcto")
    e.add_argument("--clase", default="ambos-errados", choices=CLASES)
    e.add_argument("--tipo", default="")
    e.add_argument("--nota", default="")
    s = sub.add_parser("estado")
    s.add_argument("id")
    a = ap.parse_args(argv)

    ruta = DIR_FINAL / f"{a.id}.diferencias.tsv"
    filas = leer_tsv(ruta)
    for f in filas:
        for c in TSV_COLUMNAS:
            f.setdefault(c, "")
    if a.cmd == "estado":
        pend = [f["n"] for f in filas if not f["clase"]]
        print(f"{a.id}: {len(filas)} filas, {len(pend)} pendientes: {','.join(pend)}")
        return
    if a.cmd == "poner":
        if not (a.final in ("A", "B") or a.final.startswith("=")):
            ap.error("final debe ser A, B o =texto")
        objetivo = set(rango(a.filas))
        hechos = 0
        for f in filas:
            if f["n"] in objetivo:
                f["clase"], f["final"] = a.clase, a.final
                if a.tipo or not f["tipo_error"]:
                    f["tipo_error"] = a.tipo
                if a.nota or not f["nota"]:
                    f["nota"] = a.nota
                hechos += 1
        if hechos != len(objetivo):
            ap.error(f"filas inexistentes: {objetivo - {f['n'] for f in filas}}")
    else:
        n = 1 + sum(1 for f in filas if f["n"].startswith("R"))
        filas.append({"id": a.id, "n": f"R{n}", "pagina": a.pagina, "linea_a": "", "linea_b": "",
                      "pista": "revisión-extra", "a": a.errado, "b": a.errado, "contexto": "", "ocr": "",
                      "clase": a.clase, "final": "=" + a.correcto, "tipo_error": a.tipo, "nota": a.nota})
    escribir_tsv(ruta, filas)


if __name__ == "__main__":
    main()
