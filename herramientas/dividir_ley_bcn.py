#!/usr/bin/env python3
"""Divide una norma descargada con `descargar_bcn.py` en nodos por articulo.

Uso:
    python3 herramientas/dividir_ley_bcn.py <slug> [--fuente "Ley 21.442"] [--ley-base ley-21442]
                                            [--propia "21.442"] [--limpiar]

Lee `fuentes/otros/<slug>.md` y escribe en `nodos/leyes/<slug>/`:
  - `<slug>.md`                   nodo raiz (estructura) con encabezado y promulgacion
  - `<slug>-titulo-N[-parrafo-M]`  nodos estructura (titulo, capitulo, parrafo, libro)
  - `<slug>-<n>`                   articulos (`-26-bis`), `<slug>-articulo-primero` si el articulo
                                   se numera con palabra, `<slug>-transitorio-<n>` transitorios
Texto literal sin alterar palabras. Cabecera segun ESQUEMA.md (resumen vacio, palabras_clave vacias).
`relaciones.cita` se extrae por expresiones regulares: articulos de la misma norma (solo si el
nodo existe), `lguc-<n>`, `oguc-<n>`; otras normas van a `cita_externa`.

--ley-base: id de la ley a la que remite "de la ley" a secas (p. ej. el reglamento de la Ley 21.442).
--propia:   numero con puntos de la propia ley, para reconocer "ley N° 21.442" como autoreferencia.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

ORD = {"primero": 1, "primer": 1, "segundo": 2, "tercero": 3, "tercer": 3, "cuarto": 4, "quinto": 5, "sexto": 6,
       "septimo": 7, "octavo": 8, "noveno": 9, "decimo": 10, "undecimo": 11, "duodecimo": 12,
       "vigesimo": 20, "trigesimo": 30, "cuadragesimo": 40, "quincuagesimo": 50, "unico": 1}
DECENAS = {"decimo": 10, "vigesimo": 20, "trigesimo": 30, "cuadragesimo": 40, "quincuagesimo": 50}
UNIDADES = {"primero": 1, "primer": 1, "segundo": 2, "tercero": 3, "tercer": 3, "cuarto": 4, "quinto": 5,
            "sexto": 6, "septimo": 7, "octavo": 8, "noveno": 9}
ROMANOS = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}


def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def slug_txt(s):
    s = sin_tildes(s.lower())
    s = re.sub(r"[°º\.ª]", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def romano(s):
    s = s.lower()
    if not s or any(c not in ROMANOS for c in s):
        return None
    total = 0
    for i, c in enumerate(s):
        v = ROMANOS[c]
        total += -v if i + 1 < len(s) and ROMANOS[s[i + 1]] > v else v
    return total


def ordinal_a_numero(s):
    toks = slug_txt(s).split("-")
    if all(t in ORD for t in toks) and toks:
        if len(toks) == 1:
            return ORD[toks[0]]
        if toks[0] in DECENAS and toks[1] in UNIDADES:
            return DECENAS[toks[0]] + UNIDADES[toks[1]]
    return None


def num_slug(nombre):
    """'26 BIS' -> '26-bis'; '5°' -> '5'; 'primero' -> 'primero' (marcado aparte)."""
    return slug_txt(nombre)


def q(s):
    return json.dumps(s, ensure_ascii=False)


def lista(xs):
    return "[" + ", ".join(q(x) if not re.fullmatch(r"[a-z0-9.\-]+", x) else x for x in xs) + "]"


# ---------------------------------------------------------------- lectura del .md
RE_PARTE = re.compile(
    r'<!-- parte: id=(\d+); tipo=([^;]+); nombre="([^"]*)"; transitorio=(si|no); derogado=(si|no); '
    r'version=([\d-]+); nivel=(\d+) -->\n')


def leer(slug):
    md = (RAIZ / "fuentes" / "otros" / f"{slug}.md").read_text(encoding="utf-8")
    fm, resto = md.split("---\n", 2)[1], md.split("---\n", 2)[2]
    meta = {}
    for linea in fm.splitlines():
        k, _, v = linea.partition(": ")
        meta[k] = v.strip().strip('"')
    pos = [(m.start(), m.end(), m) for m in RE_PARTE.finditer(resto)]
    partes = []
    for i, (s, e, m) in enumerate(pos):
        fin = pos[i + 1][0] if i + 1 < len(pos) else len(resto)
        txt = resto[e:fin]
        # la cola (promulgacion, anexos) pertenece a la ultima parte: cortarla
        txt = re.split(r"\n<!-- promulgacion -->", txt)[0]
        partes.append({"idparte": m.group(1), "tipo": m.group(2), "nombre": m.group(3),
                       "trans": m.group(4) == "si", "derog": m.group(5) == "si",
                       "version": m.group(6), "nivel": int(m.group(7)), "texto": txt.strip()})
    enc = re.search(r"<!-- encabezado -->\n(.*?)(?=\n<!-- parte:|\Z)", resto, re.S)
    enc = enc.group(1).strip() if enc else ""
    prom = re.search(r"<!-- promulgacion -->\n(.*?)(?=\n<!-- anexo:|\Z)", resto, re.S)
    prom = prom.group(1).strip() if prom else ""
    return meta, partes, enc, prom


# ---------------------------------------------------------------- ids
def clasificar(p):
    t = sin_tildes(p["tipo"]).lower()
    if t.startswith("articulo transitorio") and not p["nombre"].strip():
        return "titulo"  # encabezado "ARTICULOS TRANSITORIOS" (el articulo propiamente tal es otra parte)
    if t.startswith("articulo"):
        return "articulo"
    if t.startswith("doble"):
        return "salto"
    if t == "paragrafo":
        return "parrafo"
    if t in ("titulo", "capitulo", "parrafo", "libro", "seccion"):
        return t
    return "titulo"  # cualquier otra division se trata como nivel de titulo (p. ej. "Parte")


def id_estructura(p, tipo, padre_id, slug, usados):
    primera0 = p["texto"].split("\n\n")[0].strip().lstrip('"«“ ')
    if p["trans"] or re.match(r"(?i)^(art[ií]culos?|disposiciones?)\s+transitori[oa]s?\b", sin_tildes(primera0)):
        return f"{slug}-transitorios"
    primera = p["texto"].split("\n\n")[0].strip().lstrip('"«“ ')
    primera_n = sin_tildes(primera)
    m = re.match(r"(?i)^(titulo|capitulo|parrafo|paragrafo|libro|seccion)\s+([^\s]+)(\s+(bis|ter))?", primera_n)
    abrev = {"titulo": "titulo", "capitulo": "cap", "parrafo": "parrafo", "libro": "libro", "seccion": "seccion"}[tipo]
    if m:
        tok = m.group(2).strip(".-:°º")
        n = romano(tok) if re.fullmatch(r"[ivxlc]+", tok.lower()) else None
        if n is None and re.fullmatch(r"\d+", re.sub(r"[°º]", "", tok)):
            n = int(re.sub(r"[°º]", "", tok))
        etiqueta = str(n) if n is not None else slug_txt(tok)
        if m.group(3):
            etiqueta += "-" + m.group(4).lower()
        parte = f"{abrev}-{etiqueta}"
    else:
        parte = f"{abrev}-{slug_txt(primera)[:30]}"
    base = f"{padre_id}-{parte}" if tipo in ("capitulo", "parrafo", "seccion") and padre_id != slug else f"{slug}-{parte}"
    if tipo in ("capitulo", "parrafo", "seccion") and padre_id != slug and padre_id.endswith("-transitorios"):
        base = f"{slug}-{parte}"
    return base


def titulo_estructura(p):
    return " ".join(x.strip() for x in p["texto"].split("\n\n")[:3] if x.strip())


def id_articulo(p, slug):
    nombre = re.sub(r"(?i)\s+transitorios?$", "", p["nombre"].strip())
    if not nombre and p["trans"]:
        return f"{slug}-transitorio-unico", "Artículo transitorio"
    if not slug_txt(nombre):
        # articulo sin numero en la fuente (BCN lo rotula "Artículo..."; p. ej. el agregado al final del DFL 2)
        pref = f"{slug}-transitorio-" if p["trans"] else f"{slug}-"
        return f"{pref}articulo-sin-numero", "Artículo sin número" + (" transitorio" if p["trans"] else "")
    n = None if re.match(r"^\d", nombre) else ordinal_a_numero(nombre.split(" ")[0] if " " not in nombre else nombre)
    if p["trans"]:
        pref = f"{slug}-transitorio-"
        return pref + (str(n) if n else num_slug(nombre)), f"Artículo {nombre} transitorio" if not n else f"Artículo {n}° transitorio"
    if n is not None:
        return f"{slug}-articulo-{slug_txt(nombre)}", f"Artículo {nombre}"
    return f"{slug}-{num_slug(nombre)}", f"Artículo {re.sub(r'(?i)bis', 'bis', nombre)}"


# ---------------------------------------------------------------- citas
NUM = r"\d+(?:\.\d+)*[°º]?(?:\s+(?:bis|ter|qu[aá]ter|quinquies|sexies)(?:\s+[A-Z]\b)?)?"
RE_ART = re.compile(
    r"(?<![A-Za-zÁÉÍÓÚáéíóú])(?:art[íi]culos?|arts?\.)\s+(" + NUM + r"(?:\s*(?:,|y|e|o|u|al|a)\s*(?:los\s+|las\s+)?(?:art[íi]culos?\s+)?" + NUM + r")*)"
    r"(\s+transitorios?)?", re.I)
RE_TOK = re.compile(NUM)
OWNERS = [
    ("lguc", re.compile(r"Ley General de Urbanismo y Construcciones|\bLGUC\b|decreto con fuerza de ley\s+(?:N[°ºo.]*\s*)?458\b|D\.?F\.?L\.?\s*(?:N[°ºo.]*\s*)?458\b", re.I)),
    ("oguc", re.compile(r"Ordenanza General(?: de Urbanismo y Construcciones)?|\bOGUC\b", re.I)),
    ("self", re.compile(r"\b(?:esta|la presente|presente) (?:ley|norma)\b|\b(?:este|el presente) (?:reglamento|decreto)\b", re.I)),
    ("ley", re.compile(r"\bley(?: org[aá]nica constitucional)?(?: de [A-ZÁÉÍÓÚa-z ]{3,40}?)?,?\s*(?:N[°ºo.]*\s*|n[úu]mero\s+)?(\d{1,2}\.\d{3})\b", re.I)),
    ("dl", re.compile(r"\bdecreto ley\s+(?:N[°ºo.]*\s*)?(\d[\d.]*)", re.I)),
    ("dfl", re.compile(r"\bdecreto con fuerza de ley\s+(?:N[°ºo.]*\s*)?(\d[\d.]*)", re.I)),
    ("ds", re.compile(r"\bdecreto(?: supremo)?\s+(?:N[°ºo.]*\s*)?(\d[\d.]*)", re.I)),
    ("codigo", re.compile(r"\b(C[óo]digo (?:Civil|Tributario|Penal|de Aguas|Sanitario|del Trabajo|de Procedimiento Civil|Procesal Penal|Org[áa]nico de Tribunales)|Constituci[óo]n Pol[íi]tica(?: de la Rep[úu]blica)?|Ley sobre Impuesto a la Renta)", re.I)),
    ("baseley", re.compile(r"\b(?:de la|la) ley\b(?!\s*(?:org|gene|N|n[úu]m|\d))", re.I)),
]
VERBOS_MOD = re.compile(r"(?i)^\W*(?:art[íi]culo[^.\-:]{0,30}[.\-:]+\s*)?(?:mod[ií]f[ií]case|introd[uú]cense|incorp[oó]ranse|agr[eé]gase|agr[eé]ganse|reempl[aá]zase|sustit[uú]yese|intercal[aá]se|d[eé]jase|suprímese|reempl[aá]zanse|sustit[uú]yense|agr[eé]gase|incorp[oó]rase|modif[ií]canse|d[eé]rog[aá]se)")


def etiqueta_owner(kind, m):
    if kind in ("ley",):
        return f"Ley {m.group(1)}"
    if kind == "dl":
        return f"Decreto ley {m.group(1)}"
    if kind == "dfl":
        return f"DFL {m.group(1)}"
    if kind == "ds":
        return f"Decreto {m.group(1)}"
    if kind == "codigo":
        return m.group(1)
    return None


def buscar_owner(ventana, cfg):
    """Primer duenio mencionado en la ventana: devuelve (tipo, etiqueta) o None."""
    mejor = None
    for kind, rx in OWNERS:
        m = rx.search(ventana)
        if m and (mejor is None or m.start() < mejor[0]):
            mejor = (m.start(), kind, m)
    if not mejor:
        return None
    _, kind, m = mejor
    if kind == "ley" and cfg["propia"] and m.group(1) == cfg["propia"]:
        return ("self", None)
    if kind == "ley" and m.group(1) == "21.442" and cfg["slug"] != "ley-21442":
        return ("ley-21442", None)
    if kind == "baseley":
        return (cfg["ley_base"] or "self", None) if cfg["ley_base"] else ("self", None)
    if kind in ("ley", "dl", "dfl", "ds", "codigo"):
        if kind == "dfl" and m.group(1) == "458":
            return ("lguc", None)
        return ("ext", etiqueta_owner(kind, m))
    return (kind, None)


def tok_id(tok):
    """'26° bis' -> '26-bis'; '5.1.2' se conserva con puntos (ids OGUC)."""
    t = sin_tildes(tok.lower()).replace("°", "").replace("º", "").strip().strip(".")
    return re.sub(r"[^a-z0-9.]+", "-", t).strip("-")


def id_ext(owner, tok, trans):
    n = tok_id(tok)
    if owner == "lguc":
        return f"lguc-transitorio-{n}" if trans else f"lguc-{n}"
    if owner == "oguc":
        return f"oguc-transitorio-{n}" if trans else f"oguc-{n}"
    return None


def extraer_citas(texto, mi_id, cfg, existentes):
    """Devuelve (cita, cita_externa)."""
    cita, ext = [], []
    plano = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", texto)
    plano = " ".join(plano.split())
    modif = VERBOS_MOD.match(plano)
    defecto = ("self", None)
    if modif:
        d = buscar_owner(plano[:400], cfg)
        if d:
            defecto = d
    for m in RE_ART.finditer(plano):
        if m.start() <= 2:  # el rotulo del propio articulo ("Artículo 5°.-")
            continue
        ventana = plano[m.end(): m.end() + 110]
        ventana = re.split(r"[;:]|\.(?:\s|$)", ventana)[0]
        owner = buscar_owner(ventana, cfg) or defecto
        trans = bool(m.group(2))
        for tok in RE_TOK.findall(m.group(1)):
            tok = tok.strip()
            kind, etq = owner
            puntos = re.fullmatch(r"\d+\.\d+\.\d+.*", tok) is not None
            if kind == "self" and puntos:
                kind = "oguc"
            if kind == "self":
                n = tok_id(tok)
                cand = f"{cfg['slug']}-transitorio-{n}" if trans else f"{cfg['slug']}-{n}"
                if cand in existentes and cand != mi_id:
                    cita.append(cand)
            elif kind in ("lguc", "oguc"):
                cita.append(id_ext(kind, tok, trans))
            elif kind == "ley-21442":
                n = tok_id(tok)
                cita.append(f"ley-21442-transitorio-{n}" if trans else f"ley-21442-{n}")
            elif kind == "ext" and etq:
                ext.append(f"{etq}, art. {tok.strip('°º')}{' transitorio' if trans else ''}")
    # menciones sueltas de otras normas
    for kind, rx in OWNERS:
        if kind in ("ley", "dl", "dfl", "ds", "codigo"):
            for m in rx.finditer(plano):
                if kind == "ley" and cfg["propia"] and m.group(1) == cfg["propia"]:
                    continue
                if kind == "ley" and m.group(1) == "21.442" and cfg["slug"] != "ley-21442":
                    cita.append("ley-21442")
                    continue
                if kind == "dfl" and m.group(1) == "458":
                    continue
                ext.append(etiqueta_owner(kind, m))
    for m in re.finditer(r"\bNCh\s?\d+(?:[-.]\w+)?", plano):
        ext.append(re.sub(r"NCh\s?", "NCh ", m.group(0)))

    def unicos(xs):
        vistos, out = set(), []
        for x in xs:
            if x and x not in vistos:
                vistos.add(x)
                out.append(x)
        return out
    cita = unicos(cita)
    # la mencion suelta "Decreto N" no debe duplicar las que ya llevan articulo
    ext = unicos(ext)
    base = {e.split(", art.")[0] for e in ext if ", art." in e}
    ext = [e for e in ext if ", art." in e or e not in base]
    return cita, ext


# ---------------------------------------------------------------- escritura
def cabecera(d):
    l = ["---", f"id: {d['id']}", f"tipo: {d['tipo']}", f"fuente: {q(d['fuente'])}", f"titulo: {q(d['titulo'])}"]
    if d.get("padre"):
        l.append(f"padre: {d['padre']}")
    l += [f"vigencia: {d['vigencia']}", f"version: {q(d['version'])}", 'resumen: ""', "palabras_clave: []", "relaciones:"]
    l.append(f"  cita: {lista(d['cita'])}")
    l.append(f"  cita_externa: {lista(d['cita_externa'])}")
    if d["tipo"] == "articulo":
        l.append(f"modificaciones: {lista(d.get('modificaciones', []))}")
    l.append("---")
    return "\n".join(l) + "\n"


PIE = "\n<!-- generado:inicio -->\n<!-- generado:fin -->\n"


def _palabras(s):
    """Palabras de un texto sin comentarios HTML, <br> ni sintaxis de tabla (para comparar parches)."""
    s = re.sub(r"<!--.*?-->|<br>", " ", s, flags=re.S)
    s = re.sub(r"\|\s*-{3,}\s*(?=\|)", " ", s)
    return sorted(w for w in re.split(r"[\s|]+", s) if w and not re.fullmatch(r"-{3,}", w))


def aplicar_parche_tabla(nid, texto, parches):
    """Sustituye, desde el marcador `desde` hasta el final del texto, el bloque aplanado por una tabla Markdown.
    Exige que las palabras (como multiconjunto) sean las mismas: solo cambia la disposicion, no el texto."""
    pa = parches.get(nid)
    if not pa:
        return texto
    i = re.search(re.escape(pa["desde"]).replace(r"\ ", r"\s+"), texto)
    if not i:
        sys.exit(f"ERROR: parche de tabla de {nid}: no se encuentra el marcador {pa['desde']!r}")
    if _palabras(texto[i.start():]) != _palabras(pa["tabla"]):
        a, b = _palabras(texto[i.start():]), _palabras(pa["tabla"])
        from collections import Counter
        ca, cb = Counter(a), Counter(b)
        sys.exit(f"ERROR: parche de tabla de {nid} altera palabras. Solo en oficial: {dict(ca - cb)}; solo en tabla: {dict(cb - ca)}")
    return texto[:i.start()].rstrip() + "\n\n" + pa["tabla"].strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--fuente")
    ap.add_argument("--ley-base", default="")
    ap.add_argument("--propia", default="")
    ap.add_argument("--nota", default="", help="nota no oficial para el nodo raiz (seccion Notas)")
    ap.add_argument("--limpiar", action="store_true", help="borra los .md previos de la carpeta de la norma")
    a = ap.parse_args()
    slug = a.slug
    meta, partes, enc, prom = leer(slug)
    fuente = a.fuente or meta["norma"]
    f_ver = meta["fecha_version_consolidada_bcn"]
    version = f"BCN versión consolidada al {f_ver} (descargada {meta['fecha_descarga']})"
    cfg = {"slug": slug, "ley_base": a.ley_base, "propia": a.propia}
    carpeta = RAIZ / "nodos" / "leyes" / slug
    carpeta.mkdir(parents=True, exist_ok=True)
    if a.limpiar:
        for f in carpeta.glob("*.md"):
            f.unlink()

    # pasada 1: ids, jerarquia
    nodos, pila, usados = [], [], {}
    raiz = {"id": slug, "tipo": "estructura", "titulo": f"{meta['norma']}: {meta['titulo']}", "padre": None,
            "hijos": [], "texto": enc, "vigencia": "vigente", "cola": prom, "kind": "raiz"}
    nodos.append(raiz)
    pila.append((-1, raiz))
    for p in partes:
        k = clasificar(p)
        if k == "salto":
            continue
        while pila and pila[-1][0] >= p["nivel"]:
            pila.pop()
        padre = pila[-1][1]
        derog = p["derog"] or bool(re.match(r'^\W*(?:art[íi]culo[^.\-:]*[.\-:]*\s*)?derogad[oa]\.?\W*$', p["texto"], re.I)) \
            or bool(re.search(r"(?i)^\W*art[íi]culo [^\n]{0,25}(?:derogado|suprimido)\W*$", p["texto"]))
        if k == "articulo":
            nid, tit = id_articulo(p, slug)
            nodo = {"id": nid, "tipo": "articulo", "titulo": tit, "padre": padre["id"], "texto": p["texto"],
                    "vigencia": "derogado" if derog else "vigente", "version_art": p["version"], "kind": "art", "p": p, "hijos": []}
        else:
            nid = id_estructura(p, k, padre["id"], slug, usados)
            nodo = {"id": nid, "tipo": "estructura", "titulo": titulo_estructura(p), "padre": padre["id"],
                    "texto": p["texto"], "vigencia": "vigente", "kind": k, "hijos": [], "p": p}
        if nid in usados:
            usados[nid] += 1
            nid2 = f"{nid}-dup{usados[nid]}"
            print(f"AVISO: id duplicado {nid} -> {nid2}", file=sys.stderr)
            nodo["id"] = nid = nid2
        usados.setdefault(nid, 1)
        padre["hijos"].append(nodo)
        nodos.append(nodo)
        pila.append((p["nivel"], nodo))
    # secciones extra (no vienen en BCN) declaradas en el archivo de parches
    pf = RAIZ / "herramientas" / "parches_tablas" / f"{slug}.json"
    parches = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}
    for sx in parches.get("_secciones", []):
        nodo = {"id": sx["id"], "tipo": "seccion", "titulo": sx["titulo"], "padre": raiz["id"], "texto": sx["texto"],
                "vigencia": "vigente", "kind": "seccion", "hijos": [], "p": None}
        raiz["hijos"].append(nodo)
        nodos.append(nodo)
    existentes = {n["id"]: n for n in nodos}
    existentes_cortos = {n["id"]: n for n in nodos}

    # parches de tabla por id (herramientas/parches_tablas/<slug>.json): el XML de BCN aplana las tablas

    # pasada 2: escribir
    total_art = 0
    for n in nodos:
        txt = aplicar_parche_tabla(n["id"], n["texto"], parches)
        txt = re.sub(r"\(\.\./\.\./nodos/leyes/[^/]+/img/", "(img/", txt)
        cita, ext = extraer_citas(n["texto"], n["id"], cfg, existentes_cortos) if n["kind"] != "raiz" else ([], [])
        d = {"id": n["id"], "tipo": n["tipo"], "fuente": fuente, "titulo": n["titulo"], "padre": n["padre"],
             "vigencia": n["vigencia"], "version": version, "cita": cita, "cita_externa": ext}
        if n["tipo"] == "articulo":
            total_art += 1
            d["modificaciones"] = [f"Texto vigente desde {n['version_art']} según BCN"] if n["version_art"] != meta["fecha_publicacion"] else []
        cuerpo = ["## Texto literal", ""]
        if n["kind"] == "raiz":
            if txt:
                cuerpo += [txt, ""]
        else:
            cuerpo += [txt if txt else "(sin texto)", ""]
        if n["hijos"]:
            cuerpo += ["## Contenido", ""]
            for h in n["hijos"]:
                etq = h["titulo"] if h["tipo"] == "articulo" else h["titulo"]
                cuerpo.append(f"- [[{h['id']}]] {etq}" + (" (derogado)" if h["vigencia"] == "derogado" else ""))
            cuerpo.append("")
        if n["kind"] == "raiz" and n["cola"]:
            cuerpo += ["## Promulgación (texto literal)", "", n["cola"], ""]
        if n["kind"] == "raiz" and a.nota:
            cuerpo += ["## Notas", "", "> [Nota no oficial: " + a.nota + "]", ""]
        (carpeta / f"{n['id']}.md").write_text(cabecera(d) + "\n" + "\n".join(cuerpo) + PIE, encoding="utf-8")

    # verificacion
    arts = [n for n in nodos if n["kind"] == "art" and not n["p"]["trans"]]
    trans = [n for n in nodos if n["kind"] == "art" and n["p"]["trans"]]
    nums = sorted({int(re.match(r"\d+", slug_txt(n["p"]["nombre"])).group(0)) for n in arts if re.match(r"\d", n["p"]["nombre"])})
    saltos = [x for x in range(nums[0], nums[-1] + 1) if x not in nums] if nums else []
    print(f"{slug}: {len(nodos)} nodos ({total_art} artículos: {len(arts)} permanentes, {len(trans)} transitorios; "
          f"{len(nodos) - total_art} estructura); derogados: {sum(1 for n in nodos if n['vigencia'] == 'derogado')}")
    print(f"  artículos numerados {nums[0] if nums else '-'}..{nums[-1] if nums else '-'}; saltos: {saltos or 'ninguno'}")


if __name__ == "__main__":
    main()
