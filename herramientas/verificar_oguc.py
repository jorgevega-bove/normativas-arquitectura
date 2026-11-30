#!/usr/bin/env python3
"""Verifica los nodos generados por dividir_oguc.py contra las fuentes.

1. Conteo de artículos por título y saltos/repeticiones en la numeración.
2. Fidelidad: compara, palabra por palabra (normalizando espacios), el texto literal de todos
   los nodos (recorridos en el orden de la estructura) contra la fuente sin encabezados, pies
   ni notas al pie. Las únicas diferencias admitidas son las llamadas a nota (números) y los
   cambios de formato del encabezado de artículo (**Artículo 1.1.1. ** -> **Artículo 1.1.1.**).
3. Definiciones: el texto de cada def-oguc-* aparece literal en su artículo.
4. Restos: líneas de nota, encabezado o pie que hayan quedado en los nodos.
5. Citas: destinos inexistentes en nodos/.

Uso: python3 herramientas/verificar_oguc.py
"""
import difflib
import glob
import os
import re
import sys
from collections import defaultdict

import yaml

from dividir_oguc import DEROGADOS_SIN_FUENTE

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES = os.path.join(RAIZ, 'fuentes', 'oguc')
NODOS = os.path.join(RAIZ, 'nodos')

NOTA_TXT = (r'(Modificad[oa]|Modifica\b|Modificación|Incorporad[oa]|Agregad[oa]|Derogad[oa]|Rectificad[oa]|'
            r'Disposición Transitoria|Disposición transitoria|Reemplaza|Capítulo incorporado|De acuerdo con|'
            r'Por D\.O\.|D\.O\.|D\.S\. \d+, \(V|Artículo transitorio derogado|Sustituid[oa]|Suprimid[oa])')
PIE_RE = re.compile(r'(GEN|PLANIF|URB|ARQ|CONST|ECONOM|CATASTROFE|TRANS|ANEXO)\.*\s*\d+[-.]\d+')


def leer_nodo(ruta):
    t = open(ruta, encoding='utf-8').read()
    _, cab, cuerpo = t.split('---\n', 2)
    return yaml.safe_load(cab), cuerpo


def texto_literal(cuerpo):
    m = re.search(r'## Texto literal\n(.*?)(?=\n## |\Z)', cuerpo, re.S)
    return m.group(1) if m else ''


def contenido(cuerpo):
    m = re.search(r'## Contenido\n(.*?)(?=\n## |\Z)', cuerpo, re.S)
    return m.group(1) if m else ''


def tokens(texto):
    texto = re.sub(r'<!--.*?-->', ' ', texto, flags=re.S)
    texto = re.sub(r'<br>|<sup>|</sup>', ' ', texto)
    texto = re.sub(r'^\|?\s*(---\s*\|\s*)+---\s*\|?\s*$', ' ', texto, flags=re.M)  # separador de tabla
    texto = texto.replace('**', ' ').replace('|', ' ').replace('###', ' ').replace('­', ' ')
    return texto.split()


# ---------------------------------------------------------------- fuente limpia (independiente)
def paginas(ruta):
    out = []
    for bloque in re.split(r'\n<a id="pagina-pdf-(\d+)"></a>\n', open(ruta, encoding='utf-8').read())[1:]:
        out.append(bloque)
    return [(int(out[i]), out[i + 1]) for i in range(0, len(out), 2)]


def limpiar(num, txt):
    ls = [l for l in txt.split('\n') if not l.startswith('## Página PDF') and l.strip() != '---'
          and 'Página en blanco' not in l]
    ls = [l for l in ls]
    while ls and not ls[-1].strip():
        ls.pop()
    while ls and not ls[0].strip():
        ls.pop(0)
    if not ls:
        return []
    if PIE_RE.search(ls[-1]):
        ls.pop()
    # encabezados
    out = []
    salto = 0
    for i, l in enumerate(ls):
        s = l.strip()
        if i < 4 and (re.match(r'^T[ÍI]+TULO\s*\d+\s*:.*CAP[ÍI]TULO\s*\d+$', s)
                      or s == 'ORDENANZA GENERAL DE URBANISMO Y CONSTRUCCIONES' and i < 3
                      or s.startswith('ARTICULOS TRANSITORIOS Y OTRAS MATERIAS RELACIONADAS')):
            if s.startswith('ARTICULOS TRANSITORIOS'):
                salto = 1
            continue
        if salto:
            salto = 0
            continue
        out.append(l)
    # bloque de notas: desde la última línea "1 Modificado…"/"Modificado por…" hasta el final
    ini = None
    if num == 417:  # la página empieza sus notas con la continuación de una nota de la pág. 416
        ini = next(k for k, l in enumerate(out) if l.strip().startswith('Su art. 3° señala'))
    for k in range(len(out) - 1, -1, -1):
        s = out[k].strip()
        if ini is not None:
            break
        if re.match(r'^1\s?' + NOTA_TXT, s) or re.match(r'^(Modificad[oa]|Incorporad[oa]) por', s):
            ini = k
            break
    if ini is None:
        for k in range(len(out) - 1, -1, -1):
            if re.match(r'^\d{1,2}\s?' + NOTA_TXT, out[k].strip()) or re.match(r'^([\d ]+1M8 odificado|\d+(\s+\d+)+\s+Modificado)', out[k].strip()):
                ini = k
                break
    if ini is not None:
        if ini > 0 and out[ini - 1].strip() == '1':
            ini -= 1
        out = out[:ini]
    return out


def fuente_tokens():
    archivos = sorted(glob.glob(os.path.join(FUENTES, 'OGUC-0*.md')))
    toks = []
    # preliminares: resumen de modificaciones (pp. 1-5) y artículo primero (p. 15)
    for num, txt in paginas(archivos[0]):
        if num in (1, 2, 3, 4, 5, 15):
            ls = limpiar(num, txt) if num == 15 else [l for l in txt.split('\n')[:-1] if not l.startswith('## ') and l.strip() != '---' and not PIE_RE.search(l)]
            if num in (2, 3, 4, 5):
                ls = [l for l in ls if not l.strip().startswith(('RESUMEN DE MODIFICACIONES', 'ORDENANZA GENERAL DE URBANISMO', '\\* '))]
            toks += tokens('\n'.join(ls))
    for ruta in archivos[1:]:
        for num, txt in paginas(ruta):
            toks += tokens('\n'.join(limpiar(num, txt)))
    return toks


# ---------------------------------------------------------------- nodos en orden de estructura
def cargar_nodos():
    nodos = {}
    for ruta in glob.glob(os.path.join(NODOS, 'oguc', 'oguc*.md')) + glob.glob(os.path.join(NODOS, 'definiciones', 'def-oguc-*.md')):
        cab, cuerpo = leer_nodo(ruta)
        nodos[cab['id']] = (cab, cuerpo)
    return nodos


def nodos_tokens(nodos):
    toks = []
    orden = []

    def visitar(i):
        cab, cuerpo = nodos[i]
        orden.append(i)
        if cab['tipo'] == 'estructura':
            nonlocal toks
            if i != 'oguc':
                toks += tokens(texto_literal(cuerpo))
            for linea in contenido(cuerpo).split('\n'):
                m = re.match(r'^- \[\[(.+?)\]\]', linea)
                if m:
                    visitar(m.group(1))
                elif linea.strip():
                    toks += tokens(linea)   # epígrafe
        elif i not in DEROGADOS_SIN_FUENTE:  # su texto ("Derogado.") no está en la fuente
            toks += tokens(texto_literal(cuerpo))
    visitar('oguc')
    return toks, orden


def alinear(a, b, ventana=400):
    """Alineación rápida: avanza mientras coinciden y resincroniza con difflib en una ventana local.
    Devuelve sólo los tramos distintos como (op, a1, a2, b1, b2)."""
    i = j = 0
    difs = []
    while i < len(a) or j < len(b):
        if i < len(a) and j < len(b) and a[i] == b[j]:
            i += 1
            j += 1
            continue
        wa, wb = a[i:i + ventana], b[j:j + ventana]
        sm = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
        bloque = next((m for m in sm.get_matching_blocks() if m.size >= 4), None)
        if bloque is None:
            if not wa and not wb:
                break
            bloque = difflib.Match(len(wa), len(wb), 0)
        da, db = bloque.a, bloque.b
        op = 'replace' if da and db else ('delete' if da else 'insert')
        difs.append((op, i, i + da, j, j + db))
        i += da
        j += db
        if bloque.size == 0 and da == 0 and db == 0:
            break
    return difs


# números sueltos al pie de página, sin nota asociada (informados por dividir_oguc.py)
ARTEFACTOS = {'918', '1318', '2518'}


def solo_llamadas(A, B):
    """Si B se obtiene de A quitando llamadas a nota, devuelve cuántas; si no, None."""
    i = j = n = 0
    while i < len(A):
        a = A[i]
        b = B[j] if j < len(B) else None
        if a == b:
            i += 1
            j += 1
        elif b is not None and any(a[:k] + a[k + d:] == b for d in (1, 2) for k in range(len(a) - d + 1)
                                   if a[k:k + d].isdigit()):
            i += 1
            j += 1
            n += 1
        elif es_llamada(a):
            i += 1
            n += 1
        else:
            return None
    return n if j == len(B) else None


def es_llamada(t):
    return re.fullmatch(r'\d{1,2}', t) is not None


def main():
    nodos = cargar_nodos()
    ok = True
    # ---------------------------------------------------------------- 1. conteo
    print('== 1. Conteo de artículos')
    arts = {i: c for i, (c, _) in nodos.items() if c['tipo'] == 'articulo' and re.match(r'oguc-\d', i)}
    por_titulo = defaultdict(list)
    for i in arts:
        t, c, a = re.match(r'oguc-(\d+)\.(\d+)\.(\d+)', i).groups()
        por_titulo[int(t)].append(i)
    total = 0
    for t in sorted(por_titulo):
        ids = por_titulo[t]
        sufijos = [i for i in ids if re.search(r'\d-', i)]
        print(f'  Título {t}: {len(ids)} artículos ({len(ids) - len(sufijos)} numerados + {len(sufijos)} bis/ter)')
        total += len(ids)
    print(f'  Total: {total}')
    caps = defaultdict(list)
    for i in arts:
        t, c, a = map(int, re.match(r'oguc-(\d+)\.(\d+)\.(\d+)', i).groups())
        if not re.search(r'\d-', i):
            caps[(t, c)].append(a)
    saltos = []
    for (t, c), nums in sorted(caps.items()):
        esperado = set(range(1, max(nums) + 1))
        faltan = sorted(esperado - set(nums))
        if faltan:
            saltos.append(f'{t}.{c}: faltan {faltan}')
        if len(nums) != len(set(nums)):
            saltos.append(f'{t}.{c}: repetidos')
    print('  Saltos/repeticiones:', saltos or 'ninguno')
    # capítulos según la estructura
    for i, (c, cuerpo) in sorted(nodos.items()):
        if c['tipo'] == 'estructura':
            for h in c.get('hijos', []):
                if h not in nodos:
                    print(f'  ERROR: {i} lista hijo inexistente {h}')
                    ok = False
    # ---------------------------------------------------------------- 2. fidelidad
    print('== 2. Fidelidad palabra a palabra')
    fu = fuente_tokens()
    no, orden = nodos_tokens(nodos)
    faltan_nodos = [i for i, (c, _) in nodos.items() if not i.startswith('def-') and i not in orden]
    if faltan_nodos:
        print('  Nodos no alcanzables desde la raíz:', faltan_nodos)
        ok = False
    print(f'  palabras fuente: {len(fu)}  palabras nodos: {len(no)}')
    llamadas = 0
    formato = 0
    reales = []
    artefactos = []
    for op, a1, a2, b1, b2 in alinear(fu, no):
        A, B = fu[a1:a2], no[b1:b2]
        # 1) llamadas separadas: números de 1-2 cifras eliminados
        if op == 'delete' and all(es_llamada(x) for x in A):
            llamadas += len(A)
            continue
        if op == 'replace':
            n = solo_llamadas(A, B)
            if n is not None:
                llamadas += n
                continue
            if ''.join(A) == ''.join(B):
                formato += 1
                continue
        if op == 'delete' and len(A) == 1 and A[0] in ARTEFACTOS:
            artefactos.append(A[0])
            continue
        ctx = ' '.join(fu[max(0, a1 - 6):a1])
        reales.append(f'{op}: fuente={" ".join(A)[:120]!r} nodos={" ".join(B)[:120]!r}  (tras: …{ctx[-60:]})')
    print(f'  llamadas a nota eliminadas: {llamadas}')
    print(f'  diferencias sólo de formato: {formato}')
    print(f'  números sueltos (artefactos del PDF) eliminados: {artefactos}')
    print(f'  diferencias reales: {len(reales)}')
    for r in reales[:80]:
        print('   ', r)
    if reales:
        ok = False
    # ---------------------------------------------------------------- 3. definiciones
    print('== 3. Definiciones')
    nd = 0
    for i, (c, cuerpo) in nodos.items():
        if c['tipo'] != 'definicion':
            continue
        nd += 1
        padre = nodos[c['definido_en']][1]
        if ' '.join(tokens(texto_literal(cuerpo))) not in ' '.join(tokens(texto_literal(padre))):
            print(f'  ERROR: {i} no aparece literal en {c["definido_en"]}')
            ok = False
    print(f'  {nd} definiciones revisadas')
    # ---------------------------------------------------------------- 4. restos
    print('== 4. Restos de encabezados, pies o notas en el texto')
    restos = []
    for i, (c, cuerpo) in nodos.items():
        for l in texto_literal(cuerpo).split('\n'):
            s = l.strip()
            if (re.match(r'^\d{1,2}\s?' + NOTA_TXT, s) or re.match(r'^T[ÍI]+TULO\s*\d+\s*:', s)
                    or (PIE_RE.search(s) and re.search(r'(ENERO|FEBRERO|MARZO|ABRIL|MAYO|JUNIO|JULIO|AGOSTO|SEPTIEMBRE|OCTUBRE|NOVIEMBRE|DICIEMBRE)', s))
                    or re.fullmatch(r'\d{1,4}', s)):
                restos.append(f'{i}: {s[:90]}')
    print('  ', restos or 'ninguno')
    # ---------------------------------------------------------------- 5. citas
    print('== 5. Citas a nodos inexistentes')
    existentes = {os.path.basename(p)[:-3] for p in glob.glob(os.path.join(NODOS, '**', '*.md'), recursive=True)}
    rotas = defaultdict(list)
    for i, (c, _) in nodos.items():
        for x in (c.get('relaciones') or {}).get('cita', []) or []:
            if x not in existentes:
                rotas[x].append(i)
    for x in sorted(rotas, key=lambda s: (s.split('-')[0], s)):
        print(f'   {x}  <- {", ".join(sorted(rotas[x])[:6])}{" …" if len(rotas[x]) > 6 else ""}')
    print('  total destinos inexistentes:', len(rotas))
    print('RESULTADO:', 'OK' if ok else 'CON OBSERVACIONES')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
