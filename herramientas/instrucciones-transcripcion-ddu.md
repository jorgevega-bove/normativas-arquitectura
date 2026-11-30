# Instrucciones de transcripción de circulares DDU desde imagen

Transcribe cada página **mirando la imagen** (herramienta Read sobre el PNG). Está prohibido usar OCR (tesseract, pdftotext, pdfplumber u otros) y está prohibido leer transcripciones existentes: la transcripción debe salir solo de tu lectura de la imagen.

Imágenes: `~/import/ddu-png/<ID>/p-<n>.png` (200 dpi, una por página). Si un trozo se lee mal (letra chica, tabla densa, nota al margen), recórtalo y amplíalo con Python/PIL a un archivo en `/tmp/` y léelo de nuevo.

## Formato de salida (`<ID>.md`)
- Sin cabecera YAML. Primera línea: `<!-- pág. 1 -->`; cada página empieza con `<!-- pág. N -->`.
- Texto exacto: misma redacción, puntuación, mayúsculas, numeración y erratas (no corrijas nada; una errata evidente se marca con `<!-- errata en el original -->` justo después).
- Une las líneas de un mismo párrafo; respeta párrafos, numerales y sangrías de listas.
- Encabezado del oficio (ORD. N°, ANT., MAT., lugar y fecha, DE:, A:) transcrito tal como aparece, cada elemento en su línea.
- Tablas en Markdown. Encabezados de varios niveles: combínalos en cada columna (`Superficie / Edificada`). Celdas combinadas: repite el valor en cada fila que abarca.
- Texto tachado: `~~texto~~`.
- Notas al margen o recuadros agregados (p. ej. de una DDU posterior que modifica el texto): `> [Nota al margen: texto exacto]` en el punto del texto donde la flecha o la posición indican que aplica.
- Ilegible: `[ilegible]` (no adivines; si dudas entre dos lecturas, escribe `[¿lectura1 | lectura2?]`).
- Firmas, timbres, sellos: `[firma: nombre/cargo si se lee]`, `[timbre: texto si se lee]`. Lista de distribución: transcríbela.
- Fórmulas: LaTeX.
- **Figuras** (dibujos, esquemas, gráficos, planos; no tablas de texto): en el punto donde aparecen escribe
  ```
  [FIGURA pág. N, caja=(x0,y0,x1,y1)]
  Título o leyenda: …
  Rótulos literales: rótulo 1 · rótulo 2 · cota "3,5 m" · …
  [/FIGURA]
  ```
  donde la caja son coordenadas aproximadas en píxeles de la imagen original de la página (ten en cuenta el factor de escala si la imagen se muestra reducida). Transcribe TODO texto que haya dentro del dibujo.
- Ignora marcas de escáner, manchas y números de página sueltos del borde (pero transcribe la numeración de página si es parte del documento, como "-2-").

Al terminar cada circular, revisa una vez la imagen completa de cada página contra tu texto (números, fechas, artículos citados, celdas de tablas).
