#!/usr/bin/env python3
"""Capa de resúmenes y palabras clave.

Fuente de verdad: datos/resumenes.tsv  (id<TAB>resumen<TAB>palabras_clave separadas por '; ').
Los nodos literales pueden regenerarse con scripts; `aplicar` reescribe resumen y
palabras_clave en la cabecera sin tocar nada más y puede correrse en cualquier momento.

Uso:
  capa_resumenes.py exportar --ids <archivo|patrón[,patrón]|padre=ID> [--tam 40] --salida DIR [--pendientes]
  capa_resumenes.py aplicar [--tsv datos/resumenes.tsv] [--raiz .] [--seco]
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
MAX_RESUMEN = 220
MAX_TEXTO = 30000  # prácticamente sin recorte: los resúmenes deben salir del texto completo
CAB = re.compile(r"\A---\n(.*?\n)---\n", re.S)


# ---------------------------------------------------------------- utilidades
def rutas_nodos(raiz: Path) -> dict[str, Path]:
    return {p.stem: p for p in sorted((raiz / "nodos").rglob("*.md"))}


def leer_cabecera(texto: str):
    m = CAB.match(texto)
    if not m:
        return None, None
    try:
        return yaml.safe_load(m.group(1)) or {}, m
    except yaml.YAMLError:
        return None, m


def leer_tsv(ruta: Path) -> dict[str, tuple[str, list[str]]]:
    datos: dict[str, tuple[str, list[str]]] = {}
    if not ruta.exists():
        return datos
    for n, linea in enumerate(ruta.read_text(encoding="utf-8").split("\n"), 1):
        if not linea.strip() or linea.startswith("#"):
            continue
        cols = linea.split("\t")
        if len(cols) < 2:
            print(f"AVISO: {ruta.name}:{n}: línea sin tabulador, se ignora", file=sys.stderr)
            continue
        kw = cols[2] if len(cols) > 2 else ""
        datos[cols[0].strip()] = (cols[1].strip(), [k.strip() for k in kw.split(";") if k.strip()])
    return datos


# ------------------------------------------------------------------ exportar
def recortar(texto: str) -> str:
    if len(texto) <= MAX_TEXTO:
        return texto
    ini, fin = texto[:1700], texto[-700:]
    omit = len(texto) - len(ini) - len(fin)
    return f"{ini}\n[... RECORTADO: {omit} caracteres omitidos de {len(texto)} ...]\n{fin}"


def cuerpo_literal(texto: str, m) -> str:
    cuerpo = texto[m.end():]
    cuerpo = re.sub(r"<!-- generado:inicio -->.*?<!-- generado:fin -->", "", cuerpo, flags=re.S)
    cuerpo = re.sub(r"\n\s*\n\s*\n+", "\n\n", cuerpo)
    return cuerpo.strip()


def seleccionar(spec: str, nodos: dict[str, Path]) -> list[str]:
    p = Path(spec)
    if p.is_file():
        ids = [l.split("\t")[0].strip() for l in p.read_text(encoding="utf-8").split("\n")
               if l.strip() and not l.startswith("#")]
        return [i for i in ids if i in nodos]
    sel: list[str] = []
    for pat in spec.split(","):
        pat = pat.strip()
        if pat.startswith("padre="):
            padre = pat[6:]
            for i, r in nodos.items():
                cab, _ = leer_cabecera(r.read_text(encoding="utf-8"))
                if cab and cab.get("padre") == padre:
                    sel.append(i)
        else:
            sel += [i for i in nodos if fnmatch.fnmatchcase(i, pat)]
    return list(dict.fromkeys(sel))


def clave_natural(s: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def cmd_exportar(a) -> int:
    raiz = Path(a.raiz)
    nodos = rutas_nodos(raiz)
    ids = sorted(seleccionar(a.ids, nodos), key=clave_natural)
    if a.pendientes:
        hechos = leer_tsv(raiz / "datos" / "resumenes.tsv")
        ids = [i for i in ids if i not in hechos]
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    nlotes = 0
    for k in range(0, len(ids), a.tam):
        lote = ids[k:k + a.tam]
        nlotes += 1
        partes = []
        for i in lote:
            texto = nodos[i].read_text(encoding="utf-8")
            cab, m = leer_cabecera(texto)
            if not cab:
                partes.append(f"=== {i} === (cabecera ilegible)")
                continue
            vig = cab.get("vigencia", "")
            partes.append(
                f"=== {i} | {cab.get('tipo')} | vigencia: {vig}\n"
                f"título: {cab.get('titulo')}\npadre: {cab.get('padre', '')}"
                + (f"\nmateria: {cab['materia']}" if cab.get("materia") else "")
                + (f"\ndescriptores: {cab['descriptores']}" if cab.get("descriptores") else "")
                + "\n---\n" + recortar(cuerpo_literal(texto, m)))
        (salida / f"lote-{nlotes:03d}.txt").write_text("\n\n".join(partes) + "\n", encoding="utf-8")
    print(f"{len(ids)} nodos en {nlotes} lotes -> {salida}")
    return 0


# ------------------------------------------------------------------- aplicar
def fmt_resumen(r: str) -> str:
    return "resumen: " + (json.dumps(r, ensure_ascii=False) if r else "''")


def fmt_kw(kws: list[str]) -> str:
    return "palabras_clave: [" + ", ".join(json.dumps(k, ensure_ascii=False) for k in kws) + "]"


def reescribir_cabecera(cab: str, resumen: str, kws: list[str]) -> str:
    """Sustituye (o inserta) resumen y palabras_clave; el resto de líneas queda intacto."""
    lineas = cab.split("\n")
    if lineas and lineas[-1] == "":
        lineas.pop()
    salida: list[str] = []
    puesto_r = puesto_k = False
    i = 0
    while i < len(lineas):
        l = lineas[i]
        clave = re.match(r"([A-Za-z_][\w]*):", l)
        if clave and clave.group(1) in ("resumen", "palabras_clave"):
            j = i + 1
            while j < len(lineas) and (lineas[j][:1] in (" ", "\t") or lineas[j].startswith("- ")):
                j += 1
            if clave.group(1) == "resumen":
                salida.append(fmt_resumen(resumen)); puesto_r = True
            else:
                salida.append(fmt_kw(kws)); puesto_k = True
            i = j
            continue
        salida.append(l)
        i += 1
    falta = ([fmt_resumen(resumen)] if not puesto_r else []) + ([fmt_kw(kws)] if not puesto_k else [])
    if falta:
        pos = next((n for n, l in enumerate(salida) if l.startswith(("relaciones:", "hijos:"))), len(salida))
        salida[pos:pos] = falta
    return "\n".join(salida) + "\n"


def cmd_aplicar(a) -> int:
    raiz = Path(a.raiz)
    tsv = Path(a.tsv) if a.tsv else raiz / "datos" / "resumenes.tsv"
    datos = leer_tsv(tsv)
    nodos = rutas_nodos(raiz)
    cambiados = iguales = 0
    for i, (res, kws) in datos.items():
        if i not in nodos:
            print(f"AVISO: id sin nodo: {i}", file=sys.stderr)
            continue
        if len(res) > MAX_RESUMEN:
            print(f"AVISO: {i}: resumen de {len(res)} caracteres (> {MAX_RESUMEN})", file=sys.stderr)
        texto = nodos[i].read_bytes().decode("utf-8")
        m = CAB.match(texto)
        if not m:
            print(f"AVISO: {i}: sin cabecera YAML", file=sys.stderr)
            continue
        nuevo = "---\n" + reescribir_cabecera(m.group(1), res, kws) + "---\n" + texto[m.end():]
        if nuevo == texto:
            iguales += 1
            continue
        cab, _ = leer_cabecera(nuevo)
        if not cab or cab.get("resumen", None) != res or list(cab.get("palabras_clave") or []) != kws:
            print(f"ERROR: {i}: la cabecera resultante no es válida; no se escribe", file=sys.stderr)
            continue
        cambiados += 1
        if not a.seco:
            nodos[i].write_bytes(nuevo.encode("utf-8"))
    print(f"{len(datos)} entradas: {cambiados} nodos actualizados, {iguales} sin cambios")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=str(RAIZ))
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("exportar")
    e.add_argument("--ids", required=True)
    e.add_argument("--tam", type=int, default=40)
    e.add_argument("--salida", required=True)
    e.add_argument("--pendientes", action="store_true", help="omite ids que ya están en el TSV")
    e.set_defaults(f=cmd_exportar)
    p = sub.add_parser("aplicar")
    p.add_argument("--tsv")
    p.add_argument("--seco", action="store_true")
    p.set_defaults(f=cmd_aplicar)
    a = ap.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
