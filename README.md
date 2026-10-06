# Flex · TC3009C

El reto busca anticipar fallas en máquinas para apoyar la planeación del mantenimiento. Actualmente se cuenta con un análisis exploratorio (EDA); el modelado está pendiente.

## Preparación para el EDA

Los datos del reto ya fueron entregados en los archivos `Resumen Downtime Current.xlsx` y `Clasificacion de Tickets 2021.xlsm`. Ambos se integraron manualmente en `Datos/Datos_Limpios.xlsx`. Partimos de esta base para realizar el EDA de `EDA/EDA_Flex.ipynb`; después del análisis exploratorio realizaremos el preprocesamiento necesario para el modelado.

Para juntarlos, se organizaron los tickets y paros en tablas separadas, se homologaron nombres y categorías, se depuraron registros repetidos y se relacionaron los paros con sus tickets mediante el identificador de ticket. También se calcularon duraciones, campos de calendario e intervalos entre eventos, y se incorporó el histórico disponible en las hojas y la caché de una tabla dinámica. Su reproducción está documentada en `Preprocesamiento/Preprocesamiento.ipynb`, con catálogos explícitos y comprobaciones contra la base del EDA.

## Características importantes de los datos

- La base reciente contiene **11,107 tickets y 10,161 paros**, de enero de 2025 a agosto de 2026; agosto es parcial. Es la base principal del EDA.
- Se conservaron **14,028 tickets históricos** de 2020, 2021 y 2023, con períodos sin información. No representan un historial continuo.
- Son registros de mantenimiento y paros, sin series de sensores ni un calendario completo de operación. Un paro no necesariamente representa una falla técnica.
- Hay campos de clasificación incompletos, paros sin ticket y cruces que requieren revisión. `Asset` agrupa tipo de equipo y celda, por lo que no siempre identifica una máquina física.

**Lo pendiente para la próxima sesión es comprender todas las variables de los dos archivos ya entregados**: su significado, unidades, forma de captura y relación con la operación de las máquinas. No estamos a la espera de nuevos archivos para iniciar el trabajo; necesitamos aclarar cómo interpretar los datos disponibles.

## Alcance y limitaciones actuales

Según la aclaración compartida por el equipo, los tickets registran reparaciones y la información disponible se centra en fallas e intervenciones; no contamos con períodos confirmados de operación normal de cada máquina. Falta confirmar con Flex la cobertura y el propósito de los archivos entregados.

- Un ticket no equivale necesariamente a una falla distinta. Una falla puede involucrar varios registros o intervenciones, y no todo paro es una falla técnica.
- La ausencia de un ticket no demuestra que una máquina estuviera funcionando. No generamos ejemplos de “no falla” a partir de días sin registros.
- Los intervalos entre tickets son tiempos entre registros, no horas de operación ni una medida validada de tiempo entre fallas.
- Diagnóstico, reparación y notas de cierre pueden conocerse después del evento; no son automáticamente señales para anticiparlo.

Si Flex indica trabajar solo con estos archivos, el alcance deberá ajustarse a lo que permitan demostrar. Sin confirmar qué equipos estuvieron observados, durante qué períodos y si se registran todas sus fallas, no podemos justificar una probabilidad de falla frente a operación normal. La base sí permite describir las reparaciones y los paros registrados.

Preguntaremos a Flex qué objetivo esperan resolver con estos archivos, cómo se relacionan tickets, fallas y equipos, y si el registro es completo o una selección de casos. **Por ahora solo se reproduce y documenta la base del EDA: no se construyen etiquetas predictivas ni conjuntos de entrenamiento, validación o prueba.**

## Reproducir los datos del EDA

Colocar los dos originales en `Originales/` (carpeta local excluida de Git), instalar `Preprocesamiento/requirements.txt` y ejecutar todas las celdas de [Preprocesamiento.ipynb](Preprocesamiento/Preprocesamiento.ipynb). Todo el proceso se muestra directamente en el notebook, con explicaciones antes del código e interpretación de los resultados. No depende de scripts `.py` ni de configuraciones `.json`; las reglas y comprobaciones están en sus celdas. `equivalencias.csv` se conserva como tabla de consulta de nombres.

El proceso genera `Datos/datos_preprocesados.xlsx` y reportes locales de trazabilidad, exclusiones, incidencias y comparación.

Las tres tablas de eventos se reproducen sin diferencias en los valores comparados. Los resúmenes se recalculan para poder leerlos con Python. La referencia manual solo se utiliza para comparar; no alimenta la generación. Las reglas heredadas ambiguas permanecen señaladas: **reproducir el EDA no significa que la salida esté lista para entrenar directamente**. Ver [instrucciones y reglas](Preprocesamiento/Preprocesamiento.ipynb).

## Pendiente antes del modelado

Los siguientes pasos son propuestas futuras, condicionadas a las respuestas de Flex; no se ejecutan en esta etapa:

1. Elaborar un diccionario de variables y confirmar la identidad de cada máquina, qué eventos se considerarán fallas y el horizonte que se quiere predecir.
2. Validar las equivalencias y reglas reconstruidas en el notebook con las aclaraciones de Flex. Definir el tratamiento de faltantes por variable, sin confundir valores ausentes con ceros, y versionar cualquier cambio de criterio.
3. Revisar duplicados y cruces por ticket. No eliminar eventos solo por compartir celda y horario, ya que pueden involucrar equipos distintos.
4. Validar duraciones, solapamientos y períodos de cobertura. Construir observaciones por máquina y fecha, incluyendo períodos sin falla solo cuando se confirme que existe seguimiento.
5. Generar variables históricas usando únicamente información disponible antes de la predicción. La duración final y las notas de cierre de una falla no pueden usarse para anticipar esa misma falla.
6. Separar entrenamiento, validación y prueba por tiempo, y ajustar imputaciones o transformaciones únicamente con entrenamiento.
