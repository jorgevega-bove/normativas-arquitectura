#!/usr/bin/env python3
"""Divide la LGUC (consolidada MINVU) en nodos, un archivo por artículo.

Uso:
  python3 herramientas/dividir_lguc.py              # genera nodos/lguc/*.md
  python3 herramientas/dividir_lguc.py --verificar  # fidelidad y numeración (no escribe)

Reproducible: borra y regenera los lguc*.md de nodos/lguc/.
Decisiones (ver informe): las llamadas a nota se quitan del texto y las notas
del pie de cada página pasan a `modificaciones` del artículo donde estaba la llamada.
"""
import re, sys, difflib, collections
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = next((RAIZ / 'fuentes/lguc').glob('LGUC-MINVU-*.md'))
SALIDA = RAIZ / 'nodos/lguc'
VERSION = 'LGUC MINVU act. 21-10-2026 (incorpora Ley 21.826, D.O. 24.06.2026)'
PAG_TEXTO = 11          # primera página con texto de la ley
PAG_TRANSITORIOS = 147  # primera página de los artículos transitorios
SUFIJOS = r'(?:bis|ter|qu[aá]ter|quinquies|sexies|septies|octies|nonies|decies|undecies|duodecies)'
ROMANOS = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10}
# Números de transitorio que ya no corresponden a un nodo y se reservan para no renumerar los
# siguientes (los ids son correlativos nuestros y otros nodos los citan).
# 34: era el "Artículo 1°" citado que la Ley 20.772 pone en lugar del art. 1° de la Ley 20.671;
#     ese texto es parte del art. 1° de la Ley 20.772 (lguc-transitorio-33).
TRANSITORIOS_RESERVADOS = {34}
ORDINALES = ['primero', 'segundo', 'tercero', 'cuarto', 'quinto', 'sexto', 'séptimo', 'octavo', 'noveno', 'décimo']

# erratas evidentes del original (se marcan, no se corrigen): fragmento exacto -> mensaje

# ------------------------------------------------------------------ lectura
def leer_paginas():
    t = FUENTE.read_text(encoding='utf-8')
    partes = re.split(r'<!-- página (\d+) -->', t)
    return {int(partes[i]): partes[i + 1].split('\n') for i in range(1, len(partes), 2)}

def separar_notas(lineas):
    """(cuerpo, {n: texto}) usando la última línea 'nota 1' como inicio del bloque de notas."""
    idx = None
    for j in range(len(lineas) - 1, -1, -1):
        if re.match(r'^1(?:\s+(?=\S)|$)', lineas[j]) and not re.match(r'^1\s*[°º.)]', lineas[j]):
            idx = j
            break
    if idx is None:
        return lineas, {}
    cuerpo, nt = lineas[:idx], lineas[idx:]
    bloques, k = [], 0
    for l in nt:
        m = re.match(r'^(\d{1,2})(?:\s+(\S.*))?$', l)
        if m and int(m.group(1)) == k + 1:
            k += 1
            bloques.append([m.group(2)] if m.group(2) else [])
        elif l.strip() and bloques:
            bloques[-1].append(l.strip())
    return cuerpo, {i: re.sub(r'\*\*', '', ' '.join(b)).strip() for i, b in enumerate(bloques, 1)}

CABECERAS = [re.compile(p) for p in (
    r'^AR[TC]?[IÍ]CULOS TRANSITORIOS( Y OTRAS MATERIAS RELACIONADAS CON LA LEY GENERAL DE( URBANISMO Y)?)?$',
    r'^ARTICULOS$', r'^I TRANSITORIOS$', r'^CONSTRUCCIONES\.?$', r'^URBANISMO Y CONSTRUCCIONES\.?$',
    r'^TITULO$', r'^I (IV|V): .*$', r'^TITULO IV: DE LAS VIVIENDAS ECONOMICAS$')]

def quitar_cabeceras(L):
    """Quita encabezados corridos de página (solo en las primeras 3 líneas con texto)."""
    out, vistos = [], 0
    for l in L:
        if l.strip():
            vistos += 1
            if vistos <= 3 and any(p.match(l.strip()) for p in CABECERAS):
                continue
        out.append(l)
    return out

# ------------------------------------------------------------------ llamadas a nota
STOP = re.compile(r'(art[ií]culos?|n[°ºo]|n[úu]meros?|incisos?|letras?|ley|leyes|hasta|entre|ni|p[áa]rrafo|cap[íi]tulo|t[íi]tulo|decreto|D\.?S\.?|DFL|numeral|numerales|al|del|el|la|las|los|con|por|en|a)$', re.I)
LETRA = 'A-Za-zÁÉÍÓÚáéíóúñÑ'

def quitar_llamadas(lineas, notas, pag, registro):
    """lineas -> [(texto, [llamadas])]. Quita llamadas a nota y las registra."""
    usados = set()
    res = []
    for l in lineas:
        s = l.rstrip()
        llam = []
        if re.fullmatch(r'\s*\d{1,2}\s*', s) and int(s) in notas and int(s) not in usados:
            v = int(s); llam = [v]; usados.add(v); registro.append((pag, v, 'sola', s.strip())); s = ''
        else:
            toks = s.split(' ')
            nums = []
            while toks and re.fullmatch(r'\d{1,2}\.?', toks[-1]) and (toks[-1].endswith('.') <= (not nums)) \
                    and int(toks[-1].rstrip('.')) in notas and int(toks[-1].rstrip('.')) not in usados:
                nums.insert(0, int(toks.pop().rstrip('.')))
            pegada = None
            if toks:
                m = re.fullmatch(rf'(.*[{LETRA})\].,;:])(\d{{1,2}})\.?', toks[-1])
                if m and not re.search(r'\d[.,]?$', m.group(1)[-2:]) and int(m.group(2)) in notas:
                    toks[-1] = m.group(1); nums.insert(0, int(m.group(2))); pegada = True
            ok = bool(nums) and all(v in notas and v not in usados for v in nums) and len(set(nums)) == len(nums)
            if ok and not pegada and toks:
                w = toks[-1]
                if not re.search(r'[.,;:)]$', w) and STOP.fullmatch(w.strip('.,;:()')):
                    ok = False
            if ok and not toks:
                ok = False
            if ok:
                llam = nums; usados.update(nums)
                registro.extend((pag, v, 'fin', ' '.join(toks)[-30:] + ' <' + ' '.join(map(str, nums)) + '>') for v in nums)
                s = ' '.join(toks).rstrip()
        fin = bool(llam) and bool(re.search(r'[.:;]$', s.rstrip())) and not re.fullmatch(r'\s*', s)
        res.append([s, llam, fin])
    # llamadas a mitad de línea para las notas sin asignar
    for v in sorted(set(notas) - usados):
        for it in res:
            s = it[0]
            m = re.search(rf'(?<=[{LETRA}.,;:)])\s+({v})(?=\s*[,;:]|\s+[A-Za-záéíóúñ(])', s) or \
                re.search(rf'(?<=\d\.)({v})$', s) or \
                re.search(rf'(?<=[a-záéíóúñ])({v})(?=\s+[a-záéíóúñ])', s)
            if m:
                w = re.findall(r'(\S+)\s+$', s[:m.start() + 1] + ' ')
                if w and STOP.fullmatch(w[-1].strip('.,;:()')):
                    continue
                it[0] = s[:m.start()] + s[m.end(1):]
                it[1].append(v); usados.add(v)
                registro.append((pag, v, 'medio', s[max(0, m.start() - 30): m.end() + 20]))
                break
    return res, sorted(set(notas) - usados)

def flujo():
    """Devuelve lista de dicts {t, pag, llam:[(n,texto)]} en orden, y diagnósticos."""
    paginas = leer_paginas()
    items, reg, sin_llamada = [], [], []
    for p in sorted(paginas):
        if p < PAG_TEXTO:
            continue
        cuerpo, notas = separar_notas(quitar_cabeceras(paginas[p]))
        res, libres = quitar_llamadas(cuerpo, notas, p, reg)
        if libres:
            sin_llamada.append((p, libres))
        for s, llam, fin in res:
            items.append({'t': s, 'pag': p, 'llam': [(n, notas[n]) for n in llam], 'fin': fin})
        for n in libres:   # nota sin llamada localizada: se asocia al último texto de la página
            for it in reversed(items):
                if it['pag'] == p and it['t'].strip():
                    it['llam'].append((n, notas[n])); break
    return items, reg, sin_llamada


# ------------------------------------------------------------------ segmentación
RE_TIT = re.compile(r'^TITULO\s+(FINAL|[IVX]+)\b\s*(.*)$')
RE_CAP = re.compile(r'^CAP[IÍ]TULO\s+([IVX]+)\b\s*(.*)$')
RE_PAR = re.compile(r'^PARRAFO\s+(PRELIMINAR|\d+)\s*[º°]?(?:\s*[.\-–])*\s*(.*)$')
RE_ART = re.compile(r'^(?:\*\*)?(Art[ií]culo\s+(\d{1,3})\s*[º°ª]?\s*((?i:' + SUFIJOS + r')(?:\s+[A-Z]\b\)?)?)?\s*(?:[.\-–]\s*)+)(?:\*\*)?\s*(.*)$')
RE_ART_TXT = re.compile(r'^(?:\*\*)?(Art[ií]culo\s+((?i:transitorio|[úu]nico|primero|segundo|tercero|cuarto|quinto|sexto|s[eé]ptimo|octavo|noveno|d[eé]cimo))\s*(?:[.\-–]\s*)+)(?:\*\*)?\s*(.*)$')
RE_ART_SIN_GUION = re.compile(r'^(Art[ií]culo\s+(\d{1,3})\s+((?i:' + SUFIJOS + r'))\.)\s+(\S.*)$')   # "Artículo 28 undecies. Observatorios..."
RE_GRUPO = re.compile(r'^(Disposici[oó]n(?:es)?\b|Prorroga\b)')
ITEM = re.compile(r'^(?:[a-z]|[ivx]{1,4}|\d{1,2})\)\s|^\d{1,2}[°º]\s|^\d{1,2}\.\s+[A-ZÁÉÍÓÚ]|^[A-Z]\)\s')

def norm_sufijo(suf):
    if not suf:
        return '', ''
    p = suf.replace(')', '').split()
    palabra = p[0].lower().replace('á', 'a')
    letra = p[1] if len(p) > 1 else ''
    return palabra, letra

def id_articulo(num, suf):
    palabra, letra = norm_sufijo(suf)
    partes = ['lguc', str(int(num))] + ([palabra] if palabra else []) + ([letra.lower()] if letra else [])
    return '-'.join(partes)

def titulo_articulo(num, suf):
    palabra, letra = norm_sufijo(suf)
    t = f'Artículo {int(num)}'
    if palabra:
        t += ' ' + palabra.replace('quater', 'quáter')
    if letra:
        t += ' ' + letra + (')' if ')' in suf else '')
    return t

def clave_orden(num, suf):
    ords = ['', 'bis', 'ter', 'quater', 'quinquies', 'sexies', 'septies', 'octies', 'nonies', 'decies', 'undecies', 'duodecies']
    palabra, letra = norm_sufijo(suf)
    return (int(num), ords.index(palabra) if palabra in ords else 99, letra)

class Nodo:
    def __init__(s, **kw):
        s.__dict__.update(dict(lineas=[], mods=[], hijos=[], padre=None, pag=None, vigencia='vigente'))
        s.__dict__.update(kw)

def segmentar():
    items, reg, _ = flujo()
    nodos, orden, avisos = {}, [], []
    estado = {'tit': None, 'cap': None, 'par': None}
    actual = None          # artículo que recibe texto
    cab = None             # estructura cuyo nombre se está leyendo
    modo_nombre = None     # 'esperando' | 'leyendo'
    grupo = None           # encabezado de grupo de transitorios en lectura
    grupo_listo = None
    n_trans = 0
    prev_blank = True
    ultimo = None

    def agregar(n):
        if n.id in nodos:
            avisos.append('id duplicado ' + n.id)
        nodos[n.id] = n; orden.append(n.id)

    def es_estructura(s):
        return bool(RE_TIT.match(s) or RE_CAP.match(s) or RE_PAR.match(s) or RE_ART.match(s) or RE_ART_TXT.match(s) or RE_ART_SIN_GUION.match(s))

    for it in items:
        t, pag = it['t'], it['pag']
        s = t.strip()
        mods = [txt for _, txt in it['llam']]
        transit = pag >= PAG_TRANSITORIOS
        # ---- lectura del nombre de una estructura
        if cab is not None:
            if not s:
                cab.mods += mods
                if modo_nombre == 'leyendo':
                    cab = None
                prev_blank = True
                continue
            if not es_estructura(s):
                cab.nombre.append(s); cab.raw.append(s); cab.mods += mods; modo_nombre = 'leyendo'
                continue
            cab = None
        # ---- encabezados de estructura
        if s and not transit or (s and pag == PAG_TRANSITORIOS and False):
            m = RE_TIT.match(s)
            if m and not s.startswith('TITULO IV:'):
                clave = m.group(1)
                cid = 'lguc-titulo-final' if clave == 'FINAL' else f'lguc-titulo-{ROMANOS[clave]}'
                if estado['tit'] == cid and actual is None:
                    nodos[cid].mods += mods; nodos[cid].raw.append(s); cab = nodos[cid]; modo_nombre = 'esperando'; continue
                n = Nodo(id=cid, tipo='estructura', nivel='titulo', rotulo='TÍTULO ' + clave, nombre=[], raw=[s], pag=pag, padre='lguc', mods=list(mods))
                if m.group(2).strip():
                    n.nombre.append(m.group(2).strip())
                agregar(n); estado.update(tit=cid, cap=None, par=None); actual = None
                cab = n; modo_nombre = 'leyendo' if n.nombre else 'esperando'
                continue
            m = RE_CAP.match(s)
            if m and estado['tit']:
                cid = f"{estado['tit']}-cap-{ROMANOS[m.group(1)]}"
                n = Nodo(id=cid, tipo='estructura', nivel='capitulo', rotulo='CAPÍTULO ' + m.group(1), nombre=[], raw=[s], pag=pag, padre=estado['tit'], mods=list(mods))
                if m.group(2).strip():
                    n.nombre.append(m.group(2).strip())
                agregar(n); estado.update(cap=cid, par=None); actual = None
                cab = n; modo_nombre = 'leyendo' if n.nombre else 'esperando'
                continue
            m = RE_PAR.match(s)
            if m and estado['cap']:
                cl = m.group(1)
                cid = f"{estado['cap']}-parrafo-{'preliminar' if cl == 'PRELIMINAR' else cl}"
                n = Nodo(id=cid, tipo='estructura', nivel='parrafo', rotulo='PÁRRAFO ' + ('PRELIMINAR' if cl == 'PRELIMINAR' else cl + 'º'), nombre=[], raw=[s], pag=pag, padre=estado['cap'], mods=list(mods))
                if m.group(2).strip():
                    n.nombre.append(m.group(2).strip())
                agregar(n); estado['par'] = cid; actual = None
                cab = n; modo_nombre = 'leyendo' if (n.nombre or mods) else 'esperando'
                continue
        # ---- grupos de transitorios ("Disposición transitoria de la Ley ...")
        if transit:
            if grupo is None and s and prev_blank and RE_GRUPO.match(s):
                grupo = Nodo(lineas=[], mods=[])
            if grupo is not None:
                if s and (RE_ART.match(s) or RE_ART_TXT.match(s)):
                    grupo_listo, grupo = grupo, None      # el artículo cierra el grupo; sigue el flujo normal
                else:
                    grupo.lineas.append((s, pag, it['fin'])); grupo.mods += mods; prev_blank = not s
                    continue
        # ---- artículos
        hdr = None
        if s:
            if not transit:
                m = RE_ART.match(s) or RE_ART_SIN_GUION.match(s)
                if m:
                    num, suf = m.group(2), (m.group(3) or '')
                    hdr = (id_articulo(num, suf), titulo_articulo(num, suf), clave_orden(num, suf), m.group(1), m.group(4))
            else:
                m = RE_ART.match(s)
                if m:
                    tx = f'Artículo {int(m.group(2))}' + (f' {m.group(3)}' if m.group(3) else '')
                    hdr = ('T', tx, None, m.group(1), m.group(4))
                else:
                    m = RE_ART_TXT.match(s)
                    if m:
                        hdr = ('T', 'Artículo ' + m.group(2).lower(), None, m.group(1), m.group(3))
        if hdr and hdr[0] == 'T' and actual is not None and actual.id.startswith('lguc-transitorio-'):
            # texto de reemplazo citado: "Reemplázase el artículo 1° de la Ley N°20.671 … por el siguiente:"
            # seguido de "**Artículo 1°.-** …" (el artículo nuevo es parte del mismo artículo modificatorio)
            previa = next((x[0] for x in reversed(actual.lineas) if x[0].strip()), '')
            if re.search(r'\bpor (?:el|los) siguientes?\s*:\s*$', previa):
                hdr = None
        if hdr:
            if hdr[0] == 'T':
                n_trans += 1
                while n_trans in TRANSITORIOS_RESERVADOS:
                    n_trans += 1
                n = Nodo(id=f'lguc-transitorio-{n_trans}', tipo='articulo', titulo=f'Artículo transitorio {n_trans}',
                         pag=pag, padre='lguc-transitorios', lineas=[], mods=[], origen=None, clave=None)
                if grupo_listo:
                    n.origen = ' '.join(x[0] for x in grupo_listo.lineas if x[0])
                    n.lineas += grupo_listo.lineas + [('', pag, False)]
                    n.mods += grupo_listo.mods
                    grupo_listo = None
                elif n_trans > 1:
                    previo = next(i for i in reversed(orden) if i.startswith('lguc-transitorio-'))
                    n.origen = nodos[previo].origen
                n.sub = hdr[1]
            else:
                n = Nodo(id=hdr[0], tipo='articulo', titulo=hdr[1], clave=hdr[2], pag=pag, padre=estado['par'] or estado['cap'] or estado['tit'], lineas=[], mods=[])
                if ultimo and ultimo >= hdr[2]:
                    avisos.append(f'numeración no creciente: {hdr[0]} tras {ultimo}')
                ultimo = hdr[2]
            n.lineas.append(('**' + hdr[3].strip() + '**' + (' ' + hdr[4] if hdr[4] else ''), pag, it['fin']))
            n.mods += mods
            agregar(n); actual = n; prev_blank = False
            continue
        # ---- continuación
        if actual is None:
            if s:
                avisos.append(f'texto sin artículo (pág. {pag}): {s[:70]}')
            continue
        actual.lineas.append((s, pag, it['fin']))
        actual.mods += mods
        prev_blank = not s
    return nodos, orden, avisos

# ------------------------------------------------------------------ citas
NUM_ENT = r'\d{1,4}(?![\d]|\.\d)(?:\s*[º°])?'
NUM_ART = rf'{NUM_ENT}(?:(?:\s+|(?<=[º°]))(?i:{SUFIJOS})(?:\s+[A-Z]\b\)?)?)?'
CIT_LISTA = re.compile(rf'\b(?:[Aa]rt[ií]culos?|arts?\.)\s+(?P<lista>{NUM_ART}(?:\s*(?:,|\by\b|\be\b|\bo\b|\bal?\b)\s*{NUM_ART})*)')
CIT_OGUC = re.compile(r'\b[Aa]rt[ií]culos?\s+(?P<lista>\d\.\d+\.\d+\.?(?:\s+(?i:bis)(?:\s+[A-Z]\b)?)?(?:\s*(?:,|\by\b|\be\b|\bo\b)\s*\d\.\d+\.\d+\.?(?:\s+(?i:bis)(?:\s+[A-Z]\b)?)?)*)')
ORD = r'(?:primero|segundo|tercero|cuarto|quinto|sexto|s[eé]ptimo|octavo|noveno|d[eé]cimo|final|inicial|\d+)'
SUBREF = re.compile(r'^\s*(?:,|\by\b)?\s*(?:incisos?\s+' + ORD + r'(?:\s*(?:,|\by\b)\s*' + ORD + r')*|letras?\s+[a-z]\)?(?:\s*(?:,|\by\b)\s*[a-z]\))*|n[úu]mer(?:o|al)(?:es)?\s+\d+\)?|N[°º]s?\s*\d+\)?|literal\s+[a-z]\)?|p[áa]rrafo\s+\d+[º°]?|\d+\))(?![\wáéíóú])[º°)]*', re.I)
SEP = re.compile(r'\s*(,|\by\b|\be\b|\bo\b|\bal\b|\ba\b)\s*')

def _etiqueta_externa(ref):
    ref = ref.strip()
    m = re.match(r'(?:la\s+|el\s+)?(?:[Ll]ey|LEY)\s*(?:N[°ºo.]*\s*)?(\d[\d.]*\d)', ref)
    if m:
        return 'Ley ' + m.group(1)
    m = re.match(r'(?:el\s+)?(?:decreto con fuerza de ley|D\.?F\.?L\.?)\s*(?:N[°ºo.]*\s*)?(\d[\d.]*)(?:\s*,?\s*de\s*(\d{4}))?', ref, re.I)
    if m:
        return 'DFL ' + m.group(1).rstrip('.') + (f' ({m.group(2)})' if m.group(2) else '')
    m = re.match(r'(?:el\s+)?(?:decreto ley|D\.?L\.?)\s*(?:N[°ºo.]*\s*)?(\d[\d.]*)', ref, re.I)
    if m:
        return 'DL ' + m.group(1).rstrip('.')
    m = re.match(r'(?:el\s+)?(?:decreto supremo|D\.?S\.?|decreto)\s*(?:N[°ºo.]*\s*)?(\d[\d.]*)', ref, re.I)
    if m:
        return 'DS ' + m.group(1).rstrip('.')
    m = re.match(r'(?:la\s+|el\s+)?(C[óo]digo [^,.;:()]{3,40}|Constituci[óo]n Pol[íi]tica(?: de la Rep[úu]blica)?|Ordenanza General(?: de Urbanismo y Construcciones)?|Ley Marco de Autorizaciones Sectoriales|Ley General de Telecomunicaciones)', ref)
    if m:
        return m.group(1).strip()
    palabras = re.split(r'[,.;:()]| y | en | que | cuyo ', ref)[0].split()
    return ' '.join(palabras[:7]) if palabras else None

def _id_art(prefijo, num, suf):
    palabra, letra = norm_sufijo(suf)
    return '-'.join([prefijo, str(int(num))] + ([palabra] if palabra else []) + ([letra.lower()] if letra else []))

def _elementos_lista(lista):
    """Divide 'N, M y K' -> [(num, sufijo)] expandiendo rangos 'N al M'."""
    pos = [m for m in re.finditer(NUM_ART, lista)]
    res, prev_sep, prev = [], None, None
    for i, m in enumerate(pos):
        mm = re.match(r'(\d{1,4})\s*[º°]?\s*(.*)$', m.group(0), re.S)
        num, suf = int(mm.group(1)), mm.group(2).strip()
        sep = lista[pos[i - 1].end():m.start()].strip() if i else ''
        if sep in ('al', 'a') and prev is not None and not prev[1] and not suf and 0 < num - prev[0] <= 40:
            for k in range(prev[0] + 1, num):
                res.append((k, ''))
        res.append((num, suf)); prev = (num, suf)
    return res

def extraer_citas(texto, prefijo, validos, lguc_validos=None, transitorio=False, propio_id=None):
    """Devuelve (cita, cita_externa, no_resueltas). `validos`: ids existentes de la misma norma."""
    cita, ext, perdidas = [], [], []
    def add(lst, x):
        if x not in lst:
            lst.append(x)
    t = re.sub(r'\s+', ' ', re.sub(r'<!--.*?-->|\*\*', '', texto))
    for m in CIT_OGUC.finditer(t):
        for x in re.finditer(r'(\d\.\d+\.\d+)\.?(?:\s+(?i:bis)(?:\s+([A-Z])\b)?)?', m.group('lista')):
            i = 'oguc-' + x.group(1) + ('-bis' + ('-' + x.group(2).lower() if x.group(2) else '') if re.search(r'bis', x.group(0), re.I) else '')
            add(cita, i)
    for m in CIT_LISTA.finditer(t):
        resto = t[m.end():m.end() + 200]
        for _ in range(6):
            r2 = SUBREF.sub('', resto, count=1)
            if r2 == resto:
                break
            resto = r2
        r = re.match(r'^\s*,?\s*(?:de|del)\s+(?P<ref>.{0,110})', resto)
        destino = 'propio'
        etiqueta = None
        if r:
            ref = r.group('ref')
            if re.match(r'(?:esta|la presente|la misma) ley|este texto legal', ref, re.I):
                destino = 'propio'
            elif re.match(r'la Ley General de Urbanismo y Construcciones|la LGUC|(?:el )?(?:decreto con fuerza de ley|D\.?F\.?L\.?)\s*(?:N[°ºo.]*\s*)?458\b', ref, re.I):
                destino = 'propio' if prefijo == 'lguc' else 'lguc'
            elif re.match(r'dicho cuerpo legal|este cuerpo legal', ref, re.I):
                destino = 'propio' if prefijo == 'lguc' else 'ninguno'
            elif re.match(r'(?:la\s+)?Ordenanza General', ref):
                destino = 'externo'; etiqueta = 'Ordenanza General'
            elif re.match(r'(?:el|la|los|las|del|de)?\s*(?:ley|decreto|D\.?F\.?L|D\.?S\.?|D\.?L|C[óo]digo|Constituci|Reglamento|Ley)', ref, re.I) or re.match(r'la ley|el decreto|el Código', ref):
                destino = 'externo'; etiqueta = _etiqueta_externa(ref)
            else:
                destino = 'externo'; etiqueta = _etiqueta_externa(ref) if re.match(r'(?:la|el)\s+[A-ZÁÉÍÓÚ]', ref) else None
                if etiqueta is None:
                    destino = 'propio'
        elif transitorio:
            destino = 'ninguno'
        for num, suf in _elementos_lista(m.group('lista')):
            if destino == 'propio':
                if transitorio:
                    continue
                i = _id_art(prefijo, num, suf)
                if i == propio_id:
                    continue
                if i in validos:
                    add(cita, i)
                else:
                    perdidas.append(i)
            elif destino == 'lguc':
                i = _id_art('lguc', num, suf)
                if lguc_validos is not None and i not in lguc_validos:
                    perdidas.append(i)
                else:
                    add(cita, i)
            elif destino == 'externo' and etiqueta:
                a = f'art. {num}' + (f' {suf}' if suf else '')
                add(ext, f'{etiqueta}, {a}')
    # menciones sin artículo: leyes, decretos y normas técnicas NCh
    propias = {'lguc': {'DFL 458'}, 'ley-20898': {'Ley 20.898'}, 'ppda-concepcion': set()}.get(prefijo, set())
    bases = []
    for m in re.finditer(r'\b(?:[Ll]ey|LEY)\s*(?:N[°ºo.]*\s*)?(\d{1,2}\.\d{3})\b', t):
        bases.append('Ley ' + m.group(1))
    for m in re.finditer(r'\bdecreto con fuerza de ley\s*(?:N[°ºo.]*\s*)?(\d+(?:\.\d+)*)|\bD\.?F\.?L\.?\s*(?:N[°ºo.]*\s*)?(\d+(?:\.\d+)*)', t, re.I):
        bases.append('DFL ' + (m.group(1) or m.group(2)))
    for m in re.finditer(r'\bdecreto ley\s*(?:N[°ºo.]*\s*)?(\d+(?:\.\d+)*)', t, re.I):
        bases.append('DL ' + m.group(1))
    for m in re.finditer(r'\b(?:decreto supremo|D\.S\.)\s*(?:N[°ºo.]*\s*)?(\d+(?:\.\d+)*)', t, re.I):
        bases.append('DS ' + m.group(1))
    for b in bases:
        if b not in propias and not any(e.startswith(b + ',') or e == b for e in ext):
            ext.append(b)
    for m in re.finditer(r'\bNCh[-\s]?(?:ISO)?[-\s]?\d[\d./:-]*\d', t):
        lab = re.sub(r'^NCh[-\s]?(ISO)?[-\s]?', lambda k: 'NCh-ISO ' if k.group(1) else 'NCh ', m.group(0))
        add(ext, lab)
    return cita, ext, perdidas

# ------------------------------------------------------------------ texto del nodo
def construir_texto(lineas):
    """lineas: [(texto, pag, fin_de_inciso)] -> texto Markdown con párrafos y marcas de página."""
    paras, cur = [], []
    prev_pag, prev_blank, prev_fin, prev_len = lineas[0][1] if lineas else None, False, False, 0
    for lin in lineas:
        s, p = lin[0], lin[1]
        fin = lin[2] if len(lin) > 2 else False
        if not s.strip():
            prev_blank = True
            continue
        s = s.strip()
        nuevo = False
        if cur:
            if p != prev_pag:
                nuevo = bool(re.search(r'[.:;]$', cur[-1])) or bool(ITEM.match(s)) or prev_fin
            elif prev_blank or prev_fin:
                nuevo = True
            elif ITEM.match(s) and re.search(r'[.;:,]$|\s(?:y|o|e)$', cur[-1]):
                nuevo = True
            elif prev_len < 86 and re.search(r'[.:;]$', cur[-1]) and re.match(r'[A-ZÁÉÍÓÚ(¿“"]', s):
                nuevo = True
        if p != prev_pag:
            if nuevo:
                paras.append(' '.join(cur)); paras.append(f'<!-- pág. {p} -->'); cur = []
            else:
                cur.append(f'<!-- pág. {p} -->')
        elif nuevo:
            paras.append(' '.join(cur)); cur = []
        cur.append(s)
        prev_pag, prev_blank, prev_fin, prev_len = p, False, fin, len(s)
    if cur:
        paras.append(' '.join(cur))
    texto = '\n\n'.join(paras)
    for malo, bueno in ERRATAS:
        texto = texto.replace(malo, bueno)
    return texto

ERRATAS = [('expropi183aciones', 'expropi183aciones <!-- errata en el original -->'),
           ('a que ser refiere', 'a que ser <!-- errata en el original --> refiere'),
           ('sus bines en', 'sus bines <!-- errata en el original --> en'),
           ('I g Imagen', 'I g <!-- errata en el original --> Imagen')]

def yaml_cab(d):
    return '---\n' + yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=100000, default_flow_style=False) + '---\n'

GEN = '<!-- generado:inicio -->\n<!-- generado:fin -->\n'

# ------------------------------------------------------------------ resumen de modificaciones
def nodo_resumen():
    paginas = leer_paginas()
    L = []
    for p in (1, 2, 3):
        for l in paginas[p]:
            if l.strip() and not (p > 1 and l.strip() == 'C. LEGAL FECHA MATERIA'):
                L.append((l.strip(), p))
    titulo = [l for l, _ in L[:2]]
    cab = L[2][0]
    assert cab == 'C. LEGAL FECHA MATERIA', cab
    filas = []
    for l, p in L[3:]:
        m = re.match(r'^(DFL 458|-{3,}|DL [\d.]+|Ley(?: [\d.]+)?)\s+(D\.\s?O\.\s?[\d.]+)\s+(.*)$', l)
        if m:
            filas.append([m.group(1), m.group(2), m.group(3), p])
        elif filas:
            if filas[-1][0] == 'Ley' and re.match(r'^\d{2}\.\d{3}\s', l):
                filas[-1][0] = 'Ley ' + l.split()[0]
                filas[-1][2] += ' ' + l.split(None, 1)[1] if ' ' in l else ''
            else:
                filas[-1][2] += ' ' + l
        else:
            raise SystemExit('línea de resumen sin fila: ' + l)
    return titulo, filas

def tabla_resumen(filas):
    out = ['| C. LEGAL | FECHA | MATERIA |', '| --- | --- | --- |']
    for c, f, m, _ in filas:
        out.append(f"| {c} | {f} | {m.replace('|', '/')} |")
    return '\n'.join(out)

# ------------------------------------------------------------------ escritura
def origen_corto(origen):
    if not origen:
        return None
    m = re.search(r'[Ll]ey\s*N?[°º]?\s*([\d.]+\d)', origen)
    if m and not origen.startswith('Prorroga'):
        return 'Ley ' + m.group(1)
    m = re.search(r'Decreto N[°º]\s*(\d+)', origen)
    return ('Decreto ' + m.group(1)) if m else origen[:60]

def rotulo_bonito(n):
    base = {'titulo': 'Título', 'capitulo': 'Capítulo', 'parrafo': 'Párrafo'}[n.nivel]
    r = n.rotulo.split(' ', 1)[1]
    r = r.capitalize() if r in ('PRELIMINAR', 'FINAL') else r
    nombre = re.sub(r'\s+', ' ', ' '.join(n.nombre)).strip(' -.')
    return f'{base} {r}' + (f'. {nombre}' if nombre else '')

# Artículos derogados que no aparecen en la fuente (ni siquiera como "Derogado."): se crean con
# cuerpo "Derogado." para que las citas no queden rotas (ESQUEMA §4). La nota sale del resumen de
# modificaciones de la propia LGUC (pág. 1: Ley 19.939 "deroga art. 84 al 87, 89, 91 al 98, 100 al 104").
DEROGADOS_SIN_TEXTO = {
    n: dict(despues_de='lguc-99' if n == 100 else f'lguc-{n - 1}', padre='lguc-titulo-2', pag=1,
            nota='Derogado por la Ley N°19.939 – D.O. 13.02.04 (resumen de modificaciones de la LGUC: '
                 '«deroga art. 84 al 87, 89, 91 al 98, 100 al 104»). La fuente no trae el artículo.')
    for n in range(100, 105)
}


def agregar_derogados_sin_texto(nodos, orden):
    for num, d in DEROGADOS_SIN_TEXTO.items():
        i = f'lguc-{num}'
        if i in nodos:
            continue
        nodos[i] = Nodo(id=i, tipo='articulo', titulo=f'Artículo {num}', clave=clave_orden(str(num), ''),
                        pag=d['pag'], padre=d['padre'], lineas=[('Derogado.', d['pag'], True)], mods=[d['nota']])
        orden.insert(orden.index(d['despues_de']) + 1, i)


def generar():
    nodos, orden, avisos = segmentar()
    agregar_derogados_sin_texto(nodos, orden)
    trans = Nodo(id='lguc-transitorios', tipo='estructura', nivel='transitorios', nombre=[], raw=[], padre='lguc', pag=PAG_TRANSITORIOS, mods=[])
    nodos[trans.id] = trans
    hijos = collections.defaultdict(list)
    for i in orden:
        hijos[nodos[i].padre].append(i)
    hijos['lguc-transitorios'] = hijos.pop('lguc-transitorios', [])
    hijos['lguc'] = ['lguc-resumen-modificaciones'] + hijos['lguc'] + ['lguc-transitorios']
    validos = {i for i in orden if nodos[i].tipo == 'articulo'}
    salida, perdidas = {}, {}
    for i in orden:
        n = nodos[i]
        if n.tipo != 'articulo':
            continue
        es_t = i.startswith('lguc-transitorio-')
        texto = construir_texto(n.lineas)
        resto = re.sub(r'<!--.*?-->', '', ' '.join(l[0] for l in n.lineas))
        resto = re.sub(r'^\*\*.*?\*\*', '', resto)
        derog = bool(re.fullmatch(r'[\s.\d]*Derogado[\s.\d]*', resto))
        cita, ext, perd = extraer_citas(texto, 'lguc', validos, lguc_validos=validos, transitorio=es_t, propio_id=i)
        if perd:
            perdidas[i] = perd
        cab = {'id': i, 'tipo': 'articulo', 'fuente': 'LGUC',
               'titulo': n.titulo if not es_t else f"{n.titulo} ({origen_corto(n.origen) or 'DFL 458, texto original'})",
               'padre': n.padre, 'vigencia': 'derogado' if derog else 'vigente', 'version': VERSION, 'pagina_pdf': n.pag}
        if es_t:
            cab['origen'] = n.origen or 'DFL 458 de 1975, artículos transitorios originales'
            cab['articulo_origen'] = n.sub
        cab.update({'modificaciones': n.mods, 'resumen': '', 'palabras_clave': [], 'relaciones': {'cita': cita, 'cita_externa': ext}})
        salida[i] = yaml_cab(cab) + f'\n## Texto literal\n\n{texto}\n\n' + GEN
    def lista_hijos(pid):
        out = []
        for h in hijos[pid]:
            if h == 'lguc-resumen-modificaciones':
                out.append(f'- [[{h}]] Resumen de modificaciones y rectificaciones')
            elif h == 'lguc-transitorios':
                out.append(f'- [[{h}]] Artículos transitorios')
            elif nodos[h].tipo == 'articulo':
                out.append(f'- [[{h}]] {nodos[h].titulo}' + (f' ({origen_corto(nodos[h].origen) or "DFL 458"})' if h.startswith('lguc-transitorio-') else ''))
            else:
                out.append(f'- [[{h}]] {rotulo_bonito(nodos[h])}')
        return '\n'.join(out)
    for i in list(nodos):
        n = nodos[i]
        if n.tipo != 'estructura':
            continue
        if i == 'lguc-transitorios':
            tit, lit = 'Artículos transitorios', None
        else:
            tit, lit = rotulo_bonito(n), '\n'.join(n.raw)
        cab = {'id': i, 'tipo': 'estructura', 'fuente': 'LGUC', 'titulo': tit, 'padre': n.padre, 'nivel': n.nivel,
               'vigencia': 'vigente', 'version': VERSION, 'pagina_pdf': n.pag, 'modificaciones': n.mods,
               'hijos': hijos[i], 'resumen': '', 'palabras_clave': [], 'relaciones': {}}
        cuerpo = (f'\n## Texto literal\n\n{lit}\n' if lit else '') + f'\n## Contenido\n\n{lista_hijos(i)}\n\n' + GEN
        salida[i] = yaml_cab(cab) + cuerpo
    # raíz
    cab = {'id': 'lguc', 'tipo': 'estructura', 'fuente': 'LGUC', 'titulo': 'Ley General de Urbanismo y Construcciones (DFL 458)', 'padre': None,
           'nivel': 'raiz', 'vigencia': 'vigente', 'version': VERSION, 'modificaciones': [], 'hijos': hijos['lguc'],
           'resumen': '', 'palabras_clave': [], 'relaciones': {}}
    nodos['lguc'] = Nodo(id='lguc', tipo='estructura')
    salida['lguc'] = yaml_cab(cab) + f'\n## Texto literal\n\nLEY GENERAL DE URBANISMO Y CONSTRUCCIONES\n\n## Contenido\n\n{lista_hijos("lguc")}\n\n' + GEN
    # resumen de modificaciones
    titulo, filas = nodo_resumen()
    cab = {'id': 'lguc-resumen-modificaciones', 'tipo': 'estructura', 'fuente': 'LGUC', 'titulo': 'Resumen de modificaciones y rectificaciones de la LGUC',
           'padre': 'lguc', 'nivel': 'resumen', 'vigencia': 'vigente', 'version': VERSION, 'pagina_pdf': 1, 'modificaciones': [],
           'resumen': '', 'palabras_clave': [], 'relaciones': {}}
    salida['lguc-resumen-modificaciones'] = yaml_cab(cab) + '\n## Texto literal\n\n' + ' '.join(titulo) + '\n\n' + tabla_resumen(filas) + '\n\n' + GEN
    return nodos, orden, hijos, salida, avisos, perdidas

def escribir(salida):
    SALIDA.mkdir(parents=True, exist_ok=True)
    for f in SALIDA.glob('lguc*.md'):
        f.unlink()
    for i, txt in salida.items():
        (SALIDA / f'{i}.md').write_text(txt, encoding='utf-8')


# ------------------------------------------------------------------ verificación
def palabras(texto):
    t = re.sub(r'<!--.*?-->', ' ', texto, flags=re.S)
    t = t.replace('**', ' ').replace('|', ' ')
    t = re.sub(r'(?<!\S)-{3,}(?!\S)', ' ', t)
    return re.findall(r'\S+', t)

def texto_literal_nodo(ruta):
    t = ruta.read_text(encoding='utf-8')
    t = t.split('\n---\n', 2)[-1] if t.startswith('---') else t
    i = t.find('## Texto literal')
    if i < 0:
        return ''
    t = t[i + len('## Texto literal'):]
    for fin in ('\n## Contenido', '\n## Notas', '<!-- generado:inicio -->'):
        j = t.find(fin)
        if j >= 0:
            t = t[:j]
    return t

def verificar():
    nodos, orden, hijos, salida, avisos, perdidas = generar()
    ok = True
    # 1. numeración
    arts = [i for i in orden if nodos[i].tipo == 'articulo' and not i.startswith('lguc-transitorio-')]
    trans = [i for i in orden if i.startswith('lguc-transitorio-')]
    nums = [int(re.match(r'lguc-(\d+)', i).group(1)) for i in arts]
    faltan = [n for n in range(1, 192) if n not in set(nums)]
    base = sorted({n for n in nums})
    n_sub = sum(1 for i in arts if re.match(r'lguc-\d+-', i))
    print(f'Artículos: {len(arts)} (números distintos {len(base)}; con bis/ter/etc.: {n_sub}); transitorios: {len(trans)}')
    print('Números 1..191 ausentes:', faltan, '| fuera de rango:', [n for n in base if n > 191])
    print('Estructura:', collections.Counter(getattr(nodos[i], 'nivel', 'raiz') for i in nodos if nodos[i].tipo == 'estructura'))
    rep = [i for i, c in collections.Counter(orden).items() if c > 1]
    print('IDs repetidos:', rep, '| avisos de orden/segmentación:', avisos)
    claves = [nodos[i].clave for i in arts]
    print('Orden estrictamente creciente:', all(a < b for a, b in zip(claves, claves[1:])))
    # 2. fidelidad: fuente (sin encabezados ni notas ni llamadas) frente a nodos
    items, reg, sin = flujo()
    fuente = []
    for it in items:
        fuente += palabras(it['t'])
    titulo, filas = nodo_resumen()
    res_fuente = palabras(' '.join(titulo) + ' C. LEGAL FECHA MATERIA ' + ' '.join(f'{c} {f} {m}' for c, f, m, _ in filas))
    # texto de los nodos en el orden del grafo (preorden por hijos)
    secuencia = []
    def visita(i):
        p = SALIDA / f'{i}.md'
        if not p.exists():
            return
        # los derogados sin texto en la fuente ("Derogado." agregado por nosotros) no cuentan
        if i != 'lguc-resumen-modificaciones' and i not in {f'lguc-{n}' for n in DEROGADOS_SIN_TEXTO}:
            secuencia.extend(palabras(texto_literal_nodo(p)))
        meta = yaml.safe_load(p.read_text(encoding='utf-8').split('---\n')[1])
        for h in meta.get('hijos') or []:
            visita(h)
    visita('lguc')
    res_nodos = palabras(texto_literal_nodo(SALIDA / 'lguc-resumen-modificaciones.md'))
    f1, f2 = collections.Counter(fuente), collections.Counter(secuencia)
    perd, agr = f1 - f2, f2 - f1
    print(f'Palabras fuente (págs. {PAG_TEXTO}+): {len(fuente)} | en nodos: {len(secuencia)} | perdidas: {sum(perd.values())} | agregadas: {sum(agr.values())}')
    if perd or agr:
        ok = False
        print('  perdidas:', list(perd.items())[:20], ' agregadas:', list(agr.items())[:20])
    sm = difflib.SequenceMatcher(None, fuente, secuencia, autojunk=False)
    difs = [(t, fuente[a:b][:8], secuencia[c:d][:8]) for t, a, b, c, d in sm.get_opcodes() if t != 'equal']
    print('Diferencias de orden/secuencia:', len(difs), difs[:10])
    r1, r2 = collections.Counter(res_fuente), collections.Counter(res_nodos)
    print(f'Resumen de modificaciones: fuente {len(res_fuente)} palabras, nodo {len(res_nodos)}; perdidas {sum((r1-r2).values())} agregadas {sum((r2-r1).values())}', dict(r1 - r2), dict(r2 - r1))
    if (r1 - r2) or (r2 - r1):
        ok = False
    # 3. independencia: texto bruto de las páginas vs lo que sale del flujo + notas + encabezados + llamadas
    paginas = leer_paginas()
    bruto = []
    for p in sorted(paginas):
        if p >= PAG_TEXTO:
            bruto += palabras('\n'.join(paginas[p]))
    notas_pal, cab_pal = [], []
    for p in sorted(paginas):
        if p < PAG_TEXTO:
            continue
        L = paginas[p]
        sin_cab = quitar_cabeceras(L)
        cab_pal += palabras('\n'.join(x for x in L if x not in sin_cab or L.count(x) > sin_cab.count(x)))
        cuerpo, notas = separar_notas(sin_cab)
        notas_pal += palabras('\n'.join(sin_cab[len(cuerpo):]))
    resto = collections.Counter(bruto) - collections.Counter(fuente) - collections.Counter(notas_pal) - collections.Counter(cab_pal)
    solo = collections.Counter(bruto)
    print(f'Cuenta cruzada: bruto {len(bruto)} = flujo {len(fuente)} + notas {len(notas_pal)} + encabezados {len(cab_pal)} + llamadas {len(reg)} (suma {len(fuente)+len(notas_pal)+len(cab_pal)+len(reg)}); residuo sin explicar: {dict(resto)}')
    # llamadas quitadas
    print(f'Llamadas a nota quitadas: {len(reg)} ({collections.Counter(r[2] for r in reg)}); notas totales: ', end='')
    tot = sum(len(separar_notas(quitar_cabeceras(paginas[p]))[1]) for p in paginas if p >= PAG_TEXTO)
    print(tot, '| sin llamada localizada:', sin)
    if tot != len(reg):
        ok = False
    print('RESULTADO:', 'OK' if ok else 'REVISAR')

if __name__ == '__main__':
    if '--verificar' in sys.argv:
        verificar()
    else:
        nodos, orden, hijos, salida, avisos, perdidas = generar()
        escribir(salida)
        print(f'{len(salida)} nodos escritos en {SALIDA}; avisos: {avisos}; citas bare a ids inexistentes (descartadas): {perdidas}')
