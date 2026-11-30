"""Utilidades compartidas por validar.py y generar.py (carga del grafo de nodos)."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

INICIO = "<!-- generado:inicio -->"
FIN = "<!-- generado:fin -->"

TIPOS = {
    "articulo", "definicion", "circular", "seccion", "figura",
    "tramite", "documento", "formulario", "actor",
    "estructura", "tema",
}

# relación -> etiqueta de la relación inversa (§5)
RELACIONES = {
    "cita": "Citado por",
    "cita_externa": None,          # texto libre, sin inversa
    "interpreta": "Interpretado por",
    "modifica": "Modificado por",
    "deroga": "Derogado por",
    "define": "Definido por",
    "usa_termino": "Término usado por",
    "ilustra": "Ilustrado por",
    "requiere": "Requerido por",
    "usa_formulario": "Formulario usado por",
    "fundamento": "Es fundamento de",
    "aplica_a": "Aplica a este tema",
    "siguiente": "Precedido por",
    "alternativa": "Alternativa a",
    "emitido_por": "Emite",
    "discrepa_con": "En discrepancia con",
}
# Orden de los subtítulos en la sección generada (padre -> "Contiene" va primero)
ETIQUETA_HIJOS = "Contiene"
ETIQUETA_MENCION = "Mencionado en"
ORDEN_ETIQUETAS = [ETIQUETA_HIJOS] + [e for e in RELACIONES.values() if e] + [ETIQUETA_MENCION]

# Relaciones cuyo destino puede ser un texto y no un id (§5: define → término)
RELACIONES_DESTINO_LIBRE = {"define"}

RE_ID = re.compile(r"^[a-z0-9][a-z0-9.\-]*$")
RE_CABECERA = re.compile(r"\A﻿?---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
RE_ENLACE = re.compile(r"!?\[\[([^\]|#]+?)(?:[#|][^\]]*)?\]\]")
RE_GENERADO = re.compile(re.escape(INICIO) + r".*?" + re.escape(FIN), re.S)

PREFIJOS_CARPETA = [
    ("oguc-", "nodos/oguc"),
    ("lguc-", "nodos/lguc"),
    ("def-", "nodos/definiciones"),
    ("ddu-", "nodos/ddu"),
    ("tramite-", "nodos/tramites"),
    ("doc-", "nodos/documentos"),
    ("actor-", "nodos/actores"),
    ("form-", "nodos/formularios"),
    ("tema-", "nodos/temas"),
]


def clave_natural(s: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def una_linea(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


class Nodo:
    def __init__(self, ruta: Path, raiz: Path):
        self.ruta = ruta
        self.rel = ruta.relative_to(raiz).as_posix()
        self.texto = ruta.read_bytes().decode("utf-8", errors="replace")
        self.cab = None
        self.error = None
        self.cuerpo = ""
        m = RE_CABECERA.match(self.texto)
        if not m:
            self.error = "no tiene cabecera YAML (---) al inicio"
        else:
            try:
                cab = yaml.safe_load(m.group(1))
            except yaml.YAMLError as e:
                cab = None
                self.error = "cabecera YAML inválida: " + una_linea(e)
            else:
                if not isinstance(cab, dict):
                    self.error = "la cabecera YAML no es un mapa clave: valor"
                else:
                    self.cab = cab
            self.cuerpo = self.texto[m.end():]
        # el cuerpo "propio" excluye la sección generada
        self.cuerpo_propio = RE_GENERADO.sub("", self.cuerpo)

    def get(self, campo, defecto=None):
        return self.cab.get(campo, defecto) if self.cab else defecto

    @property
    def id(self) -> str:
        i = self.get("id")
        return str(i) if i is not None else self.ruta.stem

    @property
    def tipo(self):
        return self.get("tipo")

    @property
    def titulo(self) -> str:
        return una_linea(self.get("titulo")) or self.id

    @property
    def resumen(self) -> str:
        return una_linea(self.get("resumen"))

    @property
    def padre(self):
        p = self.get("padre")
        return str(p) if p else None

    def relaciones_crudas(self):
        r = self.get("relaciones")
        return r if isinstance(r, dict) else {}

    def relaciones(self):
        """Pares (relacion, destino) con destino como str (listas o escalares)."""
        out = []
        for rel, val in self.relaciones_crudas().items():
            if val is None:
                continue
            vals = val if isinstance(val, list) else [val]
            for v in vals:
                if v is not None and not isinstance(v, (dict, list)):
                    out.append((str(rel), str(v).strip()))
        return out

    def menciones(self):
        """Ids enlazados con [[id]] / ![[id]] en el cuerpo (sin la sección generada)."""
        vistos, out = set(), []
        for m in RE_ENLACE.finditer(self.cuerpo_propio):
            t = m.group(1).strip()
            if t not in vistos:
                vistos.add(t)
                out.append(t)
        return out


class Grafo:
    def __init__(self, raiz: Path):
        self.raiz = raiz
        self.nodos = {}          # id -> Nodo
        self.duplicados = []     # (id, ruta1, ruta2)
        self.todos = []          # todos los Nodo, en orden de ruta
        base = raiz / "nodos"
        for p in sorted(base.rglob("*.md")) if base.is_dir() else []:
            n = Nodo(p, raiz)
            self.todos.append(n)
            if n.cab is None:
                continue
            if n.id in self.nodos:
                self.duplicados.append((n.id, self.nodos[n.id].rel, n.rel))
            else:
                self.nodos[n.id] = n

    def validos(self):
        return [self.nodos[i] for i in sorted(self.nodos, key=clave_natural)]

    def enlaces_rotos(self):
        """Devuelve {id_destino: [(origen_id, donde)]} con donde = 'relaciones.<rel>' | 'cuerpo' | 'padre'."""
        rotos = {}
        for n in self.validos():
            for rel, t in n.relaciones():
                if rel == "cita_externa":
                    continue
                if rel in RELACIONES_DESTINO_LIBRE and not RE_ID.match(t):
                    continue
                if t not in self.nodos:
                    rotos.setdefault(t, []).append((n.id, "relaciones." + rel))
            for t in n.menciones():
                if t not in self.nodos:
                    rotos.setdefault(t, []).append((n.id, "cuerpo"))
        return rotos

    def entrantes(self):
        """Calcula las relaciones inversas.

        Devuelve (tipadas, menciones, hijos):
          tipadas  {destino: {relacion: [origen,...]}}
          menciones {destino: [origen,...]}   (solo [[id]] sin relación tipada equivalente)
          hijos    {padre: [hijo,...]}
        """
        tipadas, menciones, hijos = {}, {}, {}
        for n in self.validos():
            for rel, t in n.relaciones():
                if rel == "cita_externa" or t not in self.nodos or t == n.id:
                    continue
                lst = tipadas.setdefault(t, {}).setdefault(rel, [])
                if n.id not in lst:
                    lst.append(n.id)
            p = n.padre
            if p and p in self.nodos and p != n.id:
                hijos.setdefault(p, []).append(n.id)
        for n in self.validos():
            for t in n.menciones():
                if t not in self.nodos or t == n.id:
                    continue
                ya = n.id in {o for lst in tipadas.get(t, {}).values() for o in lst} \
                    or n.id in hijos.get(t, []) or n.padre == t
                if not ya:
                    menciones.setdefault(t, []).append(n.id)
        return tipadas, menciones, hijos
