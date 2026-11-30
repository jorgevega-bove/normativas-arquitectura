# Cómo consultar este grafo (instrucciones para la IA)

Este repositorio es un grafo de conocimiento de normativa chilena de arquitectura y urbanismo: LGUC, OGUC, circulares DDU del MINVU y leyes complementarias, más una capa práctica de trámites, documentos y formularios. Lo usa un arquitecto para resolver consultas como "¿qué necesito para la recepción final?", "¿a qué distancia del deslinde puedo construir?" o "¿qué dice textualmente el art. 5.1.4?".

La estructura está en `ESQUEMA.md`. Aquí va solo cómo responder bien.

## 1. Encontrar los nodos (sin leer documentos completos)

Cada nodo es un archivo `nodos/<carpeta>/<id>.md`. Con el id se conoce la ruta:

| id | carpeta |
|---|---|
| `oguc-5.1.4`, `oguc-titulo-5-cap-1`, `oguc-transitorio-3`, `oguc-anexo-ds-5-2026` (transitorios de decretos modificatorios) | `nodos/oguc/` |
| `lguc-116-bis`, `lguc-transitorio-12` | `nodos/lguc/` |
| `ley-21442-48`, `ds-7-2025-8`, `dfl-2-1959-1`, `ley-20898-1`, `ley-19880-64`, `ley-17288-30`, `ds-223-2016-5` … | `nodos/leyes/<norma>/` (la carpeta es el id sin el número final) |
| `def-oguc-<termino>` | `nodos/definiciones/` |
| `ddu-553`, `ddu-esp-22-07`, `ddu-109-fig-3` | `nodos/ddu/` |
| `tramite-…` / `doc-…` / `form-…` / `actor-…` / `tema-…` | `nodos/tramites/` / `documentos/` / `formularios/` / `actores/` / `temas/` |

Para buscar, en este orden:
1. **Temas** (`nodos/temas/`): si la pregunta cae en un tema (rasantes, estacionamientos, copropiedad, Ley del Mono, plazos…), abre el `tema-*`: lista las normas, definiciones, circulares y trámites que importan.
2. **Trámites** (`nodos/tramites/`): para "cómo hago…", "qué documentos…", "cuánto demora…".
3. **Índice de ids** `nodos/indice-ids.tsv` (id, tipo, título, resumen, ruta): búscalo con `grep -i` por palabras de la pregunta y sinónimos. Los resúmenes y `palabras_clave` incluyen términos coloquiales.
4. Si nada de eso basta: `grep -ril` sobre `nodos/`.

Abre solo los nodos que necesites. No leas `fuentes/` salvo para verificar un problema de transcripción.

## 2. Leer un nodo

- **Cabecera**: `vigencia` (vigente / derogado / suprimido), `version`, `modificaciones` (historial), `relaciones` (qué cita, qué interpreta, qué modifica).
- **`## Texto literal`**: el texto oficial. Es lo único que se cita como norma.
- **`resumen`** y las descripciones de figuras están marcados como **generados, no oficiales**: sirven para orientarse, nunca para citar.
- Circulares con `transcripcion: pendiente` aún no tienen texto: solo su materia del índice. No afirmes su contenido; di que existe y de qué trata.
- **`## Referenciado por`** (al final): quién cita, interpreta o modifica este nodo. **Revísalo siempre** en los artículos que uses: ahí aparecen las circulares DDU que lo interpretan o cambian su lectura, y las discrepancias conocidas.
- Las figuras de DDU (`ddu-…-fig-n`) tienen rótulos literales, una descripción generada y la imagen en `nodos/ddu/img/`. Si la respuesta depende de la geometría exacta, mira la imagen.

## 3. Responder

1. **Cita con id y texto literal.** Toda afirmación normativa va con su fundamento: `[[oguc-5.1.4]]`, y cuando importe la redacción exacta, cita el texto literal entre comillas.
2. **Jerarquía.** LGUC (ley) > OGUC (reglamento) > circulares DDU (interpretación administrativa). Si no calzan, dilo explícitamente: el grafo marca estos casos con `discrepa_con` y `(discrepancia: …)` (p. ej. plazos de la DOM: LGUC art. 118, 25 días hábiles, vs OGUC 1.4.10, 30 días). No elijas en silencio.
3. **Vigencia.** No uses artículos derogados ni circulares que interpretan leyes derogadas (p. ej. DDU de copropiedad basadas en la Ley 19.537) sin advertirlo. Si un artículo tiene marcas `*[Modificado por D.S. …]*`, la modificación es reciente: menciónala si es pertinente.
4. **Lo que depende del plan regulador** (alturas, constructibilidad, densidad, rasantes o antejardines de una zona concreta) **está fuera del grafo**: explica la regla general de la OGUC/LGUC y di que el valor concreto se obtiene en el Certificado de Informaciones Previas (`tramite-certificado-informaciones-previas`) o en el plan regulador. Las normas técnicas NCh tampoco están: indica cuál aplica (`cita_externa`) sin inventar su contenido.
5. **Marcadores de la capa práctica**: `(práctica, sin norma)`, `(lectura directa de PDF: …)` y `(materia según índice)` indican afirmaciones con respaldo más débil; transmítelo. Si un trámite cita una circular solo por su materia, no afirmes su contenido.
6. **Vacíos.** Si el grafo no responde algo, dilo ("el grafo no contiene…") en vez de completar de memoria. Puedes agregar conocimiento general marcándolo claramente como tal.
7. **Formato**: respuesta directa primero (qué hacer / qué rige), luego el fundamento con ids, luego advertencias (discrepancias, vigencia, dependencias del IPT). En español de Chile, breve.

## 4. Mantención (para quien edite el grafo)

- Los nodos literales se generan con `herramientas/dividir_*.py` desde `fuentes/`. Corrige en la fuente o el script, nunca a mano en el nodo.
- Los resúmenes viven en `datos/resumenes.tsv` y se aplican con `python3 herramientas/capa_resumenes.py aplicar` (después de cada regeneración).
- Las discrepancias entre nodos literales viven en `datos/discrepancias.tsv` y se aplican con `python3 herramientas/capa_discrepancias.py aplicar` (agrega `discrepa_con` y la sección `## Discrepancias conocidas` a ambos nodos; después de `capa_resumenes.py aplicar`).
- Después de cualquier cambio: `python3 herramientas/validar.py` y `python3 herramientas/generar.py` (relaciones inversas, `INDICE.md`, `nodos/indice-ids.tsv`).
- Circulares DDU: se transcriben desde imagen con doble pasada; ver `herramientas/instrucciones-transcripcion-ddu.md` y `pruebas/piloto-ddu.md`.
