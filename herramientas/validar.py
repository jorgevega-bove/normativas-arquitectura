#!/usr/bin/env python3
"""Valida el grafo de nodos según ESQUEMA.md.

Uso: python3 herramientas/validar.py [--raiz RUTA] [--estricto] [--max N]
Código de salida: 0 sin errores; 1 con errores (con --estricto, los enlaces rotos también cuentan).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import (Grafo, PREFIJOS_CARPETA, RE_ID, RELACIONES, TIPOS,  # noqa: E402
                   clave_natural)

COMUNES = ["id", "tipo", "fuente", "titulo", "resumen"]
POR_TIPO = {
    "articulo": ["vigencia"],
    "definicion": ["termino", "definido_en", "vigencia"],
    "circular": ["numero", "fecha", "vigencia"],
    "seccion": ["padre"],
    "figura": ["circular", "pagina", "imagen"],
    "tramite": ["ante"],
}
VIGENCIAS = {"vigente", "derogado", "suprimido", "modificado-parcialmente"}


def error_carpeta(nid: str, directorio: str):
    """Mensaje si la carpeta no corresponde al id según §3, o None."""
    for pref, carpeta in PREFIJOS_CARPETA:
        if nid == pref[:-1] and directorio == carpeta:
            return None  # nodo raíz de la norma (p. ej. 'oguc')
        if nid.startswith(pref):
            return None if directorio == carpeta else f"debería estar en {carpeta}/ (según §3)"
    partes = directorio.split("/")
    if len(partes) == 3 and partes[:2] == ["nodos", "leyes"]:
        if nid == partes[2] or nid.startswith(partes[2] + "-"):
            return None
        return f"el id debería empezar con '{partes[2]}-' (carpeta de la norma)"
    return "prefijo de id sin carpeta en §3; debería estar en nodos/leyes/<norma>/"


def vacio(v):
    return v is None or v == "" or v == [] or v == {}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=str(Path(__file__).resolve().parent.parent),
                    help="raíz del repo (contiene nodos/); por defecto, la de este repo")
    ap.add_argument("--estricto", action="store_true", help="los enlaces rotos son error")
    ap.add_argument("--max", type=int, default=15, help="máx. de ejemplos por grupo (defecto 15; 0 = todos)")
    ap.add_argument("--exigir-resumen", action="store_true", help="el resumen vacío es error (fase final)")
    a = ap.parse_args(argv)
    raiz = Path(a.raiz).resolve()
    g = Grafo(raiz)
    errores, avisos = [], []
    lim = a.max or None

    for n in g.todos:
        if n.error:
            errores.append(f"{n.rel}: {n.error}")
    for nid, r1, r2 in g.duplicados:
        errores.append(f"{r2}: id duplicado '{nid}' (también en {r1})")

    for n in g.validos():
        c = n.cab
        pref = f"{n.rel}: "
        tipo = n.tipo
        # resumen y palabras_clave pueden estar vacíos mientras se construye el grafo,
        # salvo con --exigir-resumen; pero la clave 'resumen' debe existir.
        oblig = COMUNES + POR_TIPO.get(tipo, [])
        falt = [k for k in oblig if k != "resumen" and vacio(c.get(k))]
        if "resumen" not in c or (a.exigir_resumen and vacio(c.get("resumen"))):
            falt.append("resumen")
        # figura/seccion/etc.: cada campo una vez
        if falt:
            errores.append(pref + "faltan campos obligatorios: " + ", ".join(falt))
        if not vacio(c.get("id")):
            if str(c["id"]) != n.ruta.stem:
                errores.append(pref + f"id '{c['id']}' distinto del nombre de archivo '{n.ruta.stem}'")
            if not RE_ID.match(str(c["id"])):
                errores.append(pref + f"id '{c['id']}' no es minúsculas/dígitos/'-'/'.' (§3)")
            m = error_carpeta(str(c["id"]), n.ruta.parent.relative_to(raiz).as_posix())
            if m:
                errores.append(pref + "carpeta incorrecta: " + m)
        if tipo is not None and tipo not in TIPOS:
            errores.append(pref + f"tipo de nodo desconocido '{tipo}'")
        v = c.get("vigencia")
        if not vacio(v) and v not in VIGENCIAS:
            avisos.append(pref + f"vigencia desconocida '{v}'")
        rel = c.get("relaciones")
        if rel is not None and not isinstance(rel, dict):
            errores.append(pref + "'relaciones' debe ser un mapa relación: [ids]")
        else:
            for k, val in (rel or {}).items():
                if k not in RELACIONES:
                    errores.append(pref + f"tipo de relación desconocido '{k}'")
                if val is not None and not isinstance(val, list):
                    errores.append(pref + f"relaciones.{k} debe ser una lista")
        if tipo == "figura" and not vacio(c.get("imagen")):
            if not (raiz / str(c["imagen"])).is_file():
                errores.append(pref + f"figura sin PNG: no existe '{c['imagen']}'")

    # enlaces rotos agrupados por destino
    rotos = g.enlaces_rotos()
    total_rotos = sum(len(v) for v in rotos.values())
    lineas_rotos = []
    for t in sorted(rotos, key=lambda t: (-len(rotos[t]), clave_natural(t))):
        orig = rotos[t]
        ej = ", ".join(f"{o} ({d})" for o, d in orig[:3])
        mas = f", … +{len(orig) - 3}" if len(orig) > 3 else ""
        lineas_rotos.append(f"[[{t}]]: {len(orig)} referencia(s): {ej}{mas}")
    # padre inexistente
    for n in g.validos():
        if n.padre and n.padre not in g.nodos:
            avisos.append(f"{n.rel}: padre '{n.padre}' no existe")

    # huérfanos: sin padre y nadie los enlaza (estructura, tema y trámite son puntos de entrada del INDICE)
    tipadas, menciones, hijos = g.entrantes()
    huerf = []
    for n in g.validos():
        if n.tipo in ("estructura", "tema", "tramite"):
            continue
        if n.padre and n.padre in g.nodos:
            continue
        if n.id in tipadas or n.id in menciones or n.id in hijos:
            continue
        huerf.append(n)

    # salida
    print(f"Raíz: {raiz}")
    print(f"Nodos leídos: {len(g.todos)} ({len(g.nodos)} con cabecera válida)\n")

    def seccion(titulo, items, tope=lim):
        if not items:
            return
        print(f"== {titulo} ({len(items)}) ==")
        for it in (items if tope is None else items[:tope]):
            print("  " + it)
        if tope is not None and len(items) > tope:
            print(f"  … y {len(items) - tope} más (use --max 0 para verlos todos)")
        print()

    seccion("ERRORES", errores, None if lim is None else max(lim, 50))
    if a.estricto:
        seccion(f"ERRORES: enlaces rotos ({total_rotos} referencias, {len(rotos)} destinos)", lineas_rotos)
    else:
        seccion(f"ADVERTENCIAS: enlaces rotos ({total_rotos} referencias, {len(rotos)} destinos)", lineas_rotos)
    hl = [f"{n.rel} ({n.tipo})" for n in huerf]
    seccion("ADVERTENCIAS: nodos huérfanos", hl)
    seccion("ADVERTENCIAS: otras", avisos)

    n_err = len(errores) + (len(rotos) if a.estricto else 0)
    if a.estricto:
        resumen = f"{len(errores)} errores + {len(rotos)} destinos rotos (estricto); {len(huerf)} huérfanos (advertencia)"
    else:
        resumen = f"{len(errores)} errores, {len(rotos)} destinos rotos y {len(huerf)} huérfanos (advertencias)"
    print(("FALLA: " if n_err else "OK: ") + resumen)
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
