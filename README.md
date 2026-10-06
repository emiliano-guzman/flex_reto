# Flex · TC3009C

Proyecto de análisis de mantenimiento y paros de equipos industriales. El objetivo del reto es anticipar fallas para apoyar la planeación del mantenimiento.

## Estado del proyecto

El repositorio contiene datos preparados, un análisis exploratorio (EDA) y entregables de análisis. **Todavía no contiene un modelo predictivo ni un proceso reproducible de preprocesamiento.**

La revisión del 5 de octubre de 2026 concluye que `Datos_Limpios.xlsx` es una base útil para explorar el historial de mantenimiento, pero requiere resolver la identidad de los equipos, las reglas de depuración y la definición del evento objetivo antes de entrenar un modelo que anticipe fallas. Los resultados descriptivos no demuestran capacidad predictiva.

## Estructura

```text
Datos/
  Datos_Limpios.xlsx
EDA/
  EDA_Flex.ipynb
Entregables/
  Documento_analisis.pdf
  EDA_codigo.pdf
README.md
```

## Fuentes y cobertura

Los originales revisados fueron `Resumen Downtime Current.xlsx` y `Clasificacion de Tickets 2021.xlsm`. No están incluidos en el estado actual del repositorio. Los nombres de los archivos y de algunas pestañas no representan sus fechas reales.

| Tabla preparada | Registros | Procedencia y cobertura |
| --- | ---: | --- |
| `Tickets_2025_2026` | 11,107 | Pestaña `Data` del archivo de tickets. Aperturas del 01/01/2025 al 24/08/2026. |
| `Downtime_2025_2026` | 10,161 | Pestaña `2024` del archivo de downtime. Inicios del 02/01/2025 al 23/08/2026. |
| `Tickets_2020_2023` | 14,028 | 12,551 tickets de la caché de una tabla dinámica del original y 1,477 de la pestaña `2020-2021`. Contiene 2020, enero–octubre de 2021 y enero–febrero de 2023. |
| `Assets` | 918 | Grupos de equipo/celda con atributos y fórmulas de resumen. No equivalen necesariamente a 918 máquinas físicas. |
| `Monthly_Summary` | 20 meses | Enero de 2025 a agosto de 2026, más una fila de total y una nota. Agosto es parcial. |

No se debe interpretar el histórico como una observación continua de 2020 a 2026: faltan períodos completos y cambian los esquemas de captura.

## Qué se verificó de la limpieza

Se compararon los datos preparados con las tablas fuente, se revisó la caché histórica y se recalcularon duraciones, fechas, enlaces y separaciones temporales. No se modificaron los libros ni se entrenó un modelo.

- Los 11,107 identificadores de tickets recientes existen en el original y conservan su fecha de apertura. De 11,150 filas fuente se eliminaron 38 repeticiones de identificador y cinco identificadores no estándar. La exclusión de estos últimos requiere una regla documentada, especialmente el valor `11494350`.
- Los 10,161 paros conservan combinaciones de celda, inicio y fin presentes en el original. Sus duraciones coinciden con `(fin - inicio)` al redondear a cuatro decimales. Esta operación corrige al menos una duración numérica incorrecta del original.
- Los conteos y las horas de paro enlazados a los tickets coinciden con las agregaciones de la tabla de paros preparada.
- Los campos de año, mes, año-mes, hora y semana ISO coinciden con las fechas en las tres tablas de eventos.
- Las separaciones entre tickets coinciden al excluir cancelados. Las separaciones entre paros coinciden para intervalos no negativos; dos solapamientos quedaron como nulos.
- Los 12,551 identificadores históricos recuperados de la caché existen en el original. La caché contiene una fila adicional vacía.

Estas comprobaciones respaldan partes importantes de la transformación. No sustituyen un script con las reglas completas ni validan automáticamente cada decisión de clasificación.

## Problemas pendientes

### Identidad del equipo

`Asset` combina tipo de equipo y celda. En los tickets recientes, **415 de los 898 valores de `Asset` contienen más de un `Equipment ID`**, y 184 identificadores aparecen en más de un `Asset`. Por ejemplo, `Fixture - Caifanes` agrupa distintas herramientas OTT. Esto puede reflejar equipos móviles, agrupaciones o errores de captura: requiere validación con el catálogo real.

Por tanto, los intervalos calculados por `Asset` no deben llamarse tiempo entre fallas de una máquina física sin reconciliar primero la identidad. `Equipment ID` es un candidato a identificador, pero también necesita validación.

### Duplicados ambiguos

Los paros pasan de 10,167 a 10,161 filas mediante seis coincidencias de celda/inicio/fin. Cinco pares enfrentan una fila con ticket y otra sin ticket. El sexto contiene **dos equipos y tickets diferentes**:

- Celda `Las Americas`, inicio `2025-11-30 01:19:34.240`.
- `REQ-1633665`: `Cargador - Las Americas`.
- `REQ-1633540`: `IMM - Las Americas`.
- La tabla preparada conserva únicamente el segundo, como `STOP-05894`.

No puede concluirse que sean el mismo evento solo por compartir celda y horario. Debe preservarse el conflicto hasta validarlo, evitando tanto perder eventos como contar dos veces un mismo paro de producción.

### Un paro no siempre es una falla técnica

La categoría `Corrective failure` contiene 1,377 registros cuya clasificación `Corrective?` es `Not corrective`. Son campos de procedencias distintas y no constituyen una etiqueta de falla ya validada.

El filtro del EDA elimina suministro externo y limpieza de tornillo, pero conserva 9,668 paros, de los cuales 1,930 están clasificados como no correctivos y 1,344 no tienen clasificación. Este conjunto describe paros relacionados con equipos; aún no define de forma inequívoca la falla que se pretende anticipar.

### Faltantes y cruces

- 1,774 paros no tienen ticket y 1,085 tienen un `Asset` que comienza con `Unknown`.
- Tres paros con ticket no encuentran ese ticket en la tabla reciente.
- Tres enlaces tienen distintos valores de `Asset` entre ticket y paro. No deben resolverse por suposición.
- Falta `Subsystem` en 5,059 paros. En agosto de 2026 la proporción alcanza aproximadamente 99.7%.
- Los nombres de algunas columnas originales están desalineados con su contenido. Por ejemplo, `Assignment status` se corresponde con la columna original `time 24`. La interpretación de `Cost (as recorded)` como costo todavía requiere confirmación del diccionario fuente.

### Fórmulas y reproducibilidad

`Assets` y `Monthly_Summary` contienen fórmulas sin resultados guardados en el archivo auditado. Al leerlas con pandas, las métricas aparecen vacías. Deben recalcularse en una copia o reconstruirse desde las tablas de eventos antes de utilizarlas.

No se encontró un notebook o script de limpieza en el árbol ni en el historial Git local revisado. No se puede determinar si la preparación fue manual o automatizada. Se necesita documentar los mapeos de nombres y categorías, la resolución de duplicados, el tratamiento de valores ausentes y las inferencias de tipo de equipo.

## Alcance del EDA

`EDA/EDA_Flex.ipynb` describe volumen, faltantes, duración de paros, tendencias mensuales y concentraciones por equipo y clase de falla. Lee las tablas recientes y `Assets`, sin incorporar el histórico de 2020–2023 al análisis principal.

Las tres tablas que lee coinciden, en valores cargados, con las del archivo agregado junto al EDA en el commit `5384c37`. Esto respalda su correspondencia con la versión actual; no implica que se haya ejecutado de nuevo todo el notebook en esta revisión.

Para ejecutarlo se requieren Python, Jupyter, pandas, matplotlib y openpyxl. La celda de carga usa `DATA_PATH = "Datos_Limpios.xlsx"`, pero el libro está en `Datos/`. Desde un kernel con directorio de trabajo `EDA/`, cambiarla por:

```python
from pathlib import Path
DATA_PATH = Path("../Datos/Datos_Limpios.xlsx")
```

Si se ejecuta desde la raíz del repositorio, usar `Path("Datos/Datos_Limpios.xlsx")`. El notebook no fue modificado en esta revisión.

## Viabilidad de un modelo posterior

**Hay información para preparar y evaluar un primer modelo basado en historial, pero el Excel actual todavía no es una tabla de entrenamiento lista.** Un objetivo posible, pendiente de acuerdo con Flex, es estimar si un equipo presentará una falla no planeada dentro de las próximas 24 horas o siete días. La calidad predictiva solo podrá establecerse mediante evaluación temporal.

Antes de entrenar se necesita:

1. Definir equipo físico, falla objetivo, instante de predicción y horizonte.
2. Resolver los conflictos de identidad y deduplicación y guardar un preprocesamiento reproducible.
3. Construir observaciones por equipo y fecha, incluyendo períodos sin falla únicamente cuando se confirme cobertura del registro y operación/exposición del equipo. La ausencia de un ticket no demuestra funcionamiento normal.
4. Calcular características con información disponible antes del instante de predicción: conteos históricos, tiempo desde la última falla conocida y duraciones de paros ya terminados.
5. Separar entrenamiento, validación y prueba por tiempo. Respetar el horizonte al construir etiquetas y tratar el final de observación como censurado cuando no exista seguimiento suficiente.

No usar para anticipar el mismo evento su duración final, fecha de cierre, reparación, notas de cierre, clasificación posterior ni agregados de `Assets` construidos con todo el período. Tampoco usar el inicio de la falla como si fuera una señal anterior a ella. Un intervalo entre registros no equivale a horas efectivas de operación.

El material revisado contiene registros de mantenimiento y paros, no series de sensores ni un calendario completo de operación. Por ello, todavía no permite afirmar que pueda estimarse una fecha exacta de falla o la vida útil restante de una máquina.
