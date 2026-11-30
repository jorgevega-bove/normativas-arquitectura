#!/usr/bin/env python3
"""Divide en nodos (uno por artículo) la Ley 20.898 y el PPDA de Concepción Metropolitano.

Uso:
  python3 herramientas/dividir_ley_simple.py                # genera ambos
  python3 herramientas/dividir_ley_simple.py 20898|ppda     # solo uno
  python3 herramientas/dividir_ley_simple.py --verificar    # fidelidad y numeración (no escribe)

Reutiliza de dividir_lguc.py la extracción de citas y el formato de cabecera.
"""
import re, sys, difflib, collections
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dividir_lguc import extraer_citas, yaml_cab, GEN, ITEM, palabras as _palabras, RAIZ

def palabras(t):
    return _palabras(t.replace('<br>', ' '))

LEYES = {
    '20898': dict(
        prefijo='ley-20898', fuente='Ley 20.898',
        archivo=next((RAIZ / 'fuentes/otros').glob('ley-20898-*.md')),
        carpeta=RAIZ / 'nodos/leyes/ley-20898',
        titulo='Ley 20.898 (Ley del Mono): procedimiento simplificado para la regularización de viviendas de autoconstrucción',
        version='BCN, versión vigente 01-MAR-2025 (última modificación Ley 21.725)'),
    'ppda': dict(
        prefijo='ppda-concepcion', fuente='D.S. 6/2018 MMA (PPDA Concepción Metropolitano)',
        archivo=next((RAIZ / 'fuentes/otros').glob('ppda-concepcion-*.md')),
        carpeta=RAIZ / 'nodos/leyes/ppda-concepcion',
        titulo='Decreto 6 (2018) MMA: Plan de Prevención y Descontaminación Atmosférica para Concepción Metropolitano',
        version='BCN, versión única 17-DIC-2019'),
}
ROM = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10, 'XI': 11}

class N:
    def __init__(s, **kw):
        s.__dict__.update(dict(lineas=[], mods=[], hijos=[], padre=None, nombre=[], raw=[]))
        s.__dict__.update(kw)

# ---------------------------------------------------------------- texto
def parrafos(lineas, ancho_corto=None):
    """lineas: list[str] ('' = línea en blanco). Une líneas cortadas del mismo párrafo.
    Las filas de tabla y los encabezados (#) se conservan como líneas propias."""
    paras, cur = [], []
    def cierra():
        nonlocal cur
        if cur:
            paras.append(' '.join(cur)); cur = []
    for l in lineas:
        s = l.strip()
        if not s:
            cierra(); continue
        if s.startswith(('|', '#')):
            cierra(); paras.append(s); continue
        if cur:
            if ITEM.match(s) and re.search(r'[.;:,]$|\s(?:y|o|e)$', cur[-1]):
                cierra()
            elif ancho_corto and len(cur[-1]) < ancho_corto and re.search(r'[.:;]$', cur[-1]) and re.match(r'[A-ZÁÉÍÓÚ(¿“"]', s):
                cierra()
        cur.append(s)
    cierra()
    return paras

def unir_cortados(paras):
    """Une párrafos separados por una línea en blanco en medio de una oración (PPDA)."""
    out = []
    for p in paras:
        if out and not out[-1].startswith(('|', '#')) and not p.startswith(('|', '#', '**')) \
                and not re.search(r'[.:;)?!"”]$', out[-1].rstrip()) and re.match(r'[a-záéíóúñ]', p) \
                and not re.match(r'[a-z]{1,4}[.)]\s', p):
            out[-1] += ' ' + p
        else:
            out.append(p)
    return out

# ---------------------------------------------------------------- Ley 20.898
TAG_LEY = re.compile(r'\bLey (2\d{4})\b')
TAG_ART = re.compile(r'\bArt\. (?:único|\d+) N° \d+(?: [a-z]\))?')
TAG_DO = re.compile(r'\bD\.O\. \d\d\.\d\d\.(?!\d)')
TAG_EXTRA = re.compile(r' a\), i y ii$')
LABELS = [['Altura'], ['Terminación', 'Interior'], ['Ventilación'], ['Resistencia', 'al', 'Fuego'], ['Adosamientos'],
          ['Condiciones', 'generales', 'de', 'seguridad'], ['Cálculo', 'Estructural']]

def quitar_etiquetas(lineas):
    """Quita las etiquetas de modificación del margen (Ley NNNNN / Art. ... / D.O. ...).
    Devuelve [(texto|None, [notas])]; None = línea que solo contenía etiquetas."""
    res, grupo = [], []
    for l in lineas:
        s = l
        notas = []
        orig = s
        for rx in (TAG_LEY, TAG_ART, TAG_DO):
            pass
        # orden de aparición en la línea
        marcas = []
        for tipo, rx in (('ley', TAG_LEY), ('art', TAG_ART), ('do', TAG_DO)):
            for m in rx.finditer(s):
                marcas.append((m.start(), m.end(), tipo, m.group(0)))
        extra = TAG_EXTRA.search(s)
        if extra:
            marcas.append((extra.start(), extra.end(), 'extra', extra.group(0).strip()))
        for a, b, tipo, txt in sorted(marcas, reverse=True):
            s = s[:a] + ' ' + s[b:]
        for a, b, tipo, txt in sorted(marcas):
            if tipo == 'ley':
                grupo = ['Ley ' + txt.split()[1]]
            elif tipo == 'art':
                grupo.append(txt)
            elif tipo == 'extra':
                grupo[-1] += ' ' + txt
            elif tipo == 'do':
                grupo.append(txt); notas.append(', '.join(grupo)); grupo = []
        s = re.sub(r'\s+', ' ', s).strip()
        res.append((None if (marcas and not s) else s, notas))
    return res

def es_encab_materia(s):
    return bool(re.match(r'MATERIA NORMAS DE ', s))

def convertir_tablas(lineas):
    """Convierte los bloques 'MATERIA NORMAS DE ...' (texto a dos columnas) en tablas Markdown."""
    out, i = [], 0
    while i < len(lineas):
        s = lineas[i].strip()
        if not es_encab_materia(s):
            out.append(lineas[i]); i += 1; continue
        titulo = s[len('MATERIA '):]
        i += 1
        filas, actual, cola = [], None, []
        while i < len(lineas):
            t = lineas[i].strip()
            if es_encab_materia(t) or re.match(r'^Art[ií]culo \d+', t) or re.match(r'^## ', t):
                break
            i += 1
            if not t:
                continue
            nuevo = next((lb for lb in LABELS if t.split(' ')[0] == lb[0] and (len(t.split(' ')) > 1)), None)
            if nuevo and (actual is None or True) and not (actual is not None and cola and t.startswith(cola[0] + ' ') and t.split(' ')[0] != nuevo[0]):
                actual = [' '.join(nuevo), []]; filas.append(actual)
                cola = nuevo[1:]
                resto = t[len(nuevo[0]):].strip()
                actual[1].append(resto)
                continue
            if actual is None:
                raise SystemExit('fila de tabla sin etiqueta: ' + t)
            # etiquetas de varias líneas: consumir palabras de la cola al inicio de la línea
            pal = t.split(' ')
            while cola and pal and pal[0] == cola[0]:
                pal.pop(0); cola.pop(0)
                if cola and pal and pal[0] != cola[0]:
                    break
            actual[1].append(' '.join(pal)) if pal else None
        out.append('')
        out.append(f'| MATERIA | {titulo} |')
        out.append('| --- | --- |')
        for lab, txt in filas:
            celda = ''
            for t in txt:
                if not t:
                    continue
                if celda and ITEM.match(t):
                    celda += '<br>' + t
                elif celda:
                    celda += ' ' + t
                else:
                    celda = t
            out.append(f'| {lab} | {celda} |')
        out.append('')
    return out

def cargar_20898():
    cfg = LEYES['20898']
    L = cfg['archivo'].read_text(encoding='utf-8').split('\n')
    i0 = next(i for i, l in enumerate(L) if l.strip() == '## LEY NÚM. 20.')
    # lo anterior es encabezado de la fuente (metadatos BCN)
    cuerpo = []
    for l in L[i0:]:
        if l.strip() == '```':
            continue
        l = re.sub(r'^## ', '', l.rstrip())
        cuerpo.append(l.strip())
    return cuerpo

def estructura_20898():
    cfg = LEYES['20898']; p = cfg['prefijo']
    lin = quitar_etiquetas(cargar_20898())
    nodos, orden = {}, []
    def add(n):
        nodos[n.id] = n; orden.append(n.id)
    actual = N(id=f'{p}-preambulo', tipo='seccion', titulo='Preámbulo', padre=p, lineas=[], mods=[])
    add(actual)
    tit = None
    i = 0
    while i < len(lin):
        s, notas = lin[i]
        i += 1
        if s is None:
            actual.mods += notas
            continue
        m = re.match(r'^TÍTULO ([IVX]+)$', s)
        if m:
            tit = N(id=f'{p}-titulo-{ROM[m.group(1)]}', tipo='estructura', nivel='titulo', rotulo=s, padre=p, raw=[s], nombre=[], mods=list(notas))
            add(tit); actual = tit
            while i < len(lin) and lin[i][0] == '':
                i += 1
            while i < len(lin) and lin[i][0] and not re.match(r'^Art[ií]culo \d+', lin[i][0]):
                t = lin[i][0]; i += 1
                if t.endswith(' NOTA'):
                    t = t[:-5]; tit.nota_marca = True
                tit.nombre.append(t); tit.raw.append(t)
            if getattr(tit, 'nota_marca', False):
                while i < len(lin) and lin[i][0] in ('', 'NOTA'):
                    i += 1
                nota = []
                while i < len(lin) and lin[i][0]:
                    nota.append(lin[i][0]); i += 1
                tit.mods.append('NOTA (BCN): ' + ' '.join(nota))
            continue
        m = re.match(r'^Art[ií]culo (\d+)[º°]?\.-\s*(.*)$', s)
        if m:
            actual = N(id=f'{p}-{m.group(1)}', tipo='articulo', titulo=f'Artículo {m.group(1)}', padre=tit.id, lineas=[], mods=list(notas))
            actual.lineas.append('**' + s[:s.index('.-') + 2] + '**' + (' ' + m.group(2) if m.group(2) else ''))
            add(actual)
            continue
        if s.startswith('Habiéndose cumplido con lo establecido'):
            actual = N(id=f'{p}-promulgacion', tipo='seccion', titulo='Promulgación', padre=p, lineas=[], mods=[]); add(actual)
        elif s == 'Tribunal Constitucional':
            actual = N(id=f'{p}-control-constitucional', tipo='seccion', titulo='Control preventivo de constitucionalidad (Tribunal Constitucional)', padre=p, lineas=[], mods=[]); add(actual)
        actual.mods += notas
        actual.lineas.append(s)
    # tablas y párrafos
    for n in nodos.values():
        if n.tipo != 'estructura':
            n.lineas = convertir_tablas(n.lineas)
    return nodos, orden

# ---------------------------------------------------------------- PPDA
def estructura_ppda():
    cfg = LEYES['ppda']; p = cfg['prefijo']
    L = cfg['archivo'].read_text(encoding='utf-8').split('\n')
    i0 = [i for i, l in enumerate(L) if l.startswith('ESTABLECE PLAN DE PREVENCIÓN')][1]
    nodos, orden = {}, []
    def add(n):
        nodos[n.id] = n; orden.append(n.id)
    actual = N(id=f'{p}-preambulo', tipo='seccion', titulo='Preámbulo (vistos, considerandos y decreto)', padre=p, lineas=[], mods=[])
    add(actual)
    cap = None          # nodo de capítulo
    padre_art = None    # nodo estructural que contendrá los siguientes artículos
    for l in L[i0:]:
        s = l.rstrip()
        m = re.match(r'^### CAP[IÍ]TULO ([IVX]+)\b', s)
        if m:
            cap = N(id=f'{p}-cap-{ROM[m.group(1)]}', tipo='estructura', nivel='capitulo', padre=p, raw=[s], nombre=[s.lstrip('# ')], mods=[])
            add(cap); actual = cap; padre_art = cap
            continue
        m = re.match(r'^#### ([IVX]+)\.(\d+(?:\.\d+)*)\.?\s', s)
        if m and cap is not None and ROM[m.group(1)] != 1:
            partes = m.group(2).split('.')
            sid = f'{p}-cap-{ROM[m.group(1)]}-sec-' + '-'.join(partes)
            padre = f'{p}-cap-{ROM[m.group(1)]}' + ('-sec-' + '-'.join(partes[:-1]) if len(partes) > 1 else '')
            sec = N(id=sid, tipo='estructura', nivel='seccion', padre=padre, raw=[s], nombre=[s.lstrip('# ')], mods=[])
            add(sec); actual = sec; padre_art = sec
            continue
        m = re.match(r'^\*\*Art[ií]culo (\d+)[:.]\*\*', s)
        if m:
            actual = N(id=f'{p}-{m.group(1)}', tipo='articulo', titulo=f'Artículo {m.group(1)}', padre=padre_art.id, lineas=[s], mods=[])
            add(actual)
            continue
        if s.startswith('Anótese, tómese razón y publíquese'):
            actual = N(id=f'{p}-promulgacion', tipo='seccion', titulo='Promulgación y toma de razón', padre=p, lineas=[], mods=[]); add(actual)
        if actual.tipo == 'estructura':
            if s.strip():
                raise SystemExit('texto bajo estructura: ' + s[:60])
            continue
        actual.lineas.append(s)
    return nodos, orden

# ---------------------------------------------------------------- generación común
def ensamblar(paras):
    out = ''
    for k, q in enumerate(paras):
        if k:
            out += '\n' if (q.startswith('|') and paras[k - 1].startswith('|')) else '\n\n'
        out += q
    return out

ERRATAS_20898 = [('lo menos F- en todos', 'lo menos F- <!-- errata en el original --> en todos'),
                 ('más de 3, metros', 'más de 3, <!-- errata en el original --> metros'),
                 ('hastala cubierta', 'hastala <!-- errata en el original --> cubierta'),
                 ('al menos, 0,16 m2;. La', 'al menos, 0,16 m2;. <!-- errata en el original --> La')]

def lguc_ids():
    return {f.stem for f in (RAIZ / 'nodos/lguc').glob('lguc-*.md')}

def generar(clave):
    cfg = LEYES[clave]; p = cfg['prefijo']
    nodos, orden = estructura_20898() if clave == '20898' else estructura_ppda()
    raiz = N(id=p, tipo='estructura', nivel='raiz', padre=None)
    hijos = collections.defaultdict(list)
    for i in orden:
        hijos[nodos[i].padre].append(i)
    validos = {i for i in orden if nodos[i].tipo == 'articulo'}
    lg = lguc_ids()
    salida, textos = {}, {}
    perdidas = {}
    for i in orden:
        n = nodos[i]
        if n.tipo == 'estructura':
            continue
        if clave == '20898':
            paras = unir_cortados(parrafos(n.lineas, ancho_corto=50))
        else:
            paras = unir_cortados(parrafos(n.lineas))
        texto = ensamblar(paras)
        if clave == '20898':
            for a, b in ERRATAS_20898:
                texto = texto.replace(a, b)
        textos[i] = texto
        cab = {'id': i, 'tipo': n.tipo, 'fuente': cfg['fuente'], 'titulo': n.titulo, 'padre': n.padre, 'vigencia': 'vigente', 'version': cfg['version']}
        if n.tipo == 'articulo':
            cita, ext, perd = extraer_citas(texto, p, validos, lguc_validos=lg, propio_id=i)
            cita = [c for c in cita if c.startswith(p) or c in lg or c.startswith('oguc-')]
            if perd:
                perdidas[i] = perd
            cab['modificaciones'] = n.mods
        else:
            cita, ext, perd = extraer_citas(texto, p, validos, lguc_validos=lg, propio_id=i) if i.endswith('preambulo') or True else ([], [], [])
            cita = [c for c in cita if c.startswith(p) or c in lg or c.startswith('oguc-')]
        cab.update({'resumen': '', 'palabras_clave': [], 'relaciones': {'cita': cita, 'cita_externa': ext}})
        salida[i] = yaml_cab(cab) + f'\n## Texto literal\n\n{texto}\n\n' + GEN
    def etiqueta(h):
        n = nodos[h]
        return n.titulo if n.tipo != 'estructura' else titulo_estructura(n)
    def titulo_estructura(n):
        if n.nivel == 'titulo':
            return 'Título ' + n.rotulo.split()[1] + '. ' + ' '.join(n.nombre)
        txt = ' '.join(n.nombre)
        return re.sub(r'^[#\s]+', '', txt)
    for i in orden:
        n = nodos[i]
        if n.tipo != 'estructura':
            continue
        cab = {'id': i, 'tipo': 'estructura', 'fuente': cfg['fuente'], 'titulo': titulo_estructura(n), 'padre': n.padre, 'nivel': n.nivel,
               'vigencia': 'vigente', 'version': cfg['version'], 'modificaciones': n.mods, 'hijos': hijos[i],
               'resumen': '', 'palabras_clave': [], 'relaciones': {}}
        lista = '\n'.join(f'- [[{h}]] {etiqueta(h)}' for h in hijos[i])
        lit = '\n'.join(n.raw)
        salida[i] = yaml_cab(cab) + f'\n## Texto literal\n\n{lit}\n\n## Contenido\n\n{lista}\n\n' + GEN
    cab = {'id': p, 'tipo': 'estructura', 'fuente': cfg['fuente'], 'titulo': cfg['titulo'], 'padre': None, 'nivel': 'raiz', 'vigencia': 'vigente',
           'version': cfg['version'], 'modificaciones': [], 'hijos': hijos[p], 'resumen': '', 'palabras_clave': [], 'relaciones': {}}
    lista = '\n'.join(f'- [[{h}]] {etiqueta(h)}' for h in hijos[p])
    salida[p] = yaml_cab(cab) + f'\n## Contenido\n\n{lista}\n\n' + GEN
    return nodos, orden, hijos, salida, textos, perdidas

def escribir(clave, salida):
    cfg = LEYES[clave]
    cfg['carpeta'].mkdir(parents=True, exist_ok=True)
    for f in cfg['carpeta'].glob(cfg['prefijo'] + '*.md'):
        f.unlink()
    for i, t in salida.items():
        (cfg['carpeta'] / f'{i}.md').write_text(t, encoding='utf-8')

# ---------------------------------------------------------------- verificación
def literal(ruta):
    t = ruta.read_text(encoding='utf-8')
    t = t.split('\n---\n', 1)[1] if t.startswith('---') else t
    i = t.find('## Texto literal')
    if i < 0:
        return ''
    t = t[i + len('## Texto literal'):]
    for fin in ('\n## Contenido', '\n## Notas', '<!-- generado:inicio -->'):
        j = t.find(fin)
        if j >= 0:
            t = t[:j]
    return t

def verificar(clave):
    cfg = LEYES[clave]; p = cfg['prefijo']
    nodos, orden, hijos, salida, textos, perdidas = generar(clave)
    ok = True
    arts = [i for i in orden if nodos[i].tipo == 'articulo']
    nums = [int(i.rsplit('-', 1)[1]) for i in arts]
    print(f'== {cfg["fuente"]} ==')
    print(f'Artículos: {len(arts)}; estructura: {sum(1 for i in orden if nodos[i].tipo == "estructura")}; secciones: {sum(1 for i in orden if nodos[i].tipo == "seccion")}')
    print('Numeración 1..%d completa y creciente:' % max(nums), nums == list(range(1, max(nums) + 1)), '| faltan:', [n for n in range(1, max(nums) + 1) if n not in nums], '| repetidos:', [n for n, c in collections.Counter(nums).items() if c > 1])
    # fuente cruda (sin encabezado BCN)
    L = cfg['archivo'].read_text(encoding='utf-8').split('\n')
    if clave == '20898':
        i0 = next(i for i, l in enumerate(L) if l.strip() == '## LEY NÚM. 20.')
    else:
        i0 = [i for i, l in enumerate(L) if l.startswith('ESTABLECE PLAN DE PREVENCIÓN')][1]
    bruto = palabras('\n'.join(L[i0:]))
    # texto de los nodos en orden de aparición
    seq = []
    for i in orden:
        f = cfg['carpeta'] / f'{i}.md'
        seq += palabras(literal(f))
    esperado_fuera = []
    if clave == '20898':
        crudo = '\n'.join(L[i0:])
        esperado_fuera += ['```'] * crudo.count('```')
        esperado_fuera += re.findall(r'(?m)^##', crudo)
        for rx in (TAG_LEY, TAG_ART, TAG_DO):
            for m in rx.finditer(crudo):
                esperado_fuera += m.group(0).split()
        esperado_fuera += ['a),', 'i', 'y', 'ii'] * len(re.findall(r' a\), i y ii$', crudo, re.M))
        esperado_fuera += ['NOTA'] * 2 + [w for w in palabras('El artículo 2º de la Ley 21.415, publicada el 04.02.2022, dispone renovar la vigencia de las disposiciones del presente Título II por el tiempo que reste hasta completar el plazo de siete años desde la publicación de esta ley.')]
        esperado_fuera += ['MATERIA'] * 0
    f1, f2 = collections.Counter(bruto), collections.Counter(seq)
    perd, agr = f1 - f2, f2 - f1
    sin_explicar = perd - collections.Counter(esperado_fuera)
    print(f'Palabras fuente: {len(bruto)} | en nodos: {len(seq)} | fuera por diseño (etiquetas de margen, vallas, NOTA): {sum((perd - sin_explicar).values())} | perdidas sin explicar: {sum(sin_explicar.values())} | agregadas: {sum(agr.values())}')
    if sin_explicar or agr:
        ok = False
        print('  perdidas:', dict(sin_explicar), ' agregadas:', dict(agr))
    if clave == 'ppda':
        sm = difflib.SequenceMatcher(None, bruto, seq, autojunk=False)
        difs = [(t, bruto[a:b][:8], seq[c:d][:8]) for t, a, b, c, d in sm.get_opcodes() if t != 'equal']
        print('Diferencias de orden/secuencia:', len(difs), difs[:5])
        if difs:
            ok = False
    else:
        # la única reordenación admitida es la de etiquetas de fila de las tablas "MATERIA"
        print('Orden: las etiquetas de fila de las tablas MATERIA pasan a la primera columna (palabras idénticas, posición distinta)')
    print('Citas a ids inexistentes (descartadas):', perdidas)
    print('RESULTADO:', 'OK' if ok else 'REVISAR')

if __name__ == '__main__':
    claves = [a for a in sys.argv[1:] if a in LEYES] or list(LEYES)
    for c in claves:
        if '--verificar' in sys.argv:
            verificar(c)
        else:
            nodos, orden, hijos, salida, textos, perdidas = generar(c)
            escribir(c, salida)
            print(f'{LEYES[c]["fuente"]}: {len(salida)} nodos en {LEYES[c]["carpeta"]}; citas descartadas: {perdidas}')
