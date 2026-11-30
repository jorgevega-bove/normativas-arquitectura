"""Pruebas de las herramientas de transcripción DDU (ddu_comparar, ddu_aplicar) con los 10 casos del piloto.

fixture-ddu/ contiene, por circular, las pasadas A y B, el texto final y el TSV resuelto del piloto
(algoritmo v1) y la capa de texto de las tres circulares nativas (DDU-007, 109 y 126 págs. 1-10).

Ejecutar: python3 -m unittest discover -s pruebas/herramientas   (o pytest)
"""
import difflib
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent.parent / "herramientas"))
import ddu_aplicar as AP  # noqa: E402
import ddu_comparar as C  # noqa: E402

FX = AQUI / "fixture-ddu"
IDS = ["DDU-007", "DDU-091", "DDU-109", "DDU-126", "DDU-155", "DDU-168", "DDU-270", "DDU-553",
       "DDU-ESP-03-08", "DDU-ESP-85-07"]
NATIVAS = {"DDU-007": [1, 2, 3], "DDU-109": [1, 2, 3, 4, 5], "DDU-126": list(range(1, 11))}


def leer(*p):
    return (FX.joinpath(*p)).read_text(encoding="utf-8")


def contenido_doc(texto: str) -> list:
    return C.contenido(t.t for t in C.tokenizar2(texto).toks)


def oraculo(c, final_txt: str) -> list:
    """Resuelve las filas pendientes como lo hizo el piloto: compara cada tramo con el texto final."""
    fdoc = C.tokenizar2(final_txt)
    ia = [i for i, t in enumerate(c.a.toks) if C.contenido([t.t])]
    ifn = [i for i, t in enumerate(fdoc.toks) if C.contenido([t.t])]
    sm = difflib.SequenceMatcher(None, [c.a.toks[i].t for i in ia], [fdoc.toks[i].t for i in ifn], autojunk=False)
    mapa = {}
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            mapa[ia[b.a + k]] = ifn[b.b + k]
    decisiones = []
    for d in c.difs_b:
        if d.auto:
            decisiones.append("A")
            continue
        prev = next((k for k in range(d.a0 - 1, -1, -1) if k in mapa), None)
        sig = next((k for k in range(d.a1, len(c.a.toks)) if k in mapa), None)
        f0 = mapa[prev] + 1 if prev is not None else 0
        f1 = mapa[sig] if sig is not None else len(fdoc.toks)
        ftr = C.contenido(t.t for t in fdoc.toks[f0:f1])
        ca = C.contenido(t.t for t in c.a.toks[d.a0:d.a1])
        cb = C.contenido(t.t for t in c.b.toks[d.b0:d.b1])
        # contenido de A entre el vecino emparejado y el tramo (no debería haber)
        extra_a = C.contenido(t.t for t in c.a.toks[(prev + 1 if prev is not None else 0):d.a0]) + \
            C.contenido(t.t for t in c.a.toks[d.a1:(sig if sig is not None else len(c.a.toks))])
        if ftr == ca:
            decisiones.append("A")
        elif ftr == cb:
            decisiones.append("B")
        elif not extra_a and d.a1 > d.a0:
            i0 = fdoc.toks[f0].ini if f0 < len(fdoc.toks) else len(fdoc.texto)
            i1 = fdoc.toks[f1 - 1].fin if f1 > f0 else i0
            decisiones.append("=" + fdoc.texto[i0:i1].replace("\n", "⏎"))
        else:
            decisiones.append("A")
    return decisiones


class TestCompatibilidadV1(unittest.TestCase):
    def test_reproduce_finales_del_piloto(self):
        for cid in IDS:
            with self.subTest(cid=cid):
                filas = C.leer_tsv(FX / "final" / f"{cid}.diferencias.tsv")
                texto, alg, _, _ = AP.fusionar(cid, leer("A", f"{cid}.md"), leer("B", f"{cid}.md"), filas, [])
                self.assertEqual(alg, "v1")
                self.assertEqual(texto, leer("final", f"{cid}.md"))


class TestV2Piloto(unittest.TestCase):
    def comparar(self, cid):
        return C.comparar2(cid, leer("A", f"{cid}.md"), leer("B", f"{cid}.md"), [])

    def test_menos_pendientes(self):
        total = pend = 0
        for cid in IDS:
            c = self.comparar(cid)
            total += len(c.difs_b)
            pend += sum(1 for d in c.difs_b if not d.auto)
        # piloto v1: 330 filas, todas al resolvedor
        self.assertLess(total, 200)
        self.assertLess(pend, 90)

    def test_no_empeora_respecto_del_final(self):
        """Autorresolución + decisiones del piloto (oráculo) + filas R = mismo contenido que el final."""
        for cid in IDS:
            with self.subTest(cid=cid):
                c = self.comparar(cid)
                filas = list(C.filas2(c))
                for f, dec in zip(filas, oraculo(c, leer("final", f"{cid}.md"))):
                    if not f["clase"]:
                        f["clase"], f["final"] = "contenido-A-correcto", dec
                piloto = C.leer_tsv(FX / "final" / f"{cid}.diferencias.tsv")
                filas += [f for f in piloto if f["n"].startswith("R")]
                texto, alg, _, _ = AP.fusionar(cid, leer("A", f"{cid}.md"), leer("B", f"{cid}.md"), filas, [])
                self.assertEqual(alg, "v2")
                obtenido = contenido_doc(texto)
                esperado = contenido_doc(leer("final", f"{cid}.md"))
                if obtenido != esperado:
                    sm = difflib.SequenceMatcher(None, obtenido, esperado, autojunk=False)
                    dif = [(obtenido[i1:i2], esperado[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes()
                           if op != "equal"]
                    self.fail(f"{cid}: el contenido difiere del final del piloto: {dif[:5]}")

    def test_autorresueltas_son_de_formato(self):
        """Ninguna fila que el piloto resolvió como contenido queda autorresuelta en v2."""
        for cid in IDS:
            c = self.comparar(cid)
            for d in c.difs_b:
                if d.auto and d.pista != "tabla":
                    self.assertEqual(C.contenido(t.t for t in c.a.toks[d.a0:d.a1]),
                                     C.contenido(t.t for t in c.b.toks[d.b0:d.b1]))

    def test_ignora_cajas_de_figura(self):
        a = "<!-- pág. 1 -->\n[FIGURA pág. 1, caja=(10,20,30,40)]\nRótulos literales: X\n[/FIGURA]\n"
        b = a.replace("10,20,30,40", "12,25,33,41")
        self.assertEqual(C.diferencias2(C.tokenizar2(a), C.tokenizar2(b)), [])

    def test_tachado_por_linea_es_formato(self):
        a = "<!-- pág. 1 -->\n~~uno dos~~\n~~tres~~\n"
        b = "<!-- pág. 1 -->\n~~uno dos tres~~\n"
        difs = C.diferencias2(C.tokenizar2(a), C.tokenizar2(b))
        self.assertTrue(all(d.auto for d in difs))
        c = "<!-- pág. 1 -->\nuno dos tres\n"
        difs = C.diferencias2(C.tokenizar2(a), C.tokenizar2(c))
        self.assertTrue(difs and not any(d.auto for d in difs), "quitar un tachado es contenido")

    def test_formato_en_un_parrafo_se_funde(self):
        a = "<!-- pág. 1 -->\n**uno** dos\ntres *cuatro* cinco seis siete ocho **nueve**\n\ndiez"
        b = "<!-- pág. 1 -->\nuno dos tres cuatro cinco seis siete ocho nueve\n\ndiez"
        difs = C.diferencias2(C.tokenizar2(a), C.tokenizar2(b))
        self.assertEqual(len(difs), 1)
        self.assertTrue(difs[0].auto)

    def test_tabla_reestructurada(self):
        a = "<!-- pág. 1 -->\n| x | y |\n|---|---|\n| 1<br>2 | 3<br>4 |\n\nfin"
        b = "<!-- pág. 1 -->\n| x | y |\n|---|---|\n| 1 | 3 |\n| 2 | 4 |\n\nfin"
        difs = C.diferencias2(C.tokenizar2(a), C.tokenizar2(b))
        self.assertEqual(len(difs), 1)
        self.assertEqual(difs[0].pista, "tabla")
        self.assertTrue(difs[0].auto)
        b2 = b.replace("| 2 | 4 |", "| 2 | 5 |")
        difs = C.diferencias2(C.tokenizar2(a), C.tokenizar2(b2))
        self.assertEqual(len(difs), 1)
        self.assertFalse(difs[0].auto)
        self.assertIn("4", difs[0].detalle)
        # elegir la tabla de B
        c = C.comparar2("X", a, b2, [])
        filas = list(C.filas2(c))
        filas[0]["clase"], filas[0]["final"] = "contenido-B-correcto", "B"
        texto, _, _, _ = AP.fusionar("X", a, b2, filas, [])
        self.assertEqual(texto, b2)


class TestCapa(unittest.TestCase):
    def test_capa_nativas_sin_pendientes_en_texto_corrido(self):
        for cid, pags in NATIVAS.items():
            with self.subTest(cid=cid):
                a = leer("final", f"{cid}.md")
                c = C.comparar2(cid, a, leer("final", f"{cid}.md"), pags, leer("capa", f"{cid}.txt"),
                               leer("capa", f"{cid}.lectura.txt"))
                pend = [d for d in c.difs_capa if not d.auto]
                self.assertLessEqual(len(pend), 1, [d.pista for d in pend])

    def test_capa_detecta_error_y_aplica(self):
        cid = "DDU-007"
        a = leer("final", f"{cid}.md")
        errado = a.replace("artículo", "articulo", 1)
        capa = leer("capa", f"{cid}.txt")
        c = C.comparar2(cid, errado, None, [1, 2, 3], capa, None)
        filas = list(C.filas2(c))
        pend = [f for f in filas if not f["clase"]]
        self.assertEqual(len(pend), 1)
        self.assertEqual(pend[0]["vs"], "capa")
        self.assertEqual(pend[0]["pista"], "tilde")
        pend[0]["clase"], pend[0]["final"] = "contenido-B-correcto", "B"
        texto, alg, _, _ = AP.fusionar(cid, errado, None, filas, [1, 2, 3], capa, None)
        self.assertEqual(texto, a)

    def test_mixta(self):
        """Págs. 1-2 contra B, pág. 3 contra la capa; el texto final rearma las tres."""
        cid = "DDU-007"
        a = leer("A", f"{cid}.md")
        b = leer("B", f"{cid}.md")
        b12 = b[:b.index("<!-- pág. 3 -->")]
        capa = leer("capa", f"{cid}.txt")
        a_err = a.replace("<!-- pág. 3 -->", "<!-- pág. 3 -->\nPALABRA_EXTRA", 1)
        c = C.comparar2(cid, a_err, b12, [3], capa, None)
        filas = list(C.filas2(c))
        self.assertEqual({f["vs"] for f in filas}, {"B", "capa"})
        for f in filas:
            if not f["clase"]:
                f["clase"] = "contenido-B-correcto" if f["vs"] == "capa" else "contenido-A-correcto"
                f["final"] = "B" if f["vs"] == "capa" else "A"
        texto, _, _, _ = AP.fusionar(cid, a_err, b12, filas, [3], capa, None)
        self.assertNotIn("PALABRA_EXTRA", texto)
        self.assertEqual(C.paginas_doc(texto), [1, 2, 3])


class TestLoteYNodo(unittest.TestCase):
    def test_comprimir_y_rangos(self):
        import ddu_lote as L
        self.assertEqual(L.comprimir([1, 2, 3, 5, 85, 86]), "1-3,5,85-86")
        self.assertEqual(C.rango_paginas("1-3,5, 85-86"), [1, 2, 3, 5, 85, 86])

    def test_ruta_png_acepta_ceros(self):
        import tempfile
        import ddu_lote as L
        with tempfile.TemporaryDirectory() as t:
            viejo = L.DIR_PNG
            try:
                L.DIR_PNG = Path(t)
                (Path(t) / "DDU-126").mkdir()
                (Path(t) / "DDU-126" / "p-01.png").write_bytes(b"x")
                self.assertEqual(L.ruta_png("DDU-126", 1).name, "p-01.png")
                self.assertEqual(L.ruta_png("DDU-126", 2).name, "p-2.png")
            finally:
                L.DIR_PNG = viejo

    def test_tipos_mixto(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            lote = Path(t) / "lote.tsv"
            lote.write_text("id\tpaginas\ttipo\talcance\tpaginas_a_transcribir\tmotivo\tlote\n"
                            "DDU-456\t9\tmixto: nativo 1-7,9; escaneado 8\tcompleta\t1-9\t\tL00\n"
                            "DDU-227\t86\tescaneado\tparcial\t1,85-86\tmanual\tL00\n", encoding="utf-8")
            t456 = C.tipos_paginas("DDU-456", lote)
            self.assertEqual([p for p, x in t456.items() if x == "escaneado"], [8])
            self.assertEqual(len(t456), 9)
            self.assertEqual(sorted(C.tipos_paginas("DDU-227", lote)), [1, 85, 86])

    def test_marca_no_transcrito(self):
        import ddu_nodo as N
        t = "<!-- pág. 1 -->\nuno\n<!-- pág. 85 -->\nochenta y cinco\n"
        r = N.marcar_no_transcrito(t, "págs. 2–84: manual.", 86)
        self.assertLess(r.index("[Contenido no transcrito: págs. 2–84: manual.]"), r.index("<!-- pág. 85 -->"))
        t2 = "<!-- pág. 1 -->\nuno\n<!-- pág. 2 -->\ndos\n"
        self.assertTrue(N.marcar_no_transcrito(t2, "págs. 3–9: formularios.", 9).rstrip().endswith(
            "> [Contenido no transcrito: págs. 3–9: formularios.]"))

    def test_limpiar_quita_pies(self):
        import ddu_nodo as N
        t = "<!-- pág. 1 -->\ntexto\n<!-- pie: Alameda 924, Santiago -->\n<!-- errata en el original -->\n"
        r = N.limpiar(t, [])
        self.assertNotIn("Alameda", r)
        self.assertIn("errata", r)


if __name__ == "__main__":
    unittest.main()
