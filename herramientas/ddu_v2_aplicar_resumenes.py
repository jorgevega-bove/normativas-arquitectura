#!/usr/bin/env python3
"""Aplica `_trabajo/ddu/resumenes/lote-NN.tsv` (id, resumen, palabras_clave separadas por ' | ') a la cabecera de
`nodos/ddu/<id>.md` (campos `resumen` y `palabras_clave`). ddu_nodo.py los conserva al regenerar. Uso: ddu_v2_aplicar_resumenes.py [lote-01.tsv ...]"""
import sys, re, glob, json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
archivos = sys.argv[1:] or sorted(glob.glob(str(R / '_trabajo/ddu/resumenes/lote-*.tsv')))
n = mal = 0
for a in archivos:
    for lin in Path(a).read_text(encoding='utf-8').splitlines():
        p = lin.split('\t')
        if len(p) != 3 or not p[1].strip(): mal += 1; print('línea mal formada:', lin[:80]); continue
        nid, res, kw = p[0].strip(), p[1].strip(), [k.strip() for k in p[2].split('|') if k.strip()]
        f = R / 'nodos/ddu' / f'{nid}.md'
        if not f.exists(): mal += 1; print('sin nodo:', nid); continue
        t = f.read_text(encoding='utf-8')
        t2 = re.sub(r"^resumen: .*$", 'resumen: ' + json.dumps(res, ensure_ascii=False), t, count=1, flags=re.M)
        t2 = re.sub(r"^palabras_clave: .*$", 'palabras_clave: ' + json.dumps(kw, ensure_ascii=False), t2, count=1, flags=re.M)
        if t2 != t: f.write_text(t2, encoding='utf-8'); n += 1
print(n, 'nodos actualizados;', mal, 'líneas con problema')
