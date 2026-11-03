# Flex · TC3009C

El proyecto aborda el análisis de registros de mantenimiento, la predicción de downtime y el mapeo de textos de tickets a categorías. Cuenta con un primer análisis exploratorio (EDA) y un preprocesamiento reproducible de los archivos originales, actualizado después de la sesión con Flex del **06/10/26**.

## Estado del proyecto

- **Mapeo Q–AB: ejercicio implementado y evaluado.** El algoritmo recibe una nota de cierre de Q y devuelve una categoría de AB. Se documentaron el procesamiento, el algoritmo y sus resultados.
- **Predicción de downtime: pausada**, en espera del diccionario de datos de Flex. El preprocesamiento disponible es preliminar; aún no se ha entrenado un modelo para esta tarea.
- **Integración de archivos:** se realizó una vinculación para preparar los datos; falta precisar el alcance del tercer problema del reto.

## Datos disponibles

Trabajamos con dos archivos proporcionados por Flex:

- **`Resumen Downtime Current.xlsx`**: registros de paros cargados a mantenimiento, con inicio, fin, duración y clasificaciones.
- **`Clasificacion de Tickets 2021.xlsm`**: registros de tickets de mantenimiento y un histórico disponible en hojas y en la caché de una tabla dinámica.

Un ticket y un paro representan registros distintos: puede haber paros sin ticket y varios paros relacionados con un mismo ticket. El tiempo que un ticket permanece abierto no equivale necesariamente al tiempo real de paro. Los nombres de las hojas tampoco garantizan el período que contienen; se utilizan las fechas de los registros.

## Preprocesamiento para downtime

[Preprocesamiento.ipynb](Preprocesamiento/Preprocesamiento.ipynb) parte directamente de los dos originales. Todo el código, las reglas y las explicaciones están dentro del notebook, organizados por secciones. No depende de la base manual del EDA, del catálogo de equivalencias ni de ejecutar otro notebook.

El proceso limpia formatos y ausencias, convierte fechas y duraciones, vincula paros con tickets sin multiplicar filas y conserva la referencia al registro de origen. Señala repeticiones, clasificaciones contradictorias y cruces dudosos para revisión. No elimina un evento solo por compartir horario, tener duración cero o superar 24 horas, ni completa categorías mediante suposiciones.

## Cómo reproducir el preprocesamiento

1. Clonar o descargar el repositorio y colocar los dos archivos originales, con sus nombres completos, dentro de una carpeta `Originales/` en la raíz de `flex_reto`. Esta carpeta está excluida de Git; los originales deben obtenerse por separado.
2. Usar un entorno Python con kernel de Jupyter. Desde la raíz del repositorio, instalar las dependencias en ese mismo entorno:

   ```bash
   python -m pip install -r Preprocesamiento/requirements.txt
   ```

   El notebook se verificó con Python 3.12. Seleccionar ese entorno como kernel en Jupyter o VS Code.
3. Abrir [Preprocesamiento.ipynb](Preprocesamiento/Preprocesamiento.ipynb) desde la raíz o desde `Preprocesamiento/`. Si los originales están en otra ubicación, ajustar `ORIGINALES` en la primera celda de código.
4. Reiniciar el kernel y ejecutar todas las celdas en orden. Revisar los resultados y las comprobaciones; si alguna falla, resolver la causa antes de continuar.

El notebook genera **`Preprocesamiento/reportes/datos_preparados.xlsx`**. La carpeta `reportes/` permanece local y está excluida de Git. Los originales y la base del primer EDA no se sobrescriben.

## Resultado esperado

Con la versión actual de los originales, el archivo contiene:

| Hoja | Contenido |
| --- | --- |
| `Paros` | 10,167 registros de paros, con duraciones, vínculos y señales de revisión. |
| `Tickets` | 11,146 registros de tickets; un mismo ID puede tener varias versiones conservadas. |
| `Historico` | 14,028 registros de 2020, 2021 y 2023, con su procedencia. |
| `Incidencias` | Referencias a registros apartados o que requieren revisión; una fila puede tener varias incidencias. |
| `Fuentes` | Huellas SHA-256 de los originales y versiones del entorno registradas por el notebook. |

Los registros recientes abarcan de enero de 2025 a agosto de 2026. Estos conteos corresponden a registros, no necesariamente a fallas distintas, y pueden cambiar si se actualizan los originales. Las hojas separan tipos de información; **no son particiones de entrenamiento, validación o prueba**.

El notebook comprueba la conservación de registros, los cálculos de duración y la trazabilidad. Después de exportar, vuelve a leer todas las hojas y verifica sus valores.

## Mapeo de la columna Q a la columna AB

[Mapeo_Q_AB.ipynb](Mapeo/Mapeo_Q_AB.ipynb) trabaja directamente con la hoja `Data` de `Clasificacion de Tickets 2021.xlsm`. Usa **Q: `Work Description (Close Details)`** como entrada y **AB: `Dispositivo`** como categoría objetivo. No requiere ejecutar previamente los notebooks de preprocesamiento.

El notebook limpia textos y categorías, aparta etiquetas contradictorias y elimina notas repetidas. Separa los ejemplos por grupos de ticket y texto para evitar que se repitan entre entrenamiento y evaluación. Implementa **Naive Bayes multinomial**, usando palabras y pares de palabras, e incluye la función `clasificar_texto(texto)` para devolver una categoría. Las alternativas son opcionales; un texto sin vocabulario conocido no recibe una sugerencia.

En la ejecución documentada se utilizaron **3,793 ejemplos para entrenamiento y 949 para evaluación**:

| Medida | Resultado | Interpretación |
| --- | --- | --- |
| Aciertos del algoritmo | 40.0% | La primera categoría propuesta coincide con AB. |
| Referencia básica | 19.0% | Responder siempre `operation`, la categoría más frecuente en entrenamiento. |
| Acierto entre tres sugerencias | 61.7% | La categoría registrada aparece entre las tres propuestas. |

Estos resultados cumplen el alcance de la implementación solicitada, pero no justifican asignar categorías automáticamente sin revisión. El desempeño varía entre clases y la evaluación es exploratoria; las cifras no representan la confianza de cada predicción. El notebook incluye gráficas e interpretación de errores. El [reporte del mapeo](Entregables/Reporte%20Mapeo%20columna%20Q%20a%20AB.pdf) se encuentra en `Entregables/`.

Para reproducir el ejercicio, colocar el archivo original en `Originales/`, instalar las dependencias indicadas arriba y añadir `matplotlib` para las gráficas (`python -m pip install matplotlib`). Abrir el notebook desde la raíz del repositorio o desde `Mapeo/`, seleccionar el entorno como kernel y ejecutar las celdas en orden. Los resultados y las sugerencias se guardan localmente en `Preprocesamiento/reportes/clasificacion_Q_AB/`; no se sobrescribe la columna AB ni se convierten automáticamente las sugerencias en etiquetas verificadas.

## Primer EDA y su reproducibilidad

El [primer EDA](EDA/EDA_Flex.ipynb) se realizó con `Datos/Datos_Limpios.xlsx`, una base que integramos y modificamos manualmente a partir de los originales. Conservamos [preprocesamiento_eda.ipynb](Preprocesamiento/preprocesamiento_eda.ipynb) para reproducir aquella preparación y aclarar cómo se obtuvieron los datos del análisis inicial. Sus instrucciones y el uso de `equivalencias.csv` están documentados allí; no es un paso previo al preprocesamiento actual.

## Downtime: alcance y trabajo pendiente

La predicción de downtime permanece pausada hasta recibir el diccionario de datos de Flex. La base preparada permite continuar el análisis, pero todavía no constituye una matriz lista para entrenar un modelo de downtime. Para esta tarea no se han creado etiquetas predictivas, particiones ni modelos; el mapeo Q–AB sí cuenta con entrenamiento y evaluación.

- **Cobertura:** no contamos con períodos completos y confirmados de operación normal. Un día sin ticket no demuestra que una máquina estuviera funcionando; no se generan ejemplos de “no falla” ni horas operativas a partir de esa ausencia.
- **Significado e identidad:** falta recibir el diccionario de datos de Flex, validar clasificaciones y resolver qué identificador representa cada máquina física. Tipo de equipo y celda no bastan para asegurar esa identidad.
- **Objetivo y variables:** se debe definir qué evento se considerará falla, el horizonte y el momento de predicción. Diagnósticos, notas de cierre y duración final pueden conocerse después del evento y no deben utilizarse para anticipar esa misma falla.
- **Preparación posterior:** una vez definido el modelado, se decidirán las particiones temporales y el tratamiento de faltantes, escalado o codificación, ajustando las transformaciones que aprendan de los datos únicamente con entrenamiento.
