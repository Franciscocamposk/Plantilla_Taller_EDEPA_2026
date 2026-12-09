# Plantilla para construir un generador propio
# Edite las partes marcadas con "EDITAR", incluida la plantilla LaTeX.
# Ejecutar con: python generar_mi_practica.py
import os # Libreria para manejar directorios
import random # Libreria para generar numeros aleatorios

import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog

import pandas as pd
from jinja2 import Environment

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PLANTILLA = r"""%% Plantilla mínima Jinja2+LaTeX para un generador propio.
%% Variables: las que devuelve datos_estudiante() en generar_mi_practica.py, más modo, primero, ultimo y semilla.
%% El bloque "primero" emite el preámbulo una sola vez; "ultimo" cierra \end{document}.
{% if primero -%}
\documentclass[11pt]{article}
\usepackage[spanish]{babel}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}  %% comillas « » y acentos correctos
\usepackage{amsmath}
\usepackage{longtable, array, pdflscape}  %% hoja de respuestas al inicio de las soluciones
\usepackage{geometry}
\usepackage{fancyhdr}
\geometry{margin=2cm}
\pagestyle{fancy}
\fancyhf{}
\lhead{\small MI PR\'ACTICA}                       %% EDITAR: encabezado
\rhead{\small \today}
{% if modo == 'soluciones' %}\lfoot{\scriptsize Semilla: {{ semilla }}}{% endif %}  %% permite repetir la ejecución
\setlength{\headheight}{15pt}
\setlength{\parindent}{0pt}
\begin{document}
{{ clave_tex }}          %% vacío en las prácticas; en las soluciones, la hoja de respuestas
{%- endif %}

\begin{center}
    {\Large \textbf{Práctica de porcentajes}}\\[0.3em]   %% EDITAR: título
    {\normalsize Estudiante: \textbf{\underline{ {{ estudiante }} }} }
\end{center}

\noindent\textbf{Indicador:} Calcular e interpretar porcentajes a partir de frecuencias.   %% EDITAR: indicador

\vspace{0.3cm}

{% if modo == 'practicas' %}                       %% ---------- ENUNCIADO ----------

%% EDITAR: redacte la pregunta con las variables de datos_estudiante()
\textbf{1. } En una encuesta a {{ total }} {{ poblacion }}, {{ k }} {{ rasgo }}.
\begin{enumerate}
\item[a)] ¿Qué porcentaje de los encuestados {{ rasgo }}?
\item[b)] ¿Qué porcentaje no cumple esa condición?
\item[c)] Redacte una frase que comunique el resultado a la comunidad.
\end{enumerate}

{% else %}                                         %% ---------- SOLUCIÓN ----------

\textbf{1. Solución}
\begin{enumerate}
\item[a)] $\dfrac{ {{ k }} }{ {{ total }} } \cdot 100 {{ signo }} {{ porcentaje_tex }}\,\text{\%}$
\item[b)] $100 - {{ porcentaje_tex }} {{ signo }} {{ complemento_tex }}\,\text{\%}$
\item[c)] Respuesta abierta. Por ejemplo: «El {{ porcentaje }}\,\% de los {{ poblacion }} encuestados {{ rasgo }}».
\end{enumerate}

{% endif %}

{% if not ultimo %}\newpage{% endif %}             %% salto entre estudiantes, no después del último
{% if ultimo %}
\end{document}
{% endif %}
"""
JINJA = Environment()
LATEX_TR = str.maketrans({  # str.translate: un pase; evita .replace encadenados
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
    "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "<": r"\textless{}", ">": r"\textgreater{}",
})

def esc(t):
    return str(t).translate(LATEX_TR)  # escapa caracteres especiales LaTeX

def num(x, dec=2):
    return str(int(x)) if float(x).is_integer() else f"{x:.{dec}f}".replace(".", ",")

OUTPUT_DIR = os.path.join(SCRIPT_DIR, "practicas_mi_practica")

# EDITAR 1. Contextos cerrados: (poblacion encuestada, caracteristica, minimo y maximo de encuestados)
CONTEXTOS = [
    ("estudiantes de un colegio", "viajan en autobús", 40, 120),
    ("visitantes de un parque nacional", "son extranjeros", 50, 200),
    ("familias de una comunidad", "tienen acceso a internet", 30, 90),
]

# EDITAR 2. Datos y solucion de cada estudiante: las claves del diccionario son las variables de la plantilla
def datos_estudiante(idx, nombre):
    poblacion, rasgo, lo, hi = random.choice(CONTEXTOS)
    total = random.randint(lo, hi)
    k = random.randint(1, total - 1)  # al menos uno con la caracteristica y uno sin ella
    p = k * 100 / total
    exacto = (k * 10000) % total == 0  # exacto si tiene a lo sumo dos decimales
    return {
        "estudiante": esc(nombre), "estudiante_id": f"e{idx}",
        "poblacion": esc(poblacion), "rasgo": esc(rasgo), "total": total, "k": k,
        "porcentaje": num(p), "porcentaje_tex": num(p).replace(",", "{,}"),
        "complemento_tex": num(100 - p).replace(",", "{,}"),
        "signo": "=" if exacto else r"\approx",
    }

# EDITAR 3. Columnas de la hoja de respuestas: (encabezado, funcion que toma los datos del estudiante)
CLAVE = [
    ("Encuestados", lambda d: str(d["total"])), ("Casos", lambda d: str(d["k"])),
    ("Porcentaje", lambda d: d["porcentaje"] + r"\,\%"),
]

def tabla_clave(estudiantes, columnas, semilla, titulo):
    cab = " & ".join([r"\textbf{Estudiante}"] + [rf"\textbf{{{h}}}" for h, _ in columnas])
    filas = "\n".join(" & ".join([d["estudiante"]] + [f(d) for _, f in columnas]) + r" \\ \hline"
                      for d in estudiantes)
    return "\n".join([
        r"\begin{landscape}",  # pdflscape: solo esta pagina va apaisada
        rf"\begin{{center}}\textbf{{\large Hoja de respuestas: {titulo}}}\\[0.2em] \small Semilla: {semilla}\end{{center}}",
        r"{\small\renewcommand{\arraystretch}{1.3}",
        rf"\begin{{longtable}}{{|>{{\raggedright\arraybackslash}}p{{5.2cm}}|{'c|' * len(columnas)}}}",
        r"\hline", cab + r" \\ \hline\endhead", filas, r"\end{longtable}}", r"\end{landscape}", r"\newpage"])

def leer_excel(path):
    df = pd.read_excel(path, header=None)
    for i, row in df.iterrows():
        if row.astype(str).str.contains("Nombre", case=False, na=False).any():
            df.columns = df.iloc[i]  # header sin volver a abrir el xlsx
            return df.iloc[i + 1:].reset_index(drop=True)
    return df

def compilar(archivo, carpeta=OUTPUT_DIR):
    base = ["pdflatex", "-interaction=nonstopmode", "-output-directory", carpeta]
    subprocess.run([*base, "-draftmode", archivo], capture_output=True, check=False)  # .aux rápido (LastPage)
    subprocess.run([*base, archivo], capture_output=True, check=False)  # PDF final con \pageref resuelto

def procesar_comun(excel_file, log, semilla=None, datos_fn=datos_estudiante,
             plantilla=PLANTILLA, carpeta=OUTPUT_DIR, sufijo="estadistica",
             clave=CLAVE, titulo_clave="Estadística descriptiva"):
    if semilla is None:
        semilla = random.randrange(1_000_000)
    random.seed(semilla)  # la semilla queda impresa en las soluciones para reproducir la ejecución
    log(f"Archivo: {os.path.basename(excel_file)} (semilla {semilla})")
    df = leer_excel(excel_file)
    if "Nombre" not in df.columns:
        log("Error: Sin columna 'Nombre'")
        return None
    # Generar los datos de los estudiantes
    estudiantes = []
    for idx, raw in df["Nombre"].items():  # solo columna Nombre (más barato que iterrows)
        nombre = str(raw).strip()
        if nombre and nombre.lower() != "nan":  # celdas vacías / "nan" string
            log(f"  {nombre}")
            estudiantes.append(datos_fn(idx, nombre))

    if not estudiantes:
        log("No se encontraron estudiantes.")
        return None
    # Crear el directorio de salida si no existe
    os.makedirs(carpeta, exist_ok=True)
    tpl = JINJA.from_string(plantilla)
    last = len(estudiantes) - 1  # ultimo -> \end{document} en el template
    hoja = tabla_clave(estudiantes, clave, semilla, titulo_clave)
    # Generar las practicas y las soluciones (estas comienzan con la hoja de respuestas)
    for modo in ("practicas", "soluciones"):
        archivo = os.path.join(carpeta, f"{modo}_{sufijo}.tex")
        with open(archivo, "w", encoding="utf-8") as f:
            f.write("\n".join(
                tpl.render({**d, "modo": modo, "primero": i == 0, "ultimo": i == last,  # primero: preámbulo
                            "semilla": semilla, "clave_tex": hoja if modo == "soluciones" else ""})
                for i, d in enumerate(estudiantes)
            ))
        log(f"Compilando {modo}...")
        compilar(archivo, carpeta)

    log("Listo.")
    return carpeta

def main(procesar_fn=procesar_comun, titulo="Generador - Estadística descriptiva"):
    root = tk.Tk()
    root.title(titulo)
    root.geometry("360x140")
    root.resizable(False, False)

    lbl = tk.Label(root, text="Sin archivo", font=("Segoe UI", 9), fg="gray")
    lbl.pack(pady=(15, 5))
    # Funcion para loguear en la UI
    def log_ui(msg, color="black"):
        root.after(0, lambda: lbl.config(text=msg, fg=color))  # UI solo en el hilo principal (Tk)
    # Funcion para trabajar con el archivo
    def trabajar(archivo):
        try:
            carpeta = procesar_fn(archivo, log_ui)
            if carpeta and sys.platform == "win32":
                try:
                    os.startfile(carpeta)
                except OSError:
                    pass
        except Exception as e:
            log_ui(f"Error: {e}", "red")
        finally:
            root.after(0, lambda: btn.config(state="normal"))

    # Funcion para seleccionar el archivo
    def seleccionar():
        f = filedialog.askopenfilename(
            parent=root, initialdir=SCRIPT_DIR,
            filetypes=[("Excel", "*.xlsx"), ("Todos", "*.*")],
        )
        if f:
            log_ui(os.path.basename(f))
            btn.config(state="disabled")
            threading.Thread(target=trabajar, args=(f,), daemon=True).start()  # no bloquear la GUI (pdflatex)
    # Boton para seleccionar el archivo
    btn = tk.Button(root, text="Seleccionar archivo", width=20, command=seleccionar)
    btn.pack(pady=4)
    # Mover la ventana al frente
    root.lift()
    root.attributes("-topmost", True)  # ventana al frente en Windows; se quita abajo
    root.after(250, lambda: root.attributes("-topmost", False))
    root.mainloop()

# Funcion para procesar el excel (reutiliza la lectura, el escape, la compilacion y la hoja de respuestas)
def procesar(excel_file, log, semilla=None):
    return procesar_comun(excel_file, log, semilla, datos_fn=datos_estudiante,
                       plantilla=PLANTILLA, carpeta=OUTPUT_DIR, sufijo="mi_practica",
                       clave=CLAVE, titulo_clave="Mi práctica")

# Main
if __name__ == "__main__":
    main(procesar, "Generador - Mi práctica")
