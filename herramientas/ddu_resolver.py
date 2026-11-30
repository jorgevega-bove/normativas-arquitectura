#!/usr/bin/env python3
"""Anota decisiones en el TSV de diferencias de una circular (ver ddu_comparar.py).

  # resolver una o varias filas (n puede ser lista o rango: 3,5,7-9)
  python3 herramientas/ddu_resolver.py poner DDU-109 4-6 formato A
  python3 herramientas/ddu_resolver.py poner DDU-109 12 contenido-B-correcto B --tipo número --nota "cota 3,5"
  python3 herramientas/ddu_resolver.py poner DDU-109 20 ambos-errados "=texto correcto" --tipo palabra
  # error que A y B cometieron igual (revisión extra): reemplazo exacto dentro de la página
  python3 herramientas/ddu_resolver.py extra DDU-109 3 "texto común errado" "texto correcto" --tipo número --nota "…"
  # ver qué falta (una circular o un lote) y leer las filas pendientes
  python3 herramientas/ddu_resolver.py estado DDU-109
  python3 herramientas/ddu_resolver.py estado --lote L07
  python3 herramientas/ddu_resolver.py ver DDU-109 [--todas]

En `extra`, la clase es `ambos-errados` por defecto; ⏎ o \\n representan saltos de línea. La página es
la del original (la que se ve en la imagen), aunque en A el párrafo haya quedado bajo la marca de
la página vecina: si el texto no está en esa página, ddu_aplicar.py lo busca en el párrafo que
cruza de página y conserva la marca `<!-- pág. N -->` que quede dentro del tramo.
En filas con vs=capa, `B` = lo que dice la capa de texto del PDF.
Las filas autorresueltas por ddu_comparar.py (nota "auto: …") se pueden corregir con `poner`.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ddu_aplicar import _tramo_pagina, ubicar_extra  # noqa: E402
from ddu_comparar import (CLASES, DIR_A, RAIZ, TSV_COLUMNAS, TSV_COLUMNAS_V1, escribir_tsv,  # noqa: E402
                          ids_lote, imprimir_fila, leer_tsv)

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
    s.add_argument("id", nargs="?")
    s.add_argument("--lote")
    v = sub.add_parser("ver")
    v.add_argument("id")
    v.add_argument("--todas", action="store_true", help="incluye las ya resueltas")
    a = ap.parse_args(argv)

    if a.cmd == "estado":
        ids = ([a.id] if a.id else []) + (ids_lote(a.lote) if a.lote else [])
        for cid in ids:
            ruta = DIR_FINAL / f"{cid}.diferencias.tsv"
            if not ruta.exists():
                print(f"{cid}: sin TSV (falta correr ddu_comparar.py)")
                continue
            filas = leer_tsv(ruta)
            pend = [f["n"] for f in filas if not f["clase"]]
            auto = sum(1 for f in filas if f.get("nota", "").startswith("auto:"))
            print(f"{cid}: {len(filas)} filas ({auto} autorresueltas), {len(pend)} pendientes"
                  f"{': ' + ','.join(pend) if pend else ''}")
        return
    ruta = DIR_FINAL / f"{a.id}.diferencias.tsv"
    filas = leer_tsv(ruta)
    columnas = TSV_COLUMNAS if (not filas or "vs" in filas[0]) else TSV_COLUMNAS_V1
    for f in filas:
        for c in columnas:
            f.setdefault(c, "")
    if a.cmd == "ver":
        for f in filas:
            if a.todas or not f["clase"]:
                imprimir_fila(f)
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
        # comprobación temprana contra A (el texto definitivo se arma con ddu_aplicar.py)
        ra = DIR_A / f"{a.id}.md"
        if ra.exists():
            a_txt = ra.read_text(encoding="utf-8")
            viejo = a.errado.replace("\\n", "\n").replace("⏎", "\n")
            try:
                i0, _, cortes = ubicar_extra(a_txt, int(a.pagina), viejo)
                tramo = _tramo_pagina(a_txt, int(a.pagina))
                if cortes:
                    print(f"nota: en A el texto cruza la marca de pág. {', '.join(str(p) for _, p in cortes)}; "
                          "ddu_aplicar.py la conserva")
                elif not tramo[0] <= i0 < tramo[1]:
                    print(f"nota: en A el texto está en el párrafo que cruza a la pág. {a.pagina}; se aplicará ahí")
            except ValueError as e:
                print(f"aviso: en A {e}; si el texto viene de B o de la capa, se comprobará al aplicar",
                      file=sys.stderr)
        n = 1 + sum(1 for f in filas if f["n"].startswith("R"))
        filas.append({"id": a.id, "n": f"R{n}", "vs": "", "detalle": "", "pagina": a.pagina, "linea_a": "", "linea_b": "",
                      "pista": "revisión-extra", "a": a.errado, "b": a.errado, "contexto": "", "ocr": "",
                      "clase": a.clase, "final": "=" + a.correcto, "tipo_error": a.tipo, "nota": a.nota})
    escribir_tsv(ruta, filas, columnas)


if __name__ == "__main__":
    main()
