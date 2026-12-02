# Alcance de la transcripción de circulares DDU

Cada nodo de `nodos/ddu/` lleva en su cabecera `transcripcion.alcance: parcial` y `paginas_transcritas` cuando la circular no se transcribió completa, y en el texto una marca `> [Contenido no transcrito: …]` que dice qué páginas faltan.

## Versiones históricas de formularios — NO transcritas

Varias circulares (p. ej. DDU 165, 446, 451, 458, 494, 514, 520, 521, 543, 548) son compilaciones de formularios únicos nacionales adjuntos. Esos adjuntos son la **versión de formularios vigente cuando se emitió la circular**. No se transcribieron: el proyecto conserva solo la **versión vigente** de los formularios (`nodos/formularios/`, `formularios/pdf/`, fuente: minvu.gob.cl, revisada 27-10-2026).

Consecuencia: la versión de un formulario tal como la distribuyó una DDU específica (y sus cambios entre versiones) **no está en el proyecto**. Los PDF originales siguen disponibles en `~/import/ddu-pdf/` (fuera del repositorio).

El alcance exacto de cada circular parcial está en `_trabajo/ddu/parciales.tsv` (local) y, para cada nodo, en la marca de contenido no transcrito.

## Formularios MINVU vigentes aún sin transcribir (descargados 2026-12-02)

El índice oficial (`fuentes/indices/formularios-minvu.md`) lista 264 formularios con PDF; el proyecto tenía nodo para 81. Los otros 183 (sobre todo los que emite la DOM —resoluciones, permisos, certificados— y los grupos 3, 8, 15) se descargaron a `formularios/pdf/form-<código>.pdf`; la lista, con URL de origen, año de creación del PDF, páginas y hash, está en `formularios/faltantes-descargados.tsv`. **No están transcritos a nodos.** No hay archivos duplicados entre ellos ni con los 85 anteriores (se comparó el hash). La vigencia es la que declara el índice MINVU al 27-10-2026; el año de creación del PDF va de 2006 a 2026, así que la vigencia de los más antiguos (p. ej. grupo 11 de 2014, 5.7 de 2007) no se pudo confirmar de forma independiente.
