# Generación parametrizada de prácticas de Estadística y Probabilidad

Material del taller del **IX Encuentro sobre Didáctica de la Estadística, la Probabilidad y el Análisis de Datos (EDEPA 2026)**.

Autores: Francisco Antonio Campos Sandí y Gerardo Córdoba Hernández.

Los generadores leen una lista de estudiantes desde Excel y producen, para cada estudiante, una práctica con datos propios y su solución paso a paso. Usan Python, Jinja2 y LaTeX. Cada generador entrega dos PDF:

- las **prácticas**;
- las **soluciones**, que comienzan con una **hoja de respuestas** para el docente.

Cada generador es un único archivo `.py` que incluye su plantilla LaTeX. Puede copiarlo por separado; necesita Python, las librerías indicadas abajo, una distribución de LaTeX y su lista Excel.

**Guía completa:** [Guía del taller](guia/Guia_Taller_EDEPA_2026.pdf).

## Requisitos

Necesita Python 3 con `tkinter`, las librerías `pandas`, `openpyxl` y `jinja2`, y una distribución de LaTeX como MiKTeX o TeX Live. Para instalar manualmente los requisitos, consulte [INSTALAR_PAQUETES.md](INSTALAR_PAQUETES.md).

## Inicio rápido

1. En Windows, abra `verificar_instalacion.pyw` con doble clic. Manténgalo junto a `generar_mi_practica.py`.
2. El verificador comienza automáticamente, comprueba los requisitos e intenta instalar solo los que faltan. Para descargarlos necesita Internet; si debe instalar MiKTeX con `winget`, acepta los acuerdos del paquete y del repositorio.
3. Al final genera una práctica y soluciones con datos ficticios. Los archivos quedan en una subcarpeta nueva de `practicas_mi_practica/`. Use **Abrir carpeta** en la ventana para revisarlos.
4. Ejecute el generador que necesite y seleccione un archivo Excel con una columna llamada `Nombre`. Puede usar `lista_estudiantes_ficticia.xlsx` para probar.

```bash
python generar_estadistica.py
python generar_probabilidad.py
python generar_mi_practica.py
```

Cada ejecución crea los archivos LaTeX y los PDF de prácticas y soluciones en su respectiva carpeta: `practicas_estadistica/`, `practicas_probabilidad/` o `practicas_mi_practica/`. La semilla aparece en las soluciones para ayudar a reproducir la ejecución.

Para ejecutar las pruebas automáticas de cálculos y del verificador:

```bash
python pruebas.py
```

## Su propio generador, sin saber programar

Puede adaptar `generar_mi_practica.py` o pedir ayuda a ChatGPT u otra IA. El archivo [PROMPT_CREAR_GENERADOR.txt](PROMPT_CREAR_GENERADOR.txt) contiene una instrucción reutilizable: complete el tema y adjunte el generador de estadística o probabilidad como base. No comparta listas reales. Revise las prácticas, las soluciones y la hoja de respuestas antes de utilizarlas.

## Contenido

| Archivo | Para qué sirve |
|---|---|
| `generar_estadistica.py` | Estadística descriptiva (3 preguntas) |
| `generar_probabilidad.py` | Probabilidad (4 preguntas) |
| `generar_mi_practica.py` | Plantilla para construir su propio generador (ejemplo: porcentajes) |
| `verificar_instalacion.pyw` | Comprueba e intenta instalar requisitos faltantes y guarda PDF de prueba |
| `INSTALAR_PAQUETES.md` | Comandos e instrucciones para instalar los requisitos |
| `PROMPT_CREAR_GENERADOR.txt` | Prompt para adaptar un generador a otro tema con ayuda de una IA |
| `pruebas.py` | Pruebas automáticas de los cálculos |
| `lista_estudiantes_ficticia.xlsx` | Lista de prueba: 19 nombres **inventados** |
| `ejemplos/` | Los cuatro PDF de una ejecución con semilla 2026 |
| `guia/` | Guía del taller en PDF y su fuente LaTeX |
| `LEEME_TALLER.md` | Resumen de la guía y lista de cotejo |

## Privacidad

Use la lista real de su grupo solo en su computadora: no la suba a este repositorio ni la envíe a servicios externos.
