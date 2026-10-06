# Preprocesamiento en un solo notebook

El proceso completo está en **`Preprocesamiento.ipynb`**: lectura, limpieza, reglas, cruces, cálculos, comprobaciones y exportación. Cada bloque tiene una explicación antes del código y una interpretación después del resultado. No hay que abrir ni ejecutar scripts `.py` ni editar configuraciones `.json`.

## Archivos que se conservan

| Archivo | Para qué sirve |
| --- | --- |
| `Preprocesamiento.ipynb` | Ejecutar y entender todo el proceso de principio a fin. |
| `equivalencias.csv` | Consultar las 832 equivalencias de nombres y categorías. Es una tabla de datos, no código. Evita insertar cientos de correspondencias dentro de una celda. |
| `requirements.txt` | Instalar las versiones de las librerías utilizadas. |
| `README.md` | Instrucciones breves de uso y alcance. |

Los dos `.py` anteriores y los dos JSON de configuración se retiraron: sus operaciones, reglas y comprobaciones ahora están en el notebook. Las funciones pequeñas que se repiten están definidas allí mismo; la preparación de cada tabla se muestra paso a paso.

## Cómo ejecutarlo

1. Mantener los originales en la carpeta local `Originales/` de la raíz, excluida de Git:
   - `Resumen Downtime Current.xlsx`
   - `Clasificacion de Tickets 2021.xlsm`
2. Instalar las dependencias en el entorno del notebook: `python -m pip install -r Preprocesamiento/requirements.txt`. Se probaron con Python 3.12. El editor necesita un kernel de Jupyter.
3. Abrir el notebook desde la raíz de `flex_reto` o desde `Preprocesamiento/`. Si los originales están en otro lugar, cambiar `ORIGINALES` en la primera celda.
4. Reiniciar el kernel y ejecutar todas las celdas de arriba hacia abajo. Un `assert` detiene el proceso si no se cumple una comprobación.
5. Revisar `Datos/datos_preprocesados.xlsx` y los CSV locales de `Preprocesamiento/reportes/`. El archivo manual `Datos/Datos_Limpios.xlsx` no se sobrescribe.

La base manual solo se lee al final para comparar. Si no está disponible, el proceso puede generar la salida y hacer controles internos, pero no confirmar que reproduce el EDA.

## Reglas que quedan a la vista

- La asignación de columnas está escrita dentro de cada bloque. Algunos encabezados originales están desplazados; por eso se usan posiciones verificadas.
- Las equivalencias se reconstruyeron comparando originales y referencia. No constituyen un catálogo oficial de Flex y requieren validación semántica.
- Las excepciones para los tickets `REQ-1732864` y `REQ-1756815` se explican en la celda de selección de tickets. Se conserva una fila existente en el original, sin inventar valores.
- La deduplicación de paros por celda/inicio/fin reproduce el EDA. El caso de Las Americas sigue siendo ambiguo porque involucra un cargador y una IMM; ambas filas fuente quedan en el reporte de repetidos.
- La duración se calcula con las fechas. Los intervalos negativos se dejan nulos y se reportan como solapamientos. Los IDs de paro se numeran por orden cronológico y pueden cambiar si se agregan registros anteriores.
- El histórico de 2020–2021 se extrae de la caché XML de una tabla dinámica del original. Esta es la parte más técnica del archivo y se explica en dos bloques; no se ejecutan macros.

## Qué se verifica

Los controles de integridad y trazabilidad se ejecutan en las celdas, sin un archivo de pruebas aparte. Se comprueban claves, fechas, duraciones, sumas, registros fuente y conservación de conflictos.

La comparación con el EDA revisa todos los valores de las tres tablas de eventos, con tolerancias de 1 ms en fechas y 1e-8 en números; los textos deben coincidir exactamente. También revisa los seis atributos de `Assets` y las claves mensuales. Las métricas de la referencia tienen fórmulas sin resultados guardados: se recalculan y se concilian con los eventos, no se afirma equivalencia con valores históricos inexistentes.

Después de exportar, el notebook vuelve a leer las cinco hojas y las compara con las tablas en memoria. La salida conserva 11,107 tickets recientes, 10,161 paros y 14,028 tickets históricos. Los resúmenes se guardan como valores legibles con Python. No se busca igualdad binaria entre los Excel.

Los reportes CSV incluyen diferencias, controles, incidencias, descartes y trazabilidad hasta la fila o registro XML fuente. `huellas_fuentes.csv` identifica originales y catálogo mediante SHA-256. `ejecucion.csv` registra versiones de librerías y que la base aún no está lista para modelar. Los reportes permanecen fuera de Git.

## Límites y preguntas pendientes

Según la aclaración del equipo, los tickets son registros de reparaciones. No contamos con períodos confirmados de operación normal por máquina. Un ticket no equivale necesariamente a una falla y la ausencia de un ticket no demuestra funcionamiento normal. Los intervalos son tiempos entre registros, no horas operativas ni tiempo entre fallas validado.

Preguntaremos a Flex qué esperan resolver con estas fuentes, cómo se relacionan tickets y fallas, qué equipos y períodos están cubiertos, si se registran todas las fallas y qué campos se conocen antes del diagnóstico/cierre. Si debemos trabajar solo con estos archivos, el objetivo tendrá que ajustarse a lo que permitan observar.

**Esta etapa solo reproduce y documenta el EDA. No crea etiquetas predictivas ni conjuntos de entrenamiento, validación o prueba; tampoco entrena modelos.** Reproducir una decisión manual no prueba que sea correcta para modelar.
