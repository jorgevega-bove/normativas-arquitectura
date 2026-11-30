#!/usr/bin/env python3
"""Mueve de relaciones.interpreta/cita a relaciones.cita_externa (texto libre)
los códigos que no sean oguc-/lguc-/ddu-/def-oguc-. Idempotente."""
import re, sys, glob
OK = re.compile(r'^(oguc|lguc|ddu|def-oguc)-')
def num(n): return f"{int(n):,}".replace(",", ".")
def texto(c):
    m = re.match(r'^reglamento-ley-(\d+)(?:-(\d+))?$', c)
    if m: return f"Reglamento de la Ley {num(m[1])}" + (f", art. {m[2]}" if m[2] else "")
    m = re.match(r'^ley-(\d+)(?:-(\d+))?$', c)
    if m: return f"Ley {num(m[1])}" + (f", art. {m[2]}" if m[2] else "")
    m = re.match(r'^dfl-(\d+)-(\d{4})$', c)
    if m: return f"D.F.L. {m[1]} de {m[2]}"
    m = re.match(r'^dl-(\d+)-(\d+)$', c)
    if m: return f"D.L. {num(m[1])}, art. {m[2]}"
    m = re.match(r'^ds-(\d+)-(\d{4})(?:-(\w+))?$', c)
    if m: return f"D.S. {m[1]} de {m[2]}" + (f" ({m[3].upper()})" if m[3] else "")
    m = re.match(r'^codigo-civil-(\d+)$', c)
    if m: return f"Código Civil, art. {m[1]}"
    return c
def proc(f):
    t = open(f, encoding="utf-8").read(); mov = []
    def rep(m):
        items = [x.strip().strip('"\'') for x in m[2].split(",") if x.strip()]
        keep = [x for x in items if OK.match(x)]
        mov.extend(texto(x) for x in items if not OK.match(x))
        return f"{m[1]}[{', '.join(keep)}]"
    t = re.sub(r'^(\s+(?:interpreta|cita):\s*)\[(.*?)\]', rep, t, flags=re.M)
    if not mov: return False
    mov = list(dict.fromkeys(mov))
    new = "".join(f'    - "{x}"\n' for x in mov)
    if re.search(r'^  cita_externa:', t, re.M):
        t = re.sub(r'(^  cita_externa:\n(?:    - .*\n)*)', lambda m: m[1] + new, t, count=1, flags=re.M)
    else:
        t = t.rstrip("\n") + "\n  cita_externa:\n" + new
    open(f, "w", encoding="utf-8").write(t); return True
n = sum(proc(f) for f in sorted(glob.glob("_trabajo/ddu/final/*.meta.yaml")))
print(n, "archivos corregidos")
