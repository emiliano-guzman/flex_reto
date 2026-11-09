# Flex · TC3009C

Análisis de registros de mantenimiento de Flex, con preparación reproducible de datos, análisis exploratorio (EDA) y dos ejercicios de modelado:

- **Mapeo Q–AB:** asignar una categoría de dispositivo a partir de las notas de cierre de un ticket.
- **Downtime:** estimar la duración de un paro cuando comienza. Este ejercicio no predice cuándo ocurrirá la próxima falla.

Los notebooks incluyen el código, las decisiones de preparación, las gráficas y la interpretación de los resultados.

## Organización del repositorio

| Carpeta | Contenido |
| --- | --- |
| [EDA](EDA/EDA_Flex.ipynb) | Primer análisis exploratorio. |
| `Datos/` | Base `Datos_Limpios.xlsx` utilizada en el EDA inicial. |
| [Preprocesamiento](Preprocesamiento/Preprocesamiento.ipynb) | Preparación de los originales y reproducción separada de la base del EDA. |
| [Mapeo](Mapeo/Mapeo_Q_AB.ipynb) | Clasificación de notas de cierre y explicación de sus resultados. |
| [Downtime](Downtime/Downtime.ipynb) | Estimación de duración de paros y comparación con una referencia sencilla. |
| `Entregables/` | Documentos de análisis y reporte del mapeo. |

## Datos de entrada

El proyecto utiliza dos archivos proporcionados por Flex:

- **`Resumen Downtime Current.xlsx`**: registros de paros con fechas de inicio y fin, duración, equipo y clasificaciones.
- **`Clasificacion de Tickets 2021.xlsm`**: tickets de mantenimiento, descripciones y notas de cierre, además de información histórica en hojas y en una caché de tabla dinámica.

Los originales se colocan en `Originales/`, en la raíz del repositorio. Esta carpeta está excluida de Git y los archivos deben obtenerse por separado. Los nombres de las hojas no garantizan el período que contienen; se utilizan las fechas de los registros.

Un ticket y un paro son registros distintos: puede haber paros sin ticket y varios eventos relacionados con el mismo ticket. El tiempo que un ticket permanece abierto no equivale necesariamente a la duración del paro.

## Cómo reproducir el trabajo

Usar Python 3.12 y un kernel de Jupyter en Jupyter o VS Code. Desde la raíz del repositorio, instalar las dependencias en el entorno que utilizará el kernel:

```bash
python -m pip install -r Preprocesamiento/requirements.txt -r Downtime/requirements.txt
```

Estas dependencias también cubren el notebook de mapeo. Reiniciar el kernel y ejecutar las celdas en orden en cada notebook.

| Proceso | Entrada | Ejecución |
| --- | --- | --- |
| Preprocesamiento actual | Los dos originales en `Originales/`. | Ejecutar [Preprocesamiento.ipynb](Preprocesamiento/Preprocesamiento.ipynb) desde la raíz o desde `Preprocesamiento/`. |
| Mapeo Q–AB | El archivo original de tickets. | Ejecutar [Mapeo_Q_AB.ipynb](Mapeo/Mapeo_Q_AB.ipynb) desde la raíz o desde `Mapeo/`. Es independiente del preprocesamiento. |
| Downtime | `Preprocesamiento/reportes/datos_preparados.xlsx`. | Ejecutar primero el preprocesamiento y después [Downtime.ipynb](Downtime/Downtime.ipynb) con `Downtime/` como carpeta de trabajo. |

Downtime lee directamente el archivo preparado mediante una ruta relativa; no requiere copiarlo a otra carpeta. Si el kernel utiliza otra carpeta de trabajo, ajustar la ruta en `pd.read_excel`. Las instrucciones específicas para reproducir el primer EDA están en su notebook y en `preprocesamiento_eda.ipynb`.

## Preparación e integración de datos

[Preprocesamiento.ipynb](Preprocesamiento/Preprocesamiento.ipynb) parte de los originales, sin depender de la base manual del EDA. Limpia formatos y ausencias, convierte fechas y duraciones, y vincula paros con tickets sin multiplicar filas. Conserva referencias al origen y señala repeticiones, clasificaciones contradictorias y cruces dudosos.

No elimina un evento solo por compartir horario, durar cero o superar 24 horas, ni completa categorías mediante suposiciones. La vinculación implementada sirve para preparar los registros utilizados en el análisis.

La salida local es **`Preprocesamiento/reportes/datos_preparados.xlsx`**:

| Hoja | Contenido de la ejecución documentada |
| --- | --- |
| `Paros` | 10,167 registros con duraciones, vínculos y señales de revisión. |
| `Tickets` | 11,146 registros; pueden conservarse varias versiones de un identificador. |
| `Historico` | 14,028 registros de 2020, 2021 y 2023, con su procedencia. |
| `Incidencias` | Referencias a registros apartados o que requieren revisión. |
| `Fuentes` | Información para identificar los archivos de entrada y el entorno utilizado. |

Los registros recientes abarcan de enero de 2025 a agosto de 2026. Estos conteos describen registros, no necesariamente fallas distintas. El notebook comprueba los cálculos y la conservación de información, y vuelve a leer el Excel exportado para verificar sus valores. La carpeta `Preprocesamiento/reportes/` está excluida de Git.

## Primer EDA y reproducibilidad

El [EDA inicial](EDA/EDA_Flex.ipynb) se realizó con `Datos/Datos_Limpios.xlsx`, que integramos y modificamos manualmente a partir de los originales. Conservamos [preprocesamiento_eda.ipynb](Preprocesamiento/preprocesamiento_eda.ipynb) para documentar y reproducir esa preparación, de modo que pueda revisarse cómo se obtuvieron los datos de aquel análisis. Su uso de `equivalencias.csv` se explica dentro del notebook.

Esta reproducción es independiente del preprocesamiento actual y no es un paso previo para ejecutar Downtime o el mapeo.

## Mapeo de Q a AB

[Mapeo_Q_AB.ipynb](Mapeo/Mapeo_Q_AB.ipynb) utiliza la hoja `Data` del archivo de tickets:

- **Entrada:** Q, `Work Description (Close Details)`.
- **Categoría objetivo:** AB, `Dispositivo`.

El proceso limpia textos y categorías, aparta etiquetas contradictorias y elimina notas repetidas. Separa los ejemplos por grupos de ticket y texto para evitar repeticiones entre entrenamiento y evaluación. Implementa **Naive Bayes multinomial** con palabras y pares de palabras. La función `clasificar_texto(texto)` devuelve una categoría; también permite consultar alternativas.

Se utilizaron **3,793 ejemplos para entrenamiento y 949 para evaluación**:

| Medida | Resultado | Interpretación |
| --- | --- | --- |
| Aciertos del algoritmo | 40.0% | Su primera respuesta coincide con AB en aproximadamente 40 de cada 100 notas de prueba. |
| Referencia básica | 19.0% | Responder siempre `operation`, sin leer el texto, acierta aproximadamente 19 de cada 100 notas. |
| Categoría correcta entre tres sugerencias | 61.7% | La categoría registrada aparece entre las tres propuestas; no necesariamente en primer lugar. |

El ejercicio está implementado y evaluado. El desempeño varía entre categorías y las sugerencias requieren revisión humana. La evaluación es exploratoria y sus porcentajes no representan la confianza de cada respuesta.

La [explicación del mapeo](Mapeo/explicación_mapeo.qmd) desarrolla estas medidas con ejemplos. El [reporte del mapeo](Entregables/Reporte%20Mapeo%20columna%20Q%20a%20AB.pdf) presenta el procesamiento, el algoritmo y sus resultados. El notebook guarda detalles y sugerencias localmente en `Preprocesamiento/reportes/clasificacion_Q_AB/`; no sobrescribe AB ni utiliza automáticamente sus propias sugerencias como etiquetas verificadas.

## Estimación de duración de paros

[Downtime.ipynb](Downtime/Downtime.ipynb) utiliza los **10,167 paros** de la base preparada. Convierte la duración de horas a minutos para facilitar la interpretación, conservando los valores originales y los paros largos.

Compara una referencia que siempre estima la **mediana del pasado** con árboles de decisión pequeños. Las entradas candidatas son hora, día de semana y mes del inicio, además de celda, tipo de equipo, marca y modelo. También prueba árboles de solo calendario. No utiliza fecha de fin, notas de cierre, diagnósticos ni duración como entradas.

La separación es por fecha: **7,239 registros para entrenamiento, 1,409 para validación y 1,518 para prueba**. Un registro que cruza un límite se aparta de esos conjuntos. Se elige el modelo con validación y después se reajusta con **8,648 registros anteriores** al período de prueba, cuyas duraciones ya eran conocidas. No se eligen parámetros usando los resultados de prueba.

El árbol seleccionado tiene profundidad 2. Resultados en los 1,518 paros de prueba:

| Método | Error absoluto promedio (MAE) |
| --- | --- |
| Mediana del pasado | 48.83 minutos |
| Árbol de decisión | 48.45 minutos |

La reducción del error es de **0.78%**, aproximadamente 23 segundos de diferencia en el MAE. Es una mejora pequeña y no demuestra una ventaja estable. En los 49 paros de más de cuatro horas, el árbol subestima la duración y su error promedio es de **10.55 horas**. La referencia sigue siendo competitiva; los resultados no justifican usar estas estimaciones como plazos confiables de reparación.

El notebook incluye las reglas del árbol, gráficas, revisión de errores y la función `estimar_duracion(...)`. Todas sus salidas se presentan dentro del `.ipynb`, sin generar archivos de resultados externos.

## Alcance de los resultados

- **Duración y próxima falla son objetivos distintos.** El ejercicio de downtime estima cuánto durará un paro ya iniciado; no anticipa cuándo fallará una máquina.
- **La cobertura es de eventos registrados.** Un período sin tickets no demuestra operación normal. No se calculan disponibilidad ni tasas de falla por hora operativa a partir de esa ausencia.
- **Las características del equipo se usan bajo una suposición de disponibilidad al inicio.** El archivo no demuestra cuándo se capturaron y celda más tipo no confirma la identidad física de una máquina.
- **Las evaluaciones son iniciales.** Las mejoras futuras deben comprobarse con datos nuevos; consultar repetidamente la misma prueba para elegir cambios reduce su valor como evaluación independiente.

Las cifras corresponden a los archivos y ejecuciones documentados. Si se actualizan los datos o el código, deben revisarse también las salidas y sus interpretaciones.
