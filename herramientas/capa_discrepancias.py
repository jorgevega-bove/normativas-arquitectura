#!/usr/bin/env python3
"""Capa de discrepancias entre nodos literales.

Fuente de verdad: datos/discrepancias.tsv
  id_a<TAB>id_b<TAB>descripción breve<TAB>cuál prevalece y por qué, si es claro
Los nodos literales se regeneran por script, así que no se editan a mano: `aplicar` agrega a ambos nodos
de cada par `relaciones.discrepa_con` y una sección `## Discrepancias conocidas` (antes de la sección
generada) con una línea por discrepancia marcada "(nota no oficial)". Es idempotente y puede correrse
en cualquier momento (después de regenerar nodos y de capa_resumenes.py).

Uso:
  capa_discrepancias.py aplicar [--tsv datos/discrepancias.tsv] [--raiz .] [--seco]
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
CAB = re.compile(r"\A---\n(.*?\n)---\n", re.S)
TITULO = "## Discrepancias conocidas"
MARCA_GEN = "<!-- generado:inicio -->"
RE_SECCION = re.compile(r"^## Discrepancias conocidas\n.*?(?=^## |^<!-- generado:inicio -->|\Z)", re.S | re.M)


def leer_tsv(ruta: Path) -> list:
    filas = []
    for n, linea in enumerate(ruta.read_text(encoding="utf-8").split("\n"), 1):
        if not linea.strip() or linea.startswith("#"):
            continue
        c = [x.strip() for x in linea.split("\t")]
        if len(c) < 3 or not c[0] or not c[1] or not c[2]:
            print(f"AVISO: {ruta.name}:{n}: se esperan 3-4 columnas, se ignora", file=sys.stderr)
            continue
        filas.append((c[0], c[1], c[2], c[3] if len(c) > 3 else ""))
    return filas


def poner_relacion(cab: str, otros: list) -> str:
    """Deja `discrepa_con` = existentes + otros dentro de `relaciones`, sin tocar el resto del YAML."""
    d = yaml.safe_load(cab) or {}
    actuales = list(((d.get("relaciones") or {}).get("discrepa_con")) or [])
    lista = actuales + [o for o in otros if o not in actuales]
    linea = "  discrepa_con: [" + ", ".join(lista) + "]"
    lineas = cab.rstrip("\n").split("\n")
    for i, l in enumerate(lineas):
        if l.startswith("  discrepa_con:"):
            lineas[i] = linea
            return "\n".join(lineas) + "\n"
    for i, l in enumerate(lineas):
        if l.startswith("relaciones:"):
            if l.strip() != "relaciones:":  # {} o forma en línea
                lineas[i] = "relaciones:"
                lineas.insert(i + 1, linea)
                return "\n".join(lineas) + "\n"
            j = i + 1
            while j < len(lineas) and lineas[j][:1] in (" ", "\t"):
                j += 1
            lineas.insert(j, linea)
            return "\n".join(lineas) + "\n"
    return "\n".join(lineas + ["relaciones:", linea]) + "\n"


def seccion(nid: str, filas: list) -> str:
    out = [TITULO, ""]
    for a, b, desc, prev in filas:
        otro = b if a == nid else a
        txt = f"- (nota no oficial) Discrepa con [[{otro}]]: {desc.rstrip('.')}."
        if prev:
            txt += f" Prevalece: {prev[0].lower() + prev[1:] if prev[:1].isupper() and prev[1:2].islower() else prev}"
            if not txt.endswith("."):
                txt += "."
        out.append(txt)
    return "\n".join(out) + "\n\n"


def aplicar_nodo(texto: str, nid: str, filas: list) -> str:
    m = CAB.match(texto)
    if not m:
        raise ValueError("sin cabecera YAML")
    otros = [b if a == nid else a for a, b, _, _ in filas]
    cab = poner_relacion(m.group(1), otros)
    cuerpo = RE_SECCION.sub("", texto[m.end():])
    sec = seccion(nid, filas)
    if MARCA_GEN in cuerpo:
        i = cuerpo.index(MARCA_GEN)
        cuerpo = cuerpo[:i].rstrip("\n") + "\n\n" + sec + cuerpo[i:]
    else:
        cuerpo = cuerpo.rstrip("\n") + "\n\n" + sec.rstrip("\n") + "\n"
    return "---\n" + cab + "---\n" + cuerpo


def cmd_aplicar(a) -> int:
    raiz = Path(a.raiz)
    tsv = Path(a.tsv) if a.tsv else raiz / "datos" / "discrepancias.tsv"
    rutas = {p.stem: p for p in (raiz / "nodos").rglob("*.md")}
    por_nodo = defaultdict(list)
    for fila in leer_tsv(tsv):
        a_, b_ = fila[0], fila[1]
        if a_ not in rutas or b_ not in rutas:
            print(f"AVISO: par sin nodo ({a_}, {b_}); se ignora", file=sys.stderr)
            continue
        por_nodo[a_].append(fila)
        por_nodo[b_].append(fila)
    cambiados = 0
    for nid, filas in por_nodo.items():
        texto = rutas[nid].read_bytes().decode("utf-8")
        nuevo = aplicar_nodo(texto, nid, filas)
        m = CAB.match(nuevo)
        try:
            ok = bool(m) and set(yaml.safe_load(m.group(1))["relaciones"]["discrepa_con"]) >= {
                (b if x == nid else x) for x, b, _, _ in filas}
        except (yaml.YAMLError, KeyError, TypeError):
            ok = False
        if not ok:
            print(f"ERROR: {nid}: la cabecera resultante no es válida; no se escribe", file=sys.stderr)
            continue
        if nuevo != texto:
            cambiados += 1
            if not a.seco:
                rutas[nid].write_bytes(nuevo.encode("utf-8"))
    print(f"{sum(len(v) for v in por_nodo.values()) // 2} discrepancias en {len(por_nodo)} nodos: {cambiados} actualizados")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=str(RAIZ))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("aplicar")
    p.add_argument("--tsv")
    p.add_argument("--seco", action="store_true")
    p.set_defaults(f=cmd_aplicar)
    a = ap.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
