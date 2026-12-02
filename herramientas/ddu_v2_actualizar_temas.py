#!/usr/bin/env python3
"""Actualiza las menciones de circulares DDU en temas, trámites, documentos y formularios ahora que las circulares
vigentes están transcritas: quita '(materia según índice)' si el nodo existe; si el nodo no existe (circular no vigente),
lo reemplaza por '(circular no vigente; sin nodo)'. Y funde la lista 'No transcritas (…):' con 'Transcritas:'.
Uso: ddu_v2_actualizar_temas.py [--aplicar]"""
import re, sys, glob
from pathlib import Path
R = Path(__file__).resolve().parent.parent
aplicar = '--aplicar' in sys.argv
existe = {Path(f).stem for f in glob.glob(str(R / 'nodos/ddu/*.md'))}
TAG = re.compile(r'\s*\(materia según índice\)')
tot = rot = 0; arch = 0
for f in sorted(glob.glob(str(R / 'nodos/*/*.md'))):
    if '/ddu/' in f: continue
    t = Path(f).read_text(encoding='utf-8'); n = t
    def fix(m):
        global tot, rot
        linea = m.group(0); ids = re.findall(r'\[\[(ddu-[^\]]+)\]\]', linea)
        tot += 1
        if all(i in existe for i in ids): return TAG.sub('', linea)
        rot += 1; return TAG.sub(' (circular no vigente; sin nodo)', linea)
    n = re.sub(r'^.*\(materia según índice\).*$', fix, n, flags=re.M)
    n = re.sub(r'\n\nNo transcritas[^\n]*:\n', '\n', n)
    if n != t:
        arch += 1
        if aplicar: Path(f).write_text(n, encoding='utf-8')
print(f'{tot} líneas ({rot} a circulares sin nodo) en {arch} archivos', '(aplicado)' if aplicar else '(simulación)')
