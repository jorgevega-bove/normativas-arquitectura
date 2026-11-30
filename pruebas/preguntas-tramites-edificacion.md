# Prueba: trámites de obras sobre edificación existente y término de obras

Fecha: 30-11-2026. Ocho preguntas realistas de un arquitecto sobre obras menores, alteraciones, demoliciones, modificaciones, CIP, anteproyecto y recepción. Para cada una: respuesta que entrega el grafo, nodos usados y si hubo que salir del grafo. Misma leyenda que [piloto-tramite.md](piloto-tramite.md): **Sin vacío** (solo capa práctica), **Capa literal** (hubo que abrir un artículo), **Vacío** (fuera del grafo o sin respuesta cerrada).

---

## 1. Quiero ampliar en 40 m² una casa con recepción definitiva. ¿Pido permiso o presento declaración jurada? ¿Qué documentos, cuánto demora y cuánto cuesta?

**Respuesta del grafo.** Es una ampliación calificada como obra menor (hasta 100 m², sumando ampliaciones sucesivas, sobre una edificación con recepción) [[def-oguc-obra-menor]] [[def-oguc-ampliacion]]. Va por **permiso de obra menor** del art. 5.1.4 N° 1 A, formulario [[form-1-1.1]]. **No** puede ir por declaración jurada: la DJ de obra menor ([[form-1.1.2.1.1]]) solo procede para obras con subsidio D.S. 10/2015 o ampliaciones de equipamiento con revisor independiente [[oguc-5.1.4]]; la guía rápida del índice MINVU induce a error en esto. Documentos: solicitud firmada por propietario y arquitecto, declaración simple de dominio, fotocopia del CIP, declaración simple del arquitecto de cumplimiento normativo, croquis de emplazamiento a escala con distancias a deslindes y rasantes, plano 1:50 con planta, elevaciones y cuadro de superficies, especificaciones técnicas resumidas [[oguc-5.1.4]]; no se exige cálculo estructural si se declara que se ejecutará según el Cap. 6 del Título 5 [[oguc-5.1.7]]. Plazo: 15 días hábiles según la ley [[lguc-118]] (la OGUC dice 15 días, que serían corridos: discrepancia). Derechos: 1,5 % del presupuesto [[lguc-130]], menos 30 % con revisor independiente. Al terminar: recepción de obra menor con certificados de instalaciones e informe del arquitecto [[oguc-5.2.6]].

**Nodos usados:** [[tramite-permiso-obra-menor]], [[form-1-1.1]], [[form-1.1.2.1.1]], [[doc-declaracion-arquitecto-obra-menor]], [[doc-croquis-emplazamiento]], [[doc-planos-arquitectura]], [[doc-especificaciones-tecnicas]], [[tramite-recepcion-definitiva]].

**¿Fuera del grafo?** No. **Sin vacío**, salvo la discrepancia de plazo (días corridos vs hábiles) sin circular que la resuelva.

---

## 2. Un cliente quiere remodelar un local comercial (no protegido patrimonialmente), eliminando un muro soportante y cambiando la fachada. ¿Qué trámite hago?

**Respuesta del grafo.** Es una **alteración** (supresión que afecta un elemento de la estructura o de la fachada; incluye remodelación) [[def-oguc-alteracion]]. Desde el 25-04-2026, las alteraciones que no intervienen edificios en áreas de protección patrimonial ni inmuebles protegidos **deben** ejecutarse con **declaración jurada de inicio de obras**, no con permiso [[oguc-5.1.4]] [[oguc-1.6.3]]; la DOM no puede dar permiso en ese caso (DDU 542, p. 3, leída del PDF). Formulario [[form-2.1.2.1.3]], firmado por propietario, arquitecto y demás profesionales [[oguc-1.6.4]]; se acompañan los antecedentes del permiso de alteración: declaración de dominio, planos y especificaciones de las partes que cambian (diferenciando lo existente, lo nuevo y lo que se demuele), presupuesto informativo y, por afectar la estructura, memoria de cálculo y planos de estructura [[oguc-5.1.4]] [[oguc-1.6.5]], más propuesta de cálculo de derechos e IMIV si corresponde [[oguc-1.6.5]]. La DOM no revisa: gira en 3 días hábiles; pagado el 0,75 % (sin cuotas), archiva y emite comprobante, y desde ahí se puede construir [[oguc-1.6.6]] [[lguc-130]]. Plazo para ejecutar: 3 años [[oguc-1.6.7]]. Al terminar: DJ de término [[form-2.1.2.3.3]], sin derechos, que permite usar el local [[oguc-1.6.14]]. Si además cambia el destino, esa parte requiere autorización aparte (DDU 542, p. 6).

**Nodos usados:** [[tramite-permiso-alteracion-reparacion-reconstruccion]], [[tramite-declaracion-jurada-inicio-obras]], [[tramite-declaracion-jurada-termino-obras]], [[form-2.1.2.1.3]], [[form-2.1.2.3.3]], [[doc-presupuesto-obras]], [[doc-proyecto-calculo-estructural]].

**¿Fuera del grafo?** Sí, parcialmente: la obligatoriedad y la regla del cambio de destino se apoyan en la DDU 542, leída del PDF y aún no transcrita. **Vacío de capa literal (DDU).** Además, el formulario de permiso [[form-2-3.3]] es de 2020 y no advierte que hoy esta obra va por DJ.

---

## 3. Tengo que demoler una casa antigua. ¿Qué necesito? ¿Cambia si está en una zona de conservación histórica?

**Respuesta del grafo.** **Fuera de áreas o inmuebles protegidos:** declaración jurada de inicio de demolición, obligatoria [[oguc-5.1.4]], formulario [[form-5.1.2.1.1]] (grupo 5), con declaración de dominio, plano de emplazamiento indicando lo que se demuele y cuadro de superficies de lo que se conserva (firmado por profesional competente), informe de profesional si hay pareo y presupuesto [[oguc-5.1.4]]; si es demolición completa, certificado de desratización del Servicio de Salud antes de pagar [[oguc-5.1.4]]. Paga 0,75 % [[lguc-130]]; no requiere DJ de término (DDU 542, p. 13). **En zona o inmueble de conservación histórica:** permiso; antes de pedirlo, informe de un arquitecto que fundamente razones de seguridad o fuerza mayor; con él la DOM resuelve si procede y, si es favorable, se pide la autorización del CMN o de la SEREMI [[oguc-5.1.4]] [[lguc-60-bis]]; paga 0,5 % [[lguc-130]]; plazo de la DOM 25 días hábiles [[lguc-118]]. Si después se construirá algo distinto, es obra nueva y la demolición puede ir en el mismo permiso [[oguc-5.1.6]].

**Nodos usados:** [[tramite-permiso-demolicion]], [[tramite-declaracion-jurada-inicio-obras]], [[doc-certificado-desratizacion]], [[doc-informe-pareo-demolicion]], [[doc-informe-fundado-demolicion-ich]], [[doc-autorizacion-seremi-conservacion-historica]], [[tramite-intervencion-monumento-nacional]].

**¿Fuera del grafo?** Sí: el nodo del formulario 5.1.2.1.1 (grupo 5, a cargo de otro agente) no existía al cerrar esta prueba, y la regla de no presentar DJ de término sale de la DDU 542 leída del PDF. **Vacío.** Además, el grafo deja planteada una tensión sin resolver: la vía obligatoria (DJ, 0,75 %) cuesta más que el permiso (0,5 %).

---

## 4. Tengo un edificio en obra con permiso de 2025. Entretanto cambió el plan regulador y quiero agregar 300 m² (el permiso es de 8.000 m²). ¿Puedo, con qué normas y cuánto pago?

**Respuesta del grafo.** Es una **modificación de proyecto** (entre el permiso y la recepción) [[def-oguc-modificacion-de-proyecto]] [[oguc-5.1.17]]. Como cambiaron las normas, hay dos opciones [[oguc-5.1.18]]: acogerse a las nuevas normas, o modificar con las del permiso siempre que el aumento no supere **5 %** de la superficie edificada y no incorpore destinos no admitidos hoy. 300 m² son 3,75 % de 8.000 m², así que cabe con las normas antiguas, pero el 5 % es un tope para el conjunto de modificaciones posteriores al cambio normativo y se calcula sobre la superficie resultante de las modificaciones aprobadas antes de ese cambio (DDU 531, p. 1-3, leída del PDF). Antecedentes del art. 5.1.17: solicitud, lista de documentos que se agregan, reemplazan o eliminan, **CIP (por haber ampliación de superficie)**, lista de modificaciones por plano, planos con los cambios, cuadro de superficies, especificaciones, presupuesto de obras complementarias, fotocopia del permiso, informes de revisores si corresponde y certificado del IMIV para el proyecto modificado [[oguc-5.1.17]]. Derechos: 0,75 % proporcional a la superficie que modificó su estructura, y 1,5 % por los m² aumentados [[oguc-5.1.14]] [[lguc-130]].

**Nodos usados:** [[tramite-modificacion-proyecto]], [[doc-lista-modificaciones-proyecto]], [[doc-permiso-edificacion]], [[form-2-5.1]].

**¿Fuera del grafo?** Sí: el cálculo del 5 % con modificaciones previas proviene de la DDU 531 (PDF, no transcrita). El plazo de la DOM para pronunciarse sobre una modificación no está fijado expresamente (se aplica por analogía el art. 118). **Vacío.**

---

## 5. Me aprobaron un anteproyecto de 6.000 m² hace 8 meses. ¿Sigue vigente? ¿Desde cuándo se cuenta?

**Respuesta del grafo.** La vigencia es de **180 días**, o 1 año si la edificación supera 10.000 m² o el permiso requiere pronunciamiento de otra repartición pública [[oguc-1.4.11]]. Se cuenta **desde la fecha en que la DOM otorgó la aprobación**, que no puede darse antes de pagar la consignación fijada (hasta 10 % del derecho del permiso) (DDU 166, p. 1-2, leída del PDF); dentro de ese plazo basta con **ingresar** la solicitud de permiso (DDU 112, p. 1, leída del PDF). A los 8 meses (unos 240 días), un anteproyecto de 6.000 m² sin pronunciamiento de otro servicio está vencido: hay que pedir el permiso con el CIP y las normas vigentes [[oguc-5.1.6]]. Mientras está vigente, el permiso se rige por las normas del anteproyecto si mantiene destinos y volumetría, con hasta 20 % más de constructibilidad si el plan vigente lo permite [[oguc-1.4.7]].

**Nodos usados:** [[tramite-anteproyecto-edificacion-obra-nueva]], [[doc-resolucion-anteproyecto]], [[tramite-certificado-informaciones-previas]].

**¿Fuera del grafo?** Sí, se leyeron las DDU 166 (escaneada, leída como imagen) y 112. Resuelve el vacío detectado en el piloto (pregunta 4). Queda abierta una diferencia: la DDU 112 (2002) dice que el anteproyecto congela solo las normas del plan, mientras la ley vigente incluye también las de la OGUC consideradas en él [[lguc-116]]. **Vacío menor (DDU no transcritas).**

---

## 6. Terminamos un edificio de oficinas de 3.000 m² con carga de ocupación de 250 personas. ¿Qué presento para la recepción definitiva y cuánto demora?

**Respuesta del grafo.** Solicitud firmada por propietario y arquitecto ([[form-2-7.1]]) [[lguc-144]], con: informe del arquitecto de que se ejecutó conforme al permiso y sus modificaciones; informe del **revisor independiente** (obligatorio por ser edificio de uso público: equipamiento —oficinas son clase servicios— con carga > 100 personas) [[oguc-5.2.5]] [[def-oguc-edificio-de-uso-publico]]; informe del **ITO** (obligatorio en edificios de uso público) [[lguc-143]]; **plan de emergencia** ingresado a Bomberos (carga ≥ 100) [[lguc-144]]; y el legajo del art. 5.2.6: informe de gestión y control de calidad, certificados de agua potable y alcantarillado, eléctricos y de gas, ascensores, calefacción, ensayes de hormigón y acondicionamiento térmico, RPI si corresponde, mitigaciones IMIV y aportes, declaración de cambios [[oguc-5.2.6]]; Libro de Obras [[oguc-5.1.8]]; derechos del permiso pagados [[lguc-128]]. Plazo: 15 días hábiles con informe favorable del revisor (25 sin él) [[lguc-144]] [[lguc-118]]. Observaciones: 60 días para subsanar [[lguc-144]]. Costo: 1 cuota CORVI [[lguc-130]]. Después, entregar a Bomberos el plano del edificio [[oguc-5.2.10]].

**Nodos usados:** [[tramite-recepcion-definitiva]], [[doc-informe-arquitecto-recepcion]], [[doc-informe-revisor-independiente]], [[doc-informe-ito]], [[doc-plan-emergencia]], [[doc-certificados-instalaciones]], [[doc-informe-gestion-control-calidad]], [[doc-ensayes-hormigon-acondicionamiento-termico]], [[actor-inspector-tecnico-obra]].

**¿Fuera del grafo?** **Capa literal:** para saber que las oficinas son equipamiento (y por tanto edificio de uso público) hubo que abrir [[oguc-2.1.33]]. Además, la DOM revisa según la ley "únicamente las normas urbanísticas" [[lguc-144]], pero la OGUC dice que verifica la concordancia con el permiso salvo informe de revisor [[oguc-5.2.5]] (discrepancia ley/OGUC, prima la ley).

---

## 7. El condominio tiene tres torres; la primera ya está terminada. ¿Podemos entregar esos departamentos antes de terminar las otras?

**Respuesta del grafo.** Sí, mediante **recepción definitiva parcial** de la parte que pueda habilitarse independientemente [[lguc-144]] [[oguc-5.1.23]]: el arquitecto presenta una carta a la DOM; se adjuntan planos de las partes terminadas, cuadro de superficies de cada una y acreditación de la cuota proporcional de estacionamientos, cesiones y demás exigencias; y los certificados parciales de servicios [[oguc-5.1.23]]. Si una parte es independiente lo pondera fundadamente la DOM (DDU 317, p. 2, leída del PDF). Al final debe haber una recepción del total, que deja constancia de las parciales [[lguc-144]] [[oguc-5.2.5]]. No se puede habitar sin recepción [[lguc-145]]; la OGUC permite que la DOM autorice habitar parte de un conjunto habitacional antes de la recepción [[oguc-5.2.7]], pero eso choca con la ley (discrepancia; prima el art. 145). Si los derechos se pagan en cuotas, los de cada parte deben estar pagados antes de recibirla [[oguc-5.1.14]].

**Nodos usados:** [[tramite-recepcion-definitiva]] (Casos especiales), [[doc-cuadro-superficies]], [[doc-certificados-instalaciones]].

**¿Fuera del grafo?** Parcialmente: criterio de la DDU 317 (PDF). Las reglas de copropiedad para la venta de las unidades (certificado de copropiedad) están en el trámite del otro agente ([[tramite-copropiedad-inmobiliaria]]). **Capa literal / DDU.**

---

## 8. Pedí el CIP hace 10 días y la DOM no lo entrega. ¿Qué plazo tiene y qué puedo hacer? ¿Cuánto cuesta?

**Respuesta del grafo.** La DOM tiene **7 días** (15 si no tiene información catastral del predio) [[oguc-1.4.4]]; como la norma no dice "hábiles", son corridos [[oguc-1.1.1]]. El CIP lo puede pedir cualquier interesado, con el formulario [[form-5.1]] y croquis de ubicación [[oguc-1.4.4]]; el predio debe estar inscrito en el Conservador o en condiciones de enajenarse. Si el CIP emitido no se ajusta a derecho, se puede pedir pronunciamiento a la SEREMI [[oguc-1.4.4]]. Costo: el art. 130 no nombra el CIP; el formato oficial lo cobra por el n° 9 (1 cuota CORVI, "certificados de número, línea, recepción … etc.") [[lguc-130]] [[form-5.2]].

**Nodos usados:** [[tramite-certificado-informaciones-previas]], [[doc-certificado-informaciones-previas]], [[form-5.1]], [[form-5.2]], [[doc-croquis-ubicacion]].

**¿Fuera del grafo?** **Vacío normativo:** ni la LGUC ni la OGUC regulan qué ocurre si la DOM no emite el CIP en plazo (no hay silencio administrativo específico; el art. 118 es para permisos). La respuesta práctica (reclamo por la vía general de la Ley 19.880 o del art. 12 LGUC) no está respaldada por un nodo que trate el caso.

---

## Resumen de la prueba

| # | Pregunta | Resultado |
|---|---|---|
| 1 | Ampliación de 40 m² | Responde; discrepancia de plazo (corridos vs hábiles) |
| 2 | Alteración de local | Responde; DJ obligatoria apoyada en DDU 542 (PDF) |
| 3 | Demolición, con y sin ICH | Responde; formulario 5.1.2.1.1 sin nodo; tensión 0,75 % vs 0,5 % |
| 4 | Modificación con cambio de PRC | Responde; cálculo del 5 % en DDU 531 (PDF); sin plazo propio |
| 5 | Vigencia de anteproyecto | Responde (resuelve vacío del piloto) con DDU 166 y 112 (PDF) |
| 6 | Recepción de oficinas | Responde; hubo que abrir oguc-2.1.33; discrepancia 144 vs 5.2.5 |
| 7 | Recepción parcial | Responde; discrepancia 145 vs 5.2.7 |
| 8 | CIP atrasado | Plazo y costo sí; sin regla para el incumplimiento (vacío normativo) |
