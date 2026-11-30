# Transcripción DDU (método económico, una sola pasada)

Repo: /home/vercel-sandbox/normativas-arquitectura. No uses git. No leas transcripciones antiguas ni uses OCR/pdftotext.

Para cada circular asignada (imágenes en `~/import/ddu-png/<ID>/p-<n>.png`, 200 dpi):
1. Mira cada página con Read y transcribe el texto **literal**: misma redacción, puntuación, mayúsculas, tildes y erratas (no corrijas nada). Une las líneas de un mismo párrafo. Amplía con PIL a /tmp/ solo si algo del **texto normativo** no se lee (cifras, artículos, fechas).
2. Formato: cada página empieza con `<!-- pág. N -->`. Tablas en Markdown (viñetas dentro de una celda se quedan en esa celda con `<br>`). Tachado `~~…~~`. Recuadros o notas agregadas `> [Nota al margen: …]`. Ilegible `[ilegible]`.
3. **No transcribas timbres, firmas, logos ni iniciales de visación**: escribe solo `[timbre]`, `[firma]`, `[logo]`. No transcribas números de página ni pies de página institucionales. Sí transcribe encabezado del oficio (ORD., ANT., MAT., fecha, DE:, A:) y la lista de distribución.
4. Figuras (dibujos/esquemas, no tablas): `[FIGURA pág. N: título]` + una línea "Rótulos: …" con los textos del dibujo.
5. Escribe `_trabajo/ddu/final/<ID>.md` (el texto) y `_trabajo/ddu/final/<ID>.meta.yaml` con:
   ```
   vigencia: vigente
   fecha_transcripcion: AAAA-MM-DD
   relaciones:
     interpreta: [oguc-x.x.x, lguc-n]   # artículos que la circular aplica o interpreta
     cita: [...]                         # otros artículos/DDU citados (ddu-nnn)
     modifica: [...]                     # DDU que modifica, si las hay
   ```
6. Un repaso final rápido de cifras, fechas y números de artículos contra la imagen. Informe: una línea por circular.
