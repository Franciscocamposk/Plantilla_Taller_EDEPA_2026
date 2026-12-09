# Generador de practicas y soluciones de probabilidad
from fractions import Fraction # Fracciones exactas para las probabilidades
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
PLANTILLA = r"""%% Template Jinja2+LaTeX para probabilidad. Variables: estudiante, p1_*, p2_*, p3_*, modo, primero, ultimo, semilla.
%% El bloque "primero" emite el preámbulo una sola vez; "ultimo" cierra \end{document}.
{% if primero -%}
\documentclass[10pt]{article}
\usepackage[spanish]{babel}
\usepackage[utf8]{inputenc}
\usepackage{amsmath}    %% \dfrac, ecuaciones
\usepackage{longtable, array, pdflscape}  %% hoja de respuestas al inicio de las soluciones
\usepackage{fancyhdr}   %% header/footer personalizados
\usepackage{lastpage}   %% \pageref{LastPage} para "X de N"
\usepackage{geometry}
\usepackage{xcolor}
\usepackage{enumitem}   %% enumerate compacto en soluciones

\geometry{top=1.5cm, bottom=1.5cm, left=1.2cm, right=1.2cm}

\pagestyle{fancy}
\fancyhf{}
\lhead{\small PROBABILIDAD}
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
    {\Large \textbf{Práctica de Probabilidad}}\\[0.3em]
    {\normalsize Estudiante: \textbf{\underline{ {{ estudiante }} }} }
\end{center}

\vspace{0.15cm}

\noindent\textbf{Indicador:} Calcular probabilidades de eventos simples, compuestos y condicionales a partir del espacio muestral, del complemento y de una tabla de contingencia, y compararlas con la frecuencia relativa observada.

\vspace{0.1cm}

\noindent\fcolorbox{black}{gray!10}{\parbox{\dimexpr\textwidth-2\fboxsep-2\fboxrule\relax}{
\small\centering
\textit{Exprese cada probabilidad como fracción simplificada y como decimal con dos cifras. Muestre sus procedimientos.}
}}

\vspace{0.1cm}
\hrule
\vspace{0.15cm}

{% if modo == 'practicas' %}                       %% ---------- ENUNCIADOS ----------

%% PREGUNTA 1: probabilidad clásica (Laplace), complemento y extracción sin reposición.
\textbf{1. } En una bolsa hay {{ p1_r }} {{ p1_objeto }} {{ p1_c[0] }}, {{ p1_a }} {{ p1_c[1] }} y {{ p1_v }} {{ p1_c[2] }}, todas del mismo tamaño. Se extrae una al azar.
\begin{enumerate}
\item[\small a)] Calcule la probabilidad de obtener una {{ p1_objeto_s }} {{ p1_cs[0] }}.
\item[\small b)] Calcule la probabilidad de que la {{ p1_objeto_s }} \textbf{no} sea {{ p1_cs[1] }}, usando el complemento.
\item[\small c)] Si se extraen dos {{ p1_objeto }} sin reposición, calcule la probabilidad de que ambas sean {{ p1_c[0] }}.
\end{enumerate}

\vspace{0.3cm}

%% PREGUNTA 2: espacio muestral de dos dados.
\textbf{2. } Se lanzan dos dados equilibrados, uno rojo y uno azul, y se suman los puntos obtenidos.
\begin{enumerate}
\item[\small a)] ¿Cuántos resultados tiene el espacio muestral? Escriba algunos de ellos como pares ordenados.
\item[\small b)] Calcule la probabilidad de que la suma sea {{ p2_s }}.
\item[\small c)] Calcule la probabilidad de que la suma sea mayor que {{ p2_t }}.
\end{enumerate}

\vspace{0.3cm}

%% PREGUNTA 3: tabla de contingencia, probabilidad conjunta y condicional.
\textbf{3. } Se preguntó a un grupo de estudiantes si {{ p3_evento }}. Los resultados fueron:

\begin{center}
\begin{tabular}{lccc}
\hline
 & Sí & No & Total \\ \hline
Estudiantes {{ p3_g1_de }} & {{ p3_a1 }} & {{ p3_a2 }} & {{ p3_ta }} \\
Estudiantes {{ p3_g2_de }} & {{ p3_b1 }} & {{ p3_b2 }} & {{ p3_tb }} \\ \hline
Total & {{ p3_tsi }} & {{ p3_tno }} & {{ p3_total }} \\ \hline
\end{tabular}
\end{center}

Se elige un estudiante al azar.
\begin{enumerate}
\item[\small a)] ¿Cuál es la probabilidad de que responda que sí?
\item[\small b)] ¿Cuál es la probabilidad de que sea {{ p3_g1_de }} y responda que sí?
\item[\small c)] Si se sabe que es {{ p3_g1_de }}, ¿cuál es la probabilidad de que responda que sí?
\item[\small d)] Compare los resultados de a) y c). ¿Depende la respuesta del grupo?
\end{enumerate}

\vspace{0.3cm}

%% PREGUNTA 4: enfoque frecuencial con lanzamientos simulados.
\textbf{4. } Un dado equilibrado se lanzó {{ p4_N }} veces. Las frecuencias obtenidas fueron:

\begin{center}
\begin{tabular}{lcccccc}
\hline
Cara & 1 & 2 & 3 & 4 & 5 & 6 \\ \hline
Frecuencia {% for f in p4_frec %}& {{ f }} {% endfor %}\\ \hline
\end{tabular}
\end{center}

\begin{enumerate}
\item[\small a)] Calcule la frecuencia relativa de la cara {{ p4_cara }}.
\item[\small b)] ¿Cuál es la probabilidad teórica de obtener {{ p4_cara }}?
\item[\small c)] Compare a) y b). ¿Coinciden? ¿Por qué, en general, no tienen que coincidir?
\item[\small d)] Si el dado se lanzara 6000 veces, ¿qué esperaría para la frecuencia relativa de la cara {{ p4_cara }}?
\end{enumerate}

{% else %}                                         %% ---------- SOLUCIONES (compactas) ----------

\vspace{0.3cm}

\textbf{1. Probabilidad clásica} \par
\textit{Bolsa:} {{ p1_r }} {{ p1_c[0] }}, {{ p1_a }} {{ p1_c[1] }} y {{ p1_v }} {{ p1_c[2] }}; total $n = {{ p1_n }}$ {{ p1_objeto }}.
\begin{enumerate}[leftmargin=1.4em, itemsep=6pt, topsep=4pt, parsep=0pt]
\item[a)] $P(\text{{ '{' }}{{ p1_cs[0] }}{{ '}' }}) = {{ p1_sol_a }}$
\item[b)] $P(\text{no {{ p1_cs[1] }}{{ '}' }}) = {{ p1_sol_b }}$
\item[c)] $P(\text{dos {{ p1_c[0] }}{{ '}' }}) = {{ p1_sol_c }}$ \quad (la segunda extracción tiene una {{ p1_objeto_s }} menos)
\end{enumerate}

\vspace{0.3cm}

\textbf{2. Suma de dos dados} \par
\begin{enumerate}[leftmargin=1.4em, itemsep=6pt, topsep=4pt, parsep=0pt]
\item[a)] El espacio muestral tiene $6 \cdot 6 = 36$ pares ordenados igualmente probables, de $(1,1)$ a $(6,6)$.
\item[b)] Pares con suma {{ p2_s }}: {{ p2_pares }} ({{ p2_fav_s }} casos). \quad $P(\text{suma} = {{ p2_s }}) = {{ p2_sol_b }}$
\item[c)] Hay {{ p2_fav_t }} pares con suma mayor que {{ p2_t }}. \quad $P(\text{suma} > {{ p2_t }}) = {{ p2_sol_c }}$
\end{enumerate}

\vspace{0.3cm}

\textbf{3. Tabla de contingencia} \par
\textit{Total de estudiantes:} {{ p3_total }}; responden que sí: {{ p3_tsi }}; {{ p3_g1_de }}: {{ p3_ta }}.
\begin{enumerate}[leftmargin=1.4em, itemsep=6pt, topsep=4pt, parsep=0pt]
\item[a)] $P(\text{sí}) = {{ p3_sol_a }}$
\item[b)] $P(\text{{ '{' }}{{ p3_g1 }} y sí{{ '}' }}) = {{ p3_sol_b }}$
\item[c)] $P(\text{sí} \mid \text{{ '{' }}{{ p3_g1 }}{{ '}' }}) = \dfrac{P(\text{{ '{' }}{{ p3_g1 }} y sí{{ '}' }})}{P(\text{{ '{' }}{{ p3_g1 }}{{ '}' }})} = {{ p3_sol_c }}$
\item[d)] {{ p3_sol_d }}
\end{enumerate}

\vspace{0.3cm}

\textbf{4. Frecuencia relativa} \par
\textit{Lanzamientos:} {{ p4_N }}; la cara {{ p4_cara }} salió {{ p4_f }} veces.
\begin{enumerate}[leftmargin=1.4em, itemsep=6pt, topsep=4pt, parsep=0pt]
\item[a)] $f_r({{ p4_cara }}) = {{ p4_sol_a }}$
\item[b)] $P({{ p4_cara }}) = \dfrac{1}{6} \approx 0.17$ (seis caras igualmente probables)
\item[c)] {{ p4_sol_c }}
\item[d)] Se esperaría una frecuencia relativa cercana a $\dfrac{1}{6} \approx 0.17$: al aumentar el número de lanzamientos, la frecuencia relativa tiende a estabilizarse alrededor de la probabilidad teórica (ley de los grandes números).
\end{enumerate}

{% endif %}

\label{fin_{{ estudiante_id }}}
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

OUTPUT_DIR = os.path.join(SCRIPT_DIR, "practicas_probabilidad")

# Pregunta 1, probabilidad clasica: (objeto plural, objeto singular, colores plural, colores singular)
CTX1 = [("canicas", "canica", ("rojas", "azules", "verdes"), ("roja", "azul", "verde")),
        ("fichas", "ficha", ("blancas", "negras", "grises"), ("blanca", "negra", "gris")),
        ("tarjetas", "tarjeta", ("amarillas", "moradas", "anaranjadas"), ("amarilla", "morada", "anaranjada"))]
# Pregunta 3, tabla de contingencia: (pregunta de la encuesta, (grupo 1, "de" + grupo 1), (grupo 2, "de" + grupo 2))
CTX3 = [("practica algún deporte", ("décimo", "de décimo"), ("undécimo", "de undécimo")),
        ("lee al menos un libro al mes", ("sección A", "de la sección A"), ("sección B", "de la sección B")),
        ("usa transporte público para llegar al colegio",
         ("turno de la mañana", "del turno de la mañana"), ("turno de la tarde", "del turno de la tarde"))]

# Funcion para escribir una fraccion en LaTeX (ya simplificada)
def fr(f):
    return str(f.numerator) if f.denominator == 1 else rf"\dfrac{{{f.numerator}}}{{{f.denominator}}}"

# Funcion para escribir num/den, su forma simplificada y su decimal
def prob_tex(num, den):
    f = Fraction(num, den)
    s = rf"\dfrac{{{num}}}{{{den}}}"
    if (f.numerator, f.denominator) != (num, den):
        s += " = " + fr(f)
    return s + rf" \approx {float(f):.2f}"  # babel en español muestra el punto como coma

# Funcion para generar la pregunta 1: bolsa, complemento y extraccion sin reposicion
def prob_bolsa():
    obj, obj_s, cols, cols_s = random.choice(CTX1)
    r, a, v = random.randint(3, 9), random.randint(2, 9), random.randint(2, 9)
    n = r + a + v
    return {
        "p1_objeto": obj, "p1_objeto_s": obj_s, "p1_c": cols, "p1_cs": cols_s,
        "p1_r": r, "p1_a": a, "p1_v": v, "p1_n": n,
        "p1_sol_a": prob_tex(r, n),
        "p1_sol_b": rf"1 - \dfrac{{{a}}}{{{n}}} = " + prob_tex(n - a, n),
        "p1_sol_c": rf"\dfrac{{{r}}}{{{n}}} \cdot \dfrac{{{r - 1}}}{{{n - 1}}} = " + prob_tex(r * (r - 1), n * (n - 1)),
    }

# Funcion para generar la pregunta 2: suma de dos dados y espacio muestral
def prob_dados():
    s = random.randint(4, 10)
    t = random.randint(6, 9)
    sumas = [i + j for i in range(1, 7) for j in range(1, 7)]
    favorables_s = [(i, j) for i in range(1, 7) for j in range(1, 7) if i + j == s]
    mayores = sum(1 for x in sumas if x > t)
    return {
        "p2_s": s, "p2_t": t,
        "p2_pares": ", ".join(f"({i},{j})" for i, j in favorables_s),
        "p2_fav_s": len(favorables_s), "p2_fav_t": mayores,
        "p2_sol_b": prob_tex(len(favorables_s), 36),
        "p2_sol_c": prob_tex(mayores, 36),
    }

# Funcion para generar la pregunta 3: tabla de contingencia y probabilidad condicional
def prob_tabla():
    evento, (g1, g1_de), (g2, g2_de) = random.choice(CTX3)
    a1, a2, b1, b2 = (random.randint(5, 25) for _ in range(4))  # g1 si/no, g2 si/no
    total = a1 + a2 + b1 + b2
    p_si, p_si_g1 = Fraction(a1 + b1, total), Fraction(a1, a1 + a2)
    if p_si_g1 == p_si:
        indep = "Son iguales: responder que sí no depende del grupo (eventos independientes)."
    else:
        mayor = "mayor" if p_si_g1 > p_si else "menor"
        indep = (f"Son distintas: entre los estudiantes {g1_de} la proporción de respuestas afirmativas "
                 f"es {mayor} que en el grupo completo, por lo que los eventos no son independientes.")
    return {
        "p3_evento": evento, "p3_g1": g1, "p3_g2": g2, "p3_g1_de": g1_de, "p3_g2_de": g2_de,
        "p3_a1": a1, "p3_a2": a2, "p3_b1": b1, "p3_b2": b2,
        "p3_ta": a1 + a2, "p3_tb": b1 + b2, "p3_tsi": a1 + b1, "p3_tno": a2 + b2, "p3_total": total,
        "p3_sol_a": prob_tex(a1 + b1, total),
        "p3_sol_b": prob_tex(a1, total),
        "p3_sol_c": prob_tex(a1, a1 + a2),
        "p3_sol_d": indep,
    }

# Funcion para generar la pregunta 4: frecuencia relativa de una cara en lanzamientos simulados de un dado
def prob_frecuencia():
    N = random.choice((60, 120))
    cara = random.randint(1, 6)
    lanzamientos = [random.randint(1, 6) for _ in range(N)]
    frec = [lanzamientos.count(c) for c in range(1, 7)]
    f = frec[cara - 1]
    dif = abs(Fraction(f, N) - Fraction(1, 6))
    if dif == 0:
        comp = (f"En esta serie coinciden exactamente, pero es casualidad: otra serie de {N} lanzamientos "
                "daría, en general, una frecuencia relativa distinta.")
    else:
        cuanto = "menos de 0,01" if dif < Fraction(1, 200) else f"{float(dif):.2f}".replace(".", ",")
        comp = (f"Difieren en {cuanto}. Con {N} lanzamientos es normal que no coincidan, porque cada serie "
                "de lanzamientos varía por azar.")
    return {
        "p4_N": N, "p4_cara": cara, "p4_frec": frec, "p4_f": f,
        "p4_sol_a": prob_tex(f, N),
        "p4_sol_c": comp,
    }

# Funcion para generar los datos de un estudiante
def datos_estudiante(idx, nombre):
    d = {"estudiante": esc(nombre), "estudiante_id": f"e{idx}"}
    d.update(prob_bolsa())
    d.update(prob_dados())
    d.update(prob_tabla())
    d.update(prob_frecuencia())  # al final: no altera los numeros de las preguntas 1 a 3
    return d

# Funcion para escribir una probabilidad como fraccion simplificada y decimal en la hoja de respuestas
def fd(num, den):
    f = Fraction(num, den)
    return f"${fr(f)}$ ({float(f):.2f})".replace(".", ",").replace(r"\dfrac", r"\tfrac")

# Columnas de la hoja de respuestas del docente
CLAVE = [
    ("P1 a", lambda d: fd(d["p1_r"], d["p1_n"])), ("P1 b", lambda d: fd(d["p1_n"] - d["p1_a"], d["p1_n"])),
    ("P1 c", lambda d: fd(d["p1_r"] * (d["p1_r"] - 1), d["p1_n"] * (d["p1_n"] - 1))),
    ("P2 b", lambda d: fd(d["p2_fav_s"], 36)), ("P2 c", lambda d: fd(d["p2_fav_t"], 36)),
    ("P3 a", lambda d: fd(d["p3_tsi"], d["p3_total"])), ("P3 b", lambda d: fd(d["p3_a1"], d["p3_total"])),
    ("P3 c", lambda d: fd(d["p3_a1"], d["p3_ta"])), ("P4 a", lambda d: fd(d["p4_f"], d["p4_N"])),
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

# Funcion para procesar el excel
def procesar(excel_file, log, semilla=None):
    return procesar_comun(excel_file, log, semilla, datos_fn=datos_estudiante,
                            plantilla=PLANTILLA, carpeta=OUTPUT_DIR, sufijo="probabilidad",
                            clave=CLAVE, titulo_clave="Probabilidad")

# Main
if __name__ == "__main__":
    main(procesar, "Generador - Probabilidad")
