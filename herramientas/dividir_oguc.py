#!/usr/bin/env python3
"""Divide la OGUC transcrita (fuentes/oguc/OGUC-0*.md) en nodos del grafo.

Genera:
  nodos/oguc/oguc-<n>.md            un nodo por artículo (incluye bis, ter, derogados, suprimidos)
  nodos/oguc/oguc-titulo-N.md       nodos de estructura por título
  nodos/oguc/oguc-titulo-N-cap-M.md nodos de estructura por capítulo
  nodos/oguc/oguc.md                raíz de la OGUC (estructura)
  nodos/oguc/oguc-transitorio-N.md  disposiciones transitorias incorporadas a la OGUC
  nodos/oguc/oguc-anexo-ds-*.md     anexo: disposiciones transitorias y alcances de decretos modificatorios
  nodos/definiciones/def-oguc-*.md  una por cada definición de los arts. 1.1.2 y 6.1.2 (únicas listas de definiciones)

Uso:  python3 herramientas/dividir_oguc.py [--informe ruta.json]

Es reproducible: borra y regenera los archivos oguc-*.md / def-oguc-*.md que produce.
Reglas del texto literal: ESQUEMA.md §6.
"""
import argparse
import glob
import json
import os
import re
import sys
import unicodedata
from collections import OrderedDict, defaultdict

import yaml

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES = os.path.join(RAIZ, 'fuentes', 'oguc')
SALIDA_OGUC = os.path.join(RAIZ, 'nodos', 'oguc')
SALIDA_DEF = os.path.join(RAIZ, 'nodos', 'definiciones')
VERSION = 'OGUC marzo 2026 + D.S. 5/2025 (D.O. 22.05.2026) + D.S. 68 (D.O. 02.10.2026)'

# --------------------------------------------------------------------------
# Expresiones regulares de limpieza de página
# --------------------------------------------------------------------------
ANCLA_RE = re.compile(r'^<a id="pagina-pdf-(\d+)"></a>\s*$')
ENCAB_TITULO_RE = re.compile(r'^T[ÍI]+TULO\s*\d+\s*:.*CAP[ÍI]TULO\s*\d+\s*$')
ENCAB_OGUC = 'ORDENANZA GENERAL DE URBANISMO Y CONSTRUCCIONES'
ENCAB_ANEXO_RE = re.compile(r'^ARTICULOS TRANSITORIOS Y OTRAS MATERIAS RELACIONADAS CON LA ORDENANZA GENERAL DE')
MESES = r'(ENERO|FEBRERO|MARZO|ABRIL|MAYO|JUNIO|JULIO|AGOSTO|SEPTIEMBRE|OCTUBRE|NOVIEMBRE|DICIEMBRE)'
PIE_RE = re.compile(r'^(\d+\s+)?' + MESES + r'?\s*\d{0,4}\s*(O\.G\.U\.C\.\s*)?'
                    r'(GEN|PLANIF|URB|ARQ|CONST|ECONOM|CATASTROFE|TRANS|ANEXO)\.*\s*\d+[-.]\d+'
                    r'\s*(\d+\s+)?' + MESES + r'?\s*\d{0,4}\s*$')
# Inicio de nota al pie (con número) y textos típicos de nota
NOTA_TXT = (r'(Modificad[oa]|Modifica\b|Modificación|Incorporad[oa]|Agregad[oa]|Derogad[oa]|Rectificad[oa]|'
            r'Disposición Transitoria|Disposición transitoria|Reemplaza|Capítulo incorporado|De acuerdo con|'
            r'Por D\.O\.|D\.O\.|D\.S\. \d+, \(V|Artículo transitorio derogado|Sustituid[oa]|Suprimid[oa])')
NOTA_NUM_RE = re.compile(r'^(\d{1,2})\s?' + NOTA_TXT)
NOTA_SIN_NUM_RE = re.compile(r'^(Modificad[oa]|Incorporad[oa]|Agregad[oa]|Derogad[oa]|Rectificad[oa]) por')
SOLO_NUM_RE = re.compile(r'^\s*\d{1,4}(\s+\d{1,4})*\s*$')
# Líneas de notas al pie con transcripción dañada: se reparan y se informan.
# Notas con el número dañado en la extracción ("17 1 1M8 odificado por …"): el número real es el
# siguiente al de la nota anterior; los dígitos sobrantes son restos del pie de página.
NOTA_DANADA_RE = re.compile(r'^(?:[\d ]+1M8 odificado|\d+(?:\s+\d+)+\s+Modificado)(?P<resto>.*)$')
# "23 3 1D8 .O. 10.08.02, …": nota 3 con "D.O." partido por restos del pie de página
NOTA_DANADA_DO_RE = re.compile(r'^\d+ (\d{1,2}) 1D8 \.O\.(.*)$')
# Llamada a nota al final de línea: "plazos.2", "natural posible. 4", "inciso.1 2", "PLAZOS 1"
LLAMADA_RE = re.compile(r'^(?P<pre>.*?[^\s\d])(?P<sep>\s*)(?P<num>\d{1,2}(?:\s+\d{1,2})*)(?P<fin>\s*)$')
SUP_RE = re.compile(r'^\s*<sup>(\d{1,2})</sup>\s*$')
# Unidades u otras palabras tras las que un número final NO es llamada
NO_LLAMADA_PRE_RE = re.compile(r'(\bm|\bcm|\bmm|\bkm|\bNCh|N[°º]|\bart\.|\bD\.S\.|\bLey)$')
# Llamadas a nota que no siguen ningún patrón regular: (página, texto, reemplazo, notas)
# (con notas vacías la llamada se quita sin nota: la fuente no trae la nota en esa página)
LLAMADAS_MANUALES = [
    (189, 'Distanciamiento 3 / Fachada con vano | Distanciamiento 3 / Fachada sin vano',
     'Distanciamiento / Fachada con vano | Distanciamiento / Fachada sin vano', [3]),
    (244, 'a partir de 0,30 m 1 de altura', 'a partir de 0,30 m de altura', [1]),
    # p.173: el original llama a la nota 2 en el art. 2.3.10 pero la página no trae ninguna nota (irreductible)
    (173, 'en la presente Ordenanza.2', 'en la presente Ordenanza.', []),
    # p.56: llamada 3 en el art. 1.4.1 sin nota 3 en la página (la 3 está en la p.55); se quita sin nota
    (56, 'del documento electrónico. 3', 'del documento electrónico.', []),
    (505, 'en el numeral 6 1 del artículo', 'en el numeral 6 del artículo', [1]),
]
# Páginas donde el bloque de notas empieza con texto que continúa una nota de la página anterior
INICIO_NOTAS_MANUAL = {417: 'Su art. 3° señala'}
MARCA_DS68_RE = re.compile(r'^\*\[(.+)\]\*\s*$')

# --------------------------------------------------------------------------
# Expresiones de estructura
# --------------------------------------------------------------------------
TITULO_RE = re.compile(r'^###\s+T[ÍI]TULO\s+(\d+)\s*$')
CAPITULO_RE = re.compile(r'^###\s+CAP[ÍI]TULO\s+(\d+)\.?\s*$')
ARTICULO_RE = re.compile(
    r'^\*\*(?P<cab>Artículo\s+(?P<t>\d+)\.(?P<c>\d+)\.(?P<a>\d+)\.?\s*(?P<s1>bis\.?)?)\s*\*\*'
    r'(?P<suf>\s*(?P<s2>Bis|bis|ter)\b\.?(?:\s+(?P<letra>[A-E])\b\.?)?)?(?P<resto>.*)$')


def quitar_tildes(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def slug(s):
    s = quitar_tildes(s).lower()
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return s.strip('-')


# --------------------------------------------------------------------------
# 1. Lectura y limpieza de páginas
# --------------------------------------------------------------------------
class Informe:
    def __init__(self):
        self.d = defaultdict(list)

    def add(self, clave, valor):
        self.d[clave].append(valor)


INF = Informe()


def leer_paginas(ruta):
    """Devuelve lista de (pagina, [lineas]) del archivo, sin la cabecera del archivo."""
    paginas = []
    actual = None
    with open(ruta, encoding='utf-8') as f:
        for linea in f.read().split('\n'):
            m = ANCLA_RE.match(linea)
            if m:
                actual = (int(m.group(1)), [])
                paginas.append(actual)
                continue
            if actual is None:
                continue
            actual[1].append(linea)
    return paginas


def limpiar_pagina(num, lineas, archivo):
    """Quita encabezado, pie, notas al pie y llamadas. Devuelve (cuerpo, notas, llamadas).

    cuerpo: lista de (linea, [numeros_de_nota_llamados_en_esta_linea])
    notas: OrderedDict numero -> texto
    """
    ls = [l.rstrip('\n') for l in lineas]
    # quitar '## Página PDF N', separador final '---' y comentario de página en blanco
    ls = [l for l in ls if not l.startswith('## Página PDF') and l.strip() != '<!-- Página en blanco en el original. -->']
    while ls and ls[-1].strip() in ('', '---'):
        ls.pop()
    while ls and not ls[0].strip():
        ls.pop(0)
    if not ls:
        return [], OrderedDict(), {}
    # encabezado
    quitados = []
    if ENCAB_TITULO_RE.match(ls[0].strip()):
        quitados.append(ls.pop(0))
    elif ENCAB_ANEXO_RE.match(ls[0].strip()):
        quitados.append(ls.pop(0))
        quitados.append(ls.pop(0))  # 'CONSTRUCCIONES' o 'URBANISMO Y CONSTRUCCIONES'
    while ls and not ls[0].strip():
        ls.pop(0)
    if ls and ls[0].strip() == ENCAB_OGUC:
        quitados.append(ls.pop(0))
    # pie
    if PIE_RE.match(ls[-1].strip()):
        quitados.append(ls.pop())
    else:
        INF.add('pie_no_reconocido', f'{archivo} p.{num}: {ls[-1][:80]!r}')
    while ls and not ls[-1].strip():
        ls.pop()
    # notas al pie: el bloque empieza en la última línea "1 Modificado…" (o equivalente) de la página
    # y llega hasta el pie; puede tener líneas en blanco intercaladas.
    notas = OrderedDict()
    bloque_notas = []
    numeros_finales = []
    inicio = None
    for k in range(len(ls) - 1, -1, -1):
        x = ls[k].strip()
        sig = ls[k + 1].strip() if k + 1 < len(ls) else ''
        if (re.match(r'^1\s?' + NOTA_TXT, x) or NOTA_SIN_NUM_RE.match(x)
                or (x == '1' and NOTA_SIN_NUM_RE.match(sig))):
            inicio = k
            break
    # el número de la primera nota puede venir en la línea anterior ("1  " / "Modificado por …")
    if inicio is not None and inicio > 0 and re.match(r'^1$', ls[inicio - 1].strip()) and NOTA_SIN_NUM_RE.match(ls[inicio].strip()):
        inicio -= 1
    if num in INICIO_NOTAS_MANUAL:
        for k, x in enumerate(ls):
            if x.strip().startswith(INICIO_NOTAS_MANUAL[num]):
                inicio = k
                INF.add('inicio_notas_manual', f'{archivo} p.{num}: el bloque de notas empieza en {x.strip()[:50]!r}')
                break
    if inicio is None:
        # páginas cuya primera nota no es la 1: último párrafo que empieza con nota numerada
        for k in range(len(ls) - 1, -1, -1):
            if (NOTA_NUM_RE.match(ls[k].strip()) or NOTA_DANADA_RE.match(ls[k].strip())) and (k == 0 or not ls[k - 1].strip()):
                inicio = k
                break
    if inicio is not None:
        bloque_notas = ls[inicio:]
        del ls[inicio:]
        # números sueltos dentro del bloque (sin texto de nota a continuación): posibles llamadas desplazadas
        filtrado = []
        for k, x in enumerate(bloque_notas):
            sig = bloque_notas[k + 1].strip() if k + 1 < len(bloque_notas) else ''
            if SOLO_NUM_RE.match(x) and x.strip() and not NOTA_SIN_NUM_RE.match(sig):
                numeros_finales.append(x)
            else:
                filtrado.append(x)
        bloque_notas = filtrado
    while ls and not ls[-1].strip():
        ls.pop()
    # números sueltos justo antes de las notas (llamadas que quedaron en línea propia)
    while ls:
        j = len(ls)
        while j > 0 and ls[j - 1].strip():
            j -= 1
        parr = ls[j:]
        if parr and all(SOLO_NUM_RE.match(x) for x in parr):
            numeros_finales = parr + numeros_finales
            del ls[j:]
            while ls and not ls[-1].strip():
                ls.pop()
        else:
            break
    # interpretar el bloque de notas
    actual = None
    pendiente_num = None
    for x in bloque_notas:
        x = x.strip()
        if not x:
            continue
        x = NOTA_DANADA_DO_RE.sub(lambda mm: f'{mm.group(1)} D.O.{mm.group(2)}', x)
        md = NOTA_DANADA_RE.match(x)
        if md:
            n_rep = (max(notas) + 1) if notas else 1
            nuevo_x = f'{n_rep} Modificado{md.group("resto")}'
            INF.add('nota_danada_reparada', f'{archivo} p.{num}: {x[:40]!r} -> {nuevo_x[:40]!r}')
            x = nuevo_x
        m = NOTA_NUM_RE.match(x)
        if SOLO_NUM_RE.match(x) and len(x.split()) == 1:
            pendiente_num = int(x)
            continue
        if m:
            n = int(m.group(1))
            if n in notas:
                INF.add('nota_numero_repetido', f'{archivo} p.{num}: nota {n} repetida -> {n + 1}: {x[:70]!r}')
                n = max(notas) + 1
            texto = x[len(m.group(1)):].strip()
            notas[n] = texto
            actual = n
        elif NOTA_SIN_NUM_RE.match(x) and (pendiente_num is not None or actual is None):
            n = pendiente_num if pendiente_num is not None else (max(notas) + 1 if notas else 1)
            if pendiente_num is None:
                INF.add('nota_sin_numero', f'{archivo} p.{num}: se asume nota {n}: {x[:70]!r}')
            notas[n] = x
            actual = n
            pendiente_num = None
        else:
            if actual is None:
                # continuación de una nota de la página anterior
                notas[0] = '(continuación de nota de la página anterior) ' + x
                actual = 0
                continue
            notas[actual] += ' ' + x
    # llamadas a nota en el cuerpo (los números sueltos finales se evalúan como posibles llamadas)
    ls = ls + [''] + numeros_finales if numeros_finales else ls
    cuerpo = [[l, []] for l in ls]
    # correcciones manuales de llamadas difíciles de detectar
    for (pag, viejo, nuevo_txt, nums) in LLAMADAS_MANUALES:
        if pag != num:
            continue
        for fila in cuerpo:
            if viejo in fila[0]:
                fila[0] = fila[0].replace(viejo, nuevo_txt)
                fila[1].extend(n for n in nums if n not in fila[1])
                INF.add('llamada_manual', f'{archivo} p.{num}: {viejo!r} -> {nuevo_txt!r} (nota {nums})')
    manuales = {n for _, ll in cuerpo for n in ll}
    esperadas = set(notas) - manuales - {0}
    candidatos = []  # (fila, inicio, fin, nums, fuerte, tipo)
    if esperadas:
        for i, (l, _) in enumerate(cuerpo):
            if re.match(r'^###\s+(T[ÍI]TULO|CAP[ÍI]TULO)\s+\d+\.?\s*$', l.strip()):
                continue
            m_sup = SUP_RE.match(l)
            if m_sup:
                candidatos.append((i, 0, len(l), [int(m_sup.group(1))], True, 'linea'))
                continue
            if SOLO_NUM_RE.match(l) and l.strip():
                candidatos.append((i, 0, len(l), [int(x) for x in l.split()], True, 'linea'))
                continue
            if l.lstrip().startswith('|'):
                continue
            for mm in re.finditer(r'(?<=[a-záéíóúñ])(\d{1,2})(?=[,;:]\s)', l):
                if not re.search(r'(\bm|\bcm|\bkm|\bmm)$', l[:mm.start()]):
                    candidatos.append((i, mm.start(), mm.end(), [int(mm.group(1))], True, 'medio'))
            for mm in re.finditer(r'(?<=[.;:]) (\d{1,2})(?= [A-ZÁÉÍÓÚ][a-záéíóú])', l):
                candidatos.append((i, mm.start(), mm.end(), [int(mm.group(1))], False, 'medio'))
            for mm in re.finditer(r'(?<=\*\*) (\d{1,2})(?= [A-ZÁÉÍÓÚ])', l):
                candidatos.append((i, mm.start(), mm.end(), [int(mm.group(1))], True, 'medio'))
            m = LLAMADA_RE.match(l.rstrip())
            if m and not NO_LLAMADA_PRE_RE.search(m.group('pre')):
                pre = m.group('pre')
                fuerte = bool(re.search(r'[.,;:)”"»\]]$', pre)) or (m.group('sep') == '' and pre[-1].isalpha())
                if m.group('sep') == '' and re.search(r'\d[.,]$', pre):
                    fuerte = False  # "artículo 5.1.11.2" o "tabla 4.2": ambiguo
                if not re.search(r'(^|\s)0\d', m.group('num')):
                    candidatos.append((i, len(pre), len(l.rstrip()), [int(x) for x in m.group('num').split()], fuerte, 'fin'))
        candidatos.sort(key=lambda c: (c[0], c[1]))
        # programación dinámica: secuencia creciente de llamadas que maximiza las notas encontradas
        memo = {}

        def mejor(k, ultima):
            if k == len(candidatos):
                return (0, ())
            clave = (k, ultima)
            if clave in memo:
                return memo[clave]
            res = mejor(k + 1, ultima)
            fila, ini, fin, nums, fuerte, tipo = candidatos[k]
            ok = all(n in esperadas for n in nums) and nums == sorted(set(nums))
            if ok and (nums[0] > ultima or (fuerte and nums[0] == ultima and len(nums) > 1 and nums[1] > ultima)):
                nuevos = [n for n in nums if n > ultima]
                pts = 10 * len(nuevos) + (1 if fuerte else -3) + (2 if nums[0] == ultima else 0)
                # no se puede usar dos candidatos que se solapan en la misma fila
                k2 = k + 1
                while k2 < len(candidatos) and candidatos[k2][0] == fila and candidatos[k2][1] < fin:
                    k2 += 1
                sub = mejor(k2, nums[-1])
                cand = (sub[0] + pts, (k,) + sub[1])
                if cand[0] > res[0]:
                    res = cand
            memo[clave] = res
            return res

        elegidos = mejor(0, 0)[1]
        # llamadas fuera de orden (el original numera algunas notas sin seguir el orden del texto):
        # los candidatos fuertes sobrantes se aceptan si sus números son notas aún sin ubicar
        usadas = {n for k in elegidos for n in candidatos[k][3]}
        extra = []
        for k, (fila, ini, fin, nums, fuerte, tipo) in enumerate(candidatos):
            if k in elegidos or not fuerte or tipo != 'fin':
                continue
            texto_fila = cuerpo[fila][0].rstrip()
            # llamada repetida de una nota ya ubicada: sólo si va pegada a una palabra o a su punto final
            repetida = (all(n in notas and n for n in nums) and re.search(r'[a-záéíóúñ](\.\s?)?\d{1,2}$', texto_fila)
                        and not re.search(r'\b(m|cm|mm|km)\.?\s?\d{1,2}$', texto_fila))
            if not (all(n in esperadas - usadas for n in nums) or repetida):
                continue
            if any(candidatos[j][0] == fila and candidatos[j][1] < fin and ini < candidatos[j][2] for j in elegidos):
                continue
            extra.append(k)
            usadas.update(nums)
            INF.add('llamada_fuera_de_orden', f'{archivo} p.{num}: {cuerpo[fila][0].strip()[-60:]!r} -> nota {nums}')
        elegidos = tuple(elegidos) + tuple(extra)
        # aplicar de derecha a izquierda dentro de cada fila
        for k in sorted(elegidos, key=lambda k: (candidatos[k][0], -candidatos[k][1])):
            fila, ini, fin, nums, fuerte, tipo = candidatos[k]
            l = cuerpo[fila][0]
            if tipo == 'linea':
                cuerpo[fila][0] = None
            elif tipo == 'fin':
                cuerpo[fila][0] = l[:ini] + ('  ' if l.endswith('  ') else '')
            else:
                cuerpo[fila][0] = l[:ini] + l[fin:]
            cuerpo[fila][1].extend(nums)
            if not fuerte:
                INF.add('llamada_debil_aceptada', f'{archivo} p.{num}: {l.strip()[-60:]!r} -> nota {nums}')
    # filas que eran sólo la llamada: sus notas pasan a la fila anterior no vacía
    res_cuerpo = []
    for l, ll in cuerpo:
        if l is None:
            k = len(res_cuerpo) - 1
            while k >= 0 and not res_cuerpo[k][0].strip():
                k -= 1
            if k >= 0:
                res_cuerpo[k][1].extend(ll)
            else:
                res_cuerpo.append(['', ll])
            continue
        res_cuerpo.append([l, sorted(ll)])
    cuerpo = res_cuerpo
    # números sueltos al final de la página que no resultaron ser llamadas: artefactos
    while cuerpo and (not cuerpo[-1][0].strip() or SOLO_NUM_RE.match(cuerpo[-1][0])):
        if cuerpo[-1][0].strip():
            INF.add('numero_suelto_eliminado', f'{archivo} p.{num}: {cuerpo[-1][0].strip()!r}')
        fila = cuerpo.pop()
        if fila[1]:
            k = len(cuerpo) - 1
            while k >= 0 and not cuerpo[k][0].strip():
                k -= 1
            cuerpo[k][1].extend(fila[1])
    if 0 in notas:
        # la continuación va con la primera llamada de la página
        for fila in cuerpo:
            if fila[1]:
                fila[1].insert(0, 0)
                break
    encontradas = {n for _, ll in cuerpo for n in ll}
    faltan = [n for n in notas if n not in encontradas]
    if faltan:
        INF.add('llamadas_no_encontradas', f'{archivo} p.{num}: notas {faltan}')
    # líneas de guion blando (artefacto del PDF)
    limpio = []
    for l, ll in cuerpo:
        if l.strip() == '­':
            INF.add('guion_blando_eliminado', f'{archivo} p.{num}')
            if ll:
                limpio.append(['', ll])
            continue
        limpio.append([l, ll])
    return limpio, notas, quitados


# --------------------------------------------------------------------------
# 2. Flujo de bloques (párrafos) con marcas de página y notas
# --------------------------------------------------------------------------
class Bloque:
    __slots__ = ('lineas', 'pagina', 'notas', 'tipo', 'archivo')

    def __init__(self, lineas, pagina, notas, archivo, tipo='parr'):
        self.lineas = lineas      # lista de str
        self.pagina = pagina
        self.notas = notas        # lista de textos de nota (modificaciones)
        self.tipo = tipo          # 'parr' | 'pag'
        self.archivo = archivo

    @property
    def texto(self):
        return '\n'.join(self.lineas)

    def __repr__(self):
        return f'<{self.tipo} p.{self.pagina} {self.texto[:40]!r}>'


def bloques_de_archivo(ruta, paginas_excluir=()):
    archivo = os.path.basename(ruta)
    salida = []
    for num, lineas in leer_paginas(ruta):
        if num in paginas_excluir:
            continue
        cuerpo, notas, _ = limpiar_pagina(num, lineas, archivo)
        if not any(l.strip() for l, _ in cuerpo):
            if any(ll for _, ll in cuerpo):
                INF.add('notas_en_pagina_sin_texto', f'{archivo} p.{num}')
            continue
        salida.append(Bloque([], num, [], archivo, tipo='pag'))
        actual = None
        for l, ll in cuerpo:
            textos = [notas[n] for n in ll]
            if not l.strip():
                if textos:
                    destino = actual if actual is not None else (salida[-1] if salida else None)
                    if destino is not None:
                        destino.notas.extend(textos)
                actual = None
                continue
            if actual is None:
                actual = Bloque([], num, [], archivo)
                salida.append(actual)
            actual.lineas.append(l)
            actual.notas.extend(textos)
        # notas sin llamada encontrada: al último párrafo de la página (se informa)
        encontradas = {n for _, ll in cuerpo for n in ll}
        for n, t in notas.items():
            if n not in encontradas:
                ult = [b for b in salida if b.tipo == 'parr' and b.pagina == num]
                if ult:
                    ult[-1].notas.append(t)
    return salida


# --------------------------------------------------------------------------
# 3. Render del texto literal
# --------------------------------------------------------------------------
TERMINAL_RE = re.compile(r'[.:;]\s*(\*\*)?\s*$')


def es_tabla(b):
    return b.lineas and b.lineas[0].lstrip().startswith('|')


def render_parrafo(lineas):
    """Une las líneas cortadas por el PDF (terminadas en dos espacios)."""
    if not lineas:
        return ''
    if lineas[0].lstrip().startswith('|') or any(l.strip().startswith('$$') for l in lineas):
        return '\n'.join(l.rstrip() for l in lineas)
    out = lineas[0].rstrip() if not lineas[0].endswith('  ') else lineas[0]
    for i in range(1, len(lineas)):
        prev = lineas[i - 1]
        sig = lineas[i]
        if prev.endswith('  '):
            corta = len(prev.strip()) < 50
            minus = bool(re.match(r'^\s*[a-záéíóúñü]', sig))
            if (corta and not minus) or re.match(r'^\s*(\(\d+\)|[-•]\s)', sig):
                out = out.rstrip() + '  \n' + sig.strip()
            else:
                out = out.rstrip() + ' ' + sig.strip()
        else:
            out = out.rstrip() + '\n' + sig.strip()
        if sig.endswith('  '):
            out += '  '
    return out.rstrip()


def render_bloques(bloques):
    """Convierte una lista de bloques (párrafos y marcas de página) a markdown."""
    piezas = []  # lista de str (párrafos); se unen con línea en blanco
    pendiente_pag = None
    for b in bloques:
        if b.tipo == 'pag':
            pendiente_pag = b.pagina
            continue
        txt = render_parrafo(b.lineas)
        if pendiente_pag is not None and piezas:
            prev = piezas[-1]
            continua = (not TERMINAL_RE.search(prev) and not prev.lstrip().startswith(('|', '$$', '<!--'))
                        and not txt.lstrip().startswith('|')
                        and re.match(r'^[a-záéíóúñü]', txt))
            if continua:
                piezas[-1] = prev + f' <!-- pág. {pendiente_pag} --> ' + txt
                pendiente_pag = None
                continue
            piezas.append(f'<!-- pág. {pendiente_pag} -->')
        pendiente_pag = None
        piezas.append(txt)
    return '\n\n'.join(piezas)


# --------------------------------------------------------------------------
# 4. Segmentación en unidades (títulos, capítulos, epígrafes, artículos)
# --------------------------------------------------------------------------
class Unidad:
    def __init__(self, tipo, id_, titulo, padre=None):
        self.tipo = tipo            # articulo | estructura | seccion | definicion
        self.id = id_
        self.titulo = titulo
        self.padre = padre
        self.bloques = []
        self.hijos = []             # para estructura: lista de ('id', id) o ('epigrafe', texto)
        self.notas_extra = []       # modificaciones adicionales (estructura)
        self.cabecera_literal = ''  # texto literal de la cabecera de estructura
        self.extra = OrderedDict()
        self.vigencia = 'vigente'
        self.paginas = set()

    def modificaciones(self):
        mods = list(self.notas_extra)
        for b in self.bloques:
            mods.extend(b.notas)
            if b.tipo == 'parr':
                for l in b.lineas:
                    m = MARCA_DS68_RE.match(l.strip())
                    if m:
                        mods.append(m.group(1).strip())
        return mods

    def pagina_pdf(self):
        ps = sorted({b.pagina for b in self.bloques if b.tipo == 'parr' and b.pagina} | self.paginas)
        if not ps:
            return ''
        return str(ps[0]) if ps[0] == ps[-1] else f'{ps[0]}-{ps[-1]}'


def id_articulo(m):
    base = f"oguc-{m.group('t')}.{m.group('c')}.{m.group('a')}"
    suf = ''
    if m.group('s1'):
        suf = '-bis'
    if m.group('s2'):
        suf = '-' + m.group('s2').lower()
        if m.group('letra'):
            suf += '-' + m.group('letra').lower()
    return base + suf


def es_epigrafe(b):
    """Epígrafe interno de capítulo (p. ej. 'De las mitigaciones directas')."""
    if b.tipo != 'parr' or len(b.lineas) > 3:
        return False
    t = ' '.join(l.strip() for l in b.lineas)
    if len(t) > 160 or not re.match(r'^[A-ZÁÉÍÓÚÑ]', t):
        return False
    if t.startswith(('|', '*', '#', '$')) or re.search(r'[:;,]\s*$', t) or re.search(r'\(\d+\)', t):
        return False
    if t.endswith('.'):
        # epígrafe con punto final ('Consultorios y Policlínicos.'): frase nominal corta, sin verbos típicos
        palabras = t.rstrip('.').split()
        if len(palabras) > 10 or len(b.lineas) > 1 or ':' in t or re.search(
                r'\b(se|será|serán|deberá|deberán|podrá|podrán|no|es|son|cuando|que|un|una)\b', t, re.I):
            return False
    if any(l.rstrip().endswith(':') for l in b.lineas):
        return False
    return True


def segmentar_titulos(bloques):
    """Recorre los bloques de los títulos 1 a 7 y produce las unidades."""
    unidades = OrderedDict()
    titulo_actual = None
    cap_actual = None
    art_actual = None
    i = 0
    n = len(bloques)

    def siguiente_parr(k):
        while k < n and bloques[k].tipo == 'pag':
            k += 1
        return k

    pagina_actual = None
    pend_pags = []
    while i < n:
        b = bloques[i]
        if b.tipo == 'pag':
            pagina_actual = b.pagina
            if art_actual is not None:
                art_actual.bloques.append(b)
            else:
                pend_pags.append(b)
            i += 1
            continue
        primera = b.lineas[0].strip()
        mt = TITULO_RE.match(primera)
        mc = CAPITULO_RE.match(primera)
        ma = ARTICULO_RE.match(b.lineas[0])
        if mt:
            num = mt.group(1)
            nombre_lineas = [l.strip() for l in b.lineas[1:]]
            u = Unidad('estructura', f'oguc-titulo-{num}', '', 'oguc')
            u.cabecera_literal = re.sub(r'^###\s+', '', render_parrafo(b.lineas))
            u.extra['nombre'] = ' '.join(nombre_lineas)
            u.notas_extra.extend(b.notas)
            u.paginas.add(b.pagina)
            unidades[u.id] = u
            titulo_actual = u
            cap_actual = None
            art_actual = None
            pend_pags = []
            i += 1
            continue
        if mc:
            num = mc.group(1)
            bl = [b]
            nombre_lineas = [l.strip() for l in b.lineas[1:]]
            if not nombre_lineas:
                k = siguiente_parr(i + 1)
                bl.append(bloques[k])
                nombre_lineas = [l.strip() for l in bloques[k].lineas]
                i = k
            u = Unidad('estructura', f'{titulo_actual.id}-cap-{num}', '', titulo_actual.id)
            u.cabecera_literal = re.sub(r'^###\s+', '', '\n\n'.join(render_parrafo(x.lineas) for x in bl))
            u.extra['nombre'] = ' '.join(nombre_lineas)
            for x in bl:
                u.notas_extra.extend(x.notas)
                u.paginas.add(x.pagina)
            unidades[u.id] = u
            titulo_actual.hijos.append(('id', u.id))
            cap_actual = u
            art_actual = None
            pend_pags = []
            i += 1
            continue
        if ma:
            aid = id_articulo(ma)
            if aid in unidades:
                INF.add('articulo_repetido', aid)
                aid += '-dup'
            cab = re.sub(r'\s+', ' ', (ma.group('cab') + (ma.group('suf') or '')).strip())
            u = Unidad('articulo', aid, cab, cap_actual.id)
            u.extra['numero'] = (ma.group('t'), ma.group('c'), ma.group('a'))
            # reescribe la primera línea con el formato del esquema: **Artículo 5.1.2.** Texto
            resto = ma.group('resto')
            primera_linea = f'**{cab}**' + (' ' + resto.lstrip() if resto.strip() else (resto if resto.endswith('  ') else ''))
            b.lineas = [primera_linea] + b.lineas[1:]
            u.bloques.extend(pend_pags)
            pend_pags = []
            u.bloques.append(b)
            unidades[aid] = u
            cap_actual.hijos.append(('id', aid))
            art_actual = u
            i += 1
            continue
        # epígrafe interno: párrafo corto seguido inmediatamente de un artículo
        k = siguiente_parr(i + 1)
        if es_epigrafe(b) and k < n and ARTICULO_RE.match(bloques[k].lineas[0]):
            txt = ' '.join(l.strip() for l in b.lineas)
            cap_actual.hijos.append(('epigrafe', render_parrafo(b.lineas)))
            cap_actual.notas_extra.extend(f'(epígrafe «{txt}») {x}' for x in b.notas)
            cap_actual.paginas.add(b.pagina)
            INF.add('epigrafes', f'{cap_actual.id}: {txt}')
            art_actual = None
            i += 1
            continue
        if art_actual is None:
            INF.add('texto_fuera_de_articulo', f'{b.archivo} p.{b.pagina}: {b.texto[:80]!r}')
            i += 1
            continue
        art_actual.bloques.append(b)
        i += 1
    return unidades


def quitar_pag_finales(u):
    while u.bloques and u.bloques[-1].tipo == 'pag':
        u.bloques.pop()


# Artículos eliminados o derogados que la versión MINVU de la OGUC no trae (ni siquiera como "Derogado."),
# pero que existen en el texto de LeyChile: se crean con cuerpo "Derogado." para que la numeración y las
# citas no queden rotas. La fuente no trae nota de derogación para ellos. verificar_oguc.py los excluye
# de la comparación de fidelidad (su texto no está en la fuente).
NOTA_SIN_FUENTE = ('Artículo eliminado o derogado; la versión MINVU de la OGUC no lo trae '
                   '(figura como eliminado en el texto de LeyChile). La fuente no trae la nota de derogación.')
DEROGADOS_SIN_FUENTE = {
    'oguc-4.8.6': 'oguc-4.8.5',
    'oguc-4.9.15': 'oguc-4.9.14',
    'oguc-4.9.16': 'oguc-4.9.15',
    'oguc-4.9.17': 'oguc-4.9.16',
}


def agregar_derogados_sin_fuente(unidades):
    """Inserta los DEROGADOS_SIN_FUENTE justo después del artículo anterior, en su capítulo."""
    nuevas = OrderedDict()

    def crear(nid, previo, u_previo):
        t, c, a = re.match(r'oguc-(\d+)\.(\d+)\.(\d+)$', nid).groups()
        cab = f'Artículo {t}.{c}.{a}.'
        n = Unidad('articulo', nid, cab, u_previo.padre)
        n.extra['numero'] = (t, c, a)
        n.notas_extra.append(NOTA_SIN_FUENTE)
        n.bloques.append(Bloque([f'**{cab}** Derogado.'], 0, [], '', tipo='parr'))  # página 0: sin página en la fuente
        cap = unidades[u_previo.padre]
        cap.hijos.insert(cap.hijos.index(('id', previo)) + 1, ('id', nid))
        INF.add('derogado_sin_fuente', nid)
        return n

    def poner(k, u):
        nuevas[k] = u
        for nid, previo in DEROGADOS_SIN_FUENTE.items():
            if previo == k and nid not in unidades:
                poner(nid, crear(nid, previo, u))

    for k, u in unidades.items():
        poner(k, u)
    return nuevas


def vigencia_de(texto_articulo):
    cuerpo = re.sub(r'^\*\*[^*]+\*\*', '', texto_articulo.strip()).strip()
    if re.match(r'^\(?Suprimido\)?', cuerpo):
        return 'suprimido'
    if re.match(r'^\(?Derogado\)?', cuerpo):
        return 'derogado'
    return 'vigente'


# --------------------------------------------------------------------------
# 5. Preliminares (OGUC-01) y artículos finales/transitorios/anexo (OGUC-09)
# --------------------------------------------------------------------------
def unidades_preliminares(ruta):
    """Resumen de modificaciones (pp. 1-5) y Artículo primero (p. 15).

    La lista recapitulativa (pp. 7-9) y el índice (pp. 11-13) son material editorial
    del compilador: no se convierten en nodos (el índice lo reemplazan los nodos de estructura).
    """
    archivo = os.path.basename(ruta)
    uds = OrderedDict()
    res = Unidad('seccion', 'oguc-resumen-modificaciones',
                 'Resumen de modificaciones y rectificaciones de la Ordenanza General de Urbanismo y Construcciones', 'oguc')
    art1 = Unidad('articulo', 'oguc-articulo-primero', 'Artículo primero (D.S. N° 47, de 1992)', 'oguc')
    for num, lineas in leer_paginas(ruta):
        if num not in (1, 2, 3, 4, 5, 15):
            continue
        ls = [l for l in lineas if not l.startswith('## Página PDF') and l.strip() != '---']
        while ls and not ls[-1].strip():
            ls.pop()
        pie = ls.pop()
        if not PIE_RE.match(pie.strip()):
            INF.add('pie_no_reconocido', f'{archivo} p.{num}: {pie!r}')
        destino = res if num <= 5 else art1
        if num == 15:
            while ls and not ls[0].strip():
                ls.pop(0)
            if ls and ls[0].strip() == ENCAB_OGUC:
                ls.pop(0)  # encabezado de página
        destino.bloques.append(Bloque([], num, [], archivo, tipo='pag'))
        actual = None
        primera_pag = num == 1 or num == 15
        for l in ls + ['']:
            if not l.strip():
                if actual is not None:
                    txt = ' '.join(x.strip() for x in actual.lineas)
                    repetido = (not primera_pag and
                                (txt.startswith('RESUMEN DE MODIFICACIONES') or txt.startswith('ORDENANZA GENERAL DE URBANISMO')
                                 or txt.startswith('\\* ')))
                    if repetido:
                        INF.add('encabezado_preliminares_quitado', f'p.{num}: {txt[:60]}')
                    else:
                        destino.bloques.append(actual)
                actual = None
                continue
            if actual is None:
                actual = Bloque([], num, [], archivo)
            actual.lineas.append(l)
    uds[res.id] = res
    uds[art1.id] = art1
    return uds


ANEXO_INICIO_RE = re.compile(
    r'^(Disposición [Tt]ransitoria del (D\.S\.)\s*N?º?\s*(?P<n1>\d+)\s*[-–]\s*D\.O\.\s*(?P<f1>[\d.\-]+)'
    r'|Fija plazo para cumplir requisitos que indica D\.S\.\s*Nº?(?P<n2>\d+)\s*[-–]\s*D\.O\.\s*(?P<f2>[\d.\-]+)'
    r'|Cursa con alcance el D\.S\.\s*N?°?\s*(?P<n3>\d+),\s*(de|DE)\s*(?P<a3>\d{4}))')


def anio_de(fecha):
    m = re.search(r'(\d{2,4})\.?\s*$', fecha.strip().rstrip('.'))
    a = m.group(1)
    if len(a) == 2:
        a = ('19' if int(a) > 50 else '20') + a
    return a


def unidades_finales(ruta):
    """Artículos segundo y tercero, transitorios de la OGUC y anexo de disposiciones de decretos."""
    archivo = os.path.basename(ruta)
    bloques = bloques_de_archivo(ruta)
    uds = OrderedDict()
    trans = Unidad('estructura', 'oguc-transitorios', 'Artículos transitorios', 'oguc')
    trans.extra['nombre'] = 'ARTÍCULOS TRANSITORIOS'
    anexo = Unidad('estructura', 'oguc-anexo', 'Artículos transitorios y otras materias relacionadas con la OGUC', 'oguc')
    anexo.extra['nombre'] = 'ARTICULOS TRANSITORIOS Y OTRAS MATERIAS RELACIONADAS CON LA ORDENANZA GENERAL DE URBANISMO Y CONSTRUCCIONES'
    anexo.cabecera_literal = ''
    actual = None
    ntrans = 0
    pend = []
    ultimo_alcance_ds = None
    for b in bloques:
        if b.tipo == 'pag':
            if actual is not None:
                actual.bloques.append(b)
            else:
                pend.append(b)
            continue
        t0 = b.lineas[0].strip()
        nuevo = None
        if t0.startswith('ARTÍCULO SEGUNDO'):
            nuevo = Unidad('articulo', 'oguc-articulo-segundo', 'Artículo segundo (D.S. N° 47, de 1992)', 'oguc')
        elif t0.startswith('ARTÍCULO TERCERO'):
            nuevo = Unidad('articulo', 'oguc-articulo-tercero', 'Artículo tercero (D.S. N° 47, de 1992)', 'oguc')
        elif t0.startswith('ARTÍCULO TRANSITORIO'):
            ntrans += 1
            nuevo = Unidad('articulo', f'oguc-transitorio-{ntrans}', f'Artículo transitorio ({ntrans})', 'oguc-transitorios')
            trans.hijos.append(('id', nuevo.id))
        else:
            m = ANEXO_INICIO_RE.match(t0)
            if m:
                if m.group('n3'):
                    ds = m.group('n3')
                    # el alcance de Contraloría se agrega al nodo del mismo decreto si lo precede
                    if actual is not None and actual.id.startswith('oguc-anexo-') and actual.extra.get('ds') == ds:
                        nuevo = None
                    else:
                        nuevo = Unidad('seccion', f'oguc-anexo-ds-{ds}-{m.group("a3")}', t0, 'oguc-anexo')
                        nuevo.extra['ds'] = ds
                else:
                    ds = m.group('n1') or m.group('n2')
                    fecha = m.group('f1') or m.group('f2')
                    nuevo = Unidad('seccion', f'oguc-anexo-ds-{ds}-{anio_de(fecha)}', t0.rstrip('. '), 'oguc-anexo')
                    nuevo.extra['ds'] = ds
            elif t0.startswith('N° OF25144/2026'):
                nuevo = None  # alcance de Contraloría al D.S. 10 de 2026: sigue en el mismo nodo
        if nuevo is not None:
            if nuevo.id in uds:
                INF.add('anexo_id_repetido', nuevo.id)
                nuevo.id += '-b'
            if actual is not None:
                quitar_pag_finales_y_mover(actual, nuevo)
            nuevo.bloques.extend(pend)
            pend = []
            uds[nuevo.id] = nuevo
            if nuevo.padre == 'oguc-anexo':
                anexo.hijos.append(('id', nuevo.id))
            actual = nuevo
        if actual is None:
            INF.add('texto_fuera_de_articulo', f'{archivo} p.{b.pagina}: {b.texto[:80]!r}')
            continue
        actual.bloques.append(b)
    uds[trans.id] = trans
    uds[anexo.id] = anexo
    return uds


def quitar_pag_finales_y_mover(anterior, nuevo):
    mover = []
    while anterior.bloques and anterior.bloques[-1].tipo == 'pag':
        mover.insert(0, anterior.bloques.pop())
    nuevo.bloques.extend(mover)


# --------------------------------------------------------------------------
# 6. Citas
# --------------------------------------------------------------------------
SUFIJOS = r'(?:[Bb]is|BIS|[Tt]er|qu[aá]ter|quinquies|sexies|septies|octies|nonies|decies|undecies|duodecies)'
NUM_ART = (r'(?:\d+\.\d+\.\d+\.?(?:\s*' + SUFIJOS + r'\b\.?(?:\s*[A-E]\b\.?)?)?'
           r'|\d+(?:\s*[°º])?(?:\s+' + SUFIJOS + r'\b)?(?:\s+[A-E]\)?(?=[\s,.]|$))?)')
SEP = r'(?:\s*,\s*y\s+|\s*,\s*|\s+y\s+|\s+al\s+|\s+a\s+|\s+hasta\s+el\s+|\s+o\s+|\s+e\s+)'
CITA_RE = re.compile(r'\b(?P<pal>[Aa]rt[íi]culos?|ARTÍCULOS?|[Aa]rts?\.)\s+(?:N[°º]\s*)?(?P<lista>' + NUM_ART + r'(?:' + SEP + NUM_ART + r')*)')
NUM_ITEM_RE = re.compile(NUM_ART)
# Conector entre la lista de artículos y el cuerpo legal: ", de la", "del", "todos de la", "transitorios de la"…
CONECTOR_RE = re.compile(
    r'^[\s,]*(?:[°º]\s*)?(?P<trans>transitori[oa]s?\s*)?,?\s*'
    r'(?:(?:inciso|numeral|n[úu]mero|letra|literal)\s[^,.;]{0,40}?\s+)?'
    r'(?:(?:todos?|ambos|todas|ambas)\s+)?(?:de\s+la|del|de\s+los|de)\s+(?P<ref>.{0,120})', re.S)
MENCION_LEY_RE = re.compile(
    r'(Ley\s+General\s+de\s+Urbanismo|[Ll]ey\s+[Gg]eneral|LGUC|L\.G\.U\.C\.|D\.F\.L\.\s*N?[°º]?\s*\d+[^.;]{0,40}?\d{4}|D\.F\.L\.\s*N?[°º]?\s*\d+'
    r'|[Ll]ey\s+N?[°º]?\s*\d[\d.]*\d|Decreto\s+(?:con\s+Fuerza\s+de\s+Ley|Ley)\s+N?[°º]?\s*[\d.]+|D\.L\.\s*N?[°º]?\s*[\d.]+'
    r'|D\.S\.\s*N?[°º]?\s*\d+|decreto\s+supremo|[Rr]eglamento|C[oó]digo\s+\w+|Constituci[oó]n|Ordenanza\s+General|OGUC)')


def clasificar_ref(ref):
    """Clasifica el texto que sigue a 'de la'/'del'. Devuelve 'lguc', 'oguc', 'ley-N', 'dfl-2-1959',
    'otra', 'atras' (remite a un cuerpo mencionado antes) o None."""
    r = ref.strip()
    r2 = re.sub(r'^(?:mism|dich|referid|citad|aludid|mencionad)[oa]\s+', '', r)
    if r2 != r and re.match(r'([Ll]ey\s+[Gg]eneral|LGUC)', r2):
        return 'lguc'
    if re.match(r'(presente|esta|este)\s+(Ordenanza|reglamento|decreto|Decreto)|(la\s+)?Ordenanza\s+General|OGUC|O\.G\.U\.C', r):
        return 'oguc' if not re.match(r'(presente|este)\s+(decreto|Decreto)', r) else 'propio'
    if re.match(r'D\.S\.\s*N?[°º]?\s*47\b.{0,30}1992', r):
        return 'oguc'
    if re.match(r'([Ll]ey\s+[Gg]eneral|LGUC|L\.G\.U\.C|D\.F\.L\.\s*N?[°º]?\s*458\b|DFL\s*N?[°º]?\s*458\b)', r):
        return 'lguc'
    m = re.match(r'[Ll]ey\s+N?[°º]?\s*(\d[\d.]*\d)', r)
    if m:
        return 'ley-' + m.group(1).replace('.', '')
    if re.match(r'D\.F\.L\.\s*N?[°º]?\s*2\b[^.;]{0,40}1959', r):
        return 'dfl-2-1959'
    if re.match(r'(?:(?:mism|dich|referid|citad|aludid|mencionad)[oa]\s+(?:ley|Ley|cuerpo\s+legal|texto\s+legal|norma)|ese\s+mismo\s+cuerpo\s+legal)', r):
        return 'atras'
    if re.match(r'(?:[Ll]a\s+)?[Ll]ey(?=\s*[,.;)]|\s+y\b|\s+o\b|\s+para\b|\s+en\b|\s*$)', r):
        return 'ley-generica'
    if re.match(r'(D\.S\.|D\.L\.|D\.F\.L\.|[Dd]ecreto|[Rr]eglamento|C[oó]digo|Constituci[oó]n|[Ll]ey\s+(de|Orgánica)|[Ll]ey\b|'
                r'(mismo|dicho|referido|citado)\s+(reglamento|decreto))', r):
        return 'otra'
    return None


def norm_ley(s):
    return s.replace('.', '').strip()


def items_de_lista(lista):
    """Devuelve [(numero_texto, conector_previo)]."""
    items = []
    pos = 0
    for m in NUM_ITEM_RE.finditer(lista):
        entre = lista[pos:m.start()]
        conector = None
        if items:
            conector = 'al' if re.search(r'\bal\b|\ba\b|\bhasta\b', entre) else 'y'
        items.append((m.group(0), conector))
        pos = m.end()
    return items


def id_oguc_de(num_txt):
    m = re.match(r'(\d+)\.(\d+)\.(\d+)\.?\s*(' + SUFIJOS + r')?\.?\s*([A-E])?', num_txt.strip())
    base = f'oguc-{m.group(1)}.{m.group(2)}.{m.group(3)}'
    if m.group(4):
        base += '-' + quitar_tildes(m.group(4).lower())
        if m.group(5):
            base += '-' + m.group(5).lower()
    return base


def id_ley_num(num_txt):
    m = re.match(r'(\d+)\s*[°º]?\s*(' + SUFIJOS + r')?\s*([A-E])?', num_txt.strip())
    s = m.group(1)
    if m.group(2):
        s += '-' + quitar_tildes(m.group(2).lower())
    if m.group(3):
        s += '-' + m.group(3).lower()
    return s


def extraer_citas(texto, ids_oguc, orden_oguc, id_propio):
    """Devuelve (cita, cita_externa, dudosas)."""
    cita, externa, dudosas = [], [], []
    plano = re.sub(r'<!--.*?-->', ' ', texto)
    plano = re.sub(r'\*\[.*?\]\*', ' ', plano)
    plano = plano.replace('**', '')
    plano = re.sub(r'\s+', ' ', plano)

    def add(lista, x):
        if x not in lista and x != id_propio:
            lista.append(x)

    def resolver_atras(pos):
        previo = plano[:pos]
        for mm in reversed(list(MENCION_LEY_RE.finditer(previo))):
            c = clasificar_ref(mm.group(0))
            if c not in (None, 'oguc', 'propio', 'atras', 'ley-generica'):
                return c
        return None

    for m in CITA_RE.finditer(plano):
        items = items_de_lista(m.group('lista'))
        despues = plano[m.end():m.end() + 200]
        ref = None
        con = CONECTOR_RE.match(despues)
        trans = bool(re.match(r'\s*[°º]?\s*transitori', despues))
        if re.match(r'\s*[°º]?\s*([Tt]ransitorio\s*\.?\s*-|:)', despues):
            continue  # encabezado "Artículo 1° Transitorio.-" de una disposición del anexo
        if con:
            ref = clasificar_ref(con.group('ref'))
        if ref is None:
            frase = re.split(r'\.\s+[A-ZÁÉÍÓÚ]', despues + ' ', maxsplit=1)[0]
            mt = re.search(r'\b(?:todos|ambos|todas|ambas)\s+(?:de\s+la|del|de\s+ese)\s+(.{0,80})', frase)
            if mt:
                ref = clasificar_ref(mt.group(1))
        inferida = False
        if ref == 'atras':
            ref = resolver_atras(m.start())
            inferida = True
        tiene_puntos = all(re.match(r'\d+\.\d+\.\d+', n) for n, _ in items)
        if tiene_puntos:
            if ref in ('otra',):
                dudosas.append(f'{id_propio}: "{m.group(0)} {despues[:50]}" (número de otro reglamento; no se enlaza)')
                continue
        else:
            if ref in (None, 'ley-generica') and not trans:
                r2 = resolver_atras(m.start())
                if ref == 'ley-generica':
                    ref = r2 if r2 not in (None, 'oguc', 'propio') else 'lguc'
                    dudosas.append(f'{id_propio}: "de la ley" interpretado como {ref}: "{m.group(0)} {despues[:50]}"')
                elif r2 == 'lguc':
                    ref = 'lguc'
                    inferida = True
                else:
                    dudosas.append(f'{id_propio}: sin cuerpo legal identificable, no se enlaza: "{m.group(0)} {despues[:60]}"')
                    continue
            if ref in (None, 'otra', 'oguc', 'propio'):
                if ref == 'otra':
                    dudosas.append(f'{id_propio}: otra norma sin nodo, no se enlaza: "{m.group(0)} {despues[:50]}"')
                elif ref is None:
                    dudosas.append(f'{id_propio}: sin cuerpo legal identificable, no se enlaza: "{m.group(0)} {despues[:60]}"')
                continue
            if inferida:
                dudosas.append(f'{id_propio}: cuerpo legal inferido por contexto ({ref}): "{m.group(0)} {despues[:50]}"')
        prev = None
        for num_txt, conector in items:
            if re.match(r'\d+\.\d+\.\d+', num_txt):
                nid = id_oguc_de(num_txt)
                if conector == 'al' and prev in orden_oguc and nid in orden_oguc:
                    a, b = orden_oguc.index(prev), orden_oguc.index(nid)
                    if 0 <= b - a <= 30:
                        for x in orden_oguc[a + 1:b]:
                            add(cita, x)
                    else:
                        dudosas.append(f'{id_propio}: rango no expandido "{m.group(0)}"')
                if nid in ids_oguc:
                    add(cita, nid)
                else:
                    dudosas.append(f'{id_propio}: artículo OGUC inexistente "{num_txt}" en "{m.group(0)}"')
                prev = nid
            else:
                n = id_ley_num(num_txt)
                destino = ref
                nid = f'{destino}-transitorio-{n}' if trans else f'{destino}-{n}'
                if conector == 'al' and prev and not trans:
                    pa = re.match(r'.*-(\d+)$', prev)
                    pb = re.match(r'(\d+)$', n)
                    if pa and pb and 0 < int(pb.group(1)) - int(pa.group(1)) <= 20:
                        for k in range(int(pa.group(1)) + 1, int(pb.group(1))):
                            add(cita, f'{destino}-{k}')
                add(cita, nid)
                prev = nid
    # normas técnicas NCh
    for m in re.finditer(r'\bNCh\.?\s*N?[°º]?\s*(\d+(?:/\d+)?)', plano):
        add(externa, f'NCh {m.group(1)}')
    for m in re.finditer(r'\bNCh\s*-\s*ISO\s*(\d+)', plano):
        add(externa, f'NCh-ISO {m.group(1)}')
    return cita, externa, dudosas


# --------------------------------------------------------------------------
# 7. Definiciones
# --------------------------------------------------------------------------
DEF_RE = re.compile(r'^["“”]\s*(?P<term>[^"“”:]{2,120}?)\s*(?:["“”]\s*(?P<par>\([^)]*\))?\s*:|:)')
# lista con guiones: '- Vivienda económica: la que …' (art. 6.1.2)
DEF_LISTA_RE = re.compile(r'^-\s+(?P<term>[A-ZÁÉÍÓÚÑ][^:"“”]{1,60}?)(?P<par>)\s*:\s')
# término sin comilla de apertura (errata del original: 'Instalación de publicidad”:')
DEF_SIN_APERTURA_RE = re.compile(r'^(?P<term>[A-ZÁÉÍÓÚÑ][^"“”:]{1,80}?)["“”]\s*(?P<par>\([^)]*\))?\s*:')


def extraer_definiciones(u, primer_bloque_idx=1):
    """Agrupa los párrafos de un artículo de definiciones por término."""
    defs = []
    actual = None
    for b in u.bloques[primer_bloque_idx:]:
        if b.tipo == 'pag':
            if actual is not None:
                actual['bloques'].append(b)
            continue
        # el término puede ocupar más de una línea ('“Patrón nacional … de Planificación\nTerritorial”:'):
        # se busca sobre el párrafo completo unido, no solo sobre su primera línea
        cab = ' '.join(l.strip() for l in b.lineas[:3]).strip()
        m = (DEF_RE.match(cab) or DEF_SIN_APERTURA_RE.match(cab) or DEF_LISTA_RE.match(cab))
        if b.lineas[0].startswith('Las definiciones de los vocablos'):
            actual = None  # inciso final del artículo: no pertenece a ninguna definición
            continue
        if m:
            term = m.group('term').strip().rstrip('"“”').strip()
            actual = {'termino': term, 'bloques': [b]}
            if m.group('par'):
                actual['termino_completo'] = f"{term} {m.group('par')}"
            defs.append(actual)
        elif actual is not None:
            actual['bloques'].append(b)
    for d in defs:
        while d['bloques'] and d['bloques'][-1].tipo == 'pag':
            d['bloques'].pop()
    return defs


# --------------------------------------------------------------------------
# 8. Escritura
# --------------------------------------------------------------------------
class Lista(list):
    pass


def _rep_lista_flujo(dumper, data):
    return dumper.represent_sequence('tag:yaml.org,2002:seq', data, flow_style=True)


yaml.SafeDumper.add_representer(Lista, _rep_lista_flujo)


def yaml_cabecera(d):
    return yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=1000, default_flow_style=False)


def escribir(ruta, cabecera, cuerpo):
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write('---\n')
        f.write(yaml_cabecera(cabecera))
        f.write('---\n\n')
        f.write(cuerpo.rstrip() + '\n')


def cuerpo_literal(texto, extra=''):
    s = '## Texto literal\n\n' + texto.strip() + '\n'
    if extra:
        s += '\n' + extra.strip() + '\n'
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--informe', help='escribe el informe de diagnóstico en JSON')
    args = ap.parse_args()

    archivos = sorted(glob.glob(os.path.join(FUENTES, 'OGUC-0*.md')))
    assert len(archivos) == 9, archivos

    # --- preliminares
    prelim = unidades_preliminares(archivos[0])
    # --- títulos 1 a 7
    bloques = []
    for ruta in archivos[1:8]:
        bloques.extend(bloques_de_archivo(ruta))
    uds_tit = segmentar_titulos(bloques)
    # --- finales
    finales = unidades_finales(archivos[8])

    for u in list(uds_tit.values()) + list(finales.values()) + list(prelim.values()):
        quitar_pag_finales(u)

    uds_tit = agregar_derogados_sin_fuente(uds_tit)
    articulos = [u for u in uds_tit.values() if u.tipo == 'articulo']
    orden_oguc = [u.id for u in articulos]
    ids_oguc = set(orden_oguc)

    # --- raíz
    raiz = Unidad('estructura', 'oguc', 'Ordenanza General de Urbanismo y Construcciones', None)
    raiz.extra['nombre'] = 'ORDENANZA GENERAL DE URBANISMO Y CONSTRUCCIONES'
    raiz.hijos = [('id', 'oguc-resumen-modificaciones'), ('id', 'oguc-articulo-primero')]
    raiz.hijos += [('id', u.id) for u in uds_tit.values() if re.match(r'oguc-titulo-\d+$', u.id)]
    raiz.hijos += [('id', 'oguc-articulo-segundo'), ('id', 'oguc-articulo-tercero'),
                   ('id', 'oguc-transitorios'), ('id', 'oguc-anexo')]

    todas = OrderedDict()
    todas[raiz.id] = raiz
    for d in (prelim, uds_tit, finales):
        for k, v in d.items():
            todas[k] = v

    # --- limpiar salida previa
    os.makedirs(SALIDA_OGUC, exist_ok=True)
    os.makedirs(SALIDA_DEF, exist_ok=True)
    for f in glob.glob(os.path.join(SALIDA_OGUC, 'oguc*.md')) + glob.glob(os.path.join(SALIDA_DEF, 'def-oguc-*.md')):
        os.remove(f)

    titulos_nombre = {}
    citas_dudosas = []
    resumen_citas = {'cita': 0, 'cita_externa': 0}

    # nombres para los títulos de estructura
    for u in todas.values():
        if u.tipo == 'estructura' and re.match(r'oguc-titulo-\d+$', u.id):
            num = u.id.split('-')[-1]
            u.titulo = f'Título {num}: {u.extra["nombre"].rstrip(". ").capitalize()}'
        elif u.tipo == 'estructura' and '-cap-' in u.id:
            t, c = re.match(r'oguc-titulo-(\d+)-cap-(\d+)', u.id).groups()
            nombre = re.sub(r'\s+', ' ', u.extra['nombre']).rstrip('. ')
            u.titulo = f'Título {t}, Capítulo {c}: {nombre.capitalize()}'

    def paginas_desc(u):
        ps = {b.pagina for b in u.bloques if b.tipo == 'parr' and b.pagina} | set(u.paginas)
        for t, h in u.hijos:
            if t == 'id' and h in todas:
                ps |= paginas_desc(todas[h])
        return ps

    for u in todas.values():
        if u.tipo == 'estructura':
            u.paginas = paginas_desc(u)

    def rel(u, texto):
        cita, ext, dud = extraer_citas(texto, ids_oguc, orden_oguc, u.id)
        citas_dudosas.extend(dud)
        resumen_citas['cita'] += len(cita)
        resumen_citas['cita_externa'] += len(ext)
        return {'cita': Lista(cita), 'cita_externa': Lista(ext)}

    definiciones = []
    for u in todas.values():
        if u.tipo == 'estructura':
            partes = []
            if u.cabecera_literal:
                partes.append(u.cabecera_literal)
            cuerpo = ''
            if partes:
                cuerpo = cuerpo_literal('\n\n'.join(partes))
            lineas = []
            for tipo, val in u.hijos:
                if tipo == 'id':
                    lineas.append(f'- [[{val}]]')
                else:
                    if lineas:
                        lineas.append('')
                    lineas.append('**' + val.replace('  \n', ' ').replace('\n', ' ').strip() + '**')
                    lineas.append('')
            cuerpo += '\n## Contenido\n\n' + '\n'.join(lineas) + '\n'
            cab = {}
            cab['id'] = u.id
            cab['tipo'] = 'estructura'
            cab['fuente'] = 'OGUC'
            cab['titulo'] = u.titulo
            cab['padre'] = u.padre
            cab['nombre'] = re.sub(r'\s+', ' ', u.extra.get('nombre', '')).strip()
            cab['vigencia'] = 'vigente'
            cab['version'] = VERSION
            if u.pagina_pdf():
                cab['pagina_pdf'] = u.pagina_pdf()
            mods = u.modificaciones()
            if mods:
                cab['modificaciones'] = mods
            cab['resumen'] = ''
            cab['palabras_clave'] = Lista()
            cab['hijos'] = Lista([v for t, v in u.hijos if t == 'id'])
            escribir(os.path.join(SALIDA_OGUC, u.id + '.md'), cab, cuerpo)
            continue
        texto = render_bloques(u.bloques)
        u.vigencia = vigencia_de(texto) if u.tipo == 'articulo' else 'vigente'
        if u.id == 'oguc-anexo-ds-58-2010':
            u.vigencia = 'derogado'  # nota: "Artículo transitorio derogado por D.S. 109 – D.O. 04.06.15."
        if u.id.startswith('oguc-transitorio-'):
            mo = re.search(r'D\.S\.\s*0?(\d+)\s*[–-]\s*D\.O\.\s*\d{2}\.\d{2}\.(\d{2,4})\b', ' '.join(u.modificaciones()))
            if mo:
                anio = mo.group(2) if len(mo.group(2)) == 4 else '20' + mo.group(2)
                u.titulo = f'Artículo transitorio (D.S. {mo.group(1)}, D.O. {anio})'
        cab = {}
        cab['id'] = u.id
        cab['tipo'] = u.tipo
        cab['fuente'] = 'OGUC'
        cab['titulo'] = u.titulo
        cab['padre'] = u.padre
        cab['vigencia'] = u.vigencia
        cab['version'] = VERSION
        cab['pagina_pdf'] = u.pagina_pdf()
        cab['modificaciones'] = u.modificaciones()
        cab['resumen'] = ''
        cab['palabras_clave'] = Lista()
        if u.id == 'oguc-resumen-modificaciones':
            # la tabla menciona artículos con numeración histórica: no se extraen citas
            cab['relaciones'] = {'cita': Lista(), 'cita_externa': Lista()}
        else:
            cab['relaciones'] = rel(u, texto)
        escribir(os.path.join(SALIDA_OGUC, u.id + '.md'), cab, cuerpo_literal(texto))
        # definiciones
        if u.id in ('oguc-1.1.2', 'oguc-6.1.2'):
            for d in extraer_definiciones(u):
                definiciones.append((u, d))

    # --- nodos de definición
    usados = {}
    for u, d in definiciones:
        did = 'def-oguc-' + slug(d['termino'])
        if did in usados:
            INF.add('definicion_repetida', f'{did} ({usados[did]} y {u.id})')
            did += '-' + slug(u.id.replace('oguc-', 'art-'))
        usados[did] = u.id
        texto = render_bloques(d['bloques'])
        cab = {}
        cab['id'] = did
        cab['tipo'] = 'definicion'
        cab['fuente'] = 'OGUC'
        cab['titulo'] = d['termino']
        cab['padre'] = u.id
        cab['termino'] = d['termino']
        cab['definido_en'] = u.id
        cab['vigencia'] = 'vigente'
        cab['version'] = VERSION
        pags = sorted({b.pagina for b in d['bloques'] if b.tipo == 'parr'})
        cab['pagina_pdf'] = str(pags[0]) if pags[0] == pags[-1] else f'{pags[0]}-{pags[-1]}'
        mods = []
        for b in d['bloques']:
            mods.extend(b.notas)
            if b.tipo == 'parr':
                # marcas '*[Modificado por …]*' / '*[Corregido el …]*' dentro del texto de la definición
                mods.extend(m.group(1).strip() for m in (MARCA_DS68_RE.match(l.strip()) for l in b.lineas) if m)
        cab['modificaciones'] = mods
        cab['resumen'] = ''
        cab['palabras_clave'] = Lista()
        cit, ext, dud = extraer_citas(texto, ids_oguc, orden_oguc, did)
        cab['relaciones'] = {'cita': Lista(cit), 'cita_externa': Lista(ext)}
        escribir(os.path.join(SALIDA_DEF, did + '.md'), cab, cuerpo_literal(texto))

    # --- informe
    por_titulo = defaultdict(int)
    for a in articulos:
        por_titulo[a.extra['numero'][0]] += 1
    INF.d['conteo_articulos_por_titulo'] = dict(por_titulo)
    INF.d['total_articulos'] = len(articulos)
    INF.d['total_definiciones'] = len(definiciones)
    INF.d['total_estructura'] = sum(1 for u in todas.values() if u.tipo == 'estructura')
    INF.d['otros_nodos'] = [u.id for u in todas.values() if u.tipo != 'estructura' and u not in articulos]
    INF.d['vigencia_no_vigente'] = [f'{u.id}: {u.vigencia}' for u in todas.values() if u.vigencia != 'vigente']
    INF.d['citas_dudosas'] = citas_dudosas
    INF.d['citas_totales'] = resumen_citas
    if args.informe:
        with open(args.informe, 'w', encoding='utf-8') as f:
            json.dump(INF.d, f, ensure_ascii=False, indent=1)
    print(f'artículos: {len(articulos)}  definiciones: {len(definiciones)}  '
          f'estructura: {INF.d["total_estructura"]}  otros: {len(INF.d["otros_nodos"])}')
    for k, v in INF.d.items():
        if isinstance(v, list):
            print(f'  {k}: {len(v)}')


if __name__ == '__main__':
    main()
