#!/usr/bin/env python3
"""Cierra circulares transcritas con el método económico (una pasada Opus):
1) cotejo automático de cifras (ddu_cotejo_numeros.py), 2) genera los nodos (ddu_nodo.py),
3) marca el método en la cabecera, 4) valida. Uso: ddu_v2_cerrar.py DDU-465 DDU-468 ..."""
import subprocess, sys, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
ids = sys.argv[1:]
py = sys.executable
print(subprocess.run([py, 'herramientas/ddu_cotejo_numeros.py', *ids], cwd=R, capture_output=True, text=True).stdout)
r = subprocess.run([py, 'herramientas/ddu_nodo.py', *ids], cwd=R, capture_output=True, text=True)
print(r.stdout[-2000:], r.stderr[-2000:])
for i in ids:
    p = R / 'nodos/ddu' / (i.lower() + '.md')
    t = p.read_text(encoding='utf-8')
    m = re.search(r"^transcripcion: \{metodo: '[^']*', fecha: '([0-9-]+)'.*?(, alcance: parcial, paginas_transcritas: [^}]*)?\}$", t, flags=re.M)
    if m:
        extra = m.group(2) or ""
        t = t[:m.start()] + f"transcripcion: {{metodo: 'imagen, una pasada Opus + cotejo automático de cifras con OCR', fecha: '{m.group(1)}', revisada: false{extra}}}" + t[m.end():]
    p.write_text(t, encoding='utf-8')
print(subprocess.run([py, 'herramientas/validar.py'], cwd=R, capture_output=True, text=True).stdout.strip().splitlines()[-1])
