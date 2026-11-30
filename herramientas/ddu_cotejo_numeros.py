#!/usr/bin/env python3
"""Coteja números, fechas y referencias de artículos entre la transcripción final de una DDU
y una fuente independiente gratuita: la capa de texto del PDF (si es nativa) o el OCR antiguo.
Lista solo las discrepancias, para revisarlas mirando la imagen.
Uso: ddu_cotejo_numeros.py DDU-459 [DDU-460 ...]"""
import re, sys, subprocess
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parent.parent
OCR = Path.home() / 'import/orig/Circulares DDU/md'
TOK = re.compile(r'\d+(?:[.,°º/-]\d+)*')
def norm(t): return t.replace('º', '°').rstrip('.,')
def tokens(s):
    s = re.sub(r'<!--.*?-->', ' ', s)
    return Counter(norm(t) for t in TOK.findall(s) if len(norm(t)) >= 1)
def fuente(id_):
    for sub in ('generales', 'especificas'):
        p = OCR / sub / f'{id_}.md'
        if p.exists():
            t = p.read_text(encoding='utf-8', errors='replace')
            return t.split('\n', 6)[-1]  # sin cabecera
    return ''
for id_ in sys.argv[1:]:
    a = (R / f'_trabajo/ddu/final/{id_}.md').read_text(encoding='utf-8')
    pdf = Path.home() / f'import/ddu-pdf/{id_}.pdf'
    capa = subprocess.run(['pdftotext', str(pdf), '-'], capture_output=True, text=True).stdout
    ref = capa if len(capa.split()) > 100 else fuente(id_)
    ta, tr = tokens(a), tokens(ref)
    solo_a = ta - tr; solo_r = tr - ta
    print(f'== {id_}: {sum(ta.values())} números; solo en transcripción: {sum(solo_a.values())}; solo en referencia: {sum(solo_r.values())}')
    for t in solo_a:
        for m in re.finditer(re.escape(t), a):
            print(f'  A  {t!r}: …{a[max(0,m.start()-50):m.end()+30]!r}'); break
    for t in solo_r:
        for m in re.finditer(re.escape(t), ref):
            print(f'  REF {t!r}: …{ref[max(0,m.start()-50):m.end()+30]!r}'); break
