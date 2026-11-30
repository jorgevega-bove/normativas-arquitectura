# Instrucciones de transcripción de circulares DDU desde imagen

Transcribe cada página **mirando la imagen** (herramienta Read sobre el PNG). Está prohibido usar OCR o la capa de texto del PDF (tesseract, pdftotext, pdfplumber u otros) y leer transcripciones existentes: la transcripción sale solo de tu lectura de la imagen. (La capa de texto se usa después, en el cotejo automático; si la lees, el cotejo deja de servir.)

Imágenes: `~/import/ddu-png/<ID>/p-<n>.png` (200 dpi, una por página; `n` es el número de página del PDF). Si un trozo se lee mal (letra chica, tabla densa, timbre, nota al margen), recórtalo y amplíalo con Python/PIL a un archivo en `/tmp/` y léelo de nuevo. Para figuras que son imágenes incrustadas, lee el raster nativo: `python3 herramientas/ddu_lote.py imagenes <ID> <pág>`.

Transcribe **solo las páginas que te asigna la lista de tareas** (`ddu_lote.py tareas`). En circulares parciales no escribas nada sobre lo omitido (lo agrega `ddu_nodo.py`).

## Formato de salida (`<ID>.md`)
- Sin cabecera YAML. Cada página empieza con `<!-- pág. N -->` (N = número de página del PDF, aunque no empiece en 1).
- **Texto exacto**: misma redacción, puntuación, mayúsculas, numeración y ortografía, **incluidas las tildes que faltan o sobran** ("si" por "sí", "traves", "segun", "Linea"). No corrijas nunca. Una errata evidente se marca con `<!-- errata en el original -->` justo después, sin corregirla.
- Une las líneas de un mismo párrafo; respeta párrafos, numerales y sangrías de listas.
- **Palabra cortada por guion al final de línea**: únela sin guion ("cons-trucciones" → "construcciones"), salvo que el guion sea parte de la palabra. Si el corte cae entre dos páginas, la palabra entera queda en la página donde empieza y `<!-- pág. N -->` va después de ella.
- **Notas al pie**: la llamada se deja donde está (`2026¹`) y el texto de la nota va al final de su página, en párrafo propio que empieza con la misma marca (`¹ De acuerdo con…`), antes del `<!-- pie: … -->`. Si la nota sigue en la página siguiente, se transcribe solo lo que se ve en cada página.
- Encabezado del oficio (ORD. N°, ANT., MAT., lugar y fecha, DE:, A:) tal como aparece, cada elemento en su línea.
- **Énfasis**: marca negrita (`**…**`) y subrayado (`<u>…</u>`); no marques cursiva. Un `*` literal al inicio de línea se escapa: `\*`.
- `º` y `°` no se distinguen en la imagen: escribe siempre `°`, aunque en alguna página se distingan (el cotejo los trata como iguales).
- **Pies y encabezados institucionales repetidos** (dirección, teléfono, "GOBIERNO DE CHILE", "Página N de M", encabezados de libros de dictámenes): como comentario, `<!-- pie: texto -->` o `<!-- encabezado: texto -->`, no como texto.
- **Números de página: no se transcriben.** Ni el número suelto arriba o abajo ("2", "85"), ni la numeración tipo "-2-" o "2/5", ni como texto ni como comentario. La página ya la da `<!-- pág. N -->`. (Sí se transcribe "Página N de M" dentro de un `<!-- pie: … -->` cuando forma parte del pie institucional.)
- **Tablas** en Markdown. Encabezados de varios niveles: combínalos por columna (`Superficie / Edificada`). Celdas combinadas: repite el valor en cada fila; una celda de encabezado que abarca varias columnas se repite en cada una de ellas (no dejes celdas vacías). Si el original no tiene fila de encabezado, deja una vacía (`| | |`). Listas por columnas dentro de un cuadro: un ítem por fila en cada columna, sin `<br>`. Una celda tapada (por un timbre) que se lee al ampliar se transcribe sin duda.
- **Tachado**: `~~…~~` una vez por párrafo, no por línea. Si un recuadro tapa parte de lo tachado: `~~fragmento [ilegible] fragmento~~`.
- **Notas al margen y recuadros agregados** (p. ej. de una DDU posterior, normalmente recuadros o texto en rojo, también el texto nuevo que reemplaza un numeral): `> [Nota al margen: texto exacto]` donde apunta la flecha (si tacha un párrafo, inmediatamente antes de lo tachado); sin flecha, en el orden vertical en que aparece en la página. Se conservan negrita y subrayado del recuadro. Si tiene varios párrafos, cada línea empieza con `>`. Las erratas de la nota también se marcan.
- **Firmas**: `[firma]` solo si hay trazo manuscrito, sin repetir el nombre impreso que va debajo (ese se transcribe como texto). `[firma: nombre]` solo si el nombre se lee únicamente en la rúbrica. Sin trazo manuscrito, no hay `[firma]`.
- **Timbres y sellos**: `[timbre: …]` con **solo lo que se lee en la imagen**, partes separadas por ` · ` en este orden: **arco superior · centro · arco inferior** (en timbres rectangulares, de arriba abajo). Lo que no se lee es `[ilegible]`, también dentro de una palabra (`URBAN[ilegible]`).
  - **Nunca completes un timbre.** Aunque sepas cómo sigue ("MINISTERIO DE VIVIENDA Y URBANISMO", "DIV. DESARROLLO URBANO", "JEFE"), si en la imagen no se ve, no lo escribas: pon `[ilegible]`. No agregues tildes que no se ven. Es el error más frecuente de la calibración.
  - Ejemplo: timbre redondo desvaído en que solo se leen "...DE VIVIENDA Y URBAN..." arriba, "JEFE" al centro y "DIV. DESARROLLO..." abajo → `[timbre: [ilegible] DE VIVIENDA Y URBAN[ilegible] · JEFE · DIV. DESARROLLO [ilegible]]`. **Mal**: `[timbre: MINISTERIO DE VIVIENDA Y URBANISMO · JEFE · DIV. DESARROLLO URBANO]`.
  - Si no se lee nada: `[timbre: [ilegible]]`.
- Membretes y logotipos: `[logo: texto]`.
- **Dudas**: `[ilegible]` si no se lee; `[¿lectura1 | lectura2?]` solo si, ampliado, sigue sin poder decidirse. Un artefacto del escaneo (una "e" que parece "o") no es duda: amplía y decide.
- Lista de distribución: transcríbela. Fórmulas: LaTeX.
- Página girada: `<!-- página girada 90° -->` al inicio de la página. Anexo fotocopiado (dictamen, oficio adjunto): `<!-- anexo: qué es -->` al inicio.
- Ignora marcas de escáner y manchas.

## Figuras
Dibujos, esquemas, gráficos, planos, fotos (no tablas de texto). El título o leyenda impreso encima o debajo del dibujo ("Figura 1)", "Esquema N°2", "CASO 3") se escribe dos veces, esté o no dentro de la imagen: como texto en su propia línea antes del bloque (con su negrita) y en `Título o leyenda:`. `ddu_nodo.py` no lo repite en el nodo. En el punto donde aparece la figura:
```
[FIGURA pág. N, caja=(x0,y0,x1,y1)]
Título o leyenda: Figura 1)
Rótulos literales: rótulo 1 · rótulo 2 · cota "3,5 m" · …
[/FIGURA]
```
- `caja` = coordenadas aproximadas en píxeles del PNG de 200 dpi (corrige el factor de escala si la imagen se te muestra reducida).
- Transcribe **todo** texto del dibujo, tal cual (sin agregar tildes) y **tantas veces como aparece** (si "X°" está 5 veces, escríbelo 5 veces), incluidas las marcas pequeñas. Lee con el raster nativo o ampliado; no deduzcas rótulos por el contexto.

## Revisión final
Al terminar cada circular, revisa una vez cada página completa contra tu texto: números, fechas, artículos citados, celdas de tablas, tildes, rótulos de figuras, firmas y timbres. En cada timbre, comprueba palabra por palabra que lo escrito se ve en la imagen ampliada; lo que no, a `[ilegible]`. Y que no quedó ningún número de página suelto.
