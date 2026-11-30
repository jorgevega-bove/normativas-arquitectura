# RUNBOOK: transcripción de circulares DDU por lotes

Repositorio: `/home/vercel-sandbox/normativas-arquitectura` (todas las rutas son relativas a él salvo `~/import`). Trabaja siempre desde esa carpeta. **No hagas commit ni push.**

Lee antes de empezar: `herramientas/instrucciones-transcripcion-ddu.md` (agentes A y B) o `ESQUEMA.md` §4–§6 (resolvedor).

## Esquema

| Tipo de página (columna `tipo` de `lote.tsv`) | Segunda fuente | Pasadas |
|---|---|---|
| escaneado | pasada B independiente | A (Opus) + B (Sonnet) + resolvedor (Opus) |
| nativo (capa de texto confiable) | capa de texto del PDF, automática | A (Opus) + resolvedor (Opus) |
| mixto | B en las escaneadas, capa en las nativas | A en todas, B solo en las escaneadas |

Archivos:
- `_trabajo/ddu/lote.tsv`: una fila por circular (o parte), con `id, paginas, tipo, alcance, paginas_a_transcribir, motivo, lote, n_transcribir, n_escaneadas, parte`.
- `_trabajo/ddu/parciales.tsv`: decisiones de alcance y texto de `[Contenido no transcrito: …]`.
- Imágenes: `~/import/ddu-png/<ID>/p-<n>.png`, a 200 dpi y con `n` = número de página del PDF. PDF: `~/import/ddu-pdf/<ID>.pdf`.
- Salidas:
  - pasadas: `_trabajo/ddu/A/<ID>.md` y `_trabajo/ddu/B/<ID>.md`;
  - capa de texto: `_trabajo/ddu/capa/<ID>.txt`, que la genera el comparador;
  - resolución: `_trabajo/ddu/final/<ID>.{diferencias.tsv,md,meta.yaml}`;
  - nodos: `nodos/ddu/`.
- Registro de uso: `_trabajo/ddu/registro.tsv`.

Lo que queda prohibido según el papel:
- **A y B** no leen nada de lo siguiente:
  - la otra pasada;
  - `_trabajo/ddu/capa`, `_trabajo/ddu/final` ni `nodos/ddu`;
  - el OCR antiguo (`~/import/orig`);
  - la capa de texto del PDF (`pdftotext` u otro OCR).
- **El resolvedor** no edita A ni B: corrige con el TSV.

Si falta alguna imagen de página: `python3 herramientas/ddu_lote.py renderizar --ids <ID>`.

---

## Agente A (Opus): "eres el agente A del lote Lnn"

1. Anota la hora de inicio con `date`.
2. Saca tu lista de trabajo: `python3 herramientas/ddu_lote.py tareas Lnn --agente A`. Trae las circulares, las páginas, la ruta de las imágenes y la ruta de salida.
3. Para cada circular de la lista, en orden:
   - transcribe **solo las páginas indicadas**, mirando cada PNG con Read y siguiendo al pie de la letra `herramientas/instrucciones-transcripcion-ddu.md`;
   - si una parte se lee mal, amplíala con PIL a `/tmp/`. Para figuras incrustadas usa `python3 herramientas/ddu_lote.py imagenes <ID> <pág>`;
   - escribe `_trabajo/ddu/A/<ID>.md`. Si la fila tiene `parte` = k, escribe `<ID>.partek.md`;
   - la primera línea es `<!-- pág. N -->` y N es la primera página indicada. En las circulares parciales no escribas nada sobre lo omitido.
4. Repasa cada página contra su imagen: números, fechas, artículos, tildes tal como están, celdas, rótulos de figura, firmas y timbres. Los timbres se transcriben solo en lo legible.
5. Comprueba el resultado con `python3 herramientas/ddu_lote.py estado Lnn`. La columna A debe decir `sí` en todas; `incompleta` significa que faltan páginas o sobran marcas.
6. Registra el trabajo con `python3 herramientas/ddu_lote.py registrar Lnn A <ID> <ID>… --minutos <total> [--tokens <total>] [--nota "…"]`.
7. Informe al orquestador, breve:
   - circulares y páginas hechas;
   - dudas que no pudiste resolver (`[¿…?]`, `[ilegible]`);
   - páginas raras: giradas, anexos, figuras.

## Agente B (Sonnet): "eres el agente B del lote Lnn"

Sigue los mismos pasos que A, con estas diferencias:
- La lista se saca con `python3 herramientas/ddu_lote.py tareas Lnn --agente B`. Incluye **solo las páginas escaneadas**: en las mixtas, transcribe únicamente las que te indica, y salta las circulares que dicen "nada que hacer".
- La salida va en `_trabajo/ddu/B/<ID>.md`.
- Errores típicos de B en el piloto que debes evitar:
  - **no corrijas erratas** ("proferente" se queda así, y se marca);
  - **no agregues ni quites tildes** ("segun", "Linea", "si" se quedan así);
  - no completes firmas ni timbres;
  - cada nota al margen va donde apunta su flecha;
  - en figuras, cada rótulo se escribe tantas veces como aparece;
  - aplica negrita y subrayado;
  - escapa `\*` al inicio de línea.
- Registra con `registrar Lnn B …`.

## Resolvedor (Opus): "eres el resolvedor del lote Lnn"

Antes de empezar, `python3 herramientas/ddu_lote.py estado Lnn` debe mostrar A = `sí` en todas y B = `sí` o `n/a`. Si no, avisa al orquestador y no sigas.

1. **Unir partes.** Solo si alguna fila de `lote.tsv` tiene `parte`: `python3 herramientas/ddu_lote.py unir <ID>`.
2. **Comparar.** Ejecuta `python3 herramientas/ddu_comparar.py --lote Lnn --tsv-dir _trabajo/ddu/final --no-pisar --resumen`.
   - Para las páginas nativas extrae sola la capa de texto.
   - **Autorresuelve** lo que es solo formato: saltos, negrita, tablas con el mismo contenido, cajas de figura, espaciado de la capa y números de página. Esas filas quedan con `clase=formato`, `final=A` y nota `auto: …`.
   - `--no-pisar` protege los TSV ya resueltos. Si después se corrige A o B, borra el TSV de esa circular y vuelve a comparar.
3. **Resolver las pendientes**, circular por circular.
   - Lista las pendientes con `python3 herramientas/ddu_resolver.py ver <ID>`. La columna `vs` dice contra qué se comparó:
     - `B`: la otra pasada;
     - `capa`: la capa de texto del PDF. En ese caso, `final=B` significa "lo que dice la capa".
   - **Decide siempre mirando la imagen de la página**, ampliada si hace falta. Nunca por mayoría ni por lo que "suena bien".
     - La capa de texto es exacta en el texto corrido de las páginas nativas, así que si discrepa con A, normalmente tiene razón.
     - Excepciones de la capa:
       - el orden de lectura de tablas y columnas;
       - las palabras cortadas;
       - los pies de página;
       - lo que no es texto: figuras, timbres y firmas.
   - Anota cada decisión:
     ```
     python3 herramientas/ddu_resolver.py poner <ID> <filas> <clase> <A|B|=texto> [--tipo …] [--nota …]
     ```
     - Clases:
       - `formato`;
       - `contenido-A-correcto`;
       - `contenido-B-correcto`;
       - `ambos-errados` (con `=texto` correcto);
       - `ilegible-real` (con `=[ilegible]` o `=[¿x | y?]`).
     - `--tipo` admite: número, fecha, artículo, nombre, tilde, mayúsculas, puntuación, símbolo, omisión, palabra, alucinación, tabla, nota-margen, tachado, firma-timbre, figura, orden u otro.
   - Filas `tabla`: la columna `detalle` dice qué celdas difieren. Elige la tabla de A o la de B entera y corrige las celdas sueltas con `extra`.
   - Si una fila `capa` abarca una anotación (`[firma]`, FIGURA), `aplicar` se niega a reemplazarla. En ese caso usa `final=A` y corrige con `extra`.
4. **Revisión obligatoria de zonas críticas**, aunque A y B (o A y la capa) coincidan:
   - **rótulos de figuras:**
     - lee el raster nativo con `ddu_lote.py imagenes <ID> <pág>`, o amplía;
     - cuenta las repeticiones;
     - comprueba las tildes tal como están;
   - **timbres, firmas y sellos:** solo lo legible y nada completado;
   - **celdas tapadas** por timbres;
   - **tachados y recuadros** de otras DDU.

   Un error común a A y B se corrige así: `python3 herramientas/ddu_resolver.py extra <ID> <pág> "texto errado" "texto correcto" --tipo … --nota …`. El texto errado debe aparecer una sola vez en esa página.
5. **Armar el texto final.**
   - Revisa con `python3 herramientas/ddu_resolver.py estado --lote Lnn`: debe dar 0 pendientes.
   - Arma con `python3 herramientas/ddu_aplicar.py --lote Lnn`. Escribe `_trabajo/ddu/final/<ID>.md` y aborta si el TSV no corresponde a A, B o la capa actuales.
6. **Metadatos:** escribe `_trabajo/ddu/final/<ID>.meta.yaml`. El modelo es `_trabajo/ddu/final/DDU-109.meta.yaml`.
   - **`vigencia`:**
     - `vigente`;
     - `modificado-parcialmente` si el texto o el índice indican que otra DDU la modifica. Busca "DDU <n>" en la columna MATERIA de `fuentes/indices/indice-circulares-ddu.md`.
   - **`relaciones`:**
     - `interpreta`: los artículos que aplica, con ids como `oguc-2.6.3` o `lguc-116`;
     - `cita`;
     - `modifica` / `deroga`: hacia otras DDU, con ids como `ddu-456` o `ddu-esp-22-07`;
     - `cita_externa`: leyes y decretos sin nodo, como texto.
   - **`quitar_lineas`:** regex de pies o encabezados repetidos que hayan quedado como texto.
   - **`notas`:** cada una empieza con "(No oficial)".
   - **`figuras`:** una entrada por figura con:
     - `descripcion`: GENERADA y detallada (qué muestra, medidas y qué regla ilustra; ver ESQUEMA §6);
     - `ilustra`;
     - opcionalmente `caja` corregida, o `fuente`/`num`.
7. **Nodos:**
   - genera con `python3 herramientas/ddu_nodo.py <ID> <ID>… --recortar`;
   - mira cada PNG de figura en `nodos/ddu/img/` con Read: debe estar completo y legible;
   - en las parciales, comprueba que el nodo trae `> [Contenido no transcrito: …]`;
   - corre `python3 herramientas/validar.py`: **0 errores** en `nodos/ddu`. Las advertencias por enlaces a DDU aún no transcritas son aceptables; anótalas en el informe.
8. **Registrar:** `python3 herramientas/ddu_lote.py registrar Lnn R <ID>… --minutos <total> [--tokens <total>] [--nota "…"]`. Toma de cada TSV el total de diferencias, las autorresueltas, las pendientes y las correcciones extra.
9. **Informe al orquestador, breve:**
   - por circular: filas pendientes resueltas, errores de A, de B o de la capa, y errores comunes encontrados en la revisión de zonas críticas;
   - dudas `ilegible-real`;
   - advertencias de `validar.py`;
   - cualquier patrón que convenga corregir en las instrucciones.

### Criterios de calidad (todos los papeles)
- **Literalidad total:**
  - erratas y tildes tal como están, con las erratas evidentes marcadas;
  - nada inventado ni completado;
  - en la duda, `[ilegible]` o `[¿x | y?]`.
- **Páginas:**
  - cada página empieza con su `<!-- pág. N -->`;
  - no falta ni sobra ninguna página de `paginas_a_transcribir`.
- **Figuras:**
  - cada figura tiene su bloque FIGURA con todos sus rótulos y, en el nodo, imagen y descripción;
  - sin `PENDIENTE` en el nodo final.
- **Resolvedor:**
  - 0 filas pendientes;
  - zonas críticas revisadas;
  - `validar.py` sin errores.

## Orquestador

- **Orden de los lotes:** primero `L00`, la calibración. Son 19 circulares y 57 páginas, entre nativas, escaneadas, mixtas y parciales, con figuras y tablas. Después:
  - revisa `registro.tsv`;
  - calcula las diferencias pendientes por página y el tiempo;
  - ajusta las instrucciones.

  Luego siguen `L01`…`L44`.
- **Paralelismo:**
  - A y B de un mismo lote van en paralelo (son independientes);
  - el resolvedor empieza cuando terminan ambos;
  - lotes distintos también pueden ir en paralelo.
- **Tokens:** si los conoces por el resumen del subagente, pásalos al agente o agrégalos con `registrar … --tokens`.
- **Al final de todo,** `python3 herramientas/generar.py` regenera las relaciones inversas. Los nodos regenerados con `ddu_nodo.py` pierden su sección `<!-- generado -->` hasta que se vuelve a correr; `resumen` y `palabras_clave` sí se conservan.
- **Herramientas, pruebas y nuevo censo:**
  - avance: `python3 herramientas/ddu_lote.py estado [Lnn]`;
  - pruebas de las herramientas: `python3 -m unittest discover -s pruebas/herramientas`;
  - si cambian los PDF: `ddu_lote.py censo` y luego `ddu_lote.py clasificar --calibracion <ids de L00>`. Los ids de L00 son: DDU-032, DDU-075, DDU-ESP-95-07, DDU-456, DDU-ESP-16-08, DDU-497, DDU-311, DDU-354, DDU-ESP-49-07, DDU-ESP-71-07, DDU-ESP-03-14, DDU-ESP-13-09, DDU-532, DDU-266, DDU-518, DDU-227, DDU-156, DDU-325, DDU-ESP-01-07.
