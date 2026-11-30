#!/usr/bin/env python3
"""Descarga el texto vigente consolidado de una norma desde LeyChile (BCN).

Uso:
    python3 herramientas/descargar_bcn.py <idNorma> <slug> [--sigla "Ley 21.442"]

Ejemplo:
    python3 herramientas/descargar_bcn.py 1174663 ley-21442

Escribe `fuentes/otros/<slug>.md` (cabecera de fuente + texto literal por partes) y,
si la norma trae imagenes incrustadas, las guarda en `nodos/leyes/<slug>/img/`.

Fuente: servicio XML publico de LeyChile `https://www.leychile.cl/Consulta/obtxml?opt=7&idNorma=<id>`
(el dominio bcn.cl del mismo servicio exige API-KEY; leychile.cl responde con un User-Agent
de navegador y a veces devuelve 401 de forma intermitente, por eso se reintenta).

El archivo generado se divide luego en nodos con `dividir_ley_bcn.py`.
Formato de cada parte en el .md:
    <!-- parte: id=<idParte>; tipo=<Articulo|Titulo|...>; nombre="<n>"; transitorio=<si|no>;
                 derogado=<si|no>; version=<AAAA-MM-DD>; nivel=<n> -->
    texto literal (parrafos separados por linea en blanco)
"""
import argparse
import base64
import datetime
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
N = "{http://www.leychile.cl/esquemas}"
AEM = "{http://valida.aem.gob.cl}"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
URL_XML = "https://www.leychile.cl/Consulta/obtxml?opt=7&idNorma={id}"
URL_PAGINA = "https://www.bcn.cl/leychile/navegar?idNorma={id}"


def descargar_xml(id_norma, intentos=12):
    url = URL_XML.format(id=id_norma)
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                datos = r.read()
            if datos.lstrip().startswith(b"<?xml"):
                return datos
        except Exception as e:  # 401 intermitente, timeouts
            print(f"  intento {i + 1}: {e}", file=sys.stderr)
        time.sleep(2 + i)
    raise SystemExit(f"No se pudo obtener el XML de {id_norma}")


def desenvolver(texto):
    """Quita el ajuste de linea duro del XML (normas antiguas).

    Un parrafo nuevo empieza en una linea con sangria de 3 o mas espacios; las lineas
    sin sangria continuan el parrafo anterior. No se altera ninguna palabra.
    """
    texto = texto.replace("\xa0", " ").replace("\r", "")
    parrafos, actual = [], None
    for linea in texto.split("\n"):
        if not linea.strip():
            if actual is not None:
                parrafos.append(actual)
                actual = None
            continue
        sangria = len(linea) - len(linea.lstrip(" \t"))
        if actual is None or sangria >= 3:
            if actual is not None:
                parrafos.append(actual)
            actual = linea.strip()
        else:
            actual += " " + linea.strip()
    if actual is not None:
        parrafos.append(actual)
    return "\n\n".join(parrafos)


def texto_con_imagenes(elem, slug, parte_id, imagenes):
    """Texto de un nodo <Texto>, reemplazando imagenes incrustadas por una referencia."""
    partes = [elem.text or ""]
    for hijo in elem:
        if hijo.tag.endswith("ArchivoBinario"):
            nombre = hijo.findtext(AEM + "Nombre") or f"img{len(imagenes) + 1}"
            datos = hijo.findtext(AEM + "DataCodificada") or ""
            ext = Path(nombre).suffix or ".jpeg"
            archivo = f"{slug}-{parte_id}-img-{len(imagenes) + 1}{ext}"
            imagenes.append((archivo, base64.b64decode(datos)))
            partes.append(f"\n\n![imagen del original: {nombre}](IMG:{archivo})\n\n")
        partes.append(hijo.tail or "")
    return "".join(partes)


def recorrer(contenedor, nivel, slug, salida, imagenes):
    for e in contenedor.findall(N + "EstructuraFuncional"):
        meta = e.find(N + "Metadatos")
        nombre = (meta.findtext(N + "NombreParte") or "").replace("\xa0", " ").strip() if meta is not None else ""
        texto_el = e.find(N + "Texto")
        texto = desenvolver(texto_con_imagenes(texto_el, slug, e.get("idParte"), imagenes)) if texto_el is not None else ""
        salida.append(
            f'<!-- parte: id={e.get("idParte")}; tipo={e.get("tipoParte")}; nombre="{nombre}"; '
            f'transitorio={"si" if e.get("transitorio") == "transitorio" else "no"}; '
            f'derogado={"si" if e.get("derogado") == "derogado" else "no"}; '
            f'version={e.get("fechaVersion")}; nivel={nivel} -->\n{texto}\n'
        )
        for sub in e.findall(N + "EstructurasFuncionales"):
            recorrer(sub, nivel + 1, slug, salida, imagenes)


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id_norma")
    ap.add_argument("slug")
    ap.add_argument("--sigla", default="")
    ap.add_argument("--xml-local", help="usar un XML ya descargado (pruebas)")
    a = ap.parse_args()

    datos = Path(a.xml_local).read_bytes() if a.xml_local else descargar_xml(a.id_norma)
    raiz = ET.fromstring(datos)
    ident = raiz.find(N + "Identificador")
    tipo = ident.findtext(f"{N}TiposNumeros/{N}TipoNumero/{N}Tipo") or ""
    numero = ident.findtext(f"{N}TiposNumeros/{N}TipoNumero/{N}Numero") or ""
    organismos = [o.text for o in ident.findall(f"{N}Organismos/{N}Organismo")]
    titulo = " ".join((raiz.findtext(f"{N}Metadatos/{N}TituloNorma") or "").split())
    f_version = raiz.get("fechaVersion")
    derogada = raiz.get("derogado")

    salida, imagenes = [], []
    enc = raiz.find(N + "Encabezado")
    enc_txt = desenvolver(enc.findtext(N + "Texto") or "") if enc is not None else ""
    recorrer(raiz.find(N + "EstructurasFuncionales"), 0, a.slug, salida, imagenes)
    prom = raiz.find(N + "Promulgacion")
    prom_txt = desenvolver(prom.findtext(N + "Texto") or "") if prom is not None else ""
    anexos = []
    for ax in raiz.iter(N + "Anexo"):
        t = " ".join((ax.findtext(f"{N}Metadatos/{N}Titulo") or "").split())
        anexos.append((t, desenvolver(ax.findtext(N + "Texto") or "")))

    hoy = datetime.date.today().isoformat()
    cab = [
        "---",
        f"idNorma: {a.id_norma}",
        f"slug: {a.slug}",
        f"norma: {q(a.sigla or (tipo + ' ' + numero))}",
        f"tipo: {q(tipo)}",
        f"numero: {q(numero)}",
        f"titulo: {q(titulo)}",
        f"organismos: [{', '.join(q(o) for o in organismos)}]",
        f"fecha_promulgacion: {ident.get('fechaPromulgacion')}",
        f"fecha_publicacion: {ident.get('fechaPublicacion')}",
        f"fecha_version_consolidada_bcn: {f_version}",
        f"derogada_segun_bcn: {derogada}",
        f"url_fuente: {URL_PAGINA.format(id=a.id_norma)}",
        f"url_xml: {URL_XML.format(id=a.id_norma)}",
        f"fecha_descarga: {hoy}",
        "---",
        "",
        f"# {tipo} {numero}: {titulo}",
        "",
        f"Fuente: Biblioteca del Congreso Nacional, LeyChile, idNorma {a.id_norma}, "
        f"versión consolidada al {f_version}, descargada el {hoy}.",
        "",
        "<!-- encabezado -->",
        enc_txt,
        "",
    ]
    cola = ["", "<!-- promulgacion -->", prom_txt, ""]
    for t, txt in anexos:
        cola += [f"<!-- anexo: {t} -->", txt, ""]

    ruta = RAIZ / "fuentes" / "otros" / f"{a.slug}.md"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    md = "\n".join(cab) + "\n" + "\n".join(salida) + "\n".join(cola)
    md = re.sub(r"\(IMG:([^)]+)\)", lambda m: f"(../../nodos/leyes/{a.slug}/img/{m.group(1)})", md)
    ruta.write_text(md, encoding="utf-8")
    if imagenes:
        d = RAIZ / "nodos" / "leyes" / a.slug / "img"
        d.mkdir(parents=True, exist_ok=True)
        for nombre, b in imagenes:
            (d / nombre).write_bytes(b)
    print(f"{ruta.relative_to(RAIZ)}: {len(salida)} partes, {len(imagenes)} imagenes, version {f_version}")


if __name__ == "__main__":
    main()
