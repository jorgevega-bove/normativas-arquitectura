"""Pruebas de ddu_esqueletos.py y de que ddu_nodo.py no conserve resumen de un esqueleto.
Ejecutar: python3 -m unittest discover -s pruebas/herramientas"""
import sys
import tempfile
import unittest
from pathlib import Path

HERR = Path(__file__).resolve().parent.parent.parent / "herramientas"
sys.path.insert(0, str(HERR))
import ddu_esqueletos  # noqa: E402
import ddu_nodo  # noqa: E402


class Prueba(unittest.TestCase):
    def test_previos_descarta_esqueleto(self):
        with tempfile.TemporaryDirectory() as d:
            esq, real = Path(d) / "a.md", Path(d) / "b.md"
            esq.write_text("---\nid: a\ntranscripcion: {estado: pendiente}\nresumen: materia\npalabras_clave: [x]\n---\n", encoding="utf-8")
            real.write_text("---\nid: b\ntranscripcion: {revisada: true}\nresumen: bueno\npalabras_clave: [x]\n---\n", encoding="utf-8")
            self.assertEqual(ddu_nodo.previos(esq), {})
            self.assertEqual(ddu_nodo.previos(real), {"resumen": "bueno", "palabras_clave": ["x"]})

    def test_modifica_deroga(self):
        m = "Modifica Circular Ord. 390, DDU - ESPECÍFICA N° 22/2007; Circular Ord. 371, DDU 504. Deja sin efecto la Circular Ord. Nº08, DDU 515."
        self.assertEqual(ddu_esqueletos.modifica_deroga(m, "ddu-549"), (["ddu-esp-22-07", "ddu-504"], ["ddu-515"]))

    def test_acortar_y_fecha(self):
        self.assertLessEqual(len(ddu_esqueletos.acortar("palabra " * 100)), 220)
        self.assertEqual(ddu_esqueletos.fecha_iso("21-03-07"), "2007-03-21")


if __name__ == "__main__":
    unittest.main()
