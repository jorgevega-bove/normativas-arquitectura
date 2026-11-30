#!/usr/bin/env python3
"""Crea nodos esqueleto (`transcripcion.estado: pendiente`) para las circulares DDU vigentes del índice
que aún no tienen nodo en nodos/ddu/. Nunca pisa un nodo existente.

El nodo real lo genera después `ddu_nodo.py`, que sobrescribe el esqueleto (y no conserva su
resumen ni sus palabras clave, que salen solo de la materia).

Entradas: fuentes/indices/indice-circulares-ddu.md, ~/import/ddu-urls.txt
Uso: python3 herramientas/ddu_esqueletos.py [--seco]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
INDICE = RAIZ / "fuentes/indices/indice-circulares-ddu.md"
URLS = Path.home() / "import/ddu-urls.txt"
DIR = RAIZ / "nodos/ddu"
MAX_RESUMEN = 220

LEY = r"(?:L\.?\s?G\.?\s?U\.?\s?C\.?|Ley General)"
RE_LISTA = re.compile(
    r"\bart(?:[íi]culos?|s?\.)\s*(?P<lista>"
    r"\d+(?:\.\d+)*\.?(?:\s*[º°])?(?:\s+bis(?:\s+[A-Z]\b|\s+[a-xz]\b)?)?"
    r"(?:\s*(?:,|\by\b|\be\b)\s*\d+(?:\.\d+)*\.?(?:\s*[º°])?(?:\s+bis(?:\s+[A-Z]\b|\s+[a-xz]\b)?)?)*)",
    re.I)
RE_ITEM = re.compile(r"(\d+(?:\.\d+)*)\.?(?:\s*[º°])?(?:\s+(bis)(?:\s+([A-Za-z])\b)?)?", re.I)
RE_REF = re.compile(r"DDU[\s\-–]*(?:ESPEC[ÍI]FICA\s*N?[°º]?\s*(\d+)\s*/\s*(\d{4})|N?[°º]?\s*(\d{1,3})\b)", re.I)
RE_VERBO = re.compile(r"\b(modifica|deja sin efecto|deroga|complementa|reemplaza|ampl[ií]a|aclara)\b", re.I)


def fecha_iso(s: str) -> str:
    s = s.strip()
    if re.fullmatch(r"\d{1,2}/\d{2}7\d{4}", s):  # errata del índice: "29/1072014" por 29/10/2014
        s = re.sub(r"^(\d{1,2})/(\d{2})7(\d{4})$", r"\1/\2/\3", s)
    d, m, a = re.fullmatch(r"(\d{1,2})[.\-/](\d{1,2})[.\-/](\d{2}|\d{4})", s).groups()
    if len(a) == 2:
        a = ("20" if int(a) <= 40 else "19") + a
    return f"{a}-{int(m):02d}-{int(d):02d}"


def leer_indice():
    """-> lista de dicts con id, cid (clave en ddu-urls), numero, titulo, fecha, ord, materia, descriptores."""
    out, sec = [], None
    for l in INDICE.read_text(encoding="utf-8").splitlines():
        if l.startswith("## "):
            low = l.lower()
            sec = "esp" if "espec" in low else "gen" if "generales" in low else None
            continue
        if sec is None or "|" not in l:
            continue
        n, f, o, mat, desc = (l.split("|") + [""] * 5)[:5]
        n = n.strip()
        if sec == "gen" and n.isdigit():
            out.append({"id": f"ddu-{int(n):03d}", "cid": f"DDU-{int(n):03d}", "numero": int(n),
                        "titulo": f"Circular DDU {int(n)}"})
        elif sec == "esp" and re.fullmatch(r"\d+-\d{2}", n):
            num, aa = n.split("-")
            out.append({"id": f"ddu-esp-{int(num):02d}-{aa}", "cid": f"DDU-ESP-{int(num):02d}-{aa}",
                        "numero": f"{int(num)}/20{aa}", "titulo": f"Circular DDU-Específica N° {int(num)}/20{aa}"})
        else:
            continue
        out[-1].update(fecha=fecha_iso(f), ord=o.strip(), materia=mat.strip(),
                       descriptores=[d.strip() for d in desc.split(";") if d.strip()])
    return out


def leer_urls() -> dict:
    d = {}
    for l in URLS.read_text(encoding="utf-8").splitlines():
        p = l.split()
        if len(p) >= 2:
            d[p[0].upper()] = p[1]
    return d


def acortar(s: str, n: int = MAX_RESUMEN) -> str:
    s = " ".join(s.split())
    if len(s) <= n:
        return s
    corte = s[: n - 1].rsplit(" ", 1)[0].rstrip(" ,;:.")
    return corte + "…"


def articulos(materia: str) -> list:
    """Ids OGUC/LGUC que la materia nombra explícitamente (solo los que tienen nodo)."""
    ids = []
    for m in RE_LISTA.finditer(materia):
        resto = materia[m.end(): m.end() + 70]
        for it in RE_ITEM.finditer(m.group("lista")):
            num, bis, letra = it.groups()
            suf = ("-bis" + (f"-{letra.lower()}" if letra else "")) if bis else ""
            if "." in num:
                if re.match(r"\s*(?:,|y|e)?\s*(?:de|del)\s+(?:la\s+)?(?:Ley|D\.?S|Decreto)", resto, re.I):
                    continue
                cand = f"oguc-{num}{suf}"
            elif re.match(r"\s*(?:de\s+la\s+|del\s+)?" + LEY, resto, re.I):
                cand = f"lguc-{num}{suf}"
            else:
                continue
            carpeta = "oguc" if cand.startswith("oguc") else "lguc"
            if (RAIZ / "nodos" / carpeta / f"{cand}.md").exists() and cand not in ids:
                ids.append(cand)
    return ids


def ref_id(m) -> str:
    if m.group(1):
        return f"ddu-esp-{int(m.group(1)):02d}-{m.group(2)[2:]}"
    return f"ddu-{int(m.group(3)):03d}"


def modifica_deroga(materia: str, propio: str):
    mod, der = [], []
    verbos = [(v.start(), v.group(1).lower()) for v in RE_VERBO.finditer(materia)]
    for r in RE_REF.finditer(materia):
        previos = [v for p, v in verbos if p < r.start()]
        if not previos:
            continue
        rid = ref_id(r)
        if rid == propio:
            continue
        v = previos[-1]
        dest = mod if v == "modifica" else der if v in ("deja sin efecto", "deroga") else None
        if dest is not None and rid not in dest:
            dest.append(rid)
    return mod, der


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seco", action="store_true")
    a = ap.parse_args(argv)
    filas, urls = leer_indice(), leer_urls()
    pendientes = [f for f in filas if not (DIR / f"{f['id']}.md").exists()]
    existentes = {f["id"] for f in filas}  # circulares vigentes del índice (tendrán nodo)
    creados = 0
    for f in pendientes:
        mat = f["materia"]
        rel = {}
        art = articulos(mat)
        if art:
            rel["interpreta"] = art
        mod, der = modifica_deroga(mat, f["id"])
        ext = []
        for lista, clave in ((mod, "modifica"), (der, "deroga")):
            ok = [i for i in lista if i in existentes or (DIR / f"{i}.md").exists()]
            if ok:
                rel[clave] = ok
            ext += [i for i in lista if i not in ok]
        if ext:  # circulares ya derogadas: sin nodo, se registran solo como texto
            rel["cita_externa"] = [("DDU-Específica " if i.startswith("ddu-esp-") else "DDU ")
                                   + re.sub(r"^ddu-(esp-)?0*", "", i) for i in ext]
        cab = {
            "id": f["id"], "tipo": "circular", "fuente": "DDU", "titulo": f["titulo"],
            "numero": f["numero"], "fecha": f["fecha"], "ord": f["ord"], "materia": mat,
            "descriptores": f["descriptores"], "vigencia": "vigente",
            "url_fuente": urls.get(f["cid"], ""),
            "transcripcion": {"estado": "pendiente"},
            "resumen": acortar(mat),
            "palabras_clave": [d.lower() for d in f["descriptores"]],
            "relaciones": rel,
        }
        cuerpo = f"## Texto literal\n\n> [Transcripción pendiente. Materia según el índice MINVU: {mat}]\n"
        txt = "---\n" + yaml.safe_dump(cab, allow_unicode=True, sort_keys=False, width=1000,
                                        default_flow_style=None) + "---\n\n" + cuerpo
        if not a.seco:
            (DIR / f"{f['id']}.md").write_text(txt, encoding="utf-8")
        creados += 1
    print(f"{len(filas)} circulares vigentes en el índice; {creados} esqueletos {'(simulados) ' if a.seco else ''}creados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
