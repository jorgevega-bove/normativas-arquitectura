# Prueba del piloto de la capa práctica: permiso de edificación de obra nueva

Fecha: 30-11-2026. Seis preguntas realistas de un arquitecto. Para cada una se indica la respuesta que entrega el grafo, los nodos usados y si hubo que leer algo fuera del grafo (vacío) o fuera de la capa práctica (capa literal).

Leyenda del diagnóstico:
- **Sin vacío**: se responde solo con nodos prácticos.
- **Capa literal**: la capa práctica remite a un artículo y hay que abrirlo (aceptable, pero indica que el nodo práctico podría resumirlo).
- **Vacío**: hubo que leer algo que no está en el grafo, o la respuesta queda abierta.

---

## 1. ¿Qué plazo tiene la DOM para pronunciarse si tengo revisor independiente?

**Respuesta del grafo.** 15 días hábiles contados desde la presentación de la solicitud y sus antecedentes, si se acompaña informe favorable de un revisor independiente inscrito (sin revisor son 25 días hábiles). Si la carga de ocupación es de 1.000 personas o más, son 30 días hábiles con revisor (50 sin él) [[lguc-118]]. Antes corre un examen de admisibilidad de 5 días hábiles; si la DOM no declara inadmisible, la solicitud se entiende acogida a trámite [[lguc-118]]. Con revisor, la DOM no puede rechazar el ingreso [[oguc-1.4.2]]. El mismo plazo rige para revisar las observaciones subsanadas [[oguc-1.4.10]]. Advertencia: el art. 1.4.10 de la OGUC aún dice 30/15 días, sin actualizar a la Ley 21.826.

**Nodos usados:** [[tramite-permiso-edificacion-obra-nueva]] (Plazos), [[actor-revisor-independiente]], [[doc-informe-revisor-independiente]].

**¿Fuera del grafo?** No. Pero la discrepancia LGUC/OGUC queda resuelta solo por jerarquía normativa (práctica, sin norma); no hay circular sobre la Ley 21.826 en el índice. **Vacío menor.**

---

## 2. ¿Qué documentos necesito si la obra nueva es una vivienda de 140 m²?

**Respuesta del grafo.** Supuesto: una sola vivienda, urbana, sin ascensor, no acogida al art. 2.6.11, en predio sin exigencia de estudio de subsuelo.
1. Solicitud en formulario [[form-2-3.1]], firmada por propietario y arquitecto, con lista numerada de documentos y declaración de dominio [[doc-declaracion-dominio]].
2. Fotocopia del CIP vigente [[doc-certificado-informaciones-previas]].
3. Formulario INE de estadísticas (certificado de ingreso en línea) [[form-7-ine]].
4. **Informe del arquitecto proyectista bajo declaración jurada** (por ser una sola vivienda; no necesita revisor independiente) [[doc-informe-arquitecto-proyectista]].
5. Certificado de factibilidad de agua potable y alcantarillado [[doc-certificado-factibilidad-sanitaria]].
6. Planos de arquitectura 1:50 [[doc-planos-arquitectura]] y cuadro de superficies con carga de ocupación [[doc-cuadro-superficies]].
7. **Proyecto de cálculo estructural** (memoria y planos), porque supera 100 m² [[doc-proyecto-calculo-estructural]]. No requiere revisor de cálculo: una vivienda aislada no está en la lista del art. 5.1.25 [[doc-informe-revisor-calculo-estructural]].
8. Especificaciones técnicas con acreditación de acondicionamiento térmico (o informe de precalificación energética, por ser vivienda) [[doc-especificaciones-tecnicas]].
9. Levantamiento topográfico, salvo que esté en las plantas [[doc-levantamiento-topografico]].
10. Comprobante de ingreso del IMIV o certificado de que no lo requiere [[doc-comprobante-imiv]].
11. Patentes del arquitecto y del calculista [[doc-patente-profesional]].
No aplican: carpeta de ascensores, sombras, telecomunicaciones (RPI), estudio de impacto urbano. Plano de accesibilidad: solo para los edificios del art. 4.1.7.
Derechos: 1,5 % del presupuesto calculado con la tabla de costos unitarios MINVU.

**Nodos usados:** [[tramite-permiso-edificacion-obra-nueva]] (Documentos, Casos especiales) y los `doc-` citados; [[form-2-3.1]].

**¿Fuera del grafo?**
- **Capa literal:** para descartar el plano de accesibilidad hubo que abrir [[oguc-4.1.7]] (edificios de uso público, que presten servicio a la comunidad o edificaciones colectivas); el nodo práctico solo remite al artículo.
- **Ambigüedad:** la excepción de cálculo estructural del art. 5.1.7 ("superficie menor de 100 m², obras menores y clases C, D, E y F con carga inferior a 20 personas") admite dos lecturas; con 140 m² la respuesta es "se exige", salvo que la vivienda califique por la vía de clase y carga de ocupación. No resuelto en el grafo.
- **Vacío:** si el IMIV es exigible o no para una vivienda (qué certificado emite el sistema) depende del reglamento del SEIM, que no está en el grafo.

---

## 3. ¿Cuánto pago de derechos municipales y cuánto me ahorro con revisor independiente?

**Respuesta del grafo.** Obra nueva paga el 1,5 % del presupuesto [[lguc-130]], calculado con la tabla de costos unitarios por m² del MINVU según tipo y materiales [[lguc-126]] [[oguc-5.1.14]]. Con informe favorable de revisor independiente los derechos se rebajan 30 %, y esa rebaja cubre también la recepción definitiva [[lguc-116-bis]]. Hay rebajas por unidades repetidas (10 % a 50 % desde la tercera) [[oguc-5.1.14]]. La DOM puede exigir consignar hasta el 10 % al ingreso, que se descuenta [[lguc-126]], y puede dar cuotas bimestrales o trimestrales, pagadas antes de la recepción [[lguc-128]]. Si la obra fuera de las que van por declaración jurada, paga 0,75 % [[lguc-130]].

**Nodos usados:** [[tramite-permiso-edificacion-obra-nueva]] (Costos o derechos), [[actor-revisor-independiente]], [[form-2-3.1]] (sección 9, que trae la fórmula del cálculo).

**¿Fuera del grafo?** **Vacío:** para dar un monto en pesos se necesita la tabla de costos unitarios vigente del MINVU (resolución anual, reajustada trimestralmente), que no está en el grafo; tampoco los honorarios del revisor, que no son normativos.

---

## 4. Tengo un anteproyecto aprobado hace 8 meses para un edificio de 6.000 m². ¿Me sirve todavía para pedir el permiso?

**Respuesta del grafo.** Probablemente no: el anteproyecto aprobado está vigente 180 días; el plazo sube a 1 año solo si la edificación supera 10.000 m², si es loteo de más de 5 ha o si el permiso requiere pronunciamiento de otra repartición pública [[oguc-1.4.11]]. Si sigue vigente (por ejemplo, por requerir pronunciamiento de otro servicio), el permiso se rige por las normas del anteproyecto siempre que mantenga destinos y volumetría general, y la constructibilidad puede subir hasta 20 % si el plan vigente lo permite [[oguc-1.4.7]]. Si venció, hay que pedir un CIP vigente y someterse a las normas actuales [[oguc-5.1.6]].

**Nodos usados:** [[tramite-anteproyecto-edificacion-obra-nueva]], [[doc-resolucion-anteproyecto]], [[tramite-permiso-edificacion-obra-nueva]] (Casos especiales).

**¿Fuera del grafo?** **Vacío:** desde cuándo se cuentan los 180 días (fecha de la resolución, de notificación u otra) lo trata la DDU 166 ("Plazo para contar vigencia de anteproyectos", materia según índice), que no se leyó y aún no está transcrita. El grafo solo puede remitir a [[ddu-166]].

---

## 5. ¿Puedo hacer la obra nueva con declaración jurada en vez de permiso, para ahorrar tiempo?

**Respuesta del grafo.** No como opción. La declaración jurada de inicio de obras se aplica solo a las obras nuevas del inciso final del art. 5.1.6: viviendas con subsidio rural DS 10/2015 (construcción en sitio del residente) u obras rurales de apoyo a actividades productivas o infraestructura de hasta 100 m², fuera de áreas de riesgo, protección, restricción o utilidad pública y sin cesión directa de terreno [[oguc-5.1.6]] [[oguc-1.6.3]]. En esos casos es obligatoria y la DOM no puede otorgar permiso (lectura directa del PDF de la DDU 542, p. 3) [[ddu-542]]. Se usa el formulario [[form-2.1.2.1.1]], se paga 0,75 % y se puede construir apenas la DOM archiva y entrega comprobante; al terminar se presenta la declaración de término [[form-2.1.2.3.1]].

**Nodos usados:** [[tramite-permiso-edificacion-obra-nueva]] (Cuándo aplica, Casos especiales), [[form-2.1.2.1.1]], [[form-2.1.2.3.1]], [[tramite-recepcion-definitiva]].

**¿Fuera del grafo?** Sí: se leyó el PDF de la DDU 542 (fuera del grafo, porque la circular aún no está transcrita). La afirmación queda marcada como lectura directa del PDF. **Vacío de capa literal (DDU).**

---

## 6. Ingresé el permiso hace 30 días hábiles y la DOM no ha respondido. ¿Qué hago?

**Respuesta del grafo.** Vencido el plazo (25 días hábiles, o 15 con revisor), puede hacer valer el silencio administrativo negativo con una presentación ante la DOM ([[form-18]]); desde esa presentación la solicitud se entiende rechazada y la DOM queda impedida de pronunciarse [[lguc-118]]. Mientras no la haga, la DOM sigue obligada a resolver [[lguc-118]]. Luego tiene 30 días desde esa presentación para reclamar ante la SEREMI de Vivienda y Urbanismo [[lguc-118-bis]] [[lguc-12]]; la SEREMI pide informe a la DOM (10 días hábiles), y resuelve en 40 días hábiles [[lguc-118-bis]]. En la denegación presunta, si la DOM no entrega antecedentes, la SEREMI resuelve con lo que aporte el reclamante y puede ordenar otorgar el permiso [[oguc-1.4.13]].

**Nodos usados:** [[tramite-permiso-edificacion-obra-nueva]] (Recursos si se rechaza), [[form-18]].

**¿Fuera del grafo?** **Capa literal:** en la primera pasada el dato del art. 1.4.13 OGUC (la SEREMI puede ordenar el permiso) no estaba en el nodo práctico; se encontró al abrir la OGUC y se agregó al nodo después de esta prueba. Además, el art. 1.4.13 se redactó para la "denegación presuntiva" del régimen anterior; su encaje con el nuevo silencio negativo de la Ley 21.718 no está aclarado por una circular leída (ver materia de [[ddu-525]]).

---

## Resumen de la prueba

| # | Pregunta | Resultado |
|---|---|---|
| 1 | Plazo con revisor independiente | Responde; discrepancia LGUC/OGUC sin circular |
| 2 | Documentos vivienda 140 m² | Responde; requiere abrir oguc-4.1.7; ambigüedad art. 5.1.7; IMIV fuera del grafo |
| 3 | Derechos y rebaja | Responde el %; falta la tabla de costos unitarios |
| 4 | Vigencia del anteproyecto | Responde la regla; falta contenido de DDU 166 |
| 5 | Declaración jurada | Responde, pero apoyado en PDF de DDU 542 no transcrita |
| 6 | Silencio de la DOM | Responde; faltaba art. 1.4.13 en el nodo práctico |
