# Generador de practicas y soluciones de estadistica descriptiva
from collections import Counter
import os # Libreria para manejar directorios
import random # Libreria para generar numeros aleatorios
import subprocess # Libreria para ejecutar comandos del sistema
import sys # Libreria para manejar sistemas operativos
import threading # Libreria para manejar hilos
import tkinter as tk # Libreria para crear interfaces graficas
from tkinter import filedialog # Libreria para manejar archivos

import pandas as pd # Libreria para manejar datos
from jinja2 import Environment # Libreria para manejar plantillas
# Directorio de scripts y directorio de salida
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # no depende del cwd
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "practicas_estadistica")
PLANTILLA = r"""%% Template Jinja2+LaTeX. Variables: estudiante, contexto/muestra/sol{1,2,3}_*, modo, primero, ultimo.
%% El bloque "primero" emite el preámbulo una sola vez; "ultimo" cierra \end{document}.
{% if primero -%}
\documentclass[10pt]{article}
\usepackage[spanish]{babel}
\usepackage[utf8]{inputenc}
\usepackage{amsmath}    %% \dfrac, \bar, ecuaciones
\usepackage{longtable, array, pdflscape}  %% hoja de respuestas al inicio de las soluciones
\usepackage{fancyhdr}   %% header/footer personalizados
\usepackage{siunitx}
\usepackage{lastpage}   %% \pageref{LastPage} para "X de N"
\usepackage{geometry}
\usepackage{xcolor}
\usepackage{tikz}
\usepackage{pgfplots}   %% gráfico de barras pregunta 3
\usepackage{enumitem}   %% enumerate compacto en soluciones

\pgfplotsset{compat=1.18}
\geometry{top=1.5cm, bottom=1.5cm, left=1.2cm, right=1.2cm}

\pagestyle{fancy}
\fancyhf{}
\lhead{\small ESTAD\'ISTICA}                       %% \'I = Í (acento sobre la I)
\rhead{\small \today}
\renewcommand{\headrulewidth}{0.5pt}
\rfoot{\thepage\ de \pageref{LastPage}}            %% requiere 2 pasadas de pdflatex
{% if modo == 'soluciones' %}\lfoot{\scriptsize Semilla: {{ semilla }}}{% endif %}  %% permite repetir la ejecución
\setlength{\headheight}{15pt}
\setlength{\parindent}{0pt}

\begin{document}
{{ clave_tex }}          %% vacío en las prácticas; en las soluciones, la hoja de respuestas
{%- endif %}

\label{inicio_{{ estudiante_id }}}                 %% etiqueta única por estudiante
\begin{center}
    {\Large \textbf{Práctica de Estadística Descriptiva}}\\[0.3em]
    {\normalsize Estudiante: \textbf{\underline{ {{ estudiante }} }} }
\end{center}

\vspace{0.15cm}

\noindent\textbf{Indicador:} Caracterizar un grupo de datos mediante medidas estadísticas de resumen: moda, media aritmética, mediana, máximo, mínimo y recorrido; además de interpretar su representación gráfica.

\vspace{0.1cm}

%% Caja gris con la indicación general (mismo patrón se reutiliza para las muestras).
\noindent\fcolorbox{black}{gray!10}{\parbox{\dimexpr\textwidth-2\fboxsep-2\fboxrule\relax}{
\small\centering
\textit{Recuerde mostrar todos sus procedimientos. Puede usar calculadora para operaciones aritméticas básicas.}
}}

\vspace{0.1cm}
\hrule
\vspace{0.15cm}

{% if modo == 'practicas' %}                       %% ---------- ENUNCIADOS ----------

%% PREGUNTA 1: estadísticos básicos sobre muestra ordenada uniforme.
\textbf{1. } Se registraron los siguientes datos sobre {{ contexto1 }}:

\noindent\fcolorbox{black}{gray!10}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{
\small\centering
{{ muestra1 }}
}}

Determine las medidas de resumen. Primero ordene los datos y luego calcule:
\begin{enumerate}
\item[\small a)] La moda (dato que más se repite, si existe)
\item[\small b)] El mínimo y el máximo
\item[\small c)] La media aritmética aplicando la fórmula:
$$\bar{x} = \frac{\text{Suma de todos los datos}}{\text{Cantidad de datos}}$$
\item[\small d)] El recorrido: $R = M\acute{a}x - M\acute{\imath}n$
\item[\small e)] La mediana (dato central de los datos ordenados; con una cantidad par, promedio de los dos centrales)
\end{enumerate}

\vspace{0.25cm}

%% PREGUNTA 2: la muestra trae valores repetidos para forzar moda real.
\textbf{2. } Analice el siguiente conjunto de datos de {{ contexto2 }}:

\noindent\fcolorbox{black}{gray!10}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{
\small\centering
{{ muestra2 }}
}}

\begin{enumerate}
\item[\small a)] Organice los datos de menor a mayor
\item[\small b)] Determine la moda (el valor con mayor frecuencia)
\item[\small c)] Calcule la media aritmética mostrando la suma y la división
\item[\small d)] Calcule el recorrido e interprete qué significa este valor
\item[\small e)] Determine la mediana a partir de los datos ordenados
\end{enumerate}

\vspace{0.25cm}

%% PREGUNTA 3: gráfico de barras + línea de la media (TikZ/pgfplots).
\textbf{3. } Análisis gráfico de los datos de {{ contexto3 }}:

\noindent\fcolorbox{black}{gray!10}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{
\small\centering
{{ muestra3 }}
}}

\vspace{0.15cm}

\noindent\textbf{Gráfico de Barras:}

\vspace{0.1cm}

\begin{tikzpicture}[scale=0.9]
\begin{axis}[
    title style={font=\Large\bfseries},
    title={Representación de Datos},
    xlabel={Posición}, ylabel={Valor},
    ymin=0, ymax={{ (sol3_maximo * 1.15)|int }},  %% 15% de aire arriba
    xtick={1,...,{{ sol3_datos_ordenados|length }}},
    axis lines=left, width=10cm, height=6cm,
    legend style={draw=none, fill=none}, legend entries={},
]
\addplot[ybar, bar shift=0pt, fill=blue!70, draw=black, line width=0.75pt] coordinates {
{% for val in sol3_datos_ordenados -%}({{ loop.index }}, {{ val }}){% endfor -%}};
\addplot[red, dashed, thick, mark=none] coordinates {  %% línea horizontal en la media
(0.5, {{ "%.2f"|format(sol3_media) }}) ({{ sol3_datos_ordenados|length + 0.5 }}, {{ "%.2f"|format(sol3_media) }})};
\end{axis}
\end{tikzpicture}

\vspace{0.15cm}

\begin{enumerate}
\item[\small a)] Identifique el mínimo y el máximo en el gráfico
\item[\small b)] Localice dónde está la media
\item[\small c)] Calcule la mediana y compárela con la media. ¿Qué indica la diferencia entre ambas?
\item[\small d)] Escriba una breve interpretación: ¿qué le dice este gráfico sobre los datos de {{ contexto3 }}?
\end{enumerate}

\vspace{0.25cm}

{% else %}                                         %% ---------- SOLUCIONES (compactas) ----------

%% Reduce el espaciado de fórmulas para que las 3 soluciones quepan en una página.
\begingroup
\setlength{\abovedisplayskip}{6pt}
\setlength{\belowdisplayskip}{6pt}
\setlength{\abovedisplayshortskip}{6pt}
\setlength{\belowdisplayshortskip}{6pt}

\vspace{0.3cm}

\textbf{1. {{ contexto1 }}} \par
\textit{Datos:} {{ muestra1 }}
\begin{enumerate}[leftmargin=1.4em, itemsep=3pt, topsep=4pt, parsep=0pt]
\item[a)] \textbf{Moda:} {{ sol1_moda_texto }}
\item[b)] \textbf{Mínimo:} {{ sol1_minimo }} \quad \textbf{Máximo:} {{ sol1_maximo }}
\item[c)] \textbf{Media:} $\bar{x} = \dfrac{ {{ sol1_datos_ordenados|join('+') }} }{ {{sol1_n}} } = \dfrac{ {{sol1_suma}} }{ {{sol1_n}} } = {{ "%.2f"|format(sol1_media) }}$
\item[d)] \textbf{Recorrido:} $R = {{ sol1_maximo }} - {{ sol1_minimo }} = {{ sol1_recorrido }}$
\item[e)] \textbf{Mediana:} $Me = {{ sol1_mediana_tex }}$
\end{enumerate}

\vspace{0.3cm}

\textbf{2. {{ contexto2 }}} \par
\textit{Datos:} {{ muestra2 }}
\begin{enumerate}[leftmargin=1.4em, itemsep=3pt, topsep=4pt, parsep=0pt]
\item[a)] \textbf{Datos ordenados:} {{ sol2_datos_ordenados|join(', ') }}
\item[b)] \textbf{Moda:} {{ sol2_moda_texto }}
\item[c)] \textbf{Media:} $\bar{x} = \dfrac{ {{ sol2_datos_ordenados|join('+') }} }{ {{sol2_n}} } = \dfrac{ {{sol2_suma}} }{ {{sol2_n}} } = {{ "%.2f"|format(sol2_media) }}$
\item[d)] \textbf{Recorrido:} $R = {{ sol2_maximo }} - {{ sol2_minimo }} = {{ sol2_recorrido }}$ (rango entre el dato menor y el mayor)
\item[e)] \textbf{Mediana:} $Me = {{ sol2_mediana_tex }}$
\end{enumerate}

\vspace{0.3cm}

\textbf{3. {{ contexto3 }} -- Análisis gráfico} \par
\textit{Datos:} {{ muestra3 }}

%% Mismo gráfico que la pregunta 3 del enunciado, pero más pequeño para dejar espacio a los incisos.
\begin{center}
\begin{tikzpicture}[scale=0.85]
\begin{axis}[
    title style={font=\normalsize\bfseries},
    title={Representación de Datos},
    xlabel={Posición}, ylabel={Valor},
    label style={font=\small}, tick label style={font=\small},
    ymin=0, ymax={{ (sol3_maximo * 1.15)|int }},
    xtick={1,...,{{ sol3_datos_ordenados|length }}},
    axis lines=left, width=11cm, height=5cm,
    legend style={draw=none, fill=none}, legend entries={},
]
\addplot[ybar, bar shift=0pt, fill=blue!70, draw=black, line width=0.7pt] coordinates {
{% for val in sol3_datos_ordenados -%}({{ loop.index }}, {{ val }}){% endfor -%}};
\addplot[red, dashed, thick, mark=none] coordinates {
(0.5, {{ "%.2f"|format(sol3_media) }}) ({{ sol3_datos_ordenados|length + 0.5 }}, {{ "%.2f"|format(sol3_media) }})};
\end{axis}
\end{tikzpicture}
\end{center}

\begin{enumerate}[leftmargin=1.4em, itemsep=3pt, topsep=2pt, parsep=0pt]
\item[a)] \textbf{Mínimo:} {{ sol3_minimo }} \quad \textbf{Máximo:} {{ sol3_maximo }} (extremos en el gráfico)
\item[b)] \textbf{Media:} {{ "%.2f"|format(sol3_media)|replace('.', ',') }} (línea roja punteada)
\item[c)] \textbf{Mediana:} $Me = {{ sol3_mediana_tex }}$
\item[d)] \textit{Interpretación:} {{ sol3_interpretacion }}
\end{enumerate}

\endgroup

{% endif %}

\label{fin_{{ estudiante_id }}}
{% if not ultimo %}\newpage{% endif %}             %% salto entre estudiantes, no después del último
{% if ultimo %}
\end{document}
{% endif %}
"""
JINJA = Environment()
# Funcion para escapar caracteres especiales LaTeX
LATEX_TR = str.maketrans({  # str.translate: un pase; evita .replace encadenados
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
    "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "<": r"\textless{}", ">": r"\textgreater{}",
})

CTX1 = [("nacimientos por mes", 4500, 8500),  # (texto, min, max)
        ("ventas mensuales de un supermercado (miles de colones)", 15000, 35000),
        ("visitantes por mes a un parque nacional", 3000, 12000),
        ("kilogramos de café recibidos por semana en un beneficio", 5000, 15000)]
CTX2 = ["calificaciones de un examen", "puntuaciones de una prueba", "notas finales de un curso"]  # rango 25–84 fijo
CTX3 = [("edad de los asistentes a un curso (años)", 18, 45), ("horas de estudio por semana", 5, 25),
        ("puntajes de una prueba corta", 60, 100)]

# Funcion para escapar caracteres especiales LaTeX
def esc(t):
    return str(t).translate(LATEX_TR)  # escapa caracteres especiales LaTeX

# Funcion para calcular los estadisticos
def estadisticos(datos):
    if not datos:
        return {}
    freq = Counter(datos)
    max_f = max(freq.values())
    modas = sorted(k for k, v in freq.items() if v == max_f)
    moda_txt = ("No hay moda" if max_f == 1 or 1 < len(modas) == len(freq)  # todos con la misma frecuencia
                else str(modas[0]) if len(modas) == 1 else ", ".join(map(str, modas)))  # empate parcial
    orden, n = sorted(datos), len(datos)
    if n % 2:
        mediana = orden[n // 2]
        mediana_tex = rf"x_{{{n // 2 + 1}}} = {mediana}"
    else:
        a, b = orden[n // 2 - 1], orden[n // 2]
        mediana = (a + b) / 2
        mediana_tex = rf"\dfrac{{x_{{{n // 2}}} + x_{{{n // 2 + 1}}}}}{{2}} = \dfrac{{{a} + {b}}}{{2}} = {num(mediana, 1).replace(',', '{,}')}"
    return {
        "datos_ordenados": orden, "n": n, "suma": sum(datos),
        "media": sum(datos) / n, "minimo": orden[0], "maximo": orden[-1],
        "recorrido": orden[-1] - orden[0], "moda_texto": moda_txt,
        "mediana": mediana, "mediana_tex": mediana_tex,
    }

# Funcion para escribir un numero con coma decimal (entero si no tiene parte decimal)
def num(x, dec=2):
    return str(int(x)) if float(x).is_integer() else f"{x:.{dec}f}".replace(".", ",")

# Funcion para redactar la interpretacion del grafico a partir de los datos (pregunta 3)
def interpretacion(est):
    media, me, rec = est["media"], est["mediana"], est["recorrido"]
    k = sum(1 for x in est["datos_ordenados"] if x > media)
    if abs(media - me) <= 0.05 * rec:  # diferencia menor que el 5 % del recorrido
        comp = (f"La media ({num(media)}) y la mediana ({num(me, 1)}) son cercanas: los datos se reparten "
                "de forma bastante equilibrada alrededor del centro.")
    elif media > me:
        comp = (f"La media ({num(media)}) es mayor que la mediana ({num(me, 1)}): unos pocos valores altos "
                "elevan el promedio.")
    else:
        comp = (f"La media ({num(media)}) es menor que la mediana ({num(me, 1)}): unos pocos valores bajos "
                "reducen el promedio.")
    return (f"Los valores van de {est['minimo']} a {est['maximo']}, con un recorrido de {rec}; "
            f"{k} de los {est['n']} datos superan la media. {comp}")

# Funcion para generar una muestra
def muestra(n, lo, hi):
    return sorted(random.randint(lo, hi) for _ in range(n))  # n enteros ordenados en [lo, hi]

# Funcion para generar una muestra repetida
def muestra_repetida():
    base = random.sample(range(25, 85), 4)
    copias = [random.randint(1, 2) for _ in base]
    if max(copias) == 1:  # garantiza al menos un valor repetido para que exista moda
        copias[random.randrange(len(copias))] = 2
    elif min(copias) == 2:  # evita que todos empaten, caso en que no habría moda
        copias[random.randrange(len(copias))] = 1
    vals = [x for x, c in zip(base, copias) for _ in range(c)]
    random.shuffle(vals)
    return vals

# Funcion para generar los datos de un estudiante
def datos_estudiante(idx, nombre):
    c1, c2, c3 = random.choice(CTX1), random.choice(CTX2), random.choice(CTX3)
    pares = ((c1[0], muestra(8, c1[1], c1[2])), (c2, muestra_repetida()), (c3[0], muestra(8, c3[1], c3[2])))
    d = {"estudiante": esc(nombre), "estudiante_id": f"e{idx}"}
    for i, (ctx, m) in enumerate(pares, 1):
        d[f"contexto{i}"] = esc(ctx)
        d[f"muestra{i}"] = " \\qquad ".join(map(str, m))
        est = estadisticos(m)
        d.update({f"sol{i}_{k}": v for k, v in est.items()})  # sol1_media, sol2_moda_texto, …
    d["sol3_interpretacion"] = interpretacion({k[5:]: v for k, v in d.items() if k.startswith("sol3_")})
    return d

# Columnas de la hoja de respuestas del docente: (encabezado, funcion que toma los datos del estudiante)
CLAVE = [
    ("P1 moda", lambda d: d["sol1_moda_texto"]), ("P1 media", lambda d: num(d["sol1_media"])),
    ("P1 mediana", lambda d: num(d["sol1_mediana"], 1)), ("P1 $R$", lambda d: str(d["sol1_recorrido"])),
    ("P2 moda", lambda d: d["sol2_moda_texto"]), ("P2 media", lambda d: num(d["sol2_media"])),
    ("P2 $R$", lambda d: str(d["sol2_recorrido"])), ("P2 mediana", lambda d: num(d["sol2_mediana"], 1)),
    ("P3 media", lambda d: num(d["sol3_media"])), ("P3 mediana", lambda d: num(d["sol3_mediana"], 1)),
]

# Funcion para escribir la hoja de respuestas (una fila por estudiante); va al inicio del PDF de soluciones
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

# Funcion para leer el excel
def leer_excel(path):
    df = pd.read_excel(path, header=None)
    for i, row in df.iterrows():
        if row.astype(str).str.contains("Nombre", case=False, na=False).any():
            df.columns = df.iloc[i]  # header sin volver a abrir el xlsx
            return df.iloc[i + 1:].reset_index(drop=True)
    return df

# Funcion para compilar el latex
def compilar(archivo, carpeta=OUTPUT_DIR):
    base = ["pdflatex", "-interaction=nonstopmode", "-output-directory", carpeta]
    subprocess.run([*base, "-draftmode", archivo], capture_output=True, check=False)  # .aux rápido (LastPage)
    subprocess.run([*base, archivo], capture_output=True, check=False)  # PDF final con \pageref resuelto

# Funcion para procesar el excel (el generador de probabilidad la reutiliza con sus parametros)
def procesar(excel_file, log, semilla=None, datos_fn=datos_estudiante,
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

# Funcion principal
def main(procesar_fn=procesar, titulo="Generador - Estadística descriptiva"):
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

# Main
if __name__ == "__main__":
    main()
