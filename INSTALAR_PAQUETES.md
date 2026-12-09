# Instalación de requisitos en Windows

## Librerías de Python

Con Python 3 instalado, abra PowerShell y ejecute:

```powershell
python -m pip install pandas openpyxl jinja2
```

Si `python` no se reconoce y tiene instalado el lanzador de Python, use:

```powershell
py -m pip install pandas openpyxl jinja2
```

La interfaz utiliza `tkinter`, que normalmente se incluye con Python para Windows. Si falta, modifique o reinstale Python incluyendo Tcl/Tk; no se instala con el comando anterior de `pip`.

## LaTeX

Instale [MiKTeX](https://miktex.org/download) o TeX Live. Después abra una nueva terminal y compruebe que LaTeX está disponible:

```powershell
pdflatex --version
```

El proyecto utiliza paquetes LaTeX como `babel` en español, `amsmath`, `pdflscape`, `siunitx`, `lastpage`, `tikz`, `pgfplots` y `enumitem`. El verificador intenta instalar los que faltan mediante MiKTeX o TeX Live y muestra cualquier error en su ventana.

## Comprobación

Haga doble clic en `verificar_instalacion.pyw`, situado junto a `generar_mi_practica.py`. La comprobación comienza automáticamente: instala las librerías Python faltantes y, en Windows, intenta instalar MiKTeX para el usuario mediante `winget` si no encuentra LaTeX. También instala los paquetes LaTeX necesarios y genera PDF de prueba en una subcarpeta nueva de `practicas_mi_practica`; la ruta aparece en la ventana y puede abrirla con el botón **Abrir carpeta**.

La instalación automática necesita Internet. La instalación de MiKTeX mediante `winget` acepta los acuerdos de su paquete y del repositorio. Si falta `winget`, hay restricciones o falla la instalación, la ventana indica el error; instale MiKTeX manualmente y vuelva a comprobar. Python con `tkinter` debe estar instalado antes de abrir el verificador.