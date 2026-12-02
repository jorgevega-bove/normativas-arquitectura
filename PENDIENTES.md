# Pendientes del proyecto (circulares DDU y formularios)

Estado al 2026-12-02. Las 468 circulares vigentes (311 generales + 157 específicas) tienen nodo en `nodos/ddu/`; 2.681 de 4.251 páginas están transcritas (63 %). Lo que falta, de mayor a menor prioridad.

**Estados:** `Pendiente` = por hacer · `En decisión` = falta que alguien decida alcance · `Descartado` = se decidió no hacerlo; la columna *Descripción de la decisión* explica por qué y qué quedó en su lugar.

## Prioridad 1 — Confiabilidad de lo ya transcrito

| # | Tarea | Estado | Descripción de la decisión |
|---|---|---|---|
| 1.1 | **Revisión de calidad por muestreo.** 434 de 495 nodos DDU figuran `revisada: false` (una pasada de un modelo + cotejo automático con OCR, que no sirve para tablas). Propuesta: 25–30 circulares al azar (con tablas de "circulares vigentes", figuras y notas en rojo), releídas por un agente independiente contra las imágenes; estimar la tasa de error y repasar entero el tipo de documento que salga peor. | Pendiente | Registrado 2026-12-02: el dueño pidió dejarla pendiente (no ejecutar aún). Había dicho que por ahora confiaba en las transcripciones hechas con `claude-opus-5-5`; el repaso de los tramos de mayor riesgo (1.2) dio 0 correcciones en 8 de 9 circulares. |
| 1.2 | **Repasar contra las imágenes los tramos sin repaso final completo (HECHO 2026-12-02: 0 correcciones en DDU-375, 376, 377, 417, 419, 420, 455 y 509; 4 subrayados corregidos en DDU-510; para DDU-455 págs. 19–25 y DDU-509 págs. 3–12 el agente declaró que se apoyó en la lectura anterior):** DDU-375, 376, 377, 417, 419, 420 (sin repaso); DDU-455 (solo págs. 1 y 12), DDU-509 (sin segunda revisión); DDU-510 (≈ 55 págs. sin recotejar: 5–22, 128–146 y 186–208; subrayados de 169–171). En total, 9 circulares y ≈ 120 págs. (los manuales de DDU-398, 430, 440 y 516 sí tuvieron su repaso). | Hecho | Repaso con agentes Opus; queda solo la salvedad de las págs. de DDU-455 y 509 indicadas. |
| 1.3 | **Confirmar lecturas dudosas** contra el PDF original. Fechas de timbre: ESP-01-10 (`2[ilegible]`, probable 28), ESP-42-07 (¿15 de junio?), ESP-70-07 (¿16 o 18?), ESP-76-07 (probable 10-09-2007), ESP-08-08 (¿2006 o 2008?), DDU-198 (¿18 de febrero?). Números de oficio: ESP-11-09 (¿0364 o 0384?), ESP-41-09 (último dígito de 0666), DDU-443 (411, manuscrito). Celdas tapadas en tablas de vigentes: DDU-169 (`22[ilegible]`), DDU-223 (`2[ilegible](*)`). Rótulos ilegibles en figuras: DDU-235, 110 y 472. | Pendiente | |
| 1.4 | **Páginas ausentes en el escaneo:** DDU-517 (pág. 9, probablemente en blanco), DDU-356 (pág. 3), DDU-ESP-30-10 (pág. 3; distribución llega al ítem 18), DDU-340 (pág. 4). Bajar de nuevo el PDF oficial y confirmar. | Pendiente | |
| 1.5 | **Unificar criterios en `relaciones` (HECHO 2026-12-02, `herramientas/ddu_v2_unificar_relaciones.py`; 57 relaciones sin evidencia quedaron como estaban):** "complementa" va a veces en `modifica` y a veces solo en `cita`; "deja sin efecto" es `modifica` en unas y `deroga` en otras (campo no documentado en las instrucciones v2); específicas citadas como `ddu-esp-NN-AA` en `cita` o como texto en `cita_externa`; códigos sueltos (`lguc-145bis` vs `lguc-145-bis`). | Hecho | Regla escrita en las instrucciones v2. |

## Prioridad 2 — Contenido que aún no está en el grafo

| # | Tarea | Estado | Descripción de la decisión |
|---|---|---|---|
| 2.1 | **163 formularios MINVU vigentes sin nodo.** Descargados en `formularios/pdf/`; lista en `formularios/faltantes-descargados.tsv` y vigencia en `formularios/vigencia-formularios.tsv`. Transcribirlos a nodos `form-*` (los 183 PDF suman ≈ 600 págs.). Vigentes por grupo: 1 (17), 2 (25), 3 (32), 4 (4), 5 (10), 8 (39), 11 (4), 12 (4), 14 (3), 15 (25) = 163. | Pendiente | **Instrucciones del dueño (2026-12-02), por ahora solo registradas, no ejecutar aún:** (a) transcribir los formularios a markdown, todos; no hace falta una estructura fija por formulario para el grafo; (b) representar de la mejor forma posible las tablas y sus encabezados, los campos rellenables (casillas, listas desplegables con sus opciones, líneas a completar), notas e instrucciones; (c) **garantizar que no se pierda información** al adaptarlo a markdown (hoy los 85 nodos conservan solo ~31 % de las palabras de su PDF; mínimo 5 %); verificar con un script que todas las palabras del texto del PDF aparezcan en el nodo, y atender los PDF con caracteres dañados, imágenes embebidas o listas desplegables, que el texto no captura; (d) para **conservar el diseño visual**, apoyarse en la lectura de pantallazos de cada página con IA (imágenes de las páginas del PDF), no solo en el texto extraído; el nodo siempre enlaza al PDF oficial. |
| 2.2 | **19 formularios reemplazados o fuera de vigencia** (14 del grupo 8 antiguo por la DDU 532; los 4 del grupo 13 y el 12.9, sin reemplazo). | En decisión | Descargados pero no transcritos. Decidir si se registran como nodos con `vigencia: derogado` o se omiten. |
| 2.3 | **Formulario 5.7** (certificado de copropiedad): vigencia dudosa; su PDF de 2007 cita la Ley 19.537, ya reemplazada por la Ley 21.442. | En decisión | Sin circular que lo actualice; falta criterio jurídico. |
| 2.4 | **Confirmar vigencia en la página oficial** de los grupos 4, 5, 11 y 14 (solo se basó en el índice del 27-10-2026) y revisar los de confianza media (grupos 11, 13, 3 garantías, anexos del 15). | Pendiente | |
| 2.5 | **174 enlaces rotos** (`python3 herramientas/validar.py --max 0`). Casi todos son circulares no vigentes sin nodo (DDU-106, 132, 173, 033, 142, 439…) y específicas derogadas; el resto, leyes sin nodo (Ley 18.168, 16.391, 21.455, 19.175 art. 104…). | En decisión | Crear nodos mínimos "derogado", crear los nodos de ley que faltan, o aceptarlos como advertencia. |
| 2.6 | **Resúmenes y palabras clave** de los 458 nodos DDU que los tenían vacíos. | Hecho | Redactados por agentes `claude-sonnet-5-5` el 2026-12-02 a partir del oficio y títulos (en las circulares muy largas, solo del oficio). |
| 2.7 | **Integrar con temas y trámites** (30 temas, 23 trámites). | Hecho | 2026-12-02: se quitó la marca "no transcritas" de 523 menciones y se agregaron 48 líneas en temas y 56 en trámites. Hoy 413 de 468 circulares están enlazadas desde algún tema o trámite; las 57 restantes (recuento exacto con `nodos/indice-ids.tsv`; el "55" anterior era una resta aproximada) no encajan en los 30 temas actuales: unas 42 tratan de instrumentos de planificación territorial (planes reguladores, Evaluación Ambiental Estratégica, habilitación normativa de terrenos, leyes 21.450 / 21.558 / 21.807), ~6 son listados de circulares vigentes o derogadas (DDU 160, 180, 220, 287, 390, 535) y ~9 son sueltas (adobe y madera, centrales eólicas, acceso a expedientes, art. 88 LGUC, etc.). Habría que crear temas nuevos (p. ej. planificación territorial / IPT; habilitación normativa de terrenos; vigencia de circulares) si se quiere cubrirlas. |
| 2.8 | **Nodos huérfanos** (sin enlaces entrantes) según el validador. | Pendiente | Bajaron de 53 a 22 tras los enlaces nuevos. |
| 2.9 | **Rehacer los 85 nodos de formularios que ya existen** con el mismo criterio sin pérdida de información que 2.1 (hoy son descripciones: conservan una mediana de 31 % de las palabras de su PDF). | En decisión | El dueño dijo "transcribirlos todos"; falta confirmar si eso incluye reemplazar la descripción actual de los 85 o agregarles debajo el contenido íntegro. |

## Prioridad 3 — Anexos parciales y alcance

Los nodos parciales llevan `alcance: parcial` y una marca `[Contenido no transcrito: …]`.

| # | Tarea | Estado | Descripción de la decisión |
|---|---|---|---|
| 3.1 | **Versiones históricas de los formularios adjuntos a las DDU (≈ 1.570 págs.):** DDU 165, 266, 310, 446, 451, 458, 494, 514, 520, 521, 543, 545, 548. | Descartado | Decisión del dueño del proyecto (2026-12-02): conservar solo la versión **vigente** de cada formulario (`nodos/formularios/`). Se pierde la versión que cada DDU distribuyó, no la vigente. Constancia en `fuentes/NOTAS-ddu-alcance.md` y en cada nodo parcial. |
| 3.2 | **DDU-494 págs. 15–23** (formularios del Grupo 14, versión histórica). | Descartado | Mismo criterio que 3.1. La versión vigente (14.1–14.3) entra en 2.1. |
| 3.3 | **327 circulares derogadas** (listadas en `fuentes/indices/indice-circulares-ddu.md`). | Descartado | El proyecto se limita a circulares vigentes (decisión del dueño). Quedan como referencia en el índice y como enlaces rotos (ver 2.5). |
| 3.4 | **DDU-525 págs. 13–20:** modelos de resolución DOM y formatos adjuntos (8 págs.). | En decisión | El plan original lo marcó como dudoso (son plantillas orientativas). Falta decidir si se transcriben. |
| 3.5 | **Otras circulares parciales:** DDU-227, 493, 518, 539. | En decisión | Revisar si el alcance parcial sigue justificado. |
| 3.6 | **Planes reguladores y normas técnicas NCh.** | Descartado | Fuera del alcance del proyecto desde el inicio (README). |

## Prioridad 4 — Operación y respaldo

| # | Tarea | Estado | Descripción de la decisión |
|---|---|---|---|
| 4.1 | **Respaldo de los 183 PDF nuevos (185 MB) y de `_trabajo/`** (archivos de trabajo, partes de circulares largas): no están en GitHub. Hoy están en `~/Downloads/normativas-arquitectura` (PDF) y en el sandbox. | En decisión | Decidir si se commitean los PDF (el repositorio pasaría de ~105 MB a ~290 MB) o se guardan aparte. |
| 4.2 | **Actualizar `herramientas/instrucciones-transcripcion-ddu-v2.md`:** marcado del subrayado (`<u>…</u>`), campo `deroga`, notas en rojo posteriores y que `python3 -I` no carga Pillow. | Pendiente | |
| 4.3 | **Sincronización del workspace** (`.context/normativas-arquitectura`) quedó detenida en 3 MB. | Descartado | No se depende de ella; el respaldo se hizo clonando el repositorio y bajando los PDF directo en el Mac. |
| 4.4 | **Imágenes de páginas** (`~/import/ddu-png`, 2,1 GB) y **PDF originales** (`~/import/ddu-pdf`, 507 MB). | Descartado | Solo existen en el sandbox; son regenerables desde las URL en `~/import/ddu-urls.txt`, así que no se respaldan. |
