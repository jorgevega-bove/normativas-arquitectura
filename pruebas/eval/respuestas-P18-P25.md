# Respuestas P18 a P25

## P18

**Respuesta**

Si el piso **emerge del terreno en menos del 50 % de la superficie total de sus paramentos exteriores**, es subterráneo, aunque tenga una fachada completamente a la vista. Si emerge en un 50 % o más, no es subterráneo y pasa a ser el "primer piso". El cálculo se hace con **la superficie de todos los paramentos exteriores**, no con una sola fachada.

Texto literal de la OGUC, art. 1.1.2 [[def-oguc-piso-subterraneo]]:

> "Piso subterráneo": planta o nivel de un edificio cuyos paramentos que la definen exteriormente se encuentran bajo la superficie del terreno circundante con el que están en contacto, correspondiente al suelo natural o al suelo resultante del proyecto, en caso que éste fuere más bajo que el suelo natural. Se considerará también como subterráneo aquél piso que emerge del terreno circundante en un porcentaje inferior al 50% de la superficie total de sus paramentos exteriores, aun cuando una o más de sus fachadas queden al descubierto parcial o totalmente.

Y la definición complementaria de "Primer piso" [[def-oguc-primer-piso]]:

> "Primer piso": planta o nivel de un edificio que está inmediatamente sobre el nivel del suelo natural o del suelo resultante del proyecto si fuere más bajo que el terreno natural o inmediatamente bajo éste si parte del piso está parcialmente enterrado en menos de un 50% de sus paramentos exteriores y no cumple las condiciones para ser considerado piso subterráneo.

**Aplicado a su caso:** sume la superficie de los cuatro (o más) paramentos exteriores del piso semienterrado y calcule qué porcentaje queda sobre el terreno circundante. El terreno de referencia es el suelo natural, o el suelo resultante del proyecto si este queda más bajo. Si lo que queda sobre el terreno es menos del 50 %, el piso es subterráneo. Si es el 50 % o más, es primer piso.

**Por qué importa:**
- Constructibilidad: la superficie en subterráneo no se cuenta, salvo la superficie útil de unidades con destino residencial [[oguc-5.1.12]].
- Adosamiento y ocupación: los subterráneos tienen reglas propias, como adosarse a deslindes si el PRC no regula y ocupar hasta el 70 % del predio en el primer subterráneo [[oguc-2.6.3]].
- Ocupación de suelo: en terrenos en pendiente, la DDU-Esp. 49/2007 indica que para el coeficiente de ocupación de suelo se consideran **todas** las plantas que cumplan la definición de primer piso, "independiente de la denominación que tenga cada nivel" [[ddu-esp-49-07]].

**Advertencias:** la DDU-Esp. 20/2007, que según el índice "analiza la definición de piso subterráneo", no está transcrita en el grafo y no pude verificar su contenido. El PRC puede tener normas propias sobre subterráneos; revise el CIP.

**Nodos consultados**: tema-subterraneos, def-oguc-piso-subterraneo, def-oguc-primer-piso, ddu-esp-49-07, oguc-5.1.12 (parcial), indice-ids.tsv.

**Ruta de búsqueda**: Entré por `ls nodos/definiciones` y grep "subterr" en indice-ids.tsv, luego al tema-subterraneos. Fueron 2 intentos.

**Vacíos del grafo**: [[ddu-esp-20-07]] (análisis de la definición de piso subterráneo) aparece en el tema, pero no existe como nodo ni en el índice: es un enlace colgante.

**Confianza**: alta. La respuesta es el texto literal de la definición vigente.

---

## P19

**Respuesta**

**No.** Con una carga de ocupación de 90 personas, el centro médico **no es "edificio de uso público"**, porque la definición exige una carga **superior a 100** personas.

Texto literal de la OGUC, art. 1.1.2 [[def-oguc-edificio-de-uso-publico]]:

> "Edificio de uso público": aquel con destino de equipamiento cuya carga de ocupación total, es superior a 100 personas.

Son dos requisitos y deben cumplirse juntos:
1. **Destino de equipamiento.** El centro médico lo cumple. Ojo: el art. 2.1.33 menciona expresamente los "centros médicos o dentales" en la clase **Servicios**, no en Salud. La clase Salud agrupa hospitales, clínicas, policlínicos, consultorios y postas [[oguc-2.1.33]]. Esto importa para el uso de suelo del PRC, pero en ambos casos es equipamiento.
2. **Carga de ocupación total mayor que 100.** Con 90 no se cumple.

**Consecuencias de no ser edificio de uso público:**
- El revisor independiente no es obligatorio. La LGUC lo exige "cuando se trate de edificios de uso público y demás casos que determine la Ordenanza General" [[lguc-116-bis]].
- El revisor de cálculo estructural no es obligatorio por esta causal [[oguc-5.1.25]] N° 1. Revise los otros numerales del 5.1.25, por ejemplo si el edificio tiene 3 o más pisos.
- Las modificaciones de proyecto no requieren informe de revisor independiente por esta causal [[oguc-1.4.16]].

**Lo que sí rige aunque no sea de uso público:**
- **Accesibilidad universal:** el art. 4.1.7 alcanza a "todo edificio de uso público y todo aquel que **sin importar su carga de ocupación, preste un servicio a la comunidad**" [[oguc-4.1.7]]. Un centro médico que atiende público presta un servicio a la comunidad y debe cumplir la ruta accesible y las demás exigencias del 4.1.7.

**Advertencias:**
- **Verifique bien el cálculo de la carga** con la tabla del [[oguc-4.2.4]] (Salud, consultorios y policlínicos: salas de espera 0,8 m²/persona, consultas 3,0 m²/persona). Con 90 personas está cerca del umbral, y cualquier ampliación o redistribución de salas de espera puede superar las 100.
- A partir de **100 personas** (igual o superior) se exige adjuntar el plan de emergencia ingresado a Bomberos con la recepción [[lguc-144]]. Con 90 tampoco aplica.

**Nodos consultados**: def-oguc-edificio-de-uso-publico, tema-carga-ocupacion, oguc-4.1.7, lguc-116-bis, oguc-4.2.4, oguc-2.1.33, oguc-1.4.16 (grep), oguc-5.1.25 (grep), def-oguc-carga-de-ocupacion, lguc-144.

**Ruta de búsqueda**: Entré por la definición directa en nodos/definiciones, luego al tema-carga-ocupacion para ver las consecuencias, y a los artículos de revisor y accesibilidad. Fueron 3 o 4 búsquedas.

**Vacíos del grafo**: ninguno relevante. Que un "centro médico" sea "servicio a la comunidad" para el 4.1.7 es una interpretación mía: el grafo no tiene una DDU que lo precise.

**Confianza**: alta. La definición literal es clara y el umbral numérico es inequívoco.

---

## P20

**Respuesta**

**Instalar su oficina de arquitectura en su casa no es cambio de destino, siempre que la casa siga siendo principalmente vivienda.** El art. 145 de la LGUC lo dice expresamente en su inciso tercero. Por regla del art. 2.1.26 de la OGUC, la actividad profesional no debe superar la mitad de la superficie edificada; si la supera, debe cumplir el uso de suelo del PRC.

Texto literal del art. 145 de la LGUC (vigente; incisos 1° y 2° reemplazados por la Ley 21.718, en vigor desde el 23.04.2026) [[lguc-145]]:

> **Artículo 145.-** Ninguna obra podrá ser habitada o destinada a uso alguno antes de su recepción definitiva, parcial o total, o del archivo de la declaración jurada a que se refiere el artículo 144 bis.
>
> Los inmuebles construidos o que se construyan para viviendas de conformidad con un permiso municipal u otra técnica que habilite su ejecución no podrán ser destinados a otros fines, a menos que la municipalidad respectiva autorice el cambio de destino y el propietario obtenga la aprobación de los planos y pague el valor de los permisos correspondientes, cuando procediere.
>
> No se considerará alteración del destino de un inmueble la instalación en él de pequeños comercios o industrias artesanales, o el ejercicio de una actividad profesional, si su principal destinación subsiste como habitacional.
>
> Sin perjuicio de las multas que se contemplan en el artículo 20, la infracción a lo dispuesto en el inciso primero de este artículo podrá sancionarse, además, con la inhabilidad de la obra, hasta que se obtenga su recepción, y el desalojo de los ocupantes, con el auxilio de la fuerza pública, que decretará el Alcalde, a petición del Director de Obras Municipales.

El reglamento lo complementa con el art. 2.1.26 de la OGUC [[oguc-2.1.26]]:

> Las viviendas podrán consultar el funcionamiento de pequeños comercios, industrias artesanales o el ejercicio de una actividad profesional, en tanto su principal destino subsista como habitacional.
> Con todo, cuando las actividades complementarias a la vivienda que trata este artículo sobrepasen la mitad de la superficie edificada de la misma, dichas actividades deberán cumplir con los usos de suelo establecidos en el respectivo Instrumento de Planificación Territorial.
> Los Planos Reguladores Comunales podrán establecer porcentajes distintos para tales actividades según las características de cada zona.

**En la práctica:**
- Si la oficina ocupa la mitad o menos de la superficie edificada y usted sigue viviendo ahí, no necesita autorización de cambio de destino.
- Si supera la mitad, o el PRC fija un porcentaje distinto en su zona, la actividad debe ser un uso admitido en la zona (revise el CIP). Si la casa deja de ser principalmente vivienda, corresponde la autorización de cambio de destino del [[oguc-5.1.4]] N° 4, con los planos y derechos que procedan [[lguc-145]].
- **Patente:** debe ser concordante con el uso de suelo y requiere informe previo favorable de la DOM [[lguc-58]].
- Si la habilitación implica obras interiores no estructurales, en vivienda no requieren permiso ni expediente posterior [[oguc-5.1.2]] N° 1. Esa exención no aplica si hay "cambio de destino o la modificación del destino o actividad".

**Advertencias:** el porcentaje del 50 % puede variar por PRC [[oguc-2.1.26]]. Es materia del plan regulador y está fuera del grafo. La DDU 338 (actividad profesional en viviendas) y la DDU-Esp. 84/2007 (cambios de destino de una vivienda, art. 145) se citan solo por su materia según índice: no están transcritas.

**Nodos consultados**: lguc-145, tema-cambio-destino-usos-suelo, oguc-2.1.26, ddu-126 (parcial), lguc-58, oguc-5.1.2, oguc-5.1.4 (grep).

**Ruta de búsqueda**: Abrí directamente lguc-145 y luego tema-cambio-destino-usos-suelo, de ahí al 2.1.26 y al 58. Fueron 2 o 3 búsquedas.

**Vacíos del grafo**: [[ddu-338]] y [[ddu-esp-84-07]] no están transcritas. No hay criterio literal sobre cómo medir que el destino "subsiste como habitacional" más allá del 50 % de superficie.

**Confianza**: alta. El texto literal del inciso tercero responde directamente la pregunta.

---

## P21

**Respuesta**

**Lo más probable es que no necesite permiso ni declaración jurada**, si la pérgola es un elemento exterior sobrepuesto **sin cimientos**. El art. 5.1.2 N° 2 exime de permiso los "Elementos exteriores sobrepuestos que no requieran cimientos" [[oguc-5.1.2]]. Una pérgola autosoportante de aluminio, anclada con pernos a un radier existente y sin fundaciones propias, calza en principio con ese supuesto. Hay una duda en el techo de policarbonato, que explico más abajo.

**Por qué no es declaración jurada:** el art. 1.6.3 limita la declaración jurada de inicio a tres casos [[oguc-1.6.3]]:
- las obras de los numerales 1, 2, 3 y 5 del 5.1.4, el inciso final del 5.1.6 y el 7.2.3;
- las edificaciones complementarias al **área verde** (sombreaderos, pérgolas…), es decir, en áreas verdes de uso público, no en un patio privado;
- las piscinas a 1,5 m o menos del deslinde.

Una pérgola en un patio particular no está en esa lista.

**Aunque esté exenta, debe cumplir las normas:** el inciso final del 5.1.2 dice que la exención "no exime al propietario del cumplimento de todas y cada una de las normas legales, reglamentarias o técnicas aplicables a estas obras" [[oguc-5.1.2]]. En particular, revise:
- distancia o adosamiento al deslinde, si queda cerca del vecino [[oguc-2.6.2]];
- que no quede en el antejardín salvo lo que permita el [[oguc-2.5.8]] y el PRC.

**¿Suma metros construidos?** El grafo no lo resuelve para una pérgola exenta. La regla general de superficie edificada del art. 5.1.11 [[oguc-5.1.11]] es:
- se cuenta el **50 %** de "la superficie construida, techada y lateralmente abierta, siempre que su profundidad no sea superior al frente abierto";
- **no** se contabilizan "las superficies abiertas cuya cubierta esté en volado por dos o más lados convergentes".

Una pérgola con techo continuo de policarbonato es una superficie techada y lateralmente abierta. Si se tratara como construcción, contaría al 50 %, salvo que la cubierta esté en volado por dos o más lados convergentes. Si se considera "elemento sobrepuesto" sin permiso, en la práctica no se declara en un cuadro de superficies. No encontré norma literal que zanje si una pérgola exenta del 5.1.2 N° 2 computa para constructibilidad u ocupación de suelo.

**Advertencias:**
- La circular específica sobre pérgolas es la **DDU 546** ("Art. 5.1.2 N° 2: pérgolas; complementa la DDU 542"). Según el grafo es la circular vigente, pero **solo se cita por su materia según índice: no está transcrita**, y es justamente la que podría aclarar si una cubierta impermeable (policarbonato) o el anclaje a radier cambian la calificación. El tema del grafo advierte: "una pérgola con fundaciones o una construcción cerrada requiere permiso" [[tema-cierros-obras-exteriores]] (texto generado, no oficial).
- Si después la cierran lateralmente, deja de ser un elemento sobrepuesto y pasa a ser ampliación con permiso. Contaría el 100 % [[oguc-5.1.11]].
- Recomendación práctica: consulte la DDU 546 o pida un pronunciamiento a la DOM antes de instalarla, sobre todo si la superficie es grande o queda cerca del deslinde.

**Nodos consultados**: tema-cierros-obras-exteriores, tema-obras-menores-sin-permiso (grep), tramite-permiso-obra-menor (grep), tramite-declaracion-jurada-inicio-obras (grep), oguc-5.1.2, oguc-1.6.3, oguc-5.1.11, tema-antejardin (grep), indice-ids.tsv.

**Ruta de búsqueda**: Entré por tema-cierros-obras-exteriores y luego hice grep "pérgola" sobre nodos/. Leí 5.1.2, 1.6.3 y 5.1.11. Fueron unas 4 búsquedas.

**Vacíos del grafo**: [[ddu-546]] (pérgolas) no está transcrita y no aparece en el índice. Tampoco están [[ddu-esp-82-07]] ni [[ddu-esp-50-07]]. No hay norma ni criterio que diga si un techo de policarbonato o el anclaje con pernos a radier mantienen la calificación de "elemento sobrepuesto sin cimientos", ni si una pérgola exenta suma superficie edificada.

**Confianza**: baja. La exención del 5.1.2 N° 2 es clara en abstracto, pero la calificación concreta (cubierta impermeable, superficie computable) depende de la DDU 546, que no está en el grafo.

---

## P22

**Respuesta**

**Puede aumentar hasta un 5 % sobre la superficie ya aprobada de 2.300 m², es decir, hasta 115 m², para un total de 2.415 m².** Ese 5 % es el tope para **todas** las modificaciones que tramite con las normas antiguas después del cambio del plan regulador. No puede incorporar destinos que la norma vigente al pedir la modificación no admita.

Fundamento, art. 5.1.18, inciso segundo, de la OGUC [[oguc-5.1.18]]:

> En el mismo período señalado en el inciso anterior, el propietario podrá modificar el proyecto en construcción en base a las mismas normas con que éste fue aprobado, siempre que la modificación no contemple un aumento de superficie edificada mayor al 5 % o nuevos destinos no admitidos por la normativa vigente al momento de solicitar la modificación.

Ese "período" es el que media "entre el otorgamiento del permiso y la recepción de una obra" (inciso primero).

**Por qué la base es 2.300 y no 2.000:**
- La modificación de 2025 (+300 m², 15 %) se aprobó **antes** del cambio normativo. No tenía tope de superficie: la regla del 5 % solo opera cuando cambió la norma.
- Según el trámite del grafo, el 5 % "es un máximo para el conjunto de modificaciones tramitadas después del cambio normativo, y se calcula sobre la superficie resultante de las modificaciones aprobadas antes de ese cambio" [[tramite-modificacion-proyecto]]. Esa afirmación está marcada como **(lectura directa de PDF: DDU 531, p. 1-3)**, con respaldo más débil, porque la DDU 531 no está transcrita como nodo.
- Por eso: 2.300 × 5 % = **115 m²**.

**Alternativa:** puede acogerse a las **nuevas** normas del PRC para la parte que modifica [[oguc-5.1.18]] inciso 1°. Como el PRC bajó la constructibilidad, en su caso no parece conveniente.

**Trámite:** modificación de proyecto del [[oguc-5.1.17]]. Incluye CIP por haber ampliación de superficie (N° 3), cuadro de superficies, planos con los cambios y demás antecedentes. Los derechos son 0,75 % proporcional a lo modificado y 1,5 % por la superficie aumentada [[tramite-modificacion-proyecto]].

**Advertencias:**
- **No confunda con el D.S. 68 (D.O. 02.10.2026):** su disposición transitoria permite acogerse a **ese decreto** (cambio de la OGUC, no del PRC) con un aumento de hasta 20 % "de la superficie edificada autorizada en el permiso original", dentro de 2 años [[oguc-anexo-ds-68-2026]]. Solo sirve si lo que le interesa son las disposiciones del D.S. 68. No le permite eludir la baja de constructibilidad del PRC. Además, el texto habla del "permiso original", con una base distinta a la del 5 %, y el grafo no trae interpretación sobre cómo se combina con modificaciones previas.
- Que el 5 % sea acumulativo y se calcule sobre 2.300 viene de la DDU 531 por lectura de PDF, no de texto literal transcrito. Si la DOM tomara como base el permiso original, el tope sería 100 m² (2.100 m²): **no** aplica eso, porque ya tiene 2.300 aprobados con normas antiguas, pero confírmelo con la DOM.

**Nodos consultados**: oguc-5.1.18, oguc-5.1.17, tramite-modificacion-proyecto, ddu-esp-95-07, oguc-anexo-ds-68-2026, tema-permisos-recepcion (grep), indice-ids.tsv.

**Ruta de búsqueda**: Abrí oguc-5.1.18 directamente, revisé su "Referenciado por" y fui a tramite-modificacion-proyecto (casos especiales) y al anexo D.S. 68. Fueron 3 o 4 búsquedas.

**Vacíos del grafo**: [[ddu-531]] y [[ddu-328]] no existen como nodos. La regla de base y acumulación del 5 % solo está en la capa práctica como "lectura directa de PDF". El grafo tampoco interpreta cómo se combina la base "permiso original" del D.S. 68 con modificaciones previas.

**Confianza**: media. El 5 % es texto literal; la base de cálculo (2.300) descansa en una lectura de PDF de una DDU no transcrita.

---

## P23

**Respuesta**

**El permiso sigue vigente y no tiene que pedir prórroga: la prórroga es automática.** Según el texto vigente, el permiso caduca el **1 de diciembre de 2029** si para entonces no ha iniciado las obras.

Fundamento:

1. **Regla general de caducidad, 3 años sin iniciar obras**, art. 1.4.17 de la OGUC [[oguc-1.4.17]]:
   > El permiso caducará automáticamente a los tres años de concedido si no se hubieren iniciado las obras correspondientes o si éstas hubieren permanecido paralizadas durante el mismo lapso.
   > Una obra se entenderá iniciada una vez realizados los trazados y comenzadas las excavaciones contempladas en los planos del proyecto.

   Plazo base: 1 de junio de 2024 + 3 años = **1 de junio de 2027**.

2. **Prórroga extraordinaria automática**, artículo transitorio agregado por el D.S. 33 (D.O. 30.09.2024), con la cifra reemplazada por el D.S. 02 (D.O. 16.03.2026) [[oguc-transitorio-3]]:
   > Se entenderán prorrogados por treinta meses adicionales, aquellos permisos de construcción que, encontrándose vigentes a la fecha de entrada en vigencia de esta norma, no han iniciado las obras correspondientes.

   Su permiso estaba vigente al 30.09.2024 y sin obras iniciadas, así que queda prorrogado por el solo ministerio de la norma ("se entenderán prorrogados"): 1 de junio de 2027 + 30 meses = **1 de diciembre de 2029**.

3. La LGUC remite a la OGUC la vigencia, caducidad y prórroga de los permisos [[lguc-120]].

**Advertencias:**
- **Discrepancia DDU vs texto vigente:** la DDU 533, que da criterios de cómputo de esta prórroga, habla de **18 meses**. El texto vigente del transitorio dice **30 meses** tras el D.S. 02 de 2026 [[tema-plazos-silencio-administrativo]]. Con 18 meses la fecha sería el 1 de diciembre de 2028. La DDU 533 no está transcrita, así que no pude verificar sus criterios: por ejemplo, desde cuándo se cuentan los meses adicionales, o si la nueva cifra del D.S. 02 se aplica a permisos ya prorrogados. Yo sumé los 30 meses al vencimiento de los 3 años; esa es una lectura mía.
- Para no depender de la prórroga, basta **iniciar las obras** (trazados y comienzo de excavaciones) antes del 1 de junio de 2027. Después, la caducidad solo opera si las obras quedan paralizadas 3 años [[oguc-1.4.17]].
- Si en el intertanto cambia el plan regulador, el permiso no se ve afectado mientras esté vigente. Las modificaciones posteriores sí quedan sujetas al art. 5.1.18.

**Nodos consultados**: tema-plazos-silencio-administrativo, tema-permisos-recepcion (grep), oguc-1.4.17, oguc-transitorio-3, lguc-120, tramite-permiso-edificacion-obra-nueva (grep).

**Ruta de búsqueda**: Hice grep "caduc/prórroga" en los temas de plazos y permisos, y de ahí pasé a oguc-1.4.17 y oguc-transitorio-3. Fueron 2 o 3 búsquedas.

**Vacíos del grafo**: [[ddu-533]] (criterios de cómputo de la prórroga) y [[ddu-350]] (caducidad) no están transcritas. No hay texto que diga desde cuándo corren los 30 meses ni cómo se aplica el cambio de 18 a 30 meses a permisos ya prorrogados.

**Confianza**: media. Las normas son literales y claras en lo esencial (vigente y sin prórroga que pedir); la fecha exacta depende de un criterio de cómputo que el grafo no tiene.

---

## P24

**Respuesta**

**No. En los permisos de edificación no hay silencio positivo: hay silencio negativo, y hay que pedirlo.** Además, el plazo que rige no es el de 30 días de la OGUC, sino el de **25 días hábiles** de la LGUC.

1. **Plazo**, art. 118 de la LGUC [[lguc-118]]:
   > La Dirección de Obras Municipales dispondrá del plazo de veinticinco días hábiles, contado desde la presentación de la solicitud y sus antecedentes, para pronunciarse sobre los permisos de construcción. Dicho plazo será de quince días hábiles si a la solicitud se acompaña informe favorable de un revisor independiente […]

   Sin revisor, son 25 días hábiles. Seis semanas son unos 30 días hábiles, así que el plazo probablemente ya venció; descuente los feriados. La OGUC [[oguc-1.4.10]] todavía dice "30 días", pero está desactualizada respecto de la ley, y **prima la LGUC** (discrepancia marcada en el grafo: [[lguc-118]] vs [[oguc-1.4.10]]).

2. **Efecto del vencimiento: silencio negativo, a petición suya** [[lguc-118]]:
   > Transcurridos los plazos establecidos en los incisos primero y segundo sin que la Dirección de Obras Municipales se pronuncie, el solicitante podrá hacer valer el silencio administrativo negativo. La solicitud se entenderá rechazada una vez realizada la presentación del solicitante ante la mencionada Dirección, en que manifiesta su voluntad de tenerla por rechazada.

   Mientras usted no haga esa presentación, la DOM sigue obligada a resolver ("no podrá omitir la resolución […] bajo pretexto de haber transcurrido el plazo"). Desde que la presenta, la DOM queda impedida de pronunciarse.

3. **Qué puede hacer:**
   - **Opción A:** esperar o insistir ante la DOM. La solicitud sigue viva.
   - **Opción B:** presentar el escrito para tener la solicitud por rechazada y, **dentro de 30 días** contados desde esa presentación, reclamar ante la **SEREMI MINVU** [[lguc-12]] [[lguc-118-bis]] letra a). Si la SEREMI verifica que el proyecto cumple, "ordenará a la Dirección de Obras Municipales concederlo sin más trámite, previo pago de los derechos municipales, reducidos en el 50%" [[lguc-118-bis]]. Si la DOM no entrega antecedentes, la SEREMI resuelve con los del reclamante [[oguc-1.4.13]].

**Advertencias:**
- El silencio positivo de la Ley 19.880 (art. 64) **no aplica**, porque la LGUC tiene regla especial de silencio negativo [[tema-plazos-silencio-administrativo]] (advertencia generada; la remisión se ve en [[ley-19880-64]]).
- Verifique que la DOM no le haya notificado un **acta de observaciones** o una resolución de inadmisibilidad. Si no declaró la inadmisibilidad dentro de 5 días hábiles, la solicitud se entiende acogida a trámite [[lguc-118]].
- En el texto del [[lguc-118-bis]] del grafo hay párrafos repetidos: uno alude al "inciso cuarto" y otro al "inciso tercero" del art. 118. El efecto (orden de conceder con 50 % de rebaja) es el mismo.

**Nodos consultados**: tema-plazos-silencio-administrativo, lguc-118, lguc-118-bis, lguc-12, oguc-1.4.10, oguc-1.4.13.

**Ruta de búsqueda**: Entré por tema-plazos-silencio-administrativo y seguí a lguc-118, 118 bis, 12, oguc-1.4.10 y 1.4.13. Fueron 2 búsquedas.

**Vacíos del grafo**: no abrí [[ley-19880-64]] (la conclusión viene de la advertencia del tema). Las DDU 525 y 284 sobre plazos no están transcritas. El grafo no tiene calendario de feriados para el cómputo exacto de días hábiles (eso es fuera del grafo).

**Confianza**: alta. El texto literal del art. 118 LGUC responde directamente, y el grafo marca la discrepancia con la OGUC.

---

## P25

**Respuesta**

**El grafo no contiene el Plan Regulador Comunal de Ñuñoa.** No puedo darle la altura máxima ni el coeficiente de constructibilidad de la zona Z-4, ni decirle si permite 5 pisos. Esos valores se obtienen en el **Certificado de Informaciones Previas (CIP)** del predio, que emite la DOM de Ñuñoa [[tramite-certificado-informaciones-previas]] [[oguc-1.4.4]], o directamente en la ordenanza local del PRC.

**Cómo pedir el CIP:** puede pedirlo cualquier interesado, con un croquis de ubicación. La DOM lo emite en 7 días (15 si no tiene catastro del predio). Informa, entre otras normas, usos de suelo, agrupamiento, constructibilidad, ocupación de suelo, alturas, rasantes, distanciamientos, antejardín y densidad. Mantiene su validez mientras no cambien las normas que afectan al predio [[oguc-1.4.4]].

**Reglas generales de la OGUC para leer lo que diga el PRC:**
- **Altura:** se expresa siempre en metros. Si el PRC la fijó solo en pisos, "ésta se determinará multiplicando 3,50 m por el número de pisos" [[oguc-2.1.23]]. 5 pisos serían 17,5 m si el plan fija pisos sin metros.
- **Altura de edificación:** "la distancia vertical, expresada en metros, entre el suelo natural y un plano paralelo superior al mismo" [[def-oguc-altura-de-edificacion]].
- **Coeficiente de constructibilidad:** "número que multiplicado por la superficie total del predio, descontadas de esta última las áreas declaradas de utilidad pública, fija el máximo de metros cuadrados posibles de construir sobre el terreno" [[def-oguc-coeficiente-de-constructibilidad]]. Con 600 m², el máximo edificable sobre terreno es 600 × coeficiente, menos las áreas afectas a utilidad pública. Los subterráneos no se cuentan, salvo la superficie útil de unidades residenciales [[oguc-5.1.12]].
- **Que 5 pisos quepan** no depende solo de la altura. También mandan la constructibilidad, la ocupación de suelo, la densidad, las rasantes y los distanciamientos [[tema-rasantes]] [[tema-distanciamientos-adosamiento]], además de la materialidad: las clases C admiten hasta 4 pisos y las D, G, H, I hasta 2 [[oguc-5.3.2]], según el resumen del tema de altura.
- **Incrementos posibles:** fusión de predios (+30 % de constructibilidad, art. 63 LGUC) o conjunto armónico, si se cumplen sus condiciones [[tema-conjunto-armonico-fusion]]. Con 600 m², las condiciones de dimensión del conjunto armónico probablemente no se cumplen; habría que revisarlo.

**Advertencias:** no use valores "de memoria" del PRC de Ñuñoa: el plan ha tenido modificaciones y la DOM puede haber dictado postergaciones de permisos. Pida el CIP vigente antes de proyectar.

**Nodos consultados**: tema-altura-edificacion, tramite-certificado-informaciones-previas (grep), oguc-1.4.4, oguc-2.1.23, def-oguc-altura-de-edificacion, def-oguc-coeficiente-de-constructibilidad, oguc-2.6.1 (agrupamiento), grep "Ñuñoa" sobre nodos/.

**Ruta de búsqueda**: Hice grep "ñuñoa" en nodos/ (sin resultados), luego seguí el protocolo de CLAUDE.md §3.4 hacia tema-altura-edificacion, el trámite CIP y las definiciones. Fueron 3 búsquedas.

**Vacíos del grafo**: el grafo no contiene el PRC de Ñuñoa ni la zona Z-4, por diseño: los planes reguladores están fuera del grafo. No abrí oguc-5.3.2 ni las condiciones de conjunto armónico (2.6.4 y siguientes); los cito según el resumen del tema.

**Confianza**: alta en que el dato no está en el grafo y en la regla general; no hay respuesta numérica posible.
