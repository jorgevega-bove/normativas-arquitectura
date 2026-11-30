"""Prueba de herramientas/capa_resumenes.py. Ejecutar: python3 -m unittest discover -s pruebas/herramientas"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

HERR = Path(__file__).resolve().parent.parent.parent / "herramientas" / "capa_resumenes.py"

NODO = """---
id: x-1
tipo: articulo
titulo: "Artículo 1."
padre: x
resumen: ''
palabras_clave: []
relaciones:
  cita: [x-2]
---

## Texto literal

**Artículo 1.** Texto con ñ y tildes.
"""
NODO_LARGO = NODO.replace("resumen: ''\npalabras_clave: []\n",
                          "resumen: >-\n  viejo resumen\n  en dos líneas\npalabras_clave:\n- a\n- b\n").replace("x-1", "x-2")


def run(raiz, *a):
    return subprocess.run([sys.executable, str(HERR), "--raiz", str(raiz), *a], capture_output=True, text=True)


class Prueba(unittest.TestCase):
    def test_aplicar_idempotente_y_exportar(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(d)
            (raiz / "nodos").mkdir()
            (raiz / "datos").mkdir()
            (raiz / "nodos" / "x-1.md").write_text(NODO, encoding="utf-8")
            (raiz / "nodos" / "x-2.md").write_text(NODO_LARGO, encoding="utf-8")
            (raiz / "datos" / "resumenes.tsv").write_text(
                'x-1\tRegula "algo" en 30 días.\tpermiso; obra menor\nx-2\tDerogado.\t\n', encoding="utf-8")
            self.assertEqual(run(raiz, "aplicar").returncode, 0)
            t1 = (raiz / "nodos" / "x-1.md").read_text(encoding="utf-8")
            cab = yaml.safe_load(t1.split("---\n")[1])
            self.assertEqual(cab["resumen"], 'Regula "algo" en 30 días.')
            self.assertEqual(cab["palabras_clave"], ["permiso", "obra menor"])
            self.assertEqual(cab["relaciones"], {"cita": ["x-2"]})
            self.assertTrue(t1.endswith(NODO.split("---\n", 2)[2]))  # cuerpo intacto
            c2 = yaml.safe_load((raiz / "nodos" / "x-2.md").read_text(encoding="utf-8").split("---\n")[1])
            self.assertEqual((c2["resumen"], c2["palabras_clave"]), ("Derogado.", []))
            antes = {p: p.read_bytes() for p in (raiz / "nodos").iterdir()}
            self.assertIn("0 nodos actualizados", run(raiz, "aplicar").stdout)
            self.assertEqual(antes, {p: p.read_bytes() for p in (raiz / "nodos").iterdir()})
            r = run(raiz, "exportar", "--ids", "x-*", "--tam", "1", "--salida", str(raiz / "out"))
            self.assertEqual(r.returncode, 0)
            self.assertEqual(len(list((raiz / "out").glob("lote-*.txt"))), 2)
            self.assertIn("Texto con ñ", (raiz / "out" / "lote-001.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
