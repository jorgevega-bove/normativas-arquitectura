#!/usr/bin/env python3
"""Arma el texto final de una circular a partir de A, su segunda fuente (B y/o capa de texto) y el
TSV de diferencias resuelto (ver ddu_comparar.py).

Toma A como base y, para cada fila del TSV (numerada como la produjo ddu_comparar.py):
  final = A          -> deja lo de A
  final = B          -> pone lo de B (o, en filas vs=capa, lo que dice la capa de texto)
  final = =texto     -> pone el texto literal (\\n o ⏎ = salto de línea)
Filas de revisión extra (n empieza con "R"): errores que A y la segunda fuente comparten. Se
aplican al final como reemplazo exacto: el texto de la columna `a` debe aparecer UNA sola vez en
la página `pagina` del texto ya fusionado y se reemplaza por `final` (sin el "=" inicial). La
página es la del original (la imagen): si el texto no está en ese tramo, se busca en el párrafo
que cruza de página (último de la anterior o primero de la siguiente), aunque la marca
`<!-- pág. N -->` haya quedado en otro sitio o en medio del texto; una marca que quede dentro del
tramo reemplazado se conserva (después de la palabra en que cae).
Al final se comprueba que el texto conserve todas las marcas de página de A.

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
        if f["final"] == "B" and vs == "capa" and d.pista in ("tabla", "figura", "nota-margen") and d.detalle:
            problemas.append(f"fila {f['n']}: bloque ({d.pista}) leído por la capa en otro orden: no se puede "
                             "reemplazar por la capa; usa final=A y corrige con `extra`")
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


RE_MARCA_CORTE = re.compile(r"(-?)[ \t]*\n*[ \t]*<!--\s*pág\.\s*(\d+)\s*-->[ \t]*\n*[ \t]*")


def _tramo_pagina(texto: str, pag: int):
    """(inicio, fin) del texto de la página `pag` (sin su marca), o None si no hay marca."""
    marcas = list(RE_PAG.finditer(texto))
    m = next((m for m in marcas if int(m.group(1)) == pag), None)
    if m is None:
        return None
    sig = next((x for x in marcas if x.start() > m.start()), None)
    return m.end(), (sig.start() if sig else len(texto))


def _vista_sin_marcas(texto: str, ini: int, fin: int):
    """Texto[ini:fin] sin las marcas de página (una palabra cortada por guion entre páginas queda
    unida; si no, la marca y sus saltos valen un espacio). Devuelve (vista, mapa vista->texto, cortes),
    con cortes = [(posición en la vista, n.º de página)]."""
    vista, mapa, cortes, pos = [], [], [], ini
    for m in RE_MARCA_CORTE.finditer(texto, ini, fin):
        for k in range(pos, m.start()):
            vista.append(texto[k]); mapa.append(k)
        cortes.append((len(vista), int(m.group(2))))
        if not m.group(1):  # sin guion: la marca separa palabras
            vista.append(" "); mapa.append(m.start())
        pos = m.end()
    for k in range(pos, fin):
        vista.append(texto[k]); mapa.append(k)
    return "".join(vista), mapa, cortes


def ubicar_extra(texto: str, pag: int, viejo: str) -> tuple:
    """Ubica `viejo` en la página `pag` (la del original, la que ve el resolvedor en la imagen).
    Si no está en el tramo de esa página, lo busca en el párrafo que cruza de página (el último de la
    página anterior o el primero de la siguiente), aunque en A la marca `<!-- pág. N -->` haya quedado
    en otro lugar o en medio del texto buscado. Devuelve (ini, fin, cortes) en `texto`, con cortes =
    [(desplazamiento dentro de `viejo`, página)] de las marcas que quedan dentro; ValueError si no
    aparece exactamente una vez."""
    tramo = _tramo_pagina(texto, pag)
    if tramo is None:
        raise ValueError(f"no existe la página {pag}")
    ini_p, fin_p = tramo
    veces = texto.count(viejo, ini_p, fin_p)
    if veces == 1:
        k = texto.index(viejo, ini_p, fin_p)
        return k, k + len(viejo), []
    if veces > 1:
        raise ValueError(f"'{viejo[:60]}' aparece {veces} veces en la pág. {pag}")
    # párrafo que cruza de página: desde el último párrafo de la página anterior hasta el primero de la siguiente
    ant = _tramo_pagina(texto, pag - 1)
    w0 = ini_p
    if ant:
        fin_ant = len(texto[:texto.rfind("<!--", 0, ini_p)].rstrip())  # sin los saltos previos a la marca
        corte = texto.rfind("\n\n", ant[0], fin_ant)
        w0 = corte + 2 if corte >= 0 else ant[0]
    sig = _tramo_pagina(texto, pag + 1)
    w1 = fin_p
    if sig:
        corte = texto.find("\n\n", sig[0] + 1, sig[1])
        w1 = corte if corte >= 0 else sig[1]
    vista, mapa, cortes = _vista_sin_marcas(texto, w0, w1)
    hallados = [m.start() for m in re.finditer(re.escape(viejo), vista)]
    if len(hallados) != 1:
        raise ValueError(f"'{viejo[:60]}' aparece {len(hallados)} veces en la pág. {pag}"
                         f"{' (ni en el párrafo que cruza de página)' if not hallados else ' y su párrafo vecino'}")
    v0 = hallados[0]
    v1 = v0 + len(viejo)
    i0 = mapa[v0]
    i1 = mapa[v1 - 1] + 1
    dentro = [(c - v0, p) for c, p in cortes if v0 < c < v1]
    return i0, i1, dentro


def _con_marcas(viejo: str, nuevo: str, cortes: list) -> str:
    """Reinserta en `nuevo` las marcas de página que había dentro del tramo reemplazado: en la
    posición equivalente y, si cae dentro de una palabra, después de ella (la palabra cortada queda
    en la página donde empieza)."""
    import difflib
    ops = difflib.SequenceMatcher(None, viejo, nuevo, autojunk=False).get_opcodes()
    out = nuevo
    for desp, pag in sorted(cortes, reverse=True):
        x = len(nuevo)
        for op, a0, a1, b0, b1 in ops:
            if a0 <= desp < a1 or (desp == a1 and op != "equal"):
                x = b0 + (desp - a0 if op == "equal" else b1 - b0)
                break
        while 0 < x < len(out) and not out[x].isspace() and not out[x - 1].isspace():
            x += 1
        out = out[:x].rstrip(" ") + f"\n<!-- pág. {pag} -->\n" + out[x:].lstrip(" ")
    return out


def aplicar_extra(texto: str, filas: list, avisos: list | None = None) -> str:
    for f in filas:
        if not f["n"].startswith("R"):
            continue
        if not f["final"].startswith("="):
            raise SystemExit(f"fila {f['n']}: en filas R, final debe ser =texto")
        viejo = f["a"].replace("\\n", "\n").replace("⏎", "\n")
        nuevo = literal(f["final"])
        pag = int(f["pagina"])
        try:
            i0, i1, cortes = ubicar_extra(texto, pag, viejo)
        except ValueError as e:
            raise SystemExit(f"fila {f['n']}: {e}")
        if cortes and not RE_PAG.search(nuevo):
            nuevo = _con_marcas(viejo, nuevo, cortes)
        tramo = _tramo_pagina(texto, pag)
        if avisos is not None and not (tramo[0] <= i0 < tramo[1]):
            avisos.append(f"fila {f['n']}: el texto está en el párrafo que cruza a la pág. {pag}")
        texto = texto[:i0] + nuevo + texto[i1:]
    return texto


def fusionar(cid: str, a_txt: str, b_txt: str | None, filas: list, pags_capa: list,
             capa_txt: str | None = None, capa_alt: str | None = None, unir: int = 2,
             avisos: list | None = None) -> tuple:
    """Devuelve (texto final, algoritmo usado, n.º filas normales, n.º filas R)."""
    n_norm = sum(1 for f in filas if not f["n"].startswith("R"))
    n_r = len(filas) - n_norm
    es_v1 = filas and "vs" not in filas[0]
    if not es_v1:
        c = comparar2(cid, a_txt, b_txt, pags_capa, capa_txt, capa_alt, unir)
        reemp, problemas = reemplazos_v2(c, filas)
        alg = "v2"
        if problemas:  # ¿TSV resuelto con el algoritmo de la calibración L00?
            c0 = comparar2(cid, a_txt, b_txt, pags_capa, capa_txt, capa_alt, unir, ajustes_l00=False)
            reemp0, problemas0 = reemplazos_v2(c0, filas)
            if not problemas0:
                c, reemp, problemas, alg = c0, reemp0, [], "v2-L00"
        if problemas:
            raise SystemExit("TSV inconsistente con A/B/capa actuales:\n  " + "\n  ".join(problemas[:20]))
        texto = aplicar_extra(aplicar_reemplazos(c.a.texto if c.a else c.ac.texto, reemp), filas, avisos)
    else:
        texto, problemas = fusionar_v1(a_txt, b_txt, filas, unir)
        if problemas:
            raise SystemExit("TSV (v1) inconsistente:\n  " + "\n  ".join(problemas[:20]))
        texto = aplicar_extra(texto, filas, avisos)
        alg = "v1"
    if paginas_doc(texto) != paginas_doc(a_txt) or len(RE_PAG.findall(texto)) != len(RE_PAG.findall(a_txt)):
        raise SystemExit(f"{cid}: el texto final tiene las marcas de página {paginas_doc(texto)} y A "
                         f"{paginas_doc(a_txt)}: alguna fila `=texto` o `extra` se comió una marca "
                         "`<!-- pág. N -->`; inclúyela en el texto (⏎<!-- pág. N -->⏎)")
    return texto, alg, n_norm, n_r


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
        avisos = []
        texto, alg, n, r = fusionar(cid, a_txt, b_txt, filas, pc, capa_txt, capa_alt, a.unir, avisos)
        salida.write_text(texto, encoding="utf-8")
        print(f"{cid}: {n} diferencias + {r} correcciones de revisión extra ({alg}) -> {salida}")
        for x in avisos:
            print(f"  aviso: {x}")


if __name__ == "__main__":
    main()
