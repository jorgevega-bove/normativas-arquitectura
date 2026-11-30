"""Pruebas de herramientas/validar.py y herramientas/generar.py sobre un mini grafo.

Ejecutar: python3 -m unittest discover -s pruebas/herramientas   (o pytest)
"""
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
HERR = AQUI.parent.parent / "herramientas"
FIXTURE = AQUI / "fixture"


def correr(script, raiz, *args):
    return subprocess.run([sys.executable, str(HERR / script), "--raiz", str(raiz), *args],
                          capture_output=True, text=True)


def huella(raiz):
    return {p.relative_to(raiz).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(raiz).rglob("*")) if p.is_file()}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name) / "r"
        shutil.copytree(FIXTURE, self.raiz)

    def tearDown(self):
        self.tmp.cleanup()

    def leer(self, rel):
        return (self.raiz / rel).read_text(encoding="utf-8")


class TestValidar(Base):
    def test_fixture_solo_advertencias(self):
        r = correr("validar.py", self.raiz)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("[[oguc-9.9.9]]", r.stdout)
        self.assertIn("1 referencia(s)", r.stdout)

    def test_estricto_falla_por_enlace_roto(self):
        r = correr("validar.py", self.raiz, "--estricto")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("ERRORES: enlaces rotos", r.stdout)

    def test_errores_detectados(self):
        n = self.raiz / "nodos"
        (n / "oguc" / "oguc-5.1.2.md").write_text(
            "---\nid: oguc-5.1.3\ntipo: articulo\nfuente: OGUC\ntitulo: x\nresumen: y\nvigencia: vigente\n"
            "relaciones:\n  inventada: [lguc-116]\n---\ntexto\n", encoding="utf-8")
        (n / "oguc" / "oguc-malo.md").write_text("---\nid: [oguc-malo\n---\nx\n", encoding="utf-8")
        (n / "oguc" / "oguc-sin-tipo.md").write_text(
            "---\nid: oguc-sin-tipo\ntipo: cosa\nfuente: OGUC\ntitulo: t\n---\nx\n", encoding="utf-8")
        (n / "lguc" / "oguc-9.md").write_text(
            "---\nid: oguc-9\ntipo: articulo\nfuente: OGUC\ntitulo: t\nresumen: r\nvigencia: vigente\n---\nx\n",
            encoding="utf-8")
        (n / "ddu" / "img" / "ddu-168-fig-1.png").unlink()
        (n / "documentos" / "doc-huerfano.md").write_text(
            "---\nid: doc-huerfano\ntipo: documento\nfuente: P\ntitulo: t\nresumen: r\n---\nx\n", encoding="utf-8")
        r = correr("validar.py", self.raiz)
        self.assertNotEqual(r.returncode, 0)
        for esperado in ["distinto del nombre de archivo", "tipo de relación desconocido 'inventada'",
                         "cabecera YAML inválida", "tipo de nodo desconocido 'cosa'",
                         "faltan campos obligatorios: resumen", "carpeta incorrecta",
                         "figura sin PNG", "nodos/documentos/doc-huerfano.md"]:
            self.assertIn(esperado, r.stdout)

    def test_sin_nodos(self):
        vacio = Path(self.tmp.name) / "vacio"
        vacio.mkdir()
        self.assertEqual(correr("validar.py", vacio).returncode, 0)


class TestGenerar(Base):
    def test_dry_run_no_escribe(self):
        antes = huella(self.raiz)
        r = correr("generar.py", self.raiz, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("CAMBIARÍA", r.stdout)
        self.assertEqual(antes, huella(self.raiz))

    def test_inversas_y_archivos(self):
        r = correr("generar.py", self.raiz)
        self.assertEqual(r.returncode, 0, r.stderr)
        art = self.leer("nodos/lguc/lguc-116.md")
        self.assertIn("### Citado por\n- [[oguc-5.1.2]] — Documentos del permiso de edificación.", art)
        self.assertIn("### Es fundamento de", art)
        self.assertIn("[[tramite-permiso]] — Cómo se obtiene", art)
        self.assertIn("### Mencionado en\n- [[doc-cip]]", self.leer("nodos/oguc/oguc-5.1.2.md"))
        self.assertIn("### Interpretado por\n- [[ddu-168]]", self.leer("nodos/oguc/oguc-2.6.11.md"))
        self.assertIn("### Ilustrado por\n- [[ddu-168-fig-1]]", self.leer("nodos/ddu/ddu-168.md"))
        self.assertIn("### Requerido por\n- [[tramite-permiso]]", self.leer("nodos/documentos/doc-cip.md"))
        self.assertIn("### Contiene", self.leer("nodos/lguc/lguc-titulo-3.md"))
        self.assertNotIn("generado:inicio", self.leer("nodos/tramites/tramite-permiso.md"))  # nada lo referencia
        # el origen de una relación tipada no se repite como mención
        self.assertNotIn("Mencionado en", self.leer("nodos/documentos/doc-cip.md"))
        # sección stale reemplazada
        self.assertNotIn("contenido obsoleto", self.leer("nodos/oguc/oguc-2.6.11.md"))
        indice = self.leer("INDICE.md")
        for esperado in ["[[lguc-titulo-3]] — Título III. De la construcción (1 nodos)",
                         "[[tema-rasantes]] — Reglas de rasantes", "[[tramite-permiso]]",
                         "| articulo | 3 |", "1 referencias a 1 ids inexistentes"]:
            self.assertIn(esperado, indice)
        filas = self.leer("nodos/indice-ids.tsv").splitlines()
        self.assertEqual(len(filas), 12)
        lguc = [f for f in filas if f.startswith("lguc-116\t")][0].split("\t")
        self.assertEqual(lguc[1], "articulo")
        self.assertEqual(len(lguc), 5)
        self.assertEqual(lguc[4], "nodos/lguc/lguc-116.md")

    def test_idempotente(self):
        correr("generar.py", self.raiz)
        despues1 = huella(self.raiz)
        r = correr("generar.py", self.raiz)
        self.assertEqual(despues1, huella(self.raiz))
        self.assertTrue(r.stdout.startswith("0 archivos"), r.stdout)
        r = correr("generar.py", self.raiz, "--dry-run")
        self.assertTrue(r.stdout.startswith("0 archivos"), r.stdout)

    def test_no_toca_fuera_de_la_seccion(self):
        antes = {p.name: p.read_text(encoding="utf-8") for p in (self.raiz / "nodos").rglob("*.md")}
        correr("generar.py", self.raiz)
        for p in (self.raiz / "nodos").rglob("*.md"):
            a, d = antes[p.name], p.read_text(encoding="utf-8")
            ini, fin = "<!-- generado:inicio -->", "<!-- generado:fin -->"
            if ini in a:
                self.assertEqual(a.split(ini)[0], d.split(ini)[0], p.name)
                self.assertEqual(a.split(fin)[1], d.split(fin)[1], p.name)
            else:
                # sin sección previa: solo se agrega al final
                self.assertTrue(d.startswith(a.rstrip("\n")), p.name)
                if ini in d:
                    self.assertEqual(d.split(ini)[0].rstrip("\n"), a.rstrip("\n"), p.name)
        t = self.leer("nodos/oguc/oguc-2.6.11.md")
        self.assertIn("Texto antes de la sección generada. Sin cambios.", t)
        self.assertTrue(t.rstrip().endswith("no debe tocarse."))

    def test_se_actualiza_al_cambiar_el_grafo(self):
        correr("generar.py", self.raiz)
        (self.raiz / "nodos/tramites/tramite-permiso.md").unlink()
        correr("generar.py", self.raiz)
        art = self.leer("nodos/lguc/lguc-116.md")
        self.assertNotIn("tramite-permiso", art)
        self.assertIn("[[oguc-5.1.2]]", art)
        self.assertNotIn("tramite-permiso", self.leer("nodos/documentos/doc-cip.md").split("generado:inicio")[-1])


if __name__ == "__main__":
    unittest.main()
