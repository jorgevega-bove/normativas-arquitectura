# Informe del piloto de transcripción DDU (10 circulares, 43 páginas)

Fecha: 2026-11-30. Pasada A: Opus. Pasada B: Sonnet. Las dos se hicieron desde imagen y de forma independiente. Cada diferencia se resolvió mirando la imagen, ampliada cuando hizo falta. Además se revisaron contra la imagen las zonas críticas aunque A y B coincidieran.

## Archivos

- **Decisiones:** `_trabajo/ddu/final/<ID>.diferencias.tsv`, con una fila por diferencia (`clase`, `final`, `tipo_error`, `nota`). Las filas `R<n>` son errores que A y B cometieron igual y que se encontraron en la revisión extra.
- **Texto final:** `_trabajo/ddu/final/<ID>.md`.
- **Metadatos manuales:** `_trabajo/ddu/final/<ID>.meta.yaml` (vigencia, relaciones, notas, pies que se quitan y figuras).
- **Nodos:** `nodos/ddu/*.md`, más 13 nodos `figura` de la DDU-109 y sus PNG en `nodos/ddu/img/`.
- **Herramientas**, en el orden en que se usan, todas reutilizables para el lote:
  - `herramientas/ddu_comparar.py`: compara A y B. Con `--lote` y `--tsv-dir` recorre todo el lote; con `--solo-contenido` coteja contra el OCR o la capa de texto.
  - `herramientas/ddu_resolver.py`: anota las decisiones en el TSV.
  - `herramientas/ddu_aplicar.py`: arma el texto final desde A, B y el TSV. Antes comprueba que el TSV corresponda a las A/B actuales.
  - `herramientas/ddu_nodo.py`: genera el nodo y las figuras; con `--recortar`, recorta las figuras desde el PDF.

## 1. Cifras

Para atribuir errores, una fila "contenido-A-correcto" es un error de B y una "contenido-B-correcto" es un error de A. Las filas "ambos-errados" y R cuentan como error de los dos. Las "ilegible-real" no se atribuyen.

| Circular | Págs. | Palabras A / B | Diferencias | formato | A correcto | B correcto | ambos errados | ilegible real | Errores comunes (paso 3) | Errores de A | Errores de B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DDU-007 | 3 | 599 / 607 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| DDU-091 | 2 | 769 / 776 | 6 | 5 | 0 | 1 | 0 | 0 | 0 | 1 | 0 |
| DDU-109 | 5 | 1.279 / 1.236 | 54 | 39 | 13 | 2 | 0 | 0 | 6 | 8 | 19 |
| DDU-126 | 11 | 4.356 / 4.212 | 110 | 109 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| DDU-155 | 4 | 1.265 / 1.271 | 16 | 14 | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| DDU-168 | 4 | 1.861 / 1.845 | 42 | 36 | 2 | 0 | 0 | 4 | 0 (+1 de formato) | 0 | 2 |
| DDU-270 | 2 | 1.052 / 1.050 | 37 | 37 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DDU-553 | 3 | 1.478 / 1.479 | 27 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DDU-ESP-03-08 | 6 | 2.654 / 2.653 | 27 | 19 | 2 | 2 | 2 | 2 | 0 | 4 | 4 |
| DDU-ESP-85-07 | 3 | 822 / 835 | 10 | 8 | 1 | 0 | 1 | 0 | 0 | 1 | 2 |
| **Total** | **43** | **16.135 / 15.964** | **330** | **294 (89 %)** | **22** | **5** | **3** | **6** | **6** | **14** | **31** |

**Errores de contenido por cada 1.000 palabras**

| | Opus (A) | Sonnet (B) |
|---|---|---|
| Total | **0,87** (14) | **1,94** (31) |
| Solo texto corrido (sin rótulos de figuras, firmas ni timbres) | **0,19** (3) | **0,38** (6 errores, 7 filas) |
| Rótulos de figuras (todos en DDU-109) | 8, de ellos 6 comunes | 19, de ellos 6 comunes |
| Firmas, timbres y sellos | 3, todos compartidos con B | 5 |

Hallazgos clave:

1. **En el texto corrido, la doble pasada no dejó escapar nada.** La revisión extra no encontró ningún error común. Para DDU-007, 109 y las págs. 1–10 de 126 se cotejó además con la capa de texto nativa del PDF (`ddu_comparar.py --solo-contenido`); son unas 6.200 palabras por pasada:
   - el texto corrido de **Opus coincide al 100 %** con la capa de texto, incluidos todos los números, fechas, artículos y tablas;
   - el de Sonnet tiene una sola diferencia ("cuernos" por "cueros", DDU-126 pág. 11).
2. **Los 6 errores comunes están todos en rótulos de figuras.** Ambos escribieron "Línea Oficial", y el dibujo dice "Linea Oficial" (5 figuras). Ambos escribieron "EJE_DESLINDE", y el aparente guion bajo es el trazo del eje que pasa bajo el texto. Las figuras son las zonas donde la doble pasada no basta.
3. **El 89 % de las diferencias son de formato.** Vienen de saltos de línea, marcado, tablas reestructuradas, marcas de firma y timbre, y tachados partidos por línea. En el formato se mantuvo la versión de Opus en 223 de 294 casos y la de Sonnet en 63. Es ruido que se elimina sobre todo afinando las instrucciones (§4) y la herramienta.

## 2. Tipos de error por modelo

### Opus (A)
- **Completa timbres y sellos poco legibles con el texto esperado** (3 casos; el error más peligroso porque parece correcto):
  - DDU-ESP-03-08 pág. 2: transcribió `[timbre: MINISTERIO DE VIVIENDA Y URBANISMO · JEFE · DIV. DESARROLLO URBANO]` sobre un timbre casi borrado del que solo se lee "JEFE".
  - DDU-ESP-85-07 pág. 2: completó la parte inferior ilegible de un timbre como "División de Desarrollo Urbano".
  - Sello de la Contraloría: le agregó tildes.
- **Tildes que no coinciden con el original** (2 casos):
  - DDU-ESP-03-08 pág. 4: "lo cual **sí** podría", donde el original dice "si".
  - DDU-ESP-03-08 pág. 3: "traves", donde el original dice "través".
- **Rótulos de figura:** "EJE_DESLINDE" en la Fig. 5a de DDU-109. Comparte con Sonnet el error "Línea".
- **Celda de tabla tapada:** DDU-091 propuso `[¿8 | 9?]` donde, ampliada, la celda se lee 8.

### Sonnet (B)
- **Corrige erratas sin avisar:** DDU-155 pág. 2 dice "uso **proferente**" y Sonnet escribió "preferente". Opus conservó la errata y la marcó.
- **Sustituye palabras:** DDU-126 pág. 11, "greda, **cuernos**, piedras", donde el original dice "cueros".
- **Inventa o mezcla elementos de firma:**
  - DDU-007 pág. 2: `[firma: JAIME SILVA ARANCIBIA…]`, aunque no hay firma manuscrita.
  - Repite el nombre impreso dentro de `[firma: …]` (formato).
  - Omite partes de timbres, como "LA" en "MINISTERIO DE LA VIVIENDA".
- **Ubica mal una nota al margen:** en DDU-168 pág. 3 puso la nota de la DDU 456 al comienzo de la página y no donde apunta la flecha.
- **En figuras agrega tildes que no existen y omite rótulos repetidos:**
  - escribió "según I.P.T." donde dice "segun" (5 veces) y "PÚBLICA" donde dice "PUBLICA";
  - en DDU-109 listó 1 o 2 marcas "X°" donde hay 3 a 5 (Figs. 6a–7c).
- **Puntuación:** agrega ":" en "Incl." (DDU-ESP-03-08) y omite el punto final de un ítem de distribución (DDU-155).
- **Formato:**
  - no aplica negrita, cursiva ni subrayado;
  - deja `* ¿…` sin escapar en DDU-126, de modo que Markdown lo convierte en viñeta;
  - no marca erratas;
  - deja dudas que se resuelven ampliando, como `[¿ORIANA | QRIANA?]`.

En resumen, Opus es más literal en el texto corrido y más fiel a las reglas de formato, pero cuando algo no se lee tiende a completarlo con lo esperable. Sonnet comete más errores pequeños y repartidos: normaliza la ortografía, cambia palabras, mueve notas y es menos exhaustivo en los dibujos.

## 3. Recomendación para el lote completo (~4.200 págs., sin las compilaciones de formularios)

**Recomiendo dos esquemas según el tipo de PDF, con resolución por Opus y revisión obligatoria de las zonas críticas.**

1. **PDF nativo con capa de texto** (Distiller, PScript). Con un sondeo con `pdfinfo` + `pdftotext` hecho para este informe estimo unos 45 PDF y unas 1.100 páginas; hay que confirmarlo PDF por PDF antes de usar esta vía:
   - **una sola pasada Opus desde imagen**, y como segunda pasada el **cotejo automático con la capa de texto** (`ddu_comparar.py --solo-contenido`);
   - la capa de texto es exacta para el texto corrido. En el piloto Opus coincidió al 100 % en unas 6.200 palabras;
   - las figuras y los timbres no están en la capa de texto, así que se revisan contra la imagen igual que en el punto 3;
   - la pasada Sonnet sobra aquí.
2. **PDF escaneado** (el resto, unas 3.100 páginas): **Opus + Sonnet independientes, con resolución por Opus**.
   - Dos modelos distintos fallan en lugares distintos: en el texto corrido, ninguno de los 9 errores del piloto fue común.
   - **No recomiendo Sonnet + Sonnet.** Los errores de Sonnet son tendencias sistemáticas (corregir erratas, poner tildes, completar firmas) que una segunda pasada Sonnet probablemente repetiría, y una diferencia que no aparece no se revisa.
   - **No recomiendo una sola pasada Opus en escaneos.** Sus errores son pocos, 0,19 por 1.000 palabras de texto corrido, pero sin una segunda lectura independiente no hay cómo encontrarlos. En 3.100 páginas serían del orden de 200 errores invisibles, del tipo "sí/si" o "través/traves", que cambian lo que se cita.
3. **Revisión obligatoria de zonas críticas en ambos esquemas**, aunque A y B coincidan. Es donde aparecieron los errores comunes y las inferencias:
   - rótulos de figuras: leer el raster nativo con `pdfimages`; en DDU-109 las figuras son de 105–173 ppi y renderizar a 300 dpi no agrega detalle;
   - timbres, firmas y sellos;
   - celdas tapadas por timbres;
   - tachados y recuadros de otras DDU.

   Conviene hacerla con un prompt específico ("lista todo rótulo y su conteo; no agregues tildes; si no se lee, `[ilegible]`").
4. **Resolver automáticamente las diferencias de solo formato.** Tomar la versión de Opus, que se eligió en el 76 % de los casos, y dejar al resolutor solo las de contenido. En el piloto habrían sido unas 36 diferencias en 43 páginas en lugar de 330.

**Costo.** Precios de lista por millón de tokens de entrada / salida: Opus 5.5 $4 / $20; Sonnet 5.5 $2 / $10; la API Batch tiene 50 % de descuento.
- Una página PNG de 1700×2200 se reduce al entrar y queda en unos 1.600 tokens de imagen. Es una aproximación: conviene medirla con `count_tokens`.
- Con los recortes, el contexto y la salida, cada página cuesta del orden de unos centavos de dólar por pasada. Es una estimación, porque el piloto no registró el uso de tokens.
- La resolución por subagentes del piloto consumió unos 15–20 mil tokens por página.
- Para el lote, el orden de magnitud es de unos cientos de dólares por pasada. La diferencia entre Sonnet + Sonnet y Opus + Sonnet son unos 100–200 USD, insignificante frente al riesgo de dejar pasar errores en un texto que se cita como literal.
- El costo real lo dominan la resolución y la revisión de zonas críticas. Por eso conviene la vía de capa de texto para los PDF nativos y la autorresolución del formato.

Antes de lanzar el lote, conviene correr 2–3 circulares con medición de `usage` para fijar el presupuesto.

## 4. Cambios propuestos a las instrucciones de transcripción

Las propuestas están ordenadas según cuántas diferencias de formato del piloto habrían evitado.

1. **Firmas:** usar `[firma]` solo si hay firma manuscrita, sin repetir el nombre impreso debajo. Usar `[firma: nombre]` solo si el nombre se lee únicamente en la rúbrica. No usar `[firma]` si no hay trazo manuscrito.
2. **Timbres y sellos:** transcribir solo lo legible, con `[ilegible]` en el resto. **Nunca completar con el texto habitual del timbre.** Separador " · ". Usar `[logo: texto]` para los membretes y logotipos.
3. **Pies y encabezados institucionales repetidos** (direcciones, "GOBIERNO DE CHILE", "Página N de M", encabezados de libros de dictámenes): escribirlos como `<!-- pie: … -->` o `<!-- encabezado: … -->` y no como texto. Así se filtran solos y no generan diferencias.
4. **Tachados:** un `~~…~~` por párrafo, no por línea; en el piloto, tachar por línea generó 19 filas en DDU-168. Si un recuadro tapa parte del texto tachado, usar `~~fragmento [ilegible] fragmento~~`.
5. **Notas al margen y recuadros:**
   - van donde apunta la flecha;
   - si tienen varios párrafos, cada línea empieza con `>`;
   - las erratas dentro de la nota también se marcan;
   - si un párrafo queda tachado por la nota, la nota va inmediatamente antes de lo tachado.
6. **Erratas y ortografía del original:** copiar tal cual también las tildes faltantes o sobrantes ("si" por "sí", "traves"). No corregir nunca. `<!-- errata en el original -->` solo para erratas evidentes.
7. **Tablas:**
   - sin fila de encabezado en el original, dejar un encabezado vacío;
   - en cuadros de listas por columnas (como el Anexo de DDU-126), un ítem por fila en cada columna y sin `<br>`;
   - una celda tapada que se lee ampliada se transcribe sin duda.
8. **Énfasis:** marcar negrita (`**`) y subrayado (`<u>…</u>`), que llevan sentido (por ejemplo, "los subrayados y destacados son nuestros" en DDU-270). No marcar cursiva. Escapar el asterisco literal al inicio de línea (`\*`).
9. **º y °:** son indistinguibles en la imagen; escribir siempre `°`. El comparador ya los trata como formato.
10. **Figuras:**
    - la leyenda impresa fuera del dibujo ("Figura 1)") es texto y va en su propia línea antes del bloque;
    - los rótulos repetidos se listan tantas veces como aparecen, incluidas las marcas de ángulo pequeñas;
    - no agregar tildes que no se ven;
    - leer el raster nativo cuando la figura es una imagen incrustada.
11. **Dudas:** `[¿x | y?]` solo si, ampliado, sigue sin poder decidirse. Los artefactos del escaneo (una "e" que parece "o") no son una duda.
12. **Otros:**
    - aviso de página girada: `<!-- página girada 90° -->`;
    - anexos fotocopiados (dictámenes): `<!-- anexo: … -->` al inicio;
    - normalizar el nombre de las imágenes de página: DDU-126 usa `p-01.png` y no `p-1.png`.

## 5. Mejoras pendientes de las herramientas, para el lote

- **`ddu_comparar.py`:**
  - fundir las diferencias de solo formato (`¶`, `↵`, `~~`, `**`) dentro de un mismo párrafo;
  - ignorar las coordenadas de `caja=` en los bloques FIGURA: generaron 18 filas en DDU-109;
  - agregar un modo de tabla que compare celdas por columna, porque las tablas reestructuradas se fragmentan en decenas de filas;
  - normalizar "…" frente a "...".

  No se hizo en el piloto para no invalidar los TSV ya resueltos.
- **Pista automática:** acertó "formato" solo en 94 de las 294 filas de formato. Con lo anterior subiría mucho y permitiría la autorresolución del §3.4.
- **Corregido durante el piloto:**
  - `ddu_aplicar.py` ahora conserva el espaciado de B al elegir B; antes producía "EJEDESLINDE";
  - `ddu_nodo.py` ahora quita el número de página final aunque el archivo termine en salto de línea y deja los rótulos de figura en código, para que "`> a 100 mts`" no se interprete como cita.
