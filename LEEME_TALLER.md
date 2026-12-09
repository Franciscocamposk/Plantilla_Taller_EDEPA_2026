# Taller EDEPA 2026: generación parametrizada de prácticas

Carpeta de trabajo para los participantes. Todos los nombres de `lista_estudiantes_ficticia.xlsx` son inventados.

## Contenido

| Archivo | Para qué sirve |
|---|---|
| `generar_estadistica.py` | Generador de estadística descriptiva (3 preguntas) |
| `generar_probabilidad.py` | Generador de probabilidad (4 preguntas) |
| `generar_mi_practica.py` | **Plantilla** para construir su propio generador (ejemplo: porcentajes) |
| `verificar_instalacion.pyw` | Comprueba requisitos y genera PDF de prueba sin modificar sus resultados |
| `pruebas.py` | Pruebas automáticas de los cálculos |
| `lista_estudiantes_ficticia.xlsx` | Lista de prueba (19 nombres inventados; encabezado «Nombre» en la fila 3) |
| `ejemplos/` | Los cuatro PDF de la ejecución con semilla 2026, para comparar |

## Antes del taller

1. Instale Python 3 y una distribución de LaTeX con pgfplots (MiKTeX o TeX Live).
2. Instale las librerías: `pip install pandas openpyxl jinja2`
3. Compruebe los requisitos y la generación de PDF: abra `verificar_instalacion.pyw`.
4. Compruebe los cálculos: `python pruebas.py` debe terminar con `OK`.

En Windows, puede abrir la ventana de verificación sin terminal con doble clic en `verificar_instalacion.pyw`. Déjelo junto a `generar_mi_practica.py`.

## Durante el taller

1. Ejecute `python generar_estadistica.py`, elija `lista_estudiantes_ficticia.xlsx` y revise los dos PDF de `practicas_estadistica/`: prácticas y soluciones. La primera página de las soluciones es la hoja de respuestas.
2. Haga lo mismo con `python generar_probabilidad.py`.
3. Compare una práctica con su solución y con la fila correspondiente de la hoja de respuestas.

## Construir su propio generador

No necesita saber programar: comparta con ChatGPT el archivo `generar_mi_practica.py`, describa el ejercicio (tema, datos que cambian y sus rangos, preguntas y forma de la solución) y pídale el archivo completo. Si aparece un error, péguelo en la conversación y pida la corrección. Nunca comparta la lista de estudiantes. La sección 5.2 de la guía trae un ejemplo de instrucción.

Para revisar lo que entregue ChatGPT, conviene conocer las partes de `generar_mi_practica.py`, marcadas con `EDITAR`:

1. **`CONTEXTOS`**: situaciones cerradas con sus rangos de valores.
2. **`datos_estudiante`**: genera los datos y calcula la solución. Las claves del diccionario son las variables que usa la plantilla (`{{ total }}`, `{{ porcentaje }}`…). Pase por `esc()` todo texto que vaya a LaTeX.
3. **`CLAVE`**: columnas de la hoja de respuestas, que aparece al inicio del PDF de soluciones.

Luego edite el texto LaTeX de `PLANTILLA` dentro del mismo archivo: el enunciado va en el bloque `practicas` y la solución en el bloque `soluciones`. Ejecute `python generar_mi_practica.py`; los PDF aparecen en `practicas_mi_practica/`.

Consejos:

- Cambie una cosa a la vez y vuelva a ejecutar.
- La semilla queda impresa al pie de las soluciones: con la misma semilla y la misma lista se obtienen los mismos números.
- Si un PDF no aparece, abra el `.log` de la carpeta de salida y busque la primera línea que empieza con `!`.

## Lista de cotejo para revisar su ajuste

| Criterio | Sí | No | Observaciones |
|---|---|---|---|
| El objetivo de aprendizaje de la pregunta sigue siendo el mismo. | | | |
| El contexto es pertinente para el grupo y sus unidades son claras. | | | |
| Los rangos producen datos verosímiles para el contexto. | | | |
| La consigna nombra la medida o la probabilidad que se pide. | | | |
| La solución coincide con el enunciado en al menos tres estudiantes revisados. | | | |
| La moda, la mediana y el redondeo siguen la convención declarada. | | | |
| Las probabilidades aparecen como fracción simplificada y decimal. | | | |
| La ejecución registra la semilla y `python pruebas.py` termina sin fallos. | | | |

## Uso con un curso real

Use la lista real de su grupo solo en su computadora. No la comparta ni la envíe a servicios externos.
