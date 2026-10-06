# Reproducción de la base del EDA

Este proceso reconstruye las tablas de `Datos_Limpios.xlsx` desde los dos originales. La generación **no lee la base manual**. La referencia se abre después, únicamente para comparar los resultados.

El objetivo de esta versión es reproducir y documentar lo que se usó en el EDA. **`datos_preprocesados.xlsx` todavía no es una matriz de entrenamiento ni contiene una etiqueta predictiva validada.** Reproducir una decisión anterior no prueba que sea correcta para modelar.

## Qué representa la información disponible

Según la aclaración compartida por el equipo, los tickets corresponden a reparaciones. Disponemos de registros de fallas, paros e intervenciones, pero no de períodos confirmados de operación normal por máquina. Esta interpretación y la cobertura deben confirmarse con Flex.

El preprocesamiento sigue siendo útil para reproducir el EDA. Su salida debe entenderse como una base histórica de reparaciones y paros, no como un seguimiento completo del estado de las máquinas. Un ticket no garantiza una falla distinta y un intervalo entre tickets no representa horas operativas ni tiempo entre fallas validado. No se renombran los campos heredados para mantener la comparación con el EDA, pero se limita su interpretación.

No se crean filas de funcionamiento normal ni etiquetas negativas usando la ausencia de registros. Tampoco se construyen conjuntos de entrenamiento, validación o prueba. Los controles de software existentes comprueban la reproducción y no son particiones de datos para un modelo.

Antes de decidir un objetivo predictivo, preguntaremos a Flex:

1. ¿Qué problema esperan resolver con estos archivos y por qué se seleccionaron estas fuentes?
2. ¿Cada ticket corresponde a una falla, una intervención o una actualización? ¿Cómo se agrupan varias reparaciones de la misma falla?
3. ¿Se registran todas las fallas de todos los equipos o solo ciertos casos? ¿Qué equipos y períodos están cubiertos? ¿Cómo debe interpretarse un período sin tickets?
4. ¿Qué fecha representa el inicio real de la falla y qué campos estaban disponibles al reportarla, antes del diagnóstico y cierre?

Si se debe trabajar únicamente con estos archivos, se conservará esta limitación y se acordará un objetivo compatible con los registros. Sin cobertura y exposición confirmadas no puede asumirse un contraste válido entre máquinas fallando y operando normalmente. Tampoco puede afirmarse una probabilidad de falla, vida útil restante o tasa por hora de operación a partir de estos registros por sí solos.

## Ejecución

1. Mantener ambos archivos fuera de Git, en la carpeta local `Originales/` de la raíz:
   - `Resumen Downtime Current.xlsx`
   - `Clasificacion de Tickets 2021.xlsm`
2. Instalar las dependencias en el entorno de Python del notebook: `python -m pip install -r Preprocesamiento/requirements.txt`. Versiones probadas con Python 3.12. Se necesita además un kernel de Jupyter en el editor utilizado.
3. Abrir `Preprocesamiento.ipynb`, revisar las rutas de configuración y ejecutar todas las celdas desde un kernel limpio. Funciona desde la raíz o desde `Preprocesamiento/`.
4. El resultado se guarda en `Datos/datos_preprocesados.xlsx`. El archivo manual `Datos/Datos_Limpios.xlsx` no se sobrescribe. Los reportes se guardan en `Preprocesamiento/reportes/`, que también queda fuera de Git.

Se puede cambiar la ubicación de las fuentes con la variable de entorno `FLEX_ORIGINALES`. Si falta un original, el notebook se detiene con un mensaje. Si no existe la referencia manual, el proceso puede generar la salida y ejecutar los controles internos, pero no afirmar equivalencia con el EDA.

## Archivos y decisiones

- `preprocesamiento.py`: funciones de lectura, transformación, conciliación y exportación utilizadas por el notebook.
- `equivalencias.csv`: catálogo de 832 equivalencias de nombres y categorías inferidas al contrastar las fuentes con la base manual. Cada entrada identifica tabla, campo, valor fuente, valor normalizado y frecuencia observada. Es una reconstrucción explícita de decisiones previas, **pendiente de validación semántica con Flex**, no un catálogo oficial.
- `reglas.json`: categorías de paro, clasificación correctiva heredada, inferencias por nota y dos excepciones de selección de tickets. No contiene filas completas de la referencia.
- `esquemas.json`: nombres y orden de columnas de las cinco tablas de salida.
- `test_preprocesamiento.py`: controles de regresión e integridad, ejecutables con `python -m unittest discover -s Preprocesamiento -p 'test_*.py'` desde la raíz.

Las fuentes se leen por hoja y posición, verificando encabezados clave: algunas etiquetas originales no corresponden al contenido. La hoja histórica declara miles de columnas vacías por formato, por lo que se limita la lectura al bloque útil. La caché histórica se recupera del XML del `.xlsm`, sin ejecutar macros.

## Reglas de compatibilidad que deben revisarse

| Decisión reproducida | Justificación y límite |
| --- | --- |
| Tickets recientes con ID `REQ-` seguido de dígitos | Reproduce la selección del EDA. Se registran cinco filas excluidas, incluido `11494350`, cuya exclusión requiere confirmación. |
| Una fila por ticket repetido | Se conserva la primera aparición salvo los dos tickets indicados en `reglas.json`, para los que se conserva la segunda. Las filas originales y la selección quedan registradas. No se inventan valores de reemplazo. |
| Un paro por celda/inicio/fin | Se prioriza un ticket válido y después el menor ID lexicográfico. Esto reproduce seis reducciones. **Es ambiguo en Las Americas**, donde hay un cargador y una IMM: se conservan ambas filas fuente en el reporte de repetidos para revisar la decisión. |
| Ubicación primaria y alternativa | Se usa `Location` y, si es ausente/error, `Equipment Location`; se aplican equivalencias explícitas. La hoja histórica requiere posiciones diferentes por sus encabezados desplazados. |
| Ceros y errores en campos de texto | Se consideran ausentes para reproducir el libro. Los ceros numéricos de reparación y costo se conservan. No se imputa una ausencia como cero. |
| Duración = fin − inicio | Se expresa en horas y se redondea a cuatro decimales. No equivale a tiempo de reparación ni a horas operativas. |
| Intervalos por `Asset` | Se excluyen tickets cancelados del intervalo entre tickets. Dos intervalos negativos entre paros se dejan nulos y se reportan como solapamientos. `Asset` aún no identifica necesariamente una máquina física. |
| `Stop ID` ordinal | Reproduce el ID del EDA por orden cronológico. Puede cambiar al agregar eventos anteriores; para trazabilidad se conserva la fila original y la huella del archivo. |
| `Corrective?` según clase | Es una regla heredada, no la etiqueta final de falla. El catálogo externo y las clasificaciones deben validarse antes de entrenar. |

## Evidencia que se genera

`reportes/` incluye `comparacion.csv` y `diferencias.csv`, controles, incidencias, tickets excluidos, tickets/paros repetidos y trazabilidad desde cada ID de salida hasta la fila o registro XML fuente. `manifiesto.json` registra hashes SHA-256 de los originales, código y catálogos, versiones de librerías, conteos y huellas lógicas de las tablas.

La comparación revisa todas las filas y columnas de las tres tablas de eventos, usando IDs únicos. Permite como máximo 1 ms en fechas y 1e-8 en números; los textos se comparan exactamente. También revisa los seis atributos de `Assets` y las claves mensuales. Las métricas de resumen de la referencia tienen fórmulas sin caché: se reconstruyen y se concilian con los eventos, **no se consideran comparadas con valores históricos inexistentes**. Se omite la fila de nota textual de `Monthly_Summary`; la cobertura se documenta aquí.

La comparación es una prueba de reproducción, no una validación independiente de las decisiones de negocio. El Excel generado mantiene las cinco tablas y materializa los resúmenes para poder leerlos con pandas. No se busca igualdad binaria del `.xlsx`, de su formato visual ni de sus fórmulas.

## Antes de modelar

Estos pasos quedan pendientes y condicionados a las aclaraciones de Flex. No se realizan particiones de datos en esta etapa.

Comprender todas las variables con Flex; validar IDs de equipos y duplicados ambiguos; definir falla y horizonte; construir observaciones por máquina y tiempo con cobertura suficiente; usar solo antecedentes disponibles al predecir; separar entrenamiento y prueba por tiempo. No usar duración final, cierre o agregados de todo el período para anticipar esa misma falla. No se entrenó ningún modelo en esta etapa.
