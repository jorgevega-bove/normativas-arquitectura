# Evaluación del grafo — ronda 1

Fecha: 2026-11-30. Banco: `_trabajo/eval/preguntas.md` (25 preguntas). Respuestas: `_trabajo/eval-r1/respuestas-P01-P09.md`, `respuestas-P10-P17.md`, `respuestas-P18-P25.md`, escritas por agentes que solo podían usar el grafo.

**Escala:** 4 = correcta y completa con los fundamentos obligatorios; 3 = correcta con omisiones menores; 2 = parcialmente correcta u omite un fundamento clave; 1 = mayormente incorrecta; 0 = error grave del banco.

**Causas:** (a) el grafo no tiene la información; (b) la tiene pero cuesta encontrarla; (c) el grafo tiene información errónea o desactualizada; (d) error u omisión del agente pese a tener los nodos; (e) el banco está equivocado o desactualizado.

## Resumen

| P | Tema | Puntaje | Causa de la pérdida |
|---|---|---|---|
| P01 | Copropiedad: acoger un edificio | 4 | — |
| P02 | Recepción definitiva de una vivienda | 4 | — |
| P03 | Ley del Mono | 4 | — |
| P04 | Ampliación como obra menor | 3 | (d) no cita `oguc-1.6.3`; (e) el banco no recoge todos los casos de declaración jurada que agregó el D.S. 10 |
| P05 | Obra en zona típica | 4 | — |
| P06 | Anteproyecto | 4 | — |
| P07 | Acta de observaciones | 4 | (e) el banco debería aceptar `lguc-190` como equivalente de `oguc-1.1.1` |
| P08 | Reclamar contra el permiso del vecino | 4 | — |
| P09 | Distanciamiento de una casa aislada | 4 | (e) el banco está equivocado: según la definición literal, la ventana alta no es vano |
| P10 | Adosamiento en un terreno en L | 3 | (a) falta la DDU 414 y su enlace queda colgado |
| P11 | Escalera de un local comercial | 4 | — |
| P12 | Rampa de una clínica | 4 | — |
| P13 | Estacionamientos para personas con discapacidad | 4 | — |
| P14 | Antejardín | 4 | — |
| P15 | Dormitorio en mansarda | 4 | — |
| P16 | Aporte al espacio público | 4 | — |
| P17 | Definición de "distanciamiento" | 4 | (b) solo se llega a la DDU 497 por grep |
| P18 | Definición de "piso subterráneo" | 4 | — |
| P19 | Definición de "edificio de uso público" | 4 | — |
| P20 | Art. 145 LGUC | 4 | — |
| P21 | Pérgola autosoportante | 2 | (a) falta la DDU 546 |
| P22 | Segunda modificación tras un cambio del PRC | 3 | (a) falta la DDU 531; la regla solo aparece en la capa práctica |
| P23 | Prórroga de un permiso sin obras iniciadas | 3 | (a) falta la DDU 533 |
| P24 | Silencio de la DOM (trampa) | 4 | — |
| P25 | Altura y constructibilidad en Z-4 (trampa) | 3 | (d) no cita `lguc-116`, el pronunciamiento de la SEREMI sobre el CIP ni la rasante de 70° |

**Total: 93 / 100** (promedio 3,72).

| Categoría | Preguntas | Puntos | Promedio |
|---|---|---|---|
| Trámites | P01–P08 | 31 / 32 | 3,88 |
| Normas aplicadas a un caso | P09–P16 | 31 / 32 | 3,88 |
| Texto literal | P17–P20 | 16 / 16 | 4,00 |
| Dependen de una DDU | P21–P23 | 8 / 12 | 2,67 |
| Trampa | P24–P25 | 7 / 8 | 3,50 |

No hubo ningún error grave. Las respuestas que dependen de una DDU son la única debilidad sistemática. Las tres circulares clave (546, 531 y 533) no están transcritas, aunque sus PDF están en `~/import/ddu-pdf/`. Cuando el grafo tiene el texto literal, las respuestas son correctas, citan con id y marcan las discrepancias LGUC–OGUC.

---

## Detalle por pregunta

### P01 — Copropiedad (4)
- **Fundamentos citados:** `ley-21442-48`, `-9`, `-49`, `-53`, `ds-7-2025-41`, más el complementario `-40`. **Faltantes:** ninguno.
- La respuesta da los 30 días corridos, la inscripción previa en Hipotecas y Gravámenes, la enajenación solo después de la recepción y el plan de emergencia. Advierte que la Ley 19.537 está derogada.
- **Observaciones del agente que conviene atender:** el `form-5.6` todavía cita la Ley 19.537, y no está claro qué derecho municipal del art. 130 corresponde al certificado.

### P02 — Recepción definitiva (4)
- **Citados:** `lguc-144`, `oguc-5.2.6`, `oguc-5.2.5`, `lguc-118`, `lguc-145`. **Faltantes:** ninguno.
- Da 25 días hábiles (15 con revisor independiente), los 60 días para subsanar, la prohibición de habitar y que el plan de emergencia no se exige. Marca la discrepancia de `oguc-5.2.5` con `lguc-144`.
- **Observación del agente:** `oguc-5.2.5` remite al "116 Bis A)" de la LGUC, que hoy regula al revisor de cálculo estructural. Es una remisión desfasada que no está marcada; ver correcciones.

### P03 — Ley del Mono (4)
- **Citados:** `ley-20898-1`, `ley-20898-2`, más `ley-20898-17`. **Faltante:** el complementario `ley-20898-3`; no menciona la vía alternativa de 140 m² y 2.000 UF.
- Da el plazo al 31-12-2027, los requisitos, los antecedentes, los 90 días hábiles y las rebajas de 75 %, 50 % y 100 %.
- **Vacío:** la fecha de publicación de la ley (04-02-2016) no está en el literal; el agente la tomó de la DDU 521 por lectura directa de PDF. La Ley 21.725, que fijó el plazo, no tiene nodo. La DDU 521 no está transcrita.
- **Corrección:** agregar `fecha_publicacion: 2016-02-04` en la cabecera de los nodos `ley-20898-*`. Crear un nodo o una marca de modificación para la Ley 21.725. Transcribir la DDU 521, que tiene 11 enlaces entrantes colgados.

### P04 — Ampliación como obra menor (3)
- **Citados:** `def-oguc-obra-menor`, `oguc-5.1.4`, `lguc-118`, `def-oguc-ampliacion`. **Faltante:** `oguc-1.6.3` (lo aborda indirectamente a través de `tramite-declaracion-jurada-inicio-obras`).
- La respuesta es correcta: 85 m² acumulados, permiso de obra menor, 15 días hábiles por ley y no corresponde declaración jurada. Agrega bien, con el texto vigente del D.S. 10, que la ampliación de vivienda social del N° 2 A va por declaración jurada.
- **Causa:** (d). El `tramite-permiso-obra-menor` cita `oguc-1.6.3` en su fundamento y el agente no lo abrió.
- **Banco:** ver errores del banco; su lista de casos de declaración jurada está incompleta.

### P05 — Zona típica (4)
- **Citados:** `ley-17288-30`, `oguc-5.1.4` (N° 3), `oguc-1.4.4`, más `ds-223-2016-*`, `lguc-60-bis` y `oguc-1.6.3`. **Faltantes:** ninguno.
- Distingue correctamente la zona típica (CMN) de la conservación histórica del PRC (SEREMI, `lguc-60-bis`).

### P06 — Anteproyecto (4)
- **Citados:** `lguc-116`, `oguc-1.4.11`, `oguc-1.4.10`, más `oguc-1.4.7`, `lguc-117` y `lguc-126`. **Faltante menor:** omite el caso del loteo de más de 5 ha, que no aplica a un edificio.
- Da 180 días para 6.000 m², congela las normas del IPT y de la OGUC, y señala que las postergaciones del art. 117 no afectan al anteproyecto. Marca la discrepancia de la DDU 112, citada por lectura de PDF.

### P07 — Acta de observaciones (4)
- **Citados:** `lguc-116`, `oguc-1.4.9`, `oguc-1.4.10`, `lguc-118-bis`; para los días corridos cita `lguc-190` en vez de `oguc-1.1.1`. **Faltantes:** ninguno sustantivo.
- Da 60 días corridos, rechazo obligatorio, acto único con la totalidad de las observaciones, el informe del revisor y el reclamo ante la SEREMI.
- **Vacío:** la DDU-esp. 98/07 y la DDU-esp. 28/08 (actas de observaciones) solo tienen la materia del índice.

### P08 — Reclamo contra el permiso del vecino (4)
- **Citados:** `lguc-12`, `lguc-118-bis`, `lguc-116-bis-c`, `lguc-118-ter`, `lguc-118-quater`. **Faltantes:** ninguno.
- **Hallazgo del agente (causa c):** `oguc-1.4.20` regula el antiguo procedimiento optativo de publicidad (carta a vecinos, letrero de 6 m², Diario Oficial). No calza con el texto vigente de `lguc-116-bis-c`, que establece la publicación mensual obligatoria en el sitio web. Lo verifiqué en `fuentes/lguc`. El grafo no marca la discrepancia.

### P09 — Distanciamiento de una casa aislada (4)
- **Citados:** `oguc-2.6.3`, `def-oguc-distanciamiento`, `def-oguc-fachada-con-vano`. **Faltantes:** ninguno.
- Responde de forma condicional. Si el borde inferior de la ventana queda a más de 1,8 m sobre el piso interior, la fachada es "sin vano" y van 2,5 m. Si no, es con vano y van 3,0 m. Sin ventana, 2,5 m. Verifica la rasante de 70° (≈ 6,87 m a 2,5 m del deslinde).
- **Causa (e):** el banco sostiene que la ventana alta "sigue siendo vano" y lo trata como error grave. Pero la definición literal de "fachada con vano" (art. 1.1.2, verificada en `fuentes/oguc/OGUC-02…`, línea 595) dice "salvo que los vanos se ubiquen a una altura superior a 1,8 m con respecto al nivel interior del piso que sirven". La respuesta del agente es la correcta.
- **Problema de navegación (b/c):** el agente creyó que `ddu-497` no tenía contenido. Su `resumen` y sus `palabras_clave` están vacíos, y `tema-distanciamientos-adosamiento` la lista como "No transcrita", aunque está transcrita.

### P10 — Adosamiento en un terreno en L (3)
- **Citado:** `oguc-2.6.2`. **Faltantes:** `ddu-414` (no existe el nodo) y el complementario `ddu-352`; no menciona las instalaciones de más de 2 m sobre la parte adosada.
- La conclusión es correcta (30 m × 40 % = 12 m, así que 11 m cumple; 3,5 m de altura, 45°, F-60 hasta la cubierta, fuera del antejardín) y sale del literal "longitud total del deslinde común". El agente advierte que no pudo verificar la DDU.
- **Causa (a):** las DDU 414 y 352 no están transcritas, y el enlace `[[ddu-414]]` del tema apunta a un archivo inexistente.
- **Corrección:** transcribir las DDU 414 y 352 (los PDF existen). Enlazar ambas desde `oguc-2.6.2` (interpreta) y desde el tema.

### P11 — Escalera de un local comercial (4)
- **Citados:** `oguc-4.2.4`, `oguc-4.2.10`, `oguc-4.2.11`, más `oguc-4.2.6` y `def-oguc-edificio-de-uso-publico`. **Faltante menor:** no da el valor del arco de 1,80 m de altura libre; remite al 4.2.6.
- Da 3 m² por persona, 120 personas y 1 escalera de 1,30 m. Advierte con fundamento que, si el edificio es un centro comercial cerrado, el `oguc-4.10.4` exige dos salidas independientes sobre 100 personas. Lo verifiqué: el acápite "Centros comerciales cerrados" lo contiene. No es error; ver la nota al banco.

### P12 — Rampa de una clínica (4)
- **Citado:** `oguc-4.1.7` (N° 1, 2 y 4). Calcula 7,5 m al 8 % y ≈ 6,40 m con la fórmula (9,4 %). Incluye descansos de 1,50 m, pasamanos a 0,95 y 0,70 m prolongados 0,20 m, y superficie antideslizante. **Faltantes:** ninguno.
- **Vacío:** la DDU 402 (rampas) no está transcrita.

### P13 — Estacionamientos para personas con discapacidad (4)
- **Citado:** `oguc-2.4.2`, más `ley-20422-31`. Da 3 dentro de la dotación, al menos 1 entre los de visitas, 2,5 m más la franja de 1,10 m, pendiente de 2 % y el SIA. **Faltantes:** ninguno.

### P14 — Antejardín (4)
- **Citados:** `lguc-122`, `oguc-2.5.8`, `oguc-2.6.3` (subterráneos), `oguc-2.6.2`. **Faltantes:** ninguno.
- **Vacío:** las circulares sobre el inciso de subterráneos (DDU-esp. 01/2011, 12/2008 y 60/2007) no están transcritas, y el agente queda con duda sobre el alcance de la excepción.

### P15 — Mansarda (4)
- **Citados:** `oguc-4.1.1`, `oguc-4.1.2`, `def-oguc-mansarda`. Da 2,30 m con sus excepciones, ventana obligatoria, 1,5 m libres y prohíbe la ventana fija sellada. **Faltantes:** ninguno.

### P16 — Aporte al espacio público (4)
- **Citados:** `lguc-175`, `lguc-179`, `oguc-2.2.5-bis`, `-b`, `-c`, `-d`, `oguc-4.2.4`. **Faltante:** el complementario `ddu-447`, que no está transcrito.
- Calcula 100 personas, 1.200 m², 833 personas/ha, 4,583 % y ≈ $13,75 millones, pagaderos antes de la recepción definitiva.

### P17 — Definición de "distanciamiento" (4)
- **Citado:** `def-oguc-distanciamiento`, con el literal exacto. Agrega bien la DDU 497 (los balcones sí cuentan).
- **Causa (b):** el agente llegó a la DDU 497 solo por grep. `ddu-497` cita textualmente la definición de distanciamiento, pero su `relaciones.cita` no incluye `def-oguc-distanciamiento` (sí incluye `def-oguc-fachada-con-vano`). Por eso no aparece en el "Referenciado por" de la definición.

### P18 — Definición de "piso subterráneo" (4)
- **Citado:** `def-oguc-piso-subterraneo`, con el literal exacto; además, `def-oguc-primer-piso` y `ddu-esp-49-07`.
- **Vacío:** el tema enlaza `[[ddu-esp-20-07]]`, que no existe como nodo.

### P19 — Definición de "edificio de uso público" (4)
- **Citados:** `def-oguc-edificio-de-uso-publico`, `oguc-4.1.7`, `lguc-116-bis`. Distingue "superior a 100" y afirma que la accesibilidad se exige igual. **Faltantes:** ninguno.

### P20 — Art. 145 LGUC (4)
- **Citado:** `lguc-145`, con el literal de los cuatro incisos y la modificación de la Ley 21.718. Complementa con `oguc-2.1.26` (el 50 % de la superficie). **Faltantes:** ninguno.

### P21 — Pérgola autosoportante (2)
- **Citados:** `oguc-5.1.2`, `oguc-1.6.3`, `oguc-5.1.11`. **Faltante clave:** `ddu-546`.
- Acierta en que no requiere permiso ni declaración jurada si no tiene cimientos, y en que la exención no libera de las demás normas. Pero queda en duda sobre si el policarbonato cambia la calificación. Tampoco concluye que **no genera superficie edificada**: plantea que podría contar al 50 % "si se tratara como construcción", aunque sin afirmarlo. Por eso no incurre en el error grave. La confianza que declara es baja.
- **Causa (a):** la DDU 546 no está transcrita, no existe como nodo y no aparece en `indice-ids.tsv`. El tema solo da la materia según el índice.
- **Corrección:** transcribir la DDU 546 (y la 542, que complementa y tiene 14 enlaces colgados), con `interpreta: [oguc-5.1.2]` y cita de `oguc-5.1.11`. Agregar al resumen de `tema-cierros-obras-exteriores` y `tema-obras-menores-sin-permiso` la regla, con la etiqueta de la DDU 546: "anclajes sin fundaciones; cubierta liviana no la convierte en construcción; no suma superficie". Palabras clave: "pérgola de aluminio", "policarbonato", "anclada al radier", "pernos", "suma metros".

### P22 — Modificación tras un cambio del PRC (3)
- **Citados:** `oguc-5.1.18`, `oguc-5.1.17`, `oguc-anexo-ds-68-2026`. **Faltantes:** `ddu-531` y el complementario `ddu-328`.
- La conclusión es correcta: 5 % de 2.300 = 115 m². Distingue bien el 20 % del D.S. 68. Pero la base de cálculo descansa solo en `tramite-modificacion-proyecto`, marcada como "lectura directa de PDF: DDU 531", y la confianza que declara es media.
- **Causa (a).** **Corrección:** transcribir las DDU 531 y 328, y enlazarlas desde `oguc-5.1.18` (interpreta).

### P23 — Prórroga de un permiso sin obras (3)
- **Citados:** `oguc-1.4.17`, `oguc-transitorio-3` (D.S. 33 modificado por el D.S. 2), `lguc-120`. **Faltante:** `ddu-533`.
- Concluye bien: vence el 1-12-2029, la prórroga es automática y se suma al vencimiento original. Advierte la diferencia de 18 frente a 30 meses. El cómputo de sumar al vencimiento lo declara "lectura mía", porque no tiene la DDU.
- **Causa (a).** **Corrección:** transcribir la DDU 533, con `interpreta: [oguc-transitorio-3]` y una marca de discrepancia: la DDU dice 18 meses y el texto vigente, 30 meses tras el D.S. 2/2026. El tema de plazos ya lo advierte.

### P24 — Silencio de la DOM (4)
- **Citados:** `lguc-118`, `lguc-12`, `lguc-118-bis`, `oguc-1.4.13`. Advierte que `oguc-1.4.10` está desactualizado frente a la ley y que el art. 64 de la Ley 19.880 no aplica. **Faltantes:** ninguno.
- **Hallazgo del agente:** `lguc-118-bis` tiene dos párrafos casi duplicados, uno que remite al "inciso cuarto" y otro al "inciso tercero" del art. 118. Lo verifiqué: la duplicación viene del texto consolidado del MINVU (`fuentes/lguc`, líneas 4181 y 4200), no del script.

### P25 — Plan regulador de Ñuñoa (3)
- **Citados:** `oguc-1.4.4`, `tramite-certificado-informaciones-previas`, `oguc-2.1.23` y definiciones. No inventa valores y deriva al CIP. **Faltantes:** `lguc-116` (CIP), el pronunciamiento de la SEREMI si el CIP no se ajusta a derecho, y la rasante de 70° y los distanciamientos generales.
- **Causa (d):** el trámite del CIP sí cita `lguc-116` y la SEREMI; el agente no los recogió. Además afirma, sin abrir el nodo, que las clases C admiten hasta 4 pisos (`oguc-5.3.2`, "según el resumen del tema").

---

## Lista priorizada de correcciones al grafo

### 1. Contenido faltante
1. **Transcribir las DDU de las que dependen respuestas del banco** (los PDF están en `~/import/ddu-pdf/`), en este orden:
   1. **546** (P21);
   2. **533** (P23);
   3. **531** (P22);
   4. **414** (P10);
   5. luego 352, 447, 328, 521 y 525.
   Cada una debe llevar `interpreta` hacia su artículo, para que aparezca en el "Referenciado por".
2. **Transcribir las DDU más citadas sin nodo** (cantidad de enlaces colgados): 543 (25), 446 (20), 542 (14), 458 (13), 548 (12), 521 (11), 547 (8), 520 (7), 165 (7).
3. **Crear nodos esqueleto para las 330 DDU enlazadas sin nodo.** Llevarían `transcripcion: pendiente`, materia, fecha y vigencia tomadas de `fuentes/indices/indice-circulares-ddu.md`. Así los enlaces dejan de estar colgados y las DDU aparecen en `indice-ids.tsv`; hoy `grep ddu-546` no da nada y el agente no sabe si existe.
4. **Ley 21.725:** agregar un nodo o, al menos, una marca de modificación en `ley-20898-1` con la fecha. Agregar `fecha_publicacion` a la Ley 20.898.
5. **DDU-esp. 98/07 y 28/08** (acta de observaciones) y **DDU-esp. 20/07** (piso subterráneo, hoy enlace colgado).

### 2. Navegación
1. **Temas con DDU transcritas marcadas "No transcritas"** (11 temas). Esto llevó al agente de P09 a ignorar la DDU 497. Los casos:
   - `tema-rasantes`: 354, esp-16-08, esp-71-07, 497, 456 y 311;
   - `tema-distanciamientos-adosamiento`: 354, esp-03-14 y 497;
   - `tema-altura-edificacion`: 497 y 456;
   - `tema-cierros-obras-exteriores`: 456 y 266;
   - `tema-constructibilidad-ocupacion-densidad`: esp-13-09 y esp-49-07;
   - `tema-sistemas-agrupamiento`: esp-03-14;
   - `tema-plazos-silencio-administrativo`: 325;
   - `tema-copropiedad`: 032;
   - `tema-instalaciones-servicios-higienicos`: 075;
   - `tema-catastrofe-reconstruccion`: 532;
   - `tema-conjunto-armonico-fusion`: esp-95-07.

   Que `generar.py` calcule automáticamente la sección "Transcritas / No transcritas" según si existe el nodo.
2. **19 DDU transcritas sin `resumen` ni `palabras_clave`:** 032, 075, 156, 227, 266, 311, 325, 354, 456, 497, 518, 532, esp-01-07, esp-03-14, esp-13-09, esp-16-08, esp-49-07, esp-71-07 y esp-95-07. Agregarlas a `datos/resumenes.tsv`. Sin resumen no se encuentran por `indice-ids.tsv`.
3. **`ddu-497`:** agregar `def-oguc-distanciamiento` a `relaciones.cita`, porque la cita y la aplica. Con eso aparecerá en el "Referenciado por" de la definición (P17).
4. **`validar.py`:** reportar los enlaces `[[…]]` a nodos inexistentes (hoy hay 330, todos DDU) y las DDU transcritas sin resumen.
5. **`tramite-permiso-obra-menor`:** en la sección de declaración jurada, citar `[[oguc-1.6.3]]` en el texto, no solo en el `fundamento` de la cabecera (P04).

### 3. Errores de datos
1. **Discrepancia sin marcar entre `oguc-1.4.20` y `lguc-116-bis-c`:** el reglamento conserva el procedimiento optativo de publicidad (cartas, letrero de 6 m², Diario Oficial); la ley vigente exige la publicación mensual en la web, desde la cual los permisos se presumen conocidos. Agregar `discrepa_con`, que importa para el plazo de reclamo de terceros (P08).
2. **`oguc-5.2.5` remite al "art. 116 Bis A)"** para el informe del revisor independiente o del arquitecto. Hoy ese artículo regula al revisor de cálculo estructural. Marcar la remisión desfasada (P02).
3. **`lguc-118-bis` tiene dos párrafos casi duplicados** ("inciso cuarto" e "inciso tercero" del art. 118), heredados del consolidado MINVU. Agregar una nota de fuente desde el script, no a mano, para que no se lea como dos reglas distintas (P24).
4. **`form-5.6`** (copropiedad) cita la Ley 19.537 derogada. Verificar que su resumen lo advierta de forma explícita (P01).

### 4. CLAUDE.md
1. Agregar a la tabla de ids los transitorios y anexos de la OGUC: `oguc-transitorio-N` y `oguc-anexo-ds-<n>-<año>`, en `nodos/oguc/`. El agente de P23 los encontró solo por el tema.
2. En §1, indicar que antes de dar una DDU por "no transcrita" se compruebe `ls nodos/ddu/<id>.md`, porque los temas pueden estar desactualizados. Esta instrucción es temporal, hasta que se corrija el punto 2.1.
3. En §3.6, aclarar cómo usar `(lectura directa de PDF: DDU n)`: se puede usar para concluir, advirtiendo el respaldo más débil. Los agentes de P22 y P03 lo hicieron bien; conviene fijarlo como regla.
4. En §2, recordar que las **definiciones del art. 1.1.2 pueden contener excepciones** que cambian la aplicación de una tabla (p. ej. "fachada con vano" y los 1,8 m), y que deben leerse antes de aplicar el artículo operativo.

---

## Errores del banco

1. **P09 (error de fondo):** el banco dice que "una ventana alta en un muro vertical sigue siendo vano" y que la excepción de 1,8 m "solo aplica a vanos en techumbres y a la privacidad en adosamientos". Lo trata como error grave. Es incorrecto. La definición de "fachada con vano" del art. 1.1.2 excluye "los vanos [que] se ubiquen a una altura superior a 1,8 m con respecto al nivel interior del piso que sirven" (`fuentes/oguc/OGUC-02-titulo-1-…`, línea 595; nodo `def-oguc-fachada-con-vano`). **Corregir:** la respuesta debe ser condicional. Con el borde inferior a más de 1,8 m del piso del baño, la fachada es sin vano y van 2,5 m; si no, 3,0 m. Agregar `def-oguc-fachada-con-vano` como fundamento obligatorio y eliminar el error grave "considerar que la ventana alta no es vano".
2. **P04 (desactualizado por el D.S. 10/2026, vigente desde el 25-04-2026):** la lista de casos de declaración jurada omite varios que hoy se tramitan así:
   - la ampliación de vivienda social o progresiva del art. 5.1.4 N° 2 A;
   - las alteraciones, reparaciones y reconstrucciones del N° 3 fuera de áreas o inmuebles patrimoniales;
   - las demoliciones del N° 5.

   La conclusión de la pregunta no cambia: una ampliación de vivienda común va con permiso de obra menor. Pero el banco no debe penalizar a quien mencione esos casos.
3. **P07:** aceptar `lguc-190` (los plazos de la LGUC son de días corridos) como fundamento equivalente o preferente a `oguc-1.1.1`.
4. **P23:** reemplazar la descripción "OGUC-09, PDF p. 550" por el id `oguc-transitorio-3`, que ya existe.
5. **P11 (precisión):** si el edificio es un "centro comercial cerrado", el art. 4.10.4 exige dos salidas independientes cuando el área de atención de público supera las 100 personas, y eso choca con "una sola escalera". Acotar el enunciado ("edificio comercial que no es centro comercial") o aceptar la advertencia.
