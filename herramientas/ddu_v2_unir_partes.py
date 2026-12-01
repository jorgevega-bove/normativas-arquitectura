#!/usr/bin/env python3
"""Une las partes `_trabajo/ddu/partes/<ID>_pNNN-MMM.md` al texto final `_trabajo/ddu/final/<ID>.md`
(por número de página, sin duplicar). Si quedan todas las páginas 1..total, quita la fila de parciales.tsv.
Uso: ddu_v2_unir_partes.py DDU-472 [DDU-398 ...]"""
import re, sys, csv, glob, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent.parent
RE = re.compile(r"^<!-- pág\. (\d+) -->\s*$", re.M)
def paginas(t):
    ms = list(RE.finditer(t)); out = {}
    for a, b in zip(ms, ms[1:] + [None]):
        out[int(a.group(1))] = t[a.end(): b.start() if b else len(t)].strip("\n")
    return out
for cid in sys.argv[1:]:
    fin = R / f"_trabajo/ddu/final/{cid}.md"
    pg = paginas(fin.read_text(encoding="utf-8"))
    for f in sorted(glob.glob(str(R / f"_trabajo/ddu/partes/{cid}_p*.md"))):
        for n, txt in paginas(Path(f).read_text(encoding="utf-8")).items():
            pg.setdefault(n, txt)
    for n in list(pg):  # limpia comentarios de hueco previos
        pg[n] = re.sub(r"\n*<!--[^>]*(no transcrit|hueco)[^>]*-->\n*", "\n", pg[n], flags=re.I).strip("\n")
    pdf = R.parent / "import" / "ddu-pdf" / f"{cid}.pdf"
    pdf = Path.home() / "import/ddu-pdf" / f"{cid}.pdf"
    total = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout).group(1))
    fin.write_text("\n\n".join(f"<!-- pág. {n} -->\n\n{pg[n]}" for n in sorted(pg)) + "\n", encoding="utf-8")
    falta = [n for n in range(1, total + 1) if n not in pg]
    print(cid, "páginas:", len(pg), "/", total, "faltan:", falta[:10], "..." if len(falta) > 10 else "")
    if not falta:
        p = R / "_trabajo/ddu/parciales.tsv"
        rows = list(csv.DictReader(p.open(encoding="utf-8", newline=""), delimiter="\t"))
        keep = [r for r in rows if r["id"] != cid]
        if len(keep) != len(rows):
            w = csv.DictWriter(p.open("w", encoding="utf-8", newline=""), fieldnames=list(rows[0].keys()), delimiter="\t")
            w.writeheader(); w.writerows(keep); print("  quitada de parciales.tsv")
