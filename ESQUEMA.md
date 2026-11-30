# Esquema del grafo de normativas

Este archivo es el contrato que siguen todos los que agregan nodos (personas o agentes). Si algo no calza, se discute y se cambia aquí primero; no se improvisa en los nodos.

## 1. Principios

1. **Literal y verificable.** El texto normativo se guarda tal cual. Lo que no es texto oficial (resúmenes, descripciones de imágenes, explicaciones de trámites) va siempre marcado y separado.
2. **Nodos pequeños.** La unidad de cita es el artículo (en leyes y reglamentos) y la circular (en DDU). La IA lee solo los nodos que necesita, no documentos completos.
3. **Toda afirmación apunta a su fuente.** Los nodos de la capa práctica (trámites, documentos) no inventan reglas: cada afirmación lleva el id del nodo literal que la respalda.
4. **IDs estables y predecibles.** Con el id se sabe la ruta del archivo sin buscar.
5. **Fuera de alcance:** planes reguladores (PRC, PRI, seccionales) y normas técnicas NCh. Si un artículo cita una NCh, se registra la cita como texto (`cita_externa`) y no se crea nodo.

## 2. Capas

| Capa | Qué contiene | Tipos de nodo |
|---|---|---|
| Literal | Texto oficial | `articulo`, `definicion`, `circular`, `seccion` (de circular larga), `figura` |
| Práctica | Cómo se hace algo | `tramite`, `documento`, `formulario`, `actor` |
| Navegación | Índices para entrar al grafo | `estructura` (título, capítulo, párrafo), `tema` |

## 3. IDs y rutas

Minúsculas, sin tildes, separador `-`. El archivo es `<carpeta>/<id>.md`.

| Fuente | Ejemplo de id | Ruta |
|---|---|---|
| OGUC artículo | `oguc-5.1.2`, `oguc-2.2.5-bis-b`, `oguc-1.4.4-bis` | `nodos/oguc/` |
| OGUC disposición transitoria | `oguc-transitorio-1` | `nodos/oguc/` |
| OGUC estructura | `oguc-titulo-5`, `oguc-titulo-5-cap-1` | `nodos/oguc/` |
| LGUC artículo | `lguc-116`, `lguc-116-bis`, `lguc-transitorio-3` | `nodos/lguc/` |
| LGUC estructura | `lguc-titulo-3`, `lguc-titulo-3-cap-1-parrafo-2` | `nodos/lguc/` |
| Otra ley o decreto | `ley-21442-5`, `dfl-2-1959-1`, `ley-20898-1` | `nodos/leyes/<norma>/` (ej. `nodos/leyes/ley-21442/`) |
| Definición (art. 1.1.2 OGUC y otras) | `def-oguc-acera`, `def-lguc-...` | `nodos/definiciones/` |
| Circular DDU general | `ddu-553`, `ddu-007` (3 dígitos) | `nodos/ddu/` |
| Circular DDU específica | `ddu-esp-22-07` (número-año) | `nodos/ddu/` |
| Sección de circular larga | `ddu-518-s3` | `nodos/ddu/` |
| Figura | `ddu-168-fig-1` (archivo de imagen `nodos/ddu/img/ddu-168-fig-1.png`) | `nodos/ddu/` |
| Trámite | `tramite-permiso-edificacion-obra-nueva` | `nodos/tramites/` |
| Documento exigido | `doc-certificado-informaciones-previas` | `nodos/documentos/` |
| Formulario MINVU | `form-2-3.1` (código oficial) | `nodos/formularios/`; PDF en `formularios/pdf/` |
| Actor | `actor-dom`, `actor-revisor-independiente` | `nodos/documentos/` |
| Tema | `tema-rasantes` | `nodos/temas/` |

Para enlazar a cualquier nodo se usa `[[id]]` en el texto, y el id solo en la cabecera.

## 4. Cabecera (YAML)

Campos comunes:

```yaml
id: oguc-5.1.2
tipo: articulo            # ver capas
fuente: OGUC              # OGUC | LGUC | DDU | Ley 21.442 | ...
titulo: "Artículo 5.1.2."
padre: oguc-titulo-5-cap-1   # nodo de estructura que lo contiene
vigencia: vigente         # vigente | derogado | suprimido | modificado-parcialmente
version: "OGUC marzo 2026 + D.S. 68 (D.O. 02.10.2026)"
resumen: "Una o dos líneas. GENERADO, no es texto oficial; sirve para que la IA decida si abrir el nodo."
palabras_clave: [permiso de edificación, obra menor]   # incluir sinónimos y términos coloquiales
relaciones:               # solo las que el nodo declara; las inversas las genera el script
  cita: [lguc-116, oguc-5.1.6]
  cita_externa: ["NCh 433"]
```

Campos extra por tipo:

- `articulo`: `pagina_pdf`, `modificaciones` (lista de notas al pie del tipo "Modificado por D.S. 14 – D.O. 22.02.18, agrega inciso").
- `definicion`: `termino`, `definido_en` (id del artículo).
- `circular`: `numero`, `fecha` (AAAA-MM-DD), `ord`, `materia` (copiada del índice), `descriptores` (del índice), `url_fuente`, `paginas`, `transcripcion` (método, fecha, `revisada: true|false`, `discrepancias_resueltas: n`).
- `figura`: `circular`, `pagina`, `imagen` (ruta).
- `tramite`: `ante` (actor), `plazos`, `formularios`, `documentos`.

## 5. Tipos de relación

| Relación | De → a | Ejemplo |
|---|---|---|
| `cita` | cualquier literal → literal | art. 5.1.2 cita lguc-116 |
| `interpreta` | circular → artículo | ddu-168 interpreta oguc-2.6.11 |
| `modifica` / `deroga` | circular o decreto → circular o artículo | ddu-456 modifica ddu-168 |
| `define` | definicion → término; `usa_termino`: literal → definicion | |
| `ilustra` | figura → circular o artículo | |
| `requiere` | tramite → documento | |
| `usa_formulario` | tramite → formulario | |
| `fundamento` | nodo práctico → literal | tramite → lguc-116 |
| `aplica_a` | literal o tramite → tema | |
| `siguiente` | tramite → tramite | anteproyecto → permiso → recepción |

Las relaciones inversas ("citado por", "interpretado por", etc.) **no se escriben a mano**: las genera `herramientas/` dentro de cada nodo, entre `<!-- generado:inicio -->` y `<!-- generado:fin -->`.

## 6. Cuerpo del nodo

### Nodos literales

```markdown
## Texto literal

**Artículo 5.1.2.** Texto exacto…

## Notas
(opcional; solo observaciones marcadas como no oficiales)

<!-- generado:inicio -->
## Referenciado por
…
<!-- generado:fin -->
```

Reglas del texto literal:
- Se conserva la redacción exacta, incluidas las erratas. Una errata evidente se marca con `<!-- errata en el original -->` justo después, sin corregirla.
- Las llamadas a nota al pie (números pegados a palabras) se quitan del texto; las notas pasan a `modificaciones`.
- Se quitan encabezados y pies de página repetidos del PDF. Los cambios de página se marcan `<!-- pág. N -->`.
- Tablas en Markdown. Encabezados de varios niveles: se combinan en cada columna (`Superficie / Edificada`). Celdas combinadas: se repite el valor.
- Texto tachado en el original: `~~texto~~`.
- Notas al margen o recuadros agregados (por ejemplo, de una DDU posterior que modifica): `> [Nota al margen: …]` en el punto donde aplican.
- Zonas ilegibles: `[ilegible]`. Firmas, timbres y sellos: `[firma: nombre si se lee]`, `[timbre: texto si se lee]`. Listas de distribución se transcriben.
- Fórmulas: LaTeX.

### Figuras

Cada dibujo, esquema o gráfico de una circular es un nodo `figura`:
- La imagen recortada (PNG, ancho máx. 1600 px) en `nodos/ddu/img/`.
- `## Rótulos literales`: todo texto que aparezca en el dibujo (cotas, leyendas, títulos).
- `## Descripción (GENERADA, no oficial)`: qué muestra, elementos, medidas y qué regla ilustra, en detalle suficiente para responder preguntas sin ver la imagen; si la respuesta depende de la geometría exacta, se debe abrir la imagen.
- En el texto de la circular, en el lugar de la figura: `![[ddu-168-fig-1]]` y una línea con su título.

### Nodos prácticos

Escritos en lenguaje claro, en secciones fijas (para trámites: Qué es · Cuándo aplica · Quién lo presenta y ante quién · Documentos · Formularios · Pasos · Plazos · Costos o derechos · Recursos si se rechaza · Casos especiales · Fundamento). **Cada afirmación termina con el id de su fundamento**, por ejemplo: "La DOM tiene 30 días para pronunciarse [[lguc-118]]". Una afirmación sin fundamento no se escribe; si es práctica común sin norma, se marca `(práctica, sin norma)`.

## 7. Archivos generados (no editar a mano)

- `INDICE.md`: punto de entrada. Lista fuentes, estructura y temas con su `resumen`.
- Secciones `<!-- generado -->` de cada nodo.
- `herramientas/validar.py` revisa: cabecera válida, id = nombre de archivo, enlaces que apuntan a nodos inexistentes, relaciones con tipo desconocido.
