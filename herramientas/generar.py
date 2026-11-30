#!/usr/bin/env python3
"""Genera lo derivado del grafo (ESQUEMA.md §7).

- Sección '## Referenciado por' (relaciones inversas y menciones) en cada nodo,
  entre <!-- generado:inicio --> y <!-- generado:fin -->.
- INDICE.md en la raíz.
- nodos/indice-ids.tsv (id, tipo, titulo, resumen, ruta).

Uso: python3 herramientas/generar.py [--raiz RUTA] [--dry-run]
Es idempotente: solo reescribe archivos cuyo contenido cambia.
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import (ETIQUETA_HIJOS, ETIQUETA_MENCION, FIN, INICIO, ORDEN_ETIQUETAS,  # noqa: E402
                   RE_GENERADO, RELACIONES, Grafo, clave_natural, una_linea)

ETIQUETA_DE = {rel: e for rel, e in RELACIONES.items() if e}


def entrada(g, oid):
    n = g.nodos[oid]
    return f"- [[{oid}]] — {n.resumen or n.titulo}"


def bloque_generado(g, nid, tipadas, menciones, hijos):
    por_etiqueta = {}
    if hijos.get(nid):
        por_etiqueta[ETIQUETA_HIJOS] = hijos[nid]
    for rel, orig in tipadas.get(nid, {}).items():
        por_etiqueta[ETIQUETA_DE[rel]] = orig
    if menciones.get(nid):
        por_etiqueta[ETIQUETA_MENCION] = menciones[nid]
    if not por_etiqueta:
        return None
    out = [INICIO, "## Referenciado por"]
    for et in ORDEN_ETIQUETAS:
        if et in por_etiqueta:
            out += ["", f"### {et}"]
            out += [entrada(g, o) for o in sorted(set(por_etiqueta[et]), key=clave_natural)]
    out.append(FIN)
    return "\n".join(out)


def aplicar_bloque(texto, bloque):
    """Devuelve el texto con la sección generada reemplazada/creada. Solo toca esa sección."""
    m = RE_GENERADO.search(texto)
    if m:
        if bloque is None:
            bloque = f"{INICIO}\n## Referenciado por\n\n_Sin referencias._\n{FIN}"
        return texto[:m.start()] + bloque + texto[m.end():]
    if bloque is None:
        return texto
    if not texto.endswith("\n"):
        texto += "\n"
    return texto + "\n" + bloque + "\n"


def contar_descendientes(g, hijos, raiz_id):
    total, pila, vistos = 0, list(hijos.get(raiz_id, [])), {raiz_id}
    while pila:
        h = pila.pop()
        if h in vistos:
            continue
        vistos.add(h)
        total += 1
        pila.extend(hijos.get(h, []))
    return total


def generar_indice(g, tipadas, hijos, rotos):
    nodos = g.validos()
    L = [
        "# Índice del grafo de normativas",
        "",
        "<!-- Archivo generado por herramientas/generar.py; no editar a mano. -->",
        "",
        "Grafo de normativa chilena de arquitectura y urbanismo (LGUC, OGUC, circulares DDU y leyes complementarias): "
        "un archivo Markdown por nodo, con cabecera YAML. Los nodos literales guardan el texto oficial; "
        "los trámites y documentos explican cómo se hace algo y citan su fundamento. El contrato está en `ESQUEMA.md`.",
        "",
        "## Cómo navegarlo",
        "",
        "1. Para ubicar un nodo sin abrir archivos, busque con grep en `nodos/indice-ids.tsv` "
        "(`id`, `tipo`, `titulo`, `resumen`, `ruta`, separados por tabulación).",
        "2. El id da la ruta: `nodos/<carpeta>/<id>.md` (ver `ESQUEMA.md` §3). Los enlaces `[[id]]` llevan a otros nodos.",
        "3. Parta por un `tema-*` o un `tramite-*` (listas abajo) y siga sus relaciones `fundamento` hasta el texto literal.",
        "4. Al final de cada nodo, la sección «Referenciado por» muestra quién lo cita, interpreta, modifica o ilustra "
        "(p. ej. las circulares DDU que interpretan un artículo).",
        "",
    ]
    # por fuente
    por_fuente = {}
    for n in nodos:
        por_fuente.setdefault(str(n.get("fuente") or "(sin fuente)"), []).append(n)
    L += ["## Fuentes y estructura", ""]
    for fuente in sorted(por_fuente):
        ns = por_fuente[fuente]
        L.append(f"### {fuente} ({len(ns)} nodos)")
        L.append("")
        tops = [n for n in ns if n.tipo == "estructura" and not (n.padre and n.padre in g.nodos)]
        if tops:
            for n in sorted(tops, key=lambda n: clave_natural(n.id)):
                L.append(f"- [[{n.id}]] — {n.titulo} ({contar_descendientes(g, hijos, n.id)} nodos)")
        else:
            L.append("_Sin nodos de estructura de primer nivel._")
        L.append("")
    # temas y trámites
    for tipo, titulo in (("tema", "Temas"), ("tramite", "Trámites")):
        ns = [n for n in nodos if n.tipo == tipo]
        L += [f"## {titulo} ({len(ns)})", ""]
        L += [f"- [[{n.id}]] — {n.resumen or n.titulo}" for n in ns] or ["_Aún no hay nodos de este tipo._"]
        L.append("")
    # estadísticas
    L += ["## Estadísticas", "", f"Total de nodos: {len(nodos)}", "", "### Nodos por tipo", "",
          "| Tipo | Nodos |", "|---|---:|"]
    cuenta = {}
    for n in nodos:
        cuenta[str(n.tipo)] = cuenta.get(str(n.tipo), 0) + 1
    L += [f"| {t} | {c} |" for t, c in sorted(cuenta.items())]
    rc = {}
    for n in nodos:
        for rel, _ in n.relaciones():
            rc[rel] = rc.get(rel, 0) + 1
    L += ["", "### Relaciones declaradas por tipo", "", "| Relación | Cantidad |", "|---|---:|"]
    L += [f"| {r} | {c} |" for r, c in sorted(rc.items())] or ["| (ninguna) | 0 |"]
    total_rotos = sum(len(v) for v in rotos.values())
    L += ["", "### Enlaces rotos", "",
          f"{total_rotos} referencias a {len(rotos)} ids inexistentes "
          "(el grafo aún se está construyendo; detalle con `python3 herramientas/validar.py`).", ""]
    return "\n".join(L)


def generar_tsv(g):
    def c(s):
        return una_linea(s).replace("\t", " ")
    filas = [f"{c(n.id)}\t{c(n.tipo)}\t{c(n.get('titulo'))}\t{c(n.resumen)}\t{n.rel}" for n in g.validos()]
    return "\n".join(filas) + ("\n" if filas else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=str(Path(__file__).resolve().parent.parent),
                    help="raíz del repo (contiene nodos/)")
    ap.add_argument("--dry-run", action="store_true", help="muestra qué cambiaría, sin escribir")
    ap.add_argument("--diff", action="store_true", help="con --dry-run, muestra también las líneas que cambian")
    a = ap.parse_args(argv)
    raiz = Path(a.raiz).resolve()
    g = Grafo(raiz)
    tipadas, menciones, hijos = g.entrantes()
    rotos = g.enlaces_rotos()

    cambios = []   # (ruta, texto_viejo, texto_nuevo)
    for n in g.todos:
        if n.cab is None:
            print(f"AVISO: se omite {n.rel}: {n.error}", file=sys.stderr)
    for n in g.validos():
        nuevo = aplicar_bloque(n.texto, bloque_generado(g, n.id, tipadas, menciones, hijos))
        if nuevo != n.texto:
            cambios.append((n.ruta, n.texto, nuevo))
    n_nodos = len(cambios)
    for ruta, nuevo in ((raiz / "INDICE.md", generar_indice(g, tipadas, hijos, rotos)),
                        (raiz / "nodos" / "indice-ids.tsv", generar_tsv(g))):
        viejo = ruta.read_bytes().decode("utf-8") if ruta.exists() else ""
        if viejo != nuevo or not ruta.exists():
            cambios.append((ruta, viejo, nuevo))

    for ruta, viejo, nuevo in cambios:
        rel = ruta.relative_to(raiz).as_posix()
        d = list(difflib.unified_diff(viejo.splitlines(), nuevo.splitlines(), lineterm="", n=0))
        mas = sum(1 for x in d if x.startswith("+") and not x.startswith("+++"))
        menos = sum(1 for x in d if x.startswith("-") and not x.startswith("---"))
        print(f"{'CAMBIARÍA' if a.dry_run else 'ESCRIBE'} {rel}  (+{mas} -{menos})")
        if a.dry_run and a.diff:
            print("\n".join("    " + x for x in d if not x.startswith(("---", "+++"))))
        if not a.dry_run:
            ruta.write_bytes(nuevo.encode("utf-8"))
    print(f"{len(cambios)} archivos {'cambiarían' if a.dry_run else 'escritos'} "
          f"({n_nodos} nodos; {len(cambios) - n_nodos} archivos generales); "
          f"{len(g.nodos)} nodos, {len(rotos)} destinos rotos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
