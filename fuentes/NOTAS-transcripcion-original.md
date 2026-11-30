# claude.md — Repositorio NORMATIVAS ARQUITECTURA

Instrucciones para cualquier IA (o persona) que mantenga esta carpeta. Léelo completo antes de tocar algo.

## 1. Registro de actualizaciones

| Fecha | Qué se hizo | Quién |
|---|---|---|
| 2026-11-07 | Creación del repositorio: 14 textos del proyecto en `.txt` + descarga de las 468 circulares DDU vigentes (311 generales + 157 específicas) y su conversión a Markdown (OCR tesseract spa/tessdata_best a 300 dpi en escaneados; tablas con pdfplumber). Control de calidad en `Circulares DDU/INFORME_QA.md`; 169 circulares con aviso de problemas (sección 1). Derogadas NO descargadas. | Claude |
| 2026-11-07 | **OGUC** actualizada con el D.S. 68 (D.O. 02.10.2026): 13 cambios aplicados sobre copia y verificados contra el texto oficial del Diario Oficial. **LGUC** reemplazada por la consolidada del MINVU actualizada al 21-10-2026 (incluye Ley 21.826). Respaldos de las versiones anteriores en `_respaldo_OGUC_marzo-2026/` y `_respaldo_LGUC_BCN_ago-2026/`. | Claude |
| 2026-11-30 | **Revisión del D.S. 68** contra el PDF del Diario Oficial (CVE 2882089, texto en `fuentes/otros/ds-68-2026.md`) y contra LeyChile (OGUC versión 2026-10-02): 12 de los 13 cambios estaban bien. Corregido el art. 2.6.4: el párrafo "El distanciamiento entre los edificios … no podrá ser inferior a 10 m …" era parte del número 2 eliminado y se había conservado; además, cada cambio del 2.6.4 tiene ahora su propia marca. La disposición transitoria del decreto pasó del bloque de artículos transitorios de la OGUC al anexo de disposiciones de decretos modificatorios (OGUC-09, nodo `oguc-anexo-ds-68-2026`), con su encabezado literal "Artículo único transitorio:". | Claude |
| 2026-11-30 | **OGUC cotejada artículo por artículo con LeyChile** (D.S. 47/1992, idNorma 8201, versión consolidada 2026-10-02, la última; descarga en `_trabajo/oguc-leychile/`, con las notas de modificación de BCN y la clasificación de cada diferencia en `clasificacion-diferencias.tsv`). **Aplicado el D.S. N° 5, de 2025** (urbanizaciones voluntarias; D.O. 22.05.2026, CVE 2812169; vigente desde el 22.06.2026), que faltaba en la versión MINVU de marzo de 2026: arts. 1.1.2, 1.4.4, 1.4.22, 2.2.1, 2.2.4, 2.2.4 Bis (nuevo; el anterior pasa a 2.2.4 Bis A), 2.2.5, 2.2.9, 2.6.4, 3.1.1, 3.1.4, 3.1.5, 3.1.6, 3.1.7, 3.1.8, 3.2.5, 3.2.11, 3.3.1, 3.4.1, 3.4.3, 5.1.5, 7.2.1, 7.2.2 (y epígrafe), 7.2.3, 7.3.3; disposición transitoria en el anexo (`oguc-anexo-ds-5-2026`); fila en la tabla de modificaciones. **Corregidos según el Diario Oficial** puntos que la versión MINVU aplicó mal de decretos ya incorporados: D.S. 10/2025 (D.O. 23.02.2026; arts. 5.1.1 frase omitida, 5.1.4 párrafo en el literal equivocado, 7.2.1, 7.2.3 párrafos finales de los numerales 1 y 2 intercambiados, 7.2.4, 7.3.1, 7.3.2) y D.S. 29/2024 (D.O. 14.02.2026; art. 2.1.10 bis conservaba el inciso que el decreto eliminó). Erratas de transcripción corregidas en 2.1.4 bis, 2.1.10, 2.1.11, 2.1.13 bis, 2.1.36, 3.4.1, 4.1.17, 4.7.24 y 5.1.24 (nota al pie dañada que se colaba en el texto). Textos de los decretos en `fuentes/otros/ds-5-2025.md`, `ds-10-2025.md` y `ds-29-2024.md`. No se hallaron decretos modificatorios de la OGUC publicados después del D.S. 68 (02.10.2026). Artículos cuyo texto cambió: `_trabajo/oguc-cambios-aplicados.tsv`. | Claude |

**Última revisión completa de vigencia:** 2026-11-07 (circulares DDU vigentes, OGUC con D.S. 68, LGUC con Ley 21.826).
**Próxima revisión sugerida:** mensual (circulares DDU) y cada vez que el MINVU publique una OGUC/LGUC actualizada.

### Pendientes detectados el 2026-11-30 (cotejo de la OGUC con LeyChile)
- **Cambio de id:** el antiguo `oguc-2.2.4-bis` (estándares mínimos de urbanización fuera del terreno propio) es ahora `oguc-2.2.4-bis-a`; `oguc-2.2.4-bis` es el nuevo artículo de urbanizaciones voluntarias. Su fila de `datos/resumenes.tsv` se trasladó a `oguc-2.2.4-bis-a`. Revisar los nodos que enlazan `[[oguc-2.2.4-bis]]` con el sentido antiguo (al menos `nodos/temas/tema-subdivision-loteo-urbanizacion.md`, que además anota como pendiente el D.S. 5, ya aplicado).
- **Resúmenes por rehacer:** los artículos marcados en `_trabajo/oguc-cambios-aplicados.tsv` conservan el resumen anterior al cambio (y tres nodos nuevos no tienen resumen).
- **Diferencias con LeyChile que se dejaron (clase c):** LeyChile no consolidó partes vigentes que sí están en el grafo: D.S. 29 números XX, XXI y XXIII (arts. 3.1.5 n° 7, 5.1.4 inciso final y 5.1.6, viviendas de interés público), D.S. 10/2020 sobre aguas grises (vigente desde el 05.05.2025; LeyChile lo tiene con fecha de vigencia ficticia 2222-02-02: arts. 5.1.6 y 5.2.6, entre otros), D.S. 57/2023 en varias definiciones del 1.1.2 (zonas norte, centro y sur; «Instrumento de Planificación Territorial») y D.S. 28/2026 en el art. 7.1.2 (firmas del Ministro y de la DDU en los planos). El resto son formato (tablas en imagen o con otra disposición, epígrafes asignados al artículo siguiente, rótulos «DEROGADO/INCISO ELIMINADO», definiciones derogadas listadas), ortografía y puntuación (tildes en «sólo/solo», «Área/Area», comas) y erratas de LeyChile («Muncipales», «Indpendendiente», «edifico», «quen», «allas», «sumultánea», «CARGOS»).
- **No resuelto:** (i) 12 llamadas a nota que `dividir_oguc.py` no quita (quedan como números sueltos al final de un párrafo: 1.4.1, 2.1.9, 2.1.36, 2.3.2, 2.3.8, 2.3.9, 2.3.10, 2.4.2, 4.1.13, 5.1.7, 5.1.23, 6.1.8); (ii) diferencias menores en artículos antiguos que no se pudieron contrastar con el Diario Oficial y pueden ser erratas del original MINVU o de LeyChile: 2.1.13 «lo dispuesto por/en», 3.1.7 «resolución favorable [de la] Director», 4.3.23, 4.14.2, 4.14.4, 4.7.19, 5.1.4 «corresponda(n)… deberá(n)», 5.2.5 y 5.2.6 «hayan/haya», «excede/exceden», 5.4.4, 5.7.6, 5.9.1 «Empresa Concesionarias», 6.1.8, 6.4.2 «11. 11.»; (iii) los arts. 4.8.6 y 4.9.15 a 4.9.17 (eliminados/derogados) están en LeyChile pero no en la versión MINVU ni en el grafo (no tienen nodo); (iv) la tabla de modificaciones de la versión MINVU fecha el D.S. 29 el 16.02.26, pero el Diario Oficial es del 14.02.2026 (se anotó en la tabla).

### Pendientes detectados el 2026-11-07 (resolver en la próxima actualización)
- **OGUC: D.S. 68 aplicado el 2026-11-07 (resuelto).** Fuente: texto del decreto en el Diario Oficial N° 44.564-B (CVE 2882089), en `_fuentes/`. Se editaron los 13 artículos (1.5.1, 2.1.17, 2.1.22, 2.4.1, 2.6.4, 2.6.5, 2.6.6 suprimido, 2.6.7, 2.6.9, 2.6.19, 5.1.1, 7.2.1, 7.2.3) y se agregó la disposición transitoria del decreto al final de OGUC-09 y una fila en la tabla de modificaciones de OGUC-01. Cada cambio queda marcado con una línea `*[Modificado por D.S. 68 – D.O. 02.10.2026, …]*`. Los 9 archivos llevan una nota de versión en la cabecera. Los nombres de archivo conservan «marzo-2026» (versión base). Método: edición sobre copia, cada anclaje de texto verificado una sola vez, todo párrafo nuevo comprobado palabra por palabra contra el decreto; los artículos se compararon con el texto vigente antes de editar. Para volver atrás: copiar los archivos de `_respaldo_OGUC_marzo-2026/`.
  - **Observaciones del decreto (no se tocaron):** (a) El decreto no declara fecha de entrada en vigencia distinta de su publicación: se asumió vigente desde el 02-10-2026 (verificar). (b) Los arts. 2.6.8 y 2.6.10 siguen citando el 2.6.6, que fue suprimido: así lo dejó el decreto. (c) La disposición transitoria de la OGUC sobre densidad neta/bruta (OGUC-09) no fue derogada expresamente por el decreto, aunque la Contraloría indica que esa regla ahora es permanente en el 2.1.22: pendiente de revisar si el MINVU publica texto refundido. (d) En el art. 2.6.4 (5.1 del decreto) la frase de reemplazo repite "a)"; se aplicó dejando una sola "a)". (e) Las notas al pie históricas quedaron sin renumerar (algunas pueden quedar sin referencia en el texto, por ejemplo la del numeral 2 eliminado del 2.6.4). (f) Alcance de la Contraloría: corresponde al MINVU, mediante circulares DDU, definir qué profesionales especialistas elaboran los estudios de riesgo (art. 2.1.17). (g) Cuando el MINVU publique la OGUC consolidada "actualizada por D.S. N°68", cotejarla con esta versión y, si hay diferencias, prevalece la oficial.
- **LGUC: reemplazada el 2026-11-07 (resuelto).** Antes: versión BCN del 12-AGO-2026 (última modificación Ley 21.802), sin la Ley 21.826 (D.O. 24-06-2026: arts. 118, 118 ter, 144, entre otros). Ahora: consolidada del MINVU "Ley General – Junio 2026 – Ley 21.826", actualizada al 21-10-2026 (texto digital, 168 páginas, sin OCR). Verificado: numeración de artículos continua (1 a 191; 100–104 derogados), art. 144 remite al 118. Nota de fidelidad: el PDF tiene tres párrafos que empiezan con ". " (error del original) y se dejaron igual. Formato distinto al anterior: las notas al pie van al final de cada página (no al margen). Versión anterior en `_respaldo_LGUC_BCN_ago-2026/`.
- **Ley del Mono (Ley 20.898).** En agosto de 2026 la Cámara aprobó un proyecto que extiende su plazo (hoy vence el 31-12-2027). Revisar si ya se publicó como ley.
- **PPDA Concepción.** El texto guardado es el Decreto 6 original. Existen resoluciones posteriores del MMA (p. ej. Res. Ex. 980/2025 sobre grandes establecimientos). Revisar si corresponde anotarlas.

### Vigencia de la transcripción de circulares DDU

- **Fecha de vigencia: 2026-11-07.** Las 468 circulares (311 generales + 157 específicas) son las que el MINVU tenía como **vigentes** según su índice a esa fecha. La última general es la **DDU 553 (21-10-2026)**. Las derogadas **no** se descargaron.
- Cualquier circular publicada o derogada después del 2026-11-07 no está reflejada. Revisar la sección 3 y 4 para actualizar.

### Procedimiento seguido en la conversión (2026-11-07)

1. **Lista y descarga.** Las URL se sacaron de las páginas del MINVU (generales y específicas por número) y se cruzaron con el índice. El MINVU bloquea el acceso desde el entorno de Claude, así que la descarga la hizo el usuario con `descargar_DDU.ps1` (lanzador `EJECUTAR_descarga_DDU.cmd`). Se bajaron 470 PDF (311 + 157 + 2 índices) a `Circulares DDU/pdf/`.
2. **Detección por página.** Si la página tiene menos de 80 caracteres de texto o una imagen que cubre más del 60 %, se trata como escaneada. Si no, como texto digital.
3. **Texto digital:** extracción con pdfplumber. Las tablas se detectan (tolerancias de ajuste de línea) y se convierten a tablas Markdown: títulos de una sola celda pasan a negrita sobre la tabla, los encabezados de dos niveles se combinan y las filas de continuación se unen a la fila anterior.
4. **Escaneadas:** rasterizado a 300 dpi y OCR con tesseract en español usando el modelo `tessdata_best` (más preciso que el estándar), con segmentación por bloque. Páginas giradas se detectan y enderezan. Las notas al margen (circulares modificadas por DDU posteriores) se separan como `[Nota al margen: …]`. Las líneas de confianza muy baja (sellos, firmas, manchas) se reemplazan por `[ilegible / imagen — ver PDF]`.
5. **Correcciones automáticas de símbolos** frecuentes del OCR: "N*", "N9" → "N°"; "artículo 4%" → "artículo 4°"; "1," al inicio de línea → "1.". No se corrige nada más: el texto se deja tal como lo leyó el OCR.
6. **Cabecera de cada `.md`:** título, fuente (URL), fecha de descarga, método, páginas, fecha y N° de oficio, descriptores del índice, confianza media OCR y avisos.
7. **Control de calidad:** estadísticas por archivo (`INFORME_QA.md`) y revisión visual de unas pocas páginas de prueba. **No** se hizo la comparación de 1 de cada 10 archivos con su PDF que pide la sección 5: queda pendiente.
8. **Avisos de problemas:** las circulares dudosas llevan al inicio de su `.md` un bloque "⚠️ TRANSCRIPCIÓN CON PROBLEMAS" con los motivos. Están todas registradas abajo.

Herramientas: Python (pdfplumber, numpy, PIL), pdftoppm, tesseract 5 con `spa.traineddata` de tessdata_best. Con PDF muy largos (DDU-510, 518) procesar uno por vez por la memoria.

### Circulares DDU dudosas o con problemas de transcripción (registro al 2026-11-07)

Total: **169 de 468** tienen aviso al inicio de su `.md` ("⚠️ TRANSCRIPCIÓN CON PROBLEMAS"). **Riesgo ALTO (117):** OCR bajo 75, o tablas escaneadas, o muchas zonas ilegibles. **Riesgo MEDIO (52):** OCR entre 75 y 85, tablas de texto convertidas automáticamente, o páginas giradas. Las 299 restantes no llevan aviso (OCR de 85 o más, sin tablas ni zonas ilegibles). Aun así, 443 de las 468 son OCR (solo 25 tienen texto digital): para citas textuales siempre cotejar con el PDF.

Criterio de cada motivo: *OCR* = confianza media de tesseract; *tablas escaneadas* = páginas de escaneo donde un detector de líneas halló una cuadrícula (el OCR pierde su estructura; incluye tablas pequeñas como la lista de distribución al final de una circular); *tablas automáticas* = tablas de PDF con texto digital convertidas por pdfplumber (revisar encabezados y celdas combinadas); *ilegibles* = zonas con `[ilegible / imagen — ver PDF]`.

Casos más delicados: DDU-458 (OCR 11/100, formularios con casillas), DDU-446, 548, 165 y 510 (compilaciones de formularios: la estructura de los cuadros no se conserva), DDU-518 (303 páginas), DDU-494.

#### Riesgo ALTO (117)

| Circular | Motivos |
|---|---|
| DDU-091 | tablas escaneadas p. 2 |
| DDU-126 | tablas escaneadas p. 11; 1 tabla(s) automáticas; páginas giradas p. 11 |
| DDU-155 | ilegibles en 4 págs. |
| DDU-160 | ilegibles en 3 págs. |
| DDU-161 | ilegibles en 3 págs. |
| DDU-165 | OCR 61/100; tablas escaneadas p. 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 14, 16 … (77 págs.); ilegibles en 101 págs. |
| DDU-166 | OCR 85/100; tablas escaneadas p. 2 |
| DDU-168 | tablas escaneadas p. 2; ilegibles en 3 págs. |
| DDU-171 | tablas escaneadas p. 6 |
| DDU-175 | OCR 78/100; tablas escaneadas p. 3; ilegibles en 3 págs. |
| DDU-180 | OCR 75/100; tablas escaneadas p. 2; ilegibles en 3 págs. |
| DDU-181 | tablas escaneadas p. 3 |
| DDU-182 | tablas escaneadas p. 3 |
| DDU-185 | ilegibles en 3 págs. |
| DDU-188 | OCR 79/100; tablas escaneadas p. 2 |
| DDU-192 | OCR 82/100; ilegibles en 3 págs. |
| DDU-194 | OCR 71/100; ilegibles en 3 págs. |
| DDU-195 | OCR 70/100; tablas escaneadas p. 2 |
| DDU-205 | tablas escaneadas p. 6 |
| DDU-208 | OCR 85/100; tablas escaneadas p. 2 |
| DDU-212 | OCR 82/100; tablas escaneadas p. 2 |
| DDU-217 | tablas escaneadas p. 3 |
| DDU-218 | tablas escaneadas p. 7 |
| DDU-219 | tablas escaneadas p. 2, 4, 6, 8; ilegibles en 4 págs. |
| DDU-220 | OCR 85/100; tablas escaneadas p. 3 |
| DDU-221 | tablas escaneadas p. 2 |
| DDU-223 | tablas escaneadas p. 3, 4, 5 |
| DDU-225 | ilegibles en 4 págs. |
| DDU-226 | tablas escaneadas p. 3 |
| DDU-227 | tablas escaneadas p. 14, 37, 38, 74, 77, 85 |
| DDU-230 | tablas escaneadas p. 2 |
| DDU-231 | tablas escaneadas p. 2 |
| DDU-234 | tablas escaneadas p. 3 |
| DDU-235 | OCR 77/100; tablas escaneadas p. 3, 4, 9, 13, 14; ilegibles en 10 págs. |
| DDU-236 | tablas escaneadas p. 3 |
| DDU-239 | tablas escaneadas p. 6 |
| DDU-241 | OCR 84/100; tablas escaneadas p. 1, 2 |
| DDU-254 | tablas escaneadas p. 5 |
| DDU-255 | OCR 84/100; tablas escaneadas p. 3; ilegibles en 3 págs. |
| DDU-256 | tablas escaneadas p. 3 |
| DDU-260 | tablas escaneadas p. 3 |
| DDU-266 | OCR 83/100; tablas escaneadas p. 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15; ilegibles en 11 págs. |
| DDU-267 | tablas escaneadas p. 1 |
| DDU-270 | tablas escaneadas p. 2 |
| DDU-272 | tablas escaneadas p. 3 |
| DDU-279 | ilegibles en 5 págs. |
| DDU-287 | tablas escaneadas p. 1, 3, 4 |
| DDU-310 | OCR 83/100; tablas escaneadas p. 5; ilegibles en 4 págs. |
| DDU-322 | tablas escaneadas p. 1 |
| DDU-331 | OCR 70/100 |
| DDU-335 | OCR 76/100; ilegibles en 3 págs. |
| DDU-351 | tablas escaneadas p. 3; ilegibles en 7 págs. |
| DDU-353 | tablas escaneadas p. 1 |
| DDU-354 | tablas escaneadas p. 1 |
| DDU-366 | tablas escaneadas p. 1 |
| DDU-370 | tablas escaneadas p. 1, 2; ilegibles en 3 págs. |
| DDU-374 | tablas escaneadas p. 1 |
| DDU-390 | tablas escaneadas p. 1, 2 |
| DDU-400 | tablas escaneadas p. 1; 3 tabla(s) automáticas |
| DDU-407 | tablas escaneadas p. 1 |
| DDU-417 | ilegibles en 3 págs. |
| DDU-430 | OCR 81/100; 34 tabla(s) automáticas; ilegibles en 8 págs. |
| DDU-446 | OCR 82/100; tablas escaneadas p. 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 14 … (132 págs.); ilegibles en 137 págs. |
| DDU-447 | tablas escaneadas p. 33; 9 tabla(s) automáticas |
| DDU-448 | ilegibles en 3 págs. |
| DDU-451 | tablas escaneadas p. 1; 613 tabla(s) automáticas |
| DDU-458 | OCR 11/100; tablas escaneadas p. 1, 2; 649 tabla(s) automáticas |
| DDU-461 | tablas escaneadas p. 9; ilegibles en 5 págs. |
| DDU-466 | tablas escaneadas p. 1 |
| DDU-469 | tablas escaneadas p. 1 |
| DDU-472 | tablas escaneadas p. 3, 4 |
| DDU-483 | tablas escaneadas p. 1 |
| DDU-493 | tablas escaneadas p. 4; ilegibles en 7 págs. |
| DDU-494 | OCR 68/100; tablas escaneadas p. 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 … (19 págs.); ilegibles en 17 págs.; páginas giradas p. 14 |
| DDU-496 | ilegibles en 3 págs. |
| DDU-497 | OCR 83/100; ilegibles en 3 págs. |
| DDU-498 | 3 tabla(s) automáticas; ilegibles en 5 págs. |
| DDU-501 | ilegibles en 3 págs. |
| DDU-507 | tablas escaneadas p. 3, 4 |
| DDU-510 | OCR 57/100; 35 tabla(s) automáticas; ilegibles en 11 págs. |
| DDU-511 | ilegibles en 3 págs. |
| DDU-517 | tablas escaneadas p. 4, 5; ilegibles en 3 págs. |
| DDU-518 | OCR 62/100; tablas escaneadas p. 12, 37; 164 tabla(s) automáticas; ilegibles en 18 págs. |
| DDU-520 | OCR 79/100; tablas escaneadas p. 3, 4, 5, 6, 13, 15, 16, 20, 23, 25; ilegibles en 25 págs. |
| DDU-522 | tablas escaneadas p. 3 |
| DDU-525 | tablas escaneadas p. 19; ilegibles en 9 págs. |
| DDU-528 | ilegibles en 3 págs. |
| DDU-530 | tablas escaneadas p. 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14; ilegibles en 6 págs. |
| DDU-532 | tablas escaneadas p. 2, 3, 4 |
| DDU-535 | tablas escaneadas p. 1, 2, 3, 5, 6, 7; ilegibles en 3 págs. |
| DDU-536 | tablas escaneadas p. 7, 8 |
| DDU-538 | ilegibles en 4 págs. |
| DDU-540 | tablas escaneadas p. 4 |
| DDU-542 | tablas escaneadas p. 4, 5 |
| DDU-543 | 863 tabla(s) automáticas; ilegibles en 4 págs. |
| DDU-544 | ilegibles en 4 págs. |
| DDU-545 | OCR 85/100; tablas escaneadas p. 33, 34, 36; 179 tabla(s) automáticas; ilegibles en 3 págs. |
| DDU-548 | OCR 79/100; tablas escaneadas p. 2, 7, 8, 9, 11, 12, 13, 14, 16, 17, 18, 19 … (58 págs.); ilegibles en 119 págs. |
| DDU-549 | ilegibles en 3 págs. |
| DDU-552 | tablas escaneadas p. 3 |
| DDU-553 | ilegibles en 3 págs. |
| DDU-ESP-01-08 | OCR 79/100; ilegibles en 3 págs. |
| DDU-ESP-03-08 | OCR 81/100; tablas escaneadas p. 3; ilegibles en 6 págs. |
| DDU-ESP-05-11 | OCR 79/100; ilegibles en 5 págs. |
| DDU-ESP-18-10 | ilegibles en 3 págs. |
| DDU-ESP-21-07 | ilegibles en 3 págs. |
| DDU-ESP-25-07 | ilegibles en 3 págs. |
| DDU-ESP-26-10 | tablas escaneadas p. 3; ilegibles en 3 págs. |
| DDU-ESP-41-09 | tablas escaneadas p. 2 |
| DDU-ESP-50-07 | ilegibles en 3 págs. |
| DDU-ESP-55-09 | tablas escaneadas p. 1 |
| DDU-ESP-59-07 | OCR 83/100; ilegibles en 3 págs. |
| DDU-ESP-82-07 | ilegibles en 3 págs. |
| DDU-ESP-84-07 | ilegibles en 3 págs. |
| DDU-ESP-86-07 | ilegibles en 3 págs. |
| DDU-ESP-88-07 | ilegibles en 3 págs. |
| DDU-ESP-97-07 | OCR 73/100 |

#### Riesgo MEDIO (52)

| Circular | Motivos |
|---|---|
| DDU-032 | 1 tabla(s) automáticas |
| DDU-057 | 1 tabla(s) automáticas |
| DDU-075 | 1 tabla(s) automáticas |
| DDU-076 | 1 tabla(s) automáticas |
| DDU-082 | 1 tabla(s) automáticas |
| DDU-087 | 1 tabla(s) automáticas |
| DDU-105 | 1 tabla(s) automáticas |
| DDU-107 | 1 tabla(s) automáticas |
| DDU-109 | 10 tabla(s) automáticas |
| DDU-110 | 6 tabla(s) automáticas |
| DDU-112 | 1 tabla(s) automáticas |
| DDU-115 | 1 tabla(s) automáticas |
| DDU-117 | 1 tabla(s) automáticas |
| DDU-118 | 1 tabla(s) automáticas |
| DDU-124 | 1 tabla(s) automáticas |
| DDU-129 | 1 tabla(s) automáticas |
| DDU-130 | 1 tabla(s) automáticas |
| DDU-133 | 1 tabla(s) automáticas |
| DDU-135 | 1 tabla(s) automáticas |
| DDU-137 | 1 tabla(s) automáticas |
| DDU-147 | 1 tabla(s) automáticas |
| DDU-148 | 1 tabla(s) automáticas |
| DDU-149 | 1 tabla(s) automáticas |
| DDU-178 | 1 tabla(s) automáticas |
| DDU-198 | OCR 84/100 |
| DDU-288 | OCR 76/100 |
| DDU-296 | OCR 82/100 |
| DDU-318 | OCR 78/100 |
| DDU-327 | OCR 78/100 |
| DDU-328 | OCR 79/100 |
| DDU-398 | 142 tabla(s) automáticas |
| DDU-440 | 93 tabla(s) automáticas |
| DDU-449 | 1 tabla(s) automáticas |
| DDU-455 | OCR 83/100; 15 tabla(s) automáticas |
| DDU-456 | 3 tabla(s) automáticas |
| DDU-481 | 8 tabla(s) automáticas |
| DDU-513 | 4 tabla(s) automáticas |
| DDU-514 | 349 tabla(s) automáticas |
| DDU-516 | 27 tabla(s) automáticas |
| DDU-521 | 80 tabla(s) automáticas |
| DDU-526 | 1 tabla(s) automáticas |
| DDU-534 | 9 tabla(s) automáticas |
| DDU-539 | 28 tabla(s) automáticas |
| DDU-547 | 6 tabla(s) automáticas |
| DDU-ESP-01-10 | OCR 85/100 |
| DDU-ESP-05-08 | OCR 84/100 |
| DDU-ESP-07-07 | OCR 80/100 |
| DDU-ESP-09-08 | 7 tabla(s) automáticas |
| DDU-ESP-60-07 | OCR 80/100 |
| DDU-ESP-61-07 | OCR 82/100 |
| DDU-ESP-95-07 | OCR 84/100 |
| DDU-ESP-98-07 | OCR 77/100 |

## 2. Estructura de la carpeta

```
NORMATIVAS ARQUITECTURA/
├── claude.md                  ← este archivo
├── descargar_DDU.ps1          ← script de descarga de circulares (lista de URL incluida)
├── descargar_LGUC.ps1 / descargar_DS68.ps1 + EJECUTAR_descarga_*.cmd ← lanzadores de descarga (doble clic)
├── _fuentes/                  ← PDF oficiales usados: LGUC consolidada MINVU 21-10-2026 y D.S. 68/2026
├── _respaldo_OGUC_marzo-2026/ ← OGUC antes del D.S. 68
├── _respaldo_LGUC_BCN_ago-2026/ ← LGUC antes de la Ley 21.826
├── _to_delete/ , _tmp/        ← temporales; se pueden borrar a mano
├── LGUC markdown.txt
├── OGUC-01 … OGUC-09 (.txt)   ← OGUC dividida en 9 partes
├── Ley del mono.txt           ← Ley 20.898
├── PDAA Concepción Metropolitano.txt ← D.S. 6/2019 MMA (PPDA)
├── Formularios.txt            ← índice de formularios únicos MINVU
├── Índice Circulares DDU MINVU.txt ← índice maestro de vigentes y derogadas
└── Circulares DDU/
    ├── pdf/  generales/ especificas/ indices/   ← originales del MINVU
    ├── INFORME_QA.md          ← control de calidad de la conversión
    └── md/   generales/ especificas/            ← conversión a Markdown (1 archivo por circular)
```

Nombres de archivo de las circulares:
- Generales: `DDU-553.md` (número con 3 dígitos).
- Específicas: `DDU-ESP-22-07.md` (número-año).

## 3. Fuentes oficiales (dónde revisar)

| Documento | Fuente principal | Cómo saber si cambió |
|---|---|---|
| **Circulares DDU generales** | https://www.minvu.gob.cl/elementos-tecnicos/circulares-division-de-desarrollo-urbano-ddu/circulares-generales-por-numero/ | La primera de la lista es la más nueva. Hoy es la **DDU 553 (21-10-2026)**. Cualquier número mayor es nuevo. |
| **Circulares DDU específicas** | https://www.minvu.gob.cl/elementos-tecnicos/circulares-division-de-desarrollo-urbano-ddu/circulares-especificas-ddu-por-numero/ | Casi no cambian (la última es de 2015), pero una general nueva puede derogarlas. |
| **Derogaciones** | Página "Evaluación de circulares": https://www.minvu.gob.cl/elementos-tecnicos/circulares-division-de-desarrollo-urbano-ddu/evaluacion-circulares/ y el texto de cada circular nueva ("Deja sin efecto…", "Modifica…"). | Leer la MATERIA de cada DDU nueva. |
| **OGUC (D.S. 47/1992)** | MINVU: https://www.minvu.gob.cl/elementos-tecnicos/decretos/d-s-n47-1992-ordenanza-general-de-urbanismo-y-construccione/ · BCN: https://www.bcn.cl/leychile/navegar?idNorma=8201 | El MINVU muestra la etiqueta "actualizada por D.S. N°X – D.O. fecha". Hoy dice **D.S. N°68 – D.O. 02-10-2026**. Si cambia, hay una versión nueva. |
| **LGUC (DFL 458/1976)** | MINVU: https://www.minvu.gob.cl/elementos-tecnicos/leyes/d-f-l-n458-de-1976-ley-general-de-urbanismo-y-construcciones/ · BCN: https://www.bcn.cl/leychile/navegar?idNorma=13560 | Etiqueta del MINVU (hoy: Ley N°21.826 – D.O. 24-06-2026) y el campo "Última modificación" de BCN. |
| **Ley 20.898 (Ley del Mono)** | BCN: https://www.bcn.cl/leychile/navegar?i=1087285 | Campo "Última modificación". Vigilar el plazo (31-12-2027) y los proyectos de prórroga en camara.cl. |
| **PPDA Concepción Metropolitano (D.S. 6/2019 MMA)** | https://ppda.mma.gob.cl (sección Concepción Metropolitano) · BCN https://bcn.cl/2f8fh | Resoluciones nuevas del MMA o un decreto de actualización. El art. 99 prevé revisarlo cada 5 años. |
| **Formularios únicos** | https://www.minvu.gob.cl/elementos-tecnicos/formularios/ | Las circulares DDU que "distribuyen/reemplazan formularios" avisan los cambios. |
| **Diario Oficial (todo lo anterior)** | https://www.diariooficial.interior.gob.cl → Edición del día → Normas Generales → Ministerio de Vivienda y Urbanismo | Todo decreto que diga "Modifica decreto N°47, de 1992" cambia la OGUC. Toda ley que cite "Ley General de Urbanismo y Construcciones" puede cambiar la LGUC. |

Regla clave: **el MINVU publica los textos consolidados (OGUC y LGUC) y las circulares; BCN Ley Chile sirve para confirmar versiones; el Diario Oficial es la fuente primaria de los cambios.** Si dos fuentes no coinciden, anótalo en "Pendientes" y no lo resuelvas por tu cuenta.

## 4. Procedimiento de actualización (paso a paso)

1. **Leer este archivo** y la tabla de pendientes.
2. **Circulares DDU nuevas.** Abrir la lista de generales y comparar con `Índice Circulares DDU MINVU.txt`. Por cada número nuevo:
   - descargar el PDF a `Circulares DDU/pdf/generales/DDU-NNN.pdf`;
   - convertirlo a Markdown según la sección 5;
   - agregar la fila al índice (formato `N°|FECHA|N° ORD|MATERIA|DESCRIPTORES`), copiando la MATERIA tal cual.
3. **Derogaciones y modificaciones.** Leer la MATERIA y el texto de cada circular nueva. Si deja sin efecto otra circular:
   - moverla en el índice a la sección "Derogadas" con la flecha (`DDU 428 → DDU 527`);
   - mover su PDF y su `.md` a una subcarpeta `derogadas/` (no borrarlos);
   - agregar al inicio del `.md` derogado: `> **DEROGADA** por DDU XXX (fecha).`
   Si solo la modifica, agregar al inicio del `.md` modificado: `> Modificada por DDU XXX (fecha): <qué cambia>.`
   Si el MINVU publica un PDF nuevo de esa circular con un nombre como "…-modificada-por-DDU-XXX.pdf", reemplazar el PDF y volver a convertirlo.
4. **OGUC y LGUC.** Comparar la etiqueta "actualizada por…" del MINVU con la que figura en la cabecera del archivo local. Si es distinta, descargar el PDF consolidado, convertirlo respetando la estructura actual (OGUC en 9 partes, una por Título, con marcas de página) y reemplazar los archivos. Anotar en la cabecera la fuente, la etiqueta de versión y la fecha de descarga.
5. **Ley del Mono, PPDA y Formularios.** Revisar las fuentes de la tabla. Actualizar solo si hay un cambio publicado (no proyectos de ley).
6. **Registrar.** Agregar una fila al "Registro de actualizaciones", actualizar "Última revisión completa" y vaciar o actualizar "Pendientes".
7. **Proyecto de Claude.** Si la carpeta se usa como contexto de un Proyecto de Claude, subir allí los archivos cambiados.

Descarga: el entorno de Claude suele no poder conectarse a minvu.gob.cl. En ese caso, generar o actualizar `descargar_DDU.ps1` con las URL nuevas y pedirle al usuario que lo ejecute (clic derecho → Ejecutar con PowerShell). El script salta los archivos ya descargados.

## 5. Reglas de conversión PDF → Markdown (rigor)

- **Fidelidad:** transcribir el texto tal cual, incluidas las erratas del original. No resumir, no corregir, no "mejorar". Si hay que aclarar algo, usar una nota marcada `[Nota de transcripción: …]`.
- **Cabecera de cada `.md`:**
  ```
  # Circular DDU NNN — <materia abreviada>
  > Fuente: <URL del PDF> · Descargado: AAAA-MM-DD · Método: texto | OCR · Páginas: N
  ```
  Si el índice la marca como modificada o derogada, indicarlo en la cabecera.
- **PDF con texto:** extraer el texto conservando el layout (`pdftotext -layout`) y reconstruir párrafos, títulos y numeración.
- **PDF escaneado** (si casi no tiene texto extraíble): rasterizar a 300 dpi y aplicar OCR en español (`tesseract -l spa`). Revisar visualmente las páginas dudosas (números de artículos, fechas, cifras, firmas) y marcar lo ilegible como `[ilegible]`. Nunca inventar texto.
- **Tablas:** comparar siempre con la imagen de la página. Encabezados de varios niveles: combinarlos en cada columna ("Grupo: Subcolumna"). Celdas combinadas: repetir el valor en cada fila que abarca. Saltos internos de celda: `<br>`. Si una tabla no se puede representar sin perder sentido, transcribirla como lista y avisarlo con una nota.
- **Elementos no textuales:** timbres, firmas y logos van como `[Firma: Nombre, cargo]` o `[Timbre]`. Gráficos y planos: describirlos en una línea.
- **Paginación:** marcar el inicio de cada página con `<!-- página N -->`.
- **Anexos y formularios** dentro de la circular: incluirlos en el mismo `.md` bajo `## Anexo`.
- **Control de calidad:** por cada lote, comparar al azar al menos 1 de cada 10 archivos con su PDF original, en especial las tablas y las cifras.

## 6. Qué NO hacer

- No borrar PDF ni `.md`: lo derogado se mueve a `derogadas/`.
- No tratar un proyecto de ley, una noticia o un borrador como norma vigente.
- No mezclar versiones: cada archivo debe decir en su cabecera de qué versión y fecha es.
- No editar los textos legales para "actualizarlos" a mano: siempre se reemplazan por la versión oficial nueva.
