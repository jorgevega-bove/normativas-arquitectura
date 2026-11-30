"""Pruebas de los ajustes tras la calibración L00: autorresolución de números de página sueltos y del
orden de las partes de un timbre, agrupación por bloque frente a la capa de texto, `extra` con
párrafos que cruzan de página y diagnóstico de la capa en el censo.

Ejecutar: python3 -m unittest discover -s pruebas/herramientas
"""
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent.parent / "herramientas"))
import ddu_aplicar as AP  # noqa: E402
import ddu_comparar as C  # noqa: E402
import ddu_lote as L  # noqa: E402


def difs_ab(a, b):
    return C.diferencias2(C.tokenizar2(a), C.tokenizar2(b))


class TestNumeroDePagina(unittest.TestCase):
    A = "<!-- pág. 1 -->\nUno dos tres.\n\n{n1}<!-- pág. 2 -->\n{n2}Cuatro cinco seis.\n"

    def test_numero_suelto_al_pie_o_arriba(self):
        b = self.A.format(n1="", n2="")
        for n1, n2 in (("1\n", ""), ("", "2\n\n"), ("-1-\n", ""), ("", "- 2 -\n\n")):
            with self.subTest(n1=n1, n2=n2):
                difs = difs_ab(self.A.format(n1=n1, n2=n2), b)
                self.assertEqual(len(difs), 1)
                self.assertEqual(difs[0].auto, "número de página suelto")

    def test_numero_suelto_al_final_del_documento(self):
        a = "<!-- pág. 1 -->\nUno.\n<!-- pág. 2 -->\nDos tres.\n\n2\n"
        difs = difs_ab(a, "<!-- pág. 1 -->\nUno.\n<!-- pág. 2 -->\nDos tres.\n")
        self.assertTrue(difs and all(d.auto for d in difs))

    def test_numero_de_pagina_y_negrita(self):
        a = "<!-- pág. 2 -->\n2\n\n**3.** Texto.\n"
        b = "<!-- pág. 2 -->\n3. Texto.\n"
        difs = difs_ab(a, b)
        self.assertTrue(difs and all(d.auto for d in difs))

    def test_no_autorresuelve_otros_numeros(self):
        b = self.A.format(n1="", n2="")
        casos = [
            self.A.format(n1="7\n", n2=""),             # no es el número de la página
            self.A.format(n1="", n2="2. "),             # numeral al inicio de la página
            self.A.format(n1="", n2="2 "),              # en la misma línea que el texto
        ]
        for a in casos:
            with self.subTest(a=a):
                difs = difs_ab(a, b)
                self.assertTrue(difs)
                self.assertFalse(any(d.auto for d in difs))
        # distinto número en el texto: nunca
        difs = difs_ab("<!-- pág. 1 -->\nArtículo 2.\n", "<!-- pág. 1 -->\nArtículo 3.\n")
        self.assertFalse(any(d.auto for d in difs))

    def test_capa_numero_de_pagina_en_palabra_cortada(self):
        a = "<!-- pág. 2 -->\nen la se-\n<!-- pág. 3 -->\nsión extraordinaria del consejo.\n"
        capa = "<!-- pág. 2 -->\nen la se-\n 2\n\n<!-- pág. 3 -->\nsión extraordinaria del consejo.\n"
        c = C.comparar2("X", a, None, [2, 3], capa, None)
        self.assertTrue(all(d.auto for d in c.difs_capa), [(d.pista, d.auto) for d in c.difs_capa])


class TestTimbre(unittest.TestCase):
    A = "<!-- pág. 1 -->\nSaluda atentamente.\n\n[timbre: MINISTERIO DE VIVIENDA · JEFE · DIV. DESARROLLO URBANO]\n\n[firma]\n"

    def test_orden_de_las_partes(self):
        b = self.A.replace("MINISTERIO DE VIVIENDA · JEFE · DIV. DESARROLLO URBANO",
                           "MINISTERIO DE VIVIENDA · DIV. DESARROLLO URBANO · JEFE")
        difs = difs_ab(self.A, b)
        self.assertTrue(difs)
        self.assertTrue(all(d.auto for d in difs))
        self.assertIn("timbre", difs[0].auto)

    def test_contenido_distinto_una_sola_fila(self):
        a = self.A.replace("MINISTERIO DE VIVIENDA", "MINISTERIO DE VIVI[ilegible]")
        b = self.A.replace("MINISTERIO DE VIVIENDA · JEFE · DIV. DESARROLLO URBANO",
                           "MINISTERIO DE VIVIENDA · DIV. DESARROLLO URBANO · JEFE")
        difs = difs_ab(a, b)
        pend = [d for d in difs if not d.auto]
        self.assertEqual(len(pend), 1)
        self.assertEqual(pend[0].pista, "firma/timbre")
        self.assertIn("VIVI[ilegible]", pend[0].detalle)
        self.assertNotIn("JEFE", pend[0].detalle)  # misma parte, otro orden: no es diferencia
        # y se puede elegir B entero
        c = C.comparar2("X", a, b, [])
        filas = list(C.filas2(c))
        for f in filas:
            if not f["clase"]:
                f["clase"], f["final"] = "contenido-B-correcto", "B"
        texto, _, _, _ = AP.fusionar("X", a, b, filas, [])
        self.assertEqual(texto, b)

    def test_tilde_en_timbre_no_se_autorresuelve(self):
        b = self.A.replace("JEFE · DIV.", "JEFE · DIVISIÓN").replace("DIV. DESARROLLO", "DIV. DESARROLLO")
        a = self.A.replace("JEFE · DIV.", "JEFE · DIVISION")
        self.assertFalse(any(d.auto for d in difs_ab(a, b)))


class TestCapaBloques(unittest.TestCase):
    A = ("<!-- pág. 1 -->\nTexto previo de la circular.\n\n"
         "| Circular | Materia | Motivo |\n|---|---|---|\n"
         "| DDU 339 Circular Ord. N° 0087 | Se deja sin efecto | La materia contenida en la circular |\n"
         "| DDU 322 Circular Ord. N° 0494 | Reemplázase el numeral 2 | Adecuar las citas |\n\n"
         "Texto posterior.\n")
    # la capa lee la tabla por columnas y partiendo celdas en líneas
    CAPA = ("<!-- pág. 1 -->\nTexto previo de la circular.\nMotivo\nCircular Materia\nDDU 339 Se deja sin efecto "
            "La materia contenida\nCircular Ord. N° en la circular\n0087\nDDU 322 Reemplázase el Adecuar las\n"
            "Circular Ord. N° numeral 2 citas\n0494\nTexto posterior.\n")

    def test_tabla_en_otro_orden_una_fila_autorresuelta(self):
        c = C.comparar2("X", self.A, None, [1], self.CAPA, None)
        self.assertEqual(len(c.difs_capa), 1)
        self.assertEqual(c.difs_capa[0].pista, "tabla")
        self.assertTrue(c.difs_capa[0].auto)

    def test_tabla_con_palabra_distinta_una_fila_pendiente(self):
        for cambio in (("0494", "0495"), ("Reemplázase", "Reemplazase"), ("citas", "cifras")):
            with self.subTest(cambio=cambio):
                capa = self.CAPA.replace(*cambio)
                c = C.comparar2("X", self.A, None, [1], capa, None)
                self.assertEqual(len(c.difs_capa), 1)
                d = c.difs_capa[0]
                self.assertFalse(d.auto)
                self.assertIn(cambio[0], d.detalle)
                self.assertIn(cambio[1], d.detalle)
                # elegir la capa en un bloque reordenado no se permite: final=A + extra
                filas = list(C.filas2(c))
                filas[0]["clase"], filas[0]["final"] = "contenido-B-correcto", "B"
                with self.assertRaises(SystemExit):
                    AP.fusionar("X", self.A, None, filas, [1], capa, None)

    def test_figura_rotulos(self):
        a = ("<!-- pág. 3 -->\nSe presenta un esquema:\n\n**CORTE ESQUEMÁTICO**\n\n"
             "[FIGURA pág. 3, caja=(1,2,3,4)]\nTítulo o leyenda: CORTE ESQUEMÁTICO\n"
             "Rótulos literales: Salas de Máquinas · Pérgola · Altura máxima 3,50 m. · EDIFICIO\n[/FIGURA]\n\n"
             "Texto final.\n")
        capa = "<!-- pág. 3 -->\nSe presenta un esquema:\nPérgola Salas de\nMáquinas EDIFICIO\nCORTE ESQUEMÁTICO\nTexto final.\n"
        c = C.comparar2("X", a, None, [3], capa, None)
        self.assertEqual([(d.pista, bool(d.auto)) for d in c.difs_capa], [("figura", True)])
        c = C.comparar2("X", a, None, [3], capa.replace("Pérgola", "Pergola"), None)
        self.assertEqual(len(c.difs_capa), 1)
        self.assertFalse(c.difs_capa[0].auto)
        self.assertIn("Pergola", c.difs_capa[0].detalle)


class TestExtraCruzaPagina(unittest.TestCase):
    def fila(self, pag, errado, correcto):
        return {"n": "R1", "pagina": str(pag), "a": errado, "final": "=" + correcto}

    def test_parrafo_entero_bajo_la_pagina_anterior(self):
        # A dejó el párrafo que empieza en la pág. 1 entero antes de la marca de la pág. 2; el
        # resolvedor indica la pág. 2, que es donde está la frase en la imagen
        t = ("<!-- pág. 1 -->\nPrimer párrafo.\n\nSegundo párrafo que sigue en la otra página, u otra cosa "
             "semejamte.\n\n<!-- pág. 2 -->\nTercer párrafo.\n")
        r = AP.aplicar_extra(t, [self.fila(2, "otra cosa semejamte", "otra cosa semejante")])
        self.assertIn("u otra cosa semejante.\n\n<!-- pág. 2 -->", r)
        avisos = []
        AP.aplicar_extra(t, [self.fila(2, "otra cosa semejamte", "otra cosa semejante")], avisos)
        self.assertTrue(avisos)

    def test_texto_atraviesa_la_marca(self):
        t = ("<!-- pág. 1 -->\nLa definición de eje que en-\n<!-- pág. 2 -->\ntrega el Diccionario de la "
             "Lengua.\n\nOtro párrafo.\n")
        r = AP.aplicar_extra(t, [self.fila(2, "entrega el Diccionario", "entrega al Diccionario")])
        self.assertEqual(r, "<!-- pág. 1 -->\nLa definición de eje que entrega\n<!-- pág. 2 -->\nal Diccionario "
                            "de la Lengua.\n\nOtro párrafo.\n")
        # lo mismo indicando la página donde empieza
        r1 = AP.aplicar_extra(t, [self.fila(1, "entrega el Diccionario", "entrega al Diccionario")])
        self.assertEqual(r1, r)
        # sin guion: la marca separa palabras
        t2 = t.replace("en-\n<!-- pág. 2 -->\ntrega el", "entrega\n<!-- pág. 2 -->\nel")
        r2 = AP.aplicar_extra(t2, [self.fila(2, "entrega el Diccionario", "entrega al Diccionario")])
        self.assertIn("entrega\n<!-- pág. 2 -->\nal Diccionario", r2)

    def test_sigue_exigiendo_una_sola_aparicion(self):
        t = "<!-- pág. 1 -->\nuno dos\n<!-- pág. 2 -->\nuno dos\n"
        with self.assertRaises(SystemExit):
            AP.aplicar_extra(t, [self.fila(2, "tres", "cuatro")])
        with self.assertRaises(SystemExit):
            AP.aplicar_extra("<!-- pág. 1 -->\nuno uno\n", [self.fila(1, "uno", "dos")])
        # en la propia página manda la página: no busca en las vecinas
        r = AP.aplicar_extra(t, [self.fila(2, "uno", "UNO")])
        self.assertEqual(r, "<!-- pág. 1 -->\nuno dos\n<!-- pág. 2 -->\nUNO dos\n")

    def test_fusionar_no_pierde_marcas(self):
        a = "<!-- pág. 1 -->\nque en-\n<!-- pág. 2 -->\ntrega el texto.\n"
        b = "<!-- pág. 1 -->\nque entrega el texto.\n<!-- pág. 2 -->\n"
        c = C.comparar2("X", a, b, [])
        filas = list(C.filas2(c))
        for f in filas:
            if not f["clase"]:
                f["clase"], f["final"] = "formato", "=entrega" if "trega" in f["a"] else "A"
        with self.assertRaises(SystemExit) as e:
            AP.fusionar("X", a, b, filas, [])
        self.assertIn("marca", str(e.exception))


class TestCompatibilidadL00(unittest.TestCase):
    def test_tsv_resuelto_con_el_algoritmo_de_l00(self):
        a = "<!-- pág. 1 -->\nSaluda.\n\n[timbre: MINISTERIO DE VIVI[ilegible] · JEFE · DIV. DESARROLLO URBANO]\n"
        b = "<!-- pág. 1 -->\nSaluda.\n\n[timbre: MINISTERIO DE VIVIENDA · DIV. DESARROLLO URBANO · JEFE]\n"
        viejo = list(C.filas2(C.comparar2("X", a, b, [], ajustes_l00=False)))
        nuevo = list(C.filas2(C.comparar2("X", a, b, [])))
        self.assertGreater(len(viejo), len(nuevo))  # en L00 el timbre daba varias filas
        for f in viejo:
            f["clase"], f["final"] = "contenido-A-correcto", "A"
        texto, alg, _, _ = AP.fusionar("X", a, b, viejo, [])
        self.assertEqual((alg, texto), ("v2-L00", a))
        for f in nuevo:
            f["clase"], f["final"] = "contenido-A-correcto", "A"
        self.assertEqual(AP.fusionar("X", a, b, nuevo, [])[1], "v2")


class TestCenso(unittest.TestCase):
    BASE = {"palabras": "300", "calidad": "0.88", "stop": "0.3", "cobertura": "0.0", "cobertura_total": "0.0",
            "fuente_ocr": "0", "desconocidas": "0.01"}

    def tipo(self, **kw):
        r = dict(self.BASE, **{k: str(v) for k, v in kw.items()})
        return L.capa_pagina(r), L.tipo_pagina(r)

    def test_clasificacion(self):
        self.assertEqual(self.tipo(), ("ok", "nativo"))
        self.assertEqual(self.tipo(cobertura=0.21), ("ok", "nativo"))          # figura en página nativa
        self.assertEqual(self.tipo(cobertura=0.78), ("sobre-escaneo", "escaneado"))  # DDU-ESP-16-08 p. 1
        self.assertEqual(self.tipo(fuente_ocr=1, cobertura=0.3), ("ocr", "escaneado"))
        self.assertEqual(self.tipo(cobertura=0.54, palabras=21), ("parcial", "escaneado"))
        self.assertEqual(self.tipo(cobertura=0.54, palabras=200), ("ok", "nativo"))
        self.assertEqual(self.tipo(desconocidas=0.49), ("errores", "escaneado"))
        self.assertEqual(self.tipo(cobertura=1.0), ("escaneo", "escaneado"))
        self.assertEqual(self.tipo(palabras=5), ("sin-texto", "escaneado"))

    def test_censo_antiguo_sin_columnas_nuevas(self):
        r = {"palabras": "300", "calidad": "0.88", "stop": "0.3", "cobertura": "0.1"}
        self.assertEqual(L.tipo_pagina(r), "nativo")

    def test_reclasificar_conserva_lotes(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            lote = Path(t) / "lote.tsv"
            lote.write_text("\t".join(L.LOTE_COLS) + "\n"
                            "DDU-1\t2\tnativo\tcompleta\t1-2\t\tL00\t2\t0\t\n"
                            "DDU-2\t3\tnativo\tcompleta\t1-3\t\tL05\t3\t0\t\n", encoding="utf-8")
            pag = lambda cid, p, cob: dict(self.BASE, id=cid, pag=str(p), cobertura=str(cob))  # noqa: E731
            por_id = {"DDU-1": [pag("DDU-1", 1, 0.78), pag("DDU-1", 2, 0)],
                      "DDU-2": [pag("DDU-2", 1, 0), pag("DDU-2", 2, 0.79), pag("DDU-2", 3, 0)]}
            filas, cambios = L.reclasificar_tipos(por_id, {"L00"}, lote)
            self.assertEqual([f["lote"] for f in filas], ["L00", "L05"])
            self.assertEqual(filas[0]["tipo"], "nativo")  # L00 congelado
            self.assertEqual(filas[1]["tipo"], "mixto: nativo 1,3; escaneado 2")
            self.assertEqual(filas[1]["n_escaneadas"], "1")
            self.assertEqual(cambios, [("DDU-2", "", "L05", [2], [])])


if __name__ == "__main__":
    unittest.main()
