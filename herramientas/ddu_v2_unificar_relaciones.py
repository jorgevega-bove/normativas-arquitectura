#!/usr/bin/env python3
"""Unifica modifica / deroga / cita en relaciones de las circulares DDU usando el verbo de la MATERIA oficial:
 - 'Complementa …'                      -> solo `cita` (no es modificación)
 - 'Deja sin efecto' / 'Deroga' total   -> `deroga`
 - 'Modifica', 'Reemplaza', 'Rectifica' o 'deja sin efecto' PARCIAL (numeral, punto, párrafo, frase…) -> `modifica`
Sin evidencia en la materia no toca nada (queda en el informe). Uso: ddu_v2_unificar_relaciones.py [--aplicar]"""
import re, sys, glob, yaml
from pathlib import Path
R = Path(__file__).resolve().parent.parent
aplicar = '--aplicar' in sys.argv
PARC = re.compile(r'\b(numeral|punto|párrafo|parrafo|frase|inciso|letra|capítulo|capitulo|apartado|nota|tabla)\b', re.I)
def clausulas(m):
    return [c for c in re.split(r'[.;]\s+(?=[A-ZÁÉÍÓÚ])', m) if c.strip()]
def menciona(c, cod):
    if cod.startswith('ddu-esp-'):
        n, a = cod.split('-')[2:4]
        return bool(re.search(r'ESPEC[IÍ]FICA\s*N?[°ºo.]*\s*0*%d\s*/\s*(20)?%s' % (int(n), a), c, re.I))
    n = int(cod.split('-')[1])
    return bool(re.search(r'DDU[\s\-]*(?:N[°ºo.]*\s*)?0*%d(?!\d)' % n, c, re.I)) or bool(re.search(r'\bN[°ºo.]\s*0*%d\b' % n, c))
def clasificar(materia, cod):
    for c in clausulas(materia):
        if not menciona(c, cod): continue
        l = c.lower()
        if 'complementa' in l: return 'cita'
        if re.search(r'deja sin efecto|deroga|dejar sin efecto', l):
            return 'modifica' if PARC.search(c.split('DDU')[0] if False else c) and re.search(r'(deja sin efecto|deroga)[^.]{0,80}\b(numeral|punto|párrafo|parrafo|frase|inciso|letra|capítulo)', l) else 'deroga'
        if re.search(r'modifica|reemplaza|rectifica|ajusta|sustituye|agrega', l): return 'modifica'
    return None
def por_texto(texto, cod):
    """Respaldo: verbo más cercano ANTES de cada mención en el cuerpo de la circular (sin tachados ni notas al margen)."""
    cuerpo = re.sub(r'~~.*?~~', '', texto, flags=re.S)
    cuerpo = re.sub(r'> \[Nota al margen:.*?\]', '', cuerpo, flags=re.S)
    votos = []
    for m in re.finditer(r'[^\n]{0,0}', ''):
        pass
    for lin in cuerpo.splitlines():
        if not menciona(lin, cod): continue
        l = lin.lower()
        pos = {k: max((x.start() for x in re.finditer(v, l)), default=-1) for k, v in
               {'cita': r'complementa', 'deroga': r'deja sin efecto|dejar sin efecto|deroga|queda sin efecto', 'modifica': r'modifica|reemplaza|rectifica|sustituye|ajusta|agrega'}.items()}
        k = max(pos, key=pos.get)
        if pos[k] >= 0:
            if k == 'deroga' and re.search(r'(sin efecto|deroga)[^.]{0,80}\b(numeral|punto|párrafo|parrafo|frase|inciso|letra|capítulo|apartado)', l): k = 'modifica'
            votos.append(k)
    return max(set(votos), key=votos.count) if votos else None
cambios = sin = 0
for f in sorted(glob.glob(str(R / '_trabajo/ddu/final/*.meta.yaml'))):
    cid = Path(f).name[:-10]
    nodo = R / 'nodos/ddu' / (cid.lower() + '.md')
    if not nodo.exists(): continue
    materia = (yaml.safe_load(nodo.read_text(encoding='utf-8').split('---')[1]) or {}).get('materia', '') or ''
    texto = Path(f).read_text(encoding='utf-8'); meta = yaml.safe_load(texto) or {}
    rel = meta.get('relaciones') or {}
    mod, der, cita = list(rel.get('modifica') or []), list(rel.get('deroga') or []), list(rel.get('cita') or [])
    nm, nd, nc = [], [], list(cita)
    for cod in mod + der:
        k = clasificar(materia, cod)
        if k is None: k = por_texto(Path(f).with_suffix('').with_suffix('.md').read_text(encoding='utf-8'), cod)
        if k is None: k = 'modifica' if cod in mod else 'deroga'; sin += 1; print(f'  ? {cid} {cod}: sin evidencia en la materia, se deja como estaba ({k})')
        if k == 'cita':
            if cod not in nc: nc.append(cod)
        elif k == 'deroga': nd.append(cod)
        else: nm.append(cod)
    if (nm, nd, nc) != (mod, der, cita):
        cambios += 1
        print(f'{cid}: modifica {mod}->{nm} | deroga {der}->{nd} | cita +{[c for c in nc if c not in cita]}')
        if aplicar:
            rel['modifica'], rel['deroga'], rel['cita'] = nm, nd, nc
            if not rel['deroga']: rel.pop('deroga')
            meta['relaciones'] = rel
            Path(f).write_text(yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=1000), encoding='utf-8')
print(f'{cambios} circulares con cambios; {sin} relaciones sin evidencia')
