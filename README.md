# Flex · TC3009C

Proyecto de análisis de registros de mantenimiento de Flex. Incluye preparación reproducible de datos, análisis exploratorio (EDA) y dos ejercicios:

- **Mapeo de Q a AB:** asignar una categoría de dispositivo a partir del texto de cierre de un ticket.
- **Predicción de paros técnicos:** anticipar si una máquina tendrá un nuevo paro técnico registrado durante los siguientes siete días, utilizando su historial disponible.

Los dos ejercicios están implementados y evaluados. El mapeo mejora la referencia básica, aunque necesita revisión humana. La predicción de paros utiliza un **árbol de decisión** que mejora la exactitud balanceada frente a alertar siempre, aunque todavía omite una parte importante de los eventos. Implementar el procedimiento no significa haber logrado una herramienta confiable para uso operativo ni predecir la fecha exacta de una falla.

El código, las decisiones, las tablas, las gráficas y sus interpretaciones se consultan en los notebooks. No se exportan archivos auxiliares de resultados.

## Organización y privacidad

**Este repositorio es privado y debe compartirse únicamente con personas autorizadas.** Los originales y las bases generadas se conservan localmente por privacidad y confidencialidad. Limpiar datos no elimina su carácter sensible; los notebooks con salidas y los entregables también requieren acceso restringido.

La única base Excel versionada es **`Datos/Datos_Limpios.xlsx`**, referencia del primer EDA. `Preprocesamiento/equivalencias.csv` es un catálogo necesario para reconstruir esa preparación. Las demás bases se generan desde los originales y no aparecen al clonar el repositorio.

| Carpeta | Contenido |
| --- | --- |
| `Originales/` | Los dos archivos iniciales, solo locales. |
| `Datos/` | Base manual del EDA, originales mensuales locales y bases generadas localmente. |
| `Preprocesamiento/` | Integración de los originales, reproducción de la preparación del EDA y preparación de los registros mensuales. |
| [EDA](EDA/EDA_Flex.ipynb) | Primer análisis exploratorio. |
| [Mapeo](Mapeo/Mapeo_Q_AB.ipynb) | Preparación de textos, clasificación y evaluación del mapeo Q–AB. |
| [Downtime](Downtime/Predicción_paros_árbol.ipynb) | Construcción de semanas, predicción de paros técnicos y evaluación temporal. |
| `Entregables/` | Documentos del análisis y reporte del mapeo. |

## Datos originales

La primera entrega de Flex contiene:

- **`Resumen Downtime Current.xlsx`**: registros de paros con fechas de inicio y fin, duración, equipo y clasificaciones.
- **`Clasificacion de Tickets 2021.xlsm`**: tickets de mantenimiento, descripciones y notas de cierre, además de información histórica en hojas y en una caché de tabla dinámica. Mapeo utiliza su hoja `Data`, columnas Q y AB.

La segunda entrega contiene diez archivos mensuales de enero a octubre de 2026. Sus nombres originales completos aparecen en la estructura siguiente. Cada uno contiene la hoja de detalle `Stop Machine By Line Mes`; varios incluyen además resúmenes de `Uptime`. No son únicamente tablas de totales mensuales.

Un ticket y un paro son registros distintos: puede haber paros sin ticket y varios eventos relacionados con el mismo ticket. El tiempo que un ticket permanece abierto no equivale necesariamente a la duración del paro. Los nombres de las hojas y la fecha de exportación no garantizan el período observado; se utilizan las fechas de los registros.

### Carpetas y nombres exactos

Una persona autorizada debe obtener los originales por el medio acordado con el equipo. Crear las carpetas faltantes y conservar los nombres, espacios, extensiones y acentos. Esta estructura muestra los archivos necesarios para los procesos documentados:

```text
flex_reto/
├── Originales/                               # Solo local
│   ├── Resumen Downtime Current.xlsx
│   └── Clasificacion de Tickets 2021.xlsm
├── Datos/
│   ├── Datos2Flex/                           # Diez originales, solo locales
│   │   ├── Stop Machine By Line Mes Enero.xlsx
│   │   ├── Stop Machine By Line Mes Febrero.xlsx
│   │   ├── Stop Machine By Line Mes Marzo.xlsx
│   │   ├── Stop Machine By Line Mes Abril.xlsx
│   │   ├── Stop Machine By Line Mes Mayo.xlsx
│   │   ├── Stop Machine By Line Mes Junio.xlsx
│   │   ├── Stop Machine By Line Mes Julio.xlsx
│   │   ├── Stop Machine By Line Mes Agosto.xlsx
│   │   ├── Stop Machine By Line Mes Septiembre.xlsx
│   │   └── Stop Machine By Line Mes Octubre.xlsx
│   ├── Datos_Limpios.xlsx                    # Única base Excel versionada
│   ├── datos_preprocesados.xlsx              # Reconstrucción local del EDA
│   ├── datos_preparados.xlsx                 # Integración local de paros y tickets
│   └── datos_operación.xlsx                  # Base local para predicción de paros
├── Preprocesamiento/
│   ├── preprocesamiento_eda.ipynb
│   ├── Preprocesamiento.ipynb
│   ├── Preprocesamiento_operación.ipynb
│   ├── equivalencias.csv
│   └── requirements.txt
├── EDA/
│   └── EDA_Flex.ipynb
├── Mapeo/
│   ├── Mapeo_Q_AB.ipynb
│   └── explicación_mapeo.qmd
└── Downtime/
    ├── Predicción_paros_árbol.ipynb
    └── requirements.txt
```

### Relación entre entradas y salidas

| Proceso | Entrada | Salida y uso |
| --- | --- | --- |
| EDA inicial | `Datos/Datos_Limpios.xlsx`. | Análisis dentro de `EDA_Flex.ipynb`. |
| Reproducción de la preparación del EDA | Los dos originales iniciales y `equivalencias.csv`. | `preprocesamiento_eda.ipynb` genera `Datos/datos_preprocesados.xlsx` y compara la reconstrucción con la base manual. |
| Integración de paros y tickets | Los dos originales iniciales. | `Preprocesamiento.ipynb` genera `Datos/datos_preparados.xlsx`. Es una integración independiente; no se requiere para el mapeo ni para la predicción semanal. |
| Mapeo Q–AB | `Clasificacion de Tickets 2021.xlsm`, hoja `Data`. | `Mapeo_Q_AB.ipynb` prepara los textos, entrena y evalúa dentro del notebook. |
| Preparación de operación | Los diez originales de `Datos/Datos2Flex/`. | `Preprocesamiento_operación.ipynb` genera `Datos/datos_operación.xlsx`, hojas `Eventos` y `Mensual`. |
| Predicción de paros | `Datos/datos_operación.xlsx`. | `Predicción_paros_árbol.ipynb` construye características y etiquetas semanales, selecciona un árbol mediante validación y presenta sus resultados de prueba. |

**Todos los Excel generados permanecen locales**, incluidos los de reproducción del EDA, integración y operación. Mapeo y predicción preparan sus datos de modelado en memoria: no exportan CSV, copias de Excel ni modelos guardados. No es necesario copiar datos a las carpetas de los notebooks.

`.gitignore` excluye `Originales/`, `Datos/Datos2Flex/`, las tres bases generadas y la ruta auxiliar `Preprocesamiento/reportes/`. Ningún proceso necesita generar esa carpeta de reportes. Quitar un archivo de la versión actual no elimina sus copias históricas de Git.

## Cómo reproducir el trabajo

### 1. Preparar el entorno

Clonar el repositorio con una cuenta autorizada y colocar los originales según la estructura anterior. No abrir y guardar de nuevo los originales para cambiar su formato: la preparación utiliza sus hojas y, en el archivo de tickets, la caché histórica disponible.

Usar **Python 3.12** y VS Code con las extensiones Python y Jupyter, o un entorno Jupyter ya instalado. Desde la raíz de `flex_reto`:

```bash
python -m venv .venv
```

Activar el entorno:

```bash
# macOS / Linux
source .venv/bin/activate
```

En Windows PowerShell usar `.venv\Scripts\Activate.ps1`. Después instalar las dependencias:

```bash
python -m pip install -r Preprocesamiento/requirements.txt -r Downtime/requirements.txt
```

Seleccionar el intérprete de `.venv` como kernel de los notebooks. Si se utiliza JupyterLab en lugar de VS Code, instalarlo con `python -m pip install jupyterlab`. Mantener el entorno virtual fuera de los commits.

### 2. Ejecutar cada proceso

Reiniciar el kernel y ejecutar todas las celdas en orden. Las rutas relativas dependen de la **carpeta de trabajo del kernel**, no solo de dónde está guardado el notebook. La tabla indica desde dónde ejecutar cada archivo.

| Objetivo | Orden de ejecución | Carpeta de trabajo |
| --- | --- | --- |
| **Predecir paros técnicos** | Primero [Preprocesamiento_operación.ipynb](Preprocesamiento/Preprocesamiento_operación.ipynb); después [Predicción_paros_árbol.ipynb](Downtime/Predicción_paros_árbol.ipynb). | `Preprocesamiento/` para el primero; `Downtime/` para el segundo. |
| **Mapear Q a AB** | Ejecutar [Mapeo_Q_AB.ipynb](Mapeo/Mapeo_Q_AB.ipynb); no necesita otro preprocesamiento. | Raíz del repositorio o `Mapeo/`. |
| **Consultar el EDA inicial** | Ejecutar [EDA_Flex.ipynb](EDA/EDA_Flex.ipynb) con la base manual incluida. | `EDA/`. |
| **Reproducir la base del EDA** | Ejecutar [preprocesamiento_eda.ipynb](Preprocesamiento/preprocesamiento_eda.ipynb) y revisar sus comparaciones. | Raíz del repositorio o `Preprocesamiento/`. |
| **Integrar los dos originales iniciales** | Ejecutar [Preprocesamiento.ipynb](Preprocesamiento/Preprocesamiento.ipynb). | Raíz del repositorio o `Preprocesamiento/`. |

Para predicción, el flujo completo es:

```text
Datos/Datos2Flex/ (diez originales)
    → Preprocesamiento/Preprocesamiento_operación.ipynb
    → Datos/datos_operación.xlsx (local)
    → Downtime/Predicción_paros_árbol.ipynb
    → resultados y gráficas dentro del notebook
```

La comparación de nombres con `datos_preparados.xlsx` en el preprocesamiento de operación es opcional. Si ese archivo no existe, se omite sin impedir la preparación ni la predicción. No incorpora atributos de tickets al modelo.

Para analizar la reconstrucción del EDA, cambiar `DATA_PATH` en `EDA_Flex.ipynb` de `"../Datos/Datos_Limpios.xlsx"` a `"../Datos/datos_preprocesados.xlsx"`. El valor predeterminado conserva la base del análisis inicial.

### 3. Verificar y consultar los resultados

- La preparación de operación debe guardar y volver a leer un único Excel con **87,520 filas en `Eventos` y 990 en `Mensual`**, para las fuentes documentadas.
- La predicción debe completar sus **10 celdas de código**, tablas y gráficas. La separación documentada contiene **507 ejemplos de entrenamiento, 216 de validación y 187 de prueba**.
- Mapeo debe completar su evaluación con **3,793 ejemplos de entrenamiento y 949 de prueba**. Su sección 11 explica cómo consultar las tablas completas en memoria, sin exportarlas.
- La reproducción del EDA muestra las diferencias contra la base manual. Revisar los controles antes de dar por equivalentes las bases.

Los notebooks de preprocesamiento vuelven a escribir sus Excel locales. Los de análisis y modelado reconstruyen sus tablas en memoria y guardan las salidas visibles en el `.ipynb` al guardar el notebook. Las cifras de este README corresponden a las fuentes y ejecuciones documentadas: si cambian los datos, revisar también las interpretaciones. No añadir originales ni bases generadas a commits.

## Preparación de los datos

### Primer EDA e integración de los originales

El [EDA inicial](EDA/EDA_Flex.ipynb) se realizó con una base que integramos manualmente a partir de los dos originales. [preprocesamiento_eda.ipynb](Preprocesamiento/preprocesamiento_eda.ipynb) documenta y reproduce esa preparación para que pueda revisarse el origen del análisis.

**Sí se reproduce la base del EDA.** `datos_preprocesados.xlsx` es el resultado de esa reproducción. La ejecución documentada dio **cero diferencias en los campos comprobados** contra `Datos_Limpios.xlsx`. La comprobación incluye las tablas de eventos, atributos y claves indicados en el notebook; los resúmenes se recalculan y verifican. No se afirma igualdad binaria de ambos Excel ni igualdad con valores de fórmulas que la referencia no tenía guardados.

**`equivalencias.csv` sí es necesario:** contiene 832 correspondencias de nombres y categorías para reproducir las decisiones manuales del primer EDA. Se conserva como entrada versionada del preprocesamiento del EDA. No es un reporte sobrante ni se utiliza en el mapeo Q–AB o en `Preprocesamiento.ipynb`.

[Preprocesamiento.ipynb](Preprocesamiento/Preprocesamiento.ipynb) realiza una integración independiente: limpia formatos, convierte fechas y duraciones y relaciona paros con tickets sin multiplicar filas. Conserva faltantes, procedencia y señales de revisión, sin eliminar automáticamente eventos por durar cero o más de 24 horas. Su Excel local contiene `Paros` (10,167 registros), `Tickets` (11,146), `Historico` (14,028), `Incidencias` y `Fuentes`. Estos conteos representan registros, no necesariamente fallas distintas.

### Registros mensuales de operación

[Preprocesamiento_operación.ipynb](Preprocesamiento/Preprocesamiento_operación.ipynb) reúne los diez archivos de enero a octubre de 2026. Conserva los campos originales, archivo y fila de procedencia; aparta 229 filas sin evento y prepara **87,520 registros para 99 nombres de máquina**. El resumen tiene **990 combinaciones máquina-mes**.

Se señalan fechas inválidas, solapamientos, posibles recortes mensuales e inconsistencias de `Uptime`. Los valores problemáticos no se reemplazan silenciosamente por cero. `Uptime` describe un intervalo posterior al paro de su fila y presenta anomalías; **no se utiliza como característica de la predicción**. Tampoco se interpreta automáticamente un intervalo sin paro como producción efectiva.

El archivo preparado conserva detalle y controles. La unión de tramos en episodios, las ventanas semanales, las características y la etiqueta final se construyen después, dentro del notebook de predicción.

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
| F1 macro | 0.106 | Resume el desempeño dando el mismo peso a cada categoría presente en prueba. |
| F1 ponderado | 0.356 | Resume el desempeño dando más peso a las categorías con más ejemplos en prueba. |

El ejercicio está implementado y evaluado. F1 combina qué tan correctas son las predicciones de una categoría y cuántos de sus ejemplos se recuperan; va de 0 a 1 y no equivale al porcentaje de aciertos. El desempeño varía entre categorías y las sugerencias requieren revisión humana. La evaluación es exploratoria y sus porcentajes no representan la confianza de cada respuesta.

La [explicación del mapeo](Mapeo/explicación_mapeo.qmd) desarrolla estas medidas con ejemplos. El [reporte del mapeo](Entregables/Reporte%20Mapeo%20columna%20Q%20a%20AB.pdf) presenta el procesamiento, el algoritmo y sus resultados. El notebook conserva las tablas de detalle y sugerencias en memoria, con instrucciones para consultarlas, sin exportar archivos adicionales. No sobrescribe AB ni utiliza automáticamente sus propias sugerencias como etiquetas verificadas.

## Predicción de paros técnicos

**Versión vigente:** [Predicción_paros_árbol.ipynb](Downtime/Predicción_paros_árbol.ipynb). Es la única fuente de métricas y conclusiones de predicción en este README y la versión que debe utilizarse para el reporte final. `Downtime.ipynb` y `Predicción_fallas.ipynb` se conservan únicamente como versiones antiguas; sus resultados no forman parte del análisis final aquí documentado.

[Predicción_paros_árbol.ipynb](Downtime/Predicción_paros_árbol.ipynb) responde: **al inicio de una semana, ¿se registrará un nuevo paro técnico de esta máquina durante los siguientes siete días?** Se emite una predicción cada lunes a las 00:00 para máquinas sin un paro en curso y con cobertura evaluable.

Siete días es una decisión del equipo para explorar un margen de planificación semanal; no es un plazo validado por Flex ni garantiza avisar con siete días de anticipación. Se predice la presencia de un evento en esa ventana, no su fecha u hora exactas.

### Definición y características

La etiqueta utiliza cinco motivos originales: falla de equipo, falla de equipo por automatización, mantenimiento correctivo y fallas de mantenimiento o automatización durante un cambio de modelo. Es una definición operativa explícita, no un diagnóstico independiente de todas las fallas físicas.

El notebook une tramos consecutivos para evitar contar una continuación como un nuevo paro. Toma el primer motivo del episodio y señala inicios inciertos en límites mensuales. Excluye ventanas que dependen de meses con cronología inválida o de una máquina ya detenida.

Cada ejemplo utiliza **28 días anteriores** y seis características de episodios ya terminados:

- Cantidad de paros totales en los últimos 7 y 28 días.
- Cantidad de paros técnicos en los últimos 7 y 28 días.
- Horas de paro dentro del historial de 28 días.
- Días desde un inicio técnico reciente; 29 indica que no hubo uno en ese historial.

No se usan nombres de máquina como predictores, motivos futuros, totales del mes corriente ni información del evento que se intenta anticipar. La ausencia de un evento registrado no equivale a confirmar que una máquina estaba sana.

### División temporal y selección

| Etapa | Período reservado de 2026 | Ejemplos |
| --- | --- | --- |
| Entrenamiento | Febrero–junio | 507 |
| Validación | Julio–agosto | 216 |
| Prueba | Septiembre–octubre | 187 |

La división es por fechas, no al azar. Se apartan **74 ejemplos** cuyas etiquetas no estarían disponibles al comenzar la siguiente etapa. Validación sirve para seleccionar el método y prueba para evaluarlo después de esa selección. Las mismas máquinas pueden aparecer en períodos distintos: se evalúan fechas futuras de máquinas con historial, no equipos nuevos.

Se entrenan **seis árboles de decisión de clasificación**: profundidades 2, 3 y 4, con y sin pesos equilibrados y un mínimo de 30 ejemplos por hoja. La profundidad limitada mantiene reglas fáciles de revisar y el mínimo por hoja evita decisiones apoyadas en muy pocos registros. Los pesos equilibrados dan más importancia durante el aprendizaje a la clase menos frecuente, sin inventar ejemplos.

Se elige el mejor **entre esos árboles** usando exactitud balanceada en validación: el promedio del acierto en semanas con evento y sin evento. Así se evita premiar únicamente a la clase más frecuente. En empate se prefiere menor profundidad y después pesos normales. La prueba no se utiliza para elegir estos parámetros.

El seleccionado tiene **profundidad máxima 4 y pesos equilibrados**, con exactitud balanceada de **0.589 en validación**. Se entrena de nuevo con **756 ejemplos anteriores a septiembre**, cuyas etiquetas ya estaban disponibles en ese corte. Esto recupera algunas semanas apartadas en el corte previo y permite aprender con más pasado. El árbol final tiene seis hojas.

Como comprobación breve, se compara con responder siempre la clase más frecuente del pasado, que en este caso equivale a alertar siempre. Esta referencia **no sustituye al árbol ni participa en su selección**; permite saber si el modelo aporta algo más que aprovechar la frecuencia del evento.

### Resultados de prueba

La prueba contiene **187 semanas-máquina: 177 con evento y diez sin evento**. Esa diferencia explica por qué alertar siempre puede alcanzar un porcentaje alto de aciertos sin distinguir las dos situaciones.

| Método | Aciertos | Exactitud balanceada | Precisión de alertas | Detección de semanas con evento | F1 |
| --- | --- | --- | --- | --- | --- |
| **Árbol seleccionado** | **72.7%** | **0.667** | **97.0%** | **73.4%** | **0.836** |
| Alertar siempre (referencia) | 94.7% | 0.500 | 94.7% | 100% | 0.973 |

| Respuesta del árbol | Casos | Interpretación |
| --- | --- | --- |
| Alertas acertadas | 130 | Se emitió alerta y hubo un evento registrado. |
| Falsas alarmas | 4 | Se emitió alerta y no hubo un evento registrado. |
| Omisiones | 47 | Hubo un evento registrado sin alerta. |
| Semanas sin evento correctamente identificadas | 6 | No se emitió alerta y no hubo evento registrado. |

El árbol detectó **130 de 177 semanas con evento (73.4%)** y reconoció **6 de 10 semanas sin evento (60%)**. El promedio de ambos porcentajes es su exactitud balanceada de **0.667**. Emitió 134 alertas, de las cuales 130 fueron acertadas: por eso su precisión es 97.0%. Esa precisión no equivale al porcentaje total de aciertos ni a una probabilidad garantizada para cada alerta.

**El árbol mejora la exactitud balanceada y reduce las falsas alarmas de diez a cuatro, pero omite 47 semanas con evento.** No es mejor en todas las medidas: su acierto total y detección son menores que los de alertar siempre. Sin conocer el costo de una omisión y de una falsa alarma, no puede afirmarse que ese intercambio sea conveniente para Flex ni que el modelo esté listo para uso operativo.

El notebook incluye gráficas, revisión de errores por fecha, reglas del árbol y la función **`predecir_paro(...)`**, que devuelve 1 (alerta) o 0 (sin alerta). Recibe las seis características históricas de una semana ya preparada y validada. No construye datos nuevos ni comprueba por sí sola su cobertura: antes deben aplicarse los pasos del notebook. Una respuesta 0 no confirma que la máquina esté sana.

## Alcance y limitaciones

- **Disponibilidad de información:** se supone que las fechas y motivos de episodios cerrados ya estaban disponibles al predecir; no hay un historial de captura que lo demuestre.
- **Selección retrospectiva:** se revisan meses completos para aceptar ventanas. Un problema conocido al final del mes puede excluir una semana anterior, lo que puede introducir sesgo de selección aunque esos datos futuros no entren al modelo.
- **Cobertura e identidad:** ausencia de registros no demuestra operación normal; los nombres de máquina se consideran estables sin una validación independiente de identidad física.
- **Evaluación limitada:** hay solo diez casos negativos y seis fechas con ejemplos de prueba. Semanas de una misma máquina comparten historial; no son observaciones totalmente independientes.
- **Reutilización de la prueba:** estas fechas ya se habían examinado en un ejercicio previo. La selección entre árboles utiliza validación, pero la evaluación actual es adicional, no una prueba nueva e intacta. Se necesitan datos posteriores para confirmar el resultado; no se deben elegir cambios repitiendo pruebas sobre estas mismas fechas.

La separación temporal y el uso de antecedentes protegen contra fugas directas de información, pero la evaluación depende de supuestos de disponibilidad y selección. **No equivale a una prueba en producción.** El notebook vigente explica la división, los controles y estas reservas, especialmente en las secciones 5, 6, 8 y 12.
