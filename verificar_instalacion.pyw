import importlib
import os
import queue
import re
import shutil
import site
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk
from unittest.mock import patch


def verificar_python(log):
    faltantes = []
    for modulo in ("pandas", "openpyxl", "jinja2"):
        try:
            importlib.import_module(modulo)
            log(f"[OK] {modulo}")
        except ImportError:
            faltantes.append(modulo)

    if not faltantes:
        return True

    interprete = Path(sys.executable)
    if interprete.name.lower() == "pythonw.exe" and interprete.with_name("python.exe").is_file():
        interprete = interprete.with_name("python.exe")
    opciones = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
    log("Instalando librerías de Python: " + ", ".join(faltantes))
    try:
        if importlib.util.find_spec("pip") is None:
            log("Preparando pip...")
            subprocess.run([str(interprete), "-m", "ensurepip", "--upgrade"], check=True,
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=600, **opciones)
        subprocess.run([str(interprete), "-m", "pip", "install", "--disable-pip-version-check", *faltantes],
                       check=True, capture_output=True, stdin=subprocess.DEVNULL, timeout=600, **opciones)
        if site.ENABLE_USER_SITE:
            carpeta_usuario = site.getusersitepackages()
            if carpeta_usuario not in sys.path and Path(carpeta_usuario).is_dir():
                site.addsitedir(carpeta_usuario)
        importlib.invalidate_caches()
        for modulo in faltantes:
            importlib.import_module(modulo)
            log(f"[OK] {modulo} instalado")
    except subprocess.CalledProcessError as error:
        detalle = error.stderr or error.stdout or str(error)
        if isinstance(detalle, bytes):
            detalle = detalle.decode(errors="replace")
        log(f"[ERROR] No se pudieron instalar las librerías de Python:\n{detalle[-3000:]}")
        return False
    except (ImportError, OSError, subprocess.TimeoutExpired) as error:
        log(f"[ERROR] No se pudieron instalar las librerías de Python: {error}")
        return False
    return True


def encontrar_pdflatex():
    ejecutable = shutil.which("pdflatex")
    if ejecutable or sys.platform != "win32":
        return ejecutable

    directorios = []
    for variable in ("LOCALAPPDATA", "PROGRAMFILES"):
        if os.environ.get(variable):
            directorios.append(Path(os.environ[variable]) / "MiKTeX" / "miktex" / "bin" / "x64")
            directorios.append(Path(os.environ[variable]) / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64")
    try:
        import winreg
        for raiz, clave in ((winreg.HKEY_CURRENT_USER, r"Environment"),
                            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")):
            try:
                with winreg.OpenKey(raiz, clave) as registro:
                    ruta, _ = winreg.QueryValueEx(registro, "Path")
                    directorios.extend(Path(os.path.expandvars(parte.strip(' "'))) for parte in ruta.split(os.pathsep) if parte.strip())
            except OSError:
                continue
    except ImportError:
        pass

    for directorio in directorios:
        candidato = directorio / "pdflatex.exe"
        if candidato.is_file():
            os.environ["PATH"] = str(directorio) + os.pathsep + os.environ.get("PATH", "")
            return str(candidato)
    return None


def instalar_miktex(log):
    winget = shutil.which("winget") if sys.platform == "win32" else None
    if not winget:
        log("[ERROR] No se encontró pdflatex ni el instalador winget. Instale MiKTeX desde https://miktex.org/download.")
        return None

    log("Instalando MiKTeX para el usuario con winget. Esto puede tardar varios minutos y requiere Internet.")
    comando = [winget, "install", "--id", "MiKTeX.MiKTeX", "--exact", "--source", "winget",
               "--scope", "user", "--silent", "--disable-interactivity", "--no-upgrade",
               "--accept-source-agreements", "--accept-package-agreements"]
    try:
        subprocess.run(comando, check=True, capture_output=True, stdin=subprocess.DEVNULL, timeout=1800,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    except subprocess.CalledProcessError as error:
        detalle = (error.stdout or b"") + b"\n" + (error.stderr or b"")
        log(f"[ERROR] No se pudo instalar MiKTeX:\n{detalle.decode(errors='replace')[-3000:]}")
        log("Instálelo desde https://miktex.org/download y vuelva a comprobar.")
        return None
    except (OSError, subprocess.TimeoutExpired) as error:
        log(f"[ERROR] No se pudo instalar MiKTeX: {error}")
        return None

    ejecutable = encontrar_pdflatex()
    if not ejecutable:
        log("[ERROR] MiKTeX se instaló, pero no se encontró pdflatex. Reinicie el verificador y compruebe su instalación.")
    return ejecutable


def instalar_paquetes_texlive(log):
    buscador = shutil.which("kpsewhich")
    if not buscador:
        log("[ERROR] TeX Live necesita kpsewhich para comprobar los paquetes.")
        return False

    archivos = {
        "babel.sty": "babel", "spanish.ldf": "babel-spanish", "inputenc.sty": "latex",
        "fontenc.sty": "latex", "amsmath.sty": "amsmath", "longtable.sty": "tools",
        "array.sty": "tools", "pdflscape.sty": "pdflscape", "fancyhdr.sty": "fancyhdr",
        "siunitx.sty": "siunitx", "lastpage.sty": "lastpage", "geometry.sty": "geometry",
        "xcolor.sty": "xcolor", "tikz.sty": "pgf", "pgfplots.sty": "pgfplots", "enumitem.sty": "enumitem",
    }
    opciones = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
    try:
        faltantes = set()
        for archivo, paquete in archivos.items():
            resultado = subprocess.run([buscador, archivo], capture_output=True, stdin=subprocess.DEVNULL,
                                       timeout=30, **opciones)
            if resultado.returncode != 0:
                faltantes.add(paquete)
        if not faltantes:
            log("[OK] Los paquetes de TeX Live ya están instalados.")
            return True

        gestor = shutil.which("tlmgr")
        if not gestor:
            log("[ERROR] TeX Live necesita tlmgr para instalar los paquetes faltantes.")
            return False
        log("Instalando paquetes de TeX Live: " + ", ".join(sorted(faltantes)))
        raiz = subprocess.run([buscador, "-var-value=TEXMFHOME"], check=True, capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, timeout=30, **opciones).stdout.strip()
        if not raiz:
            log("[ERROR] TeX Live no indicó dónde instalar los paquetes del usuario.")
            return False
        if not (Path(raiz) / "tlpkg" / "texlive.tlpdb").is_file():
            subprocess.run([gestor, "init-usertree"], check=True, capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=120, **opciones)
        subprocess.run([gestor, "--usermode", "install", *sorted(faltantes)], check=True,
                       capture_output=True, stdin=subprocess.DEVNULL, timeout=1800, **opciones)
        return True
    except subprocess.CalledProcessError as error:
        salida = error.stderr or error.stdout or str(error)
        if isinstance(salida, bytes):
            salida = salida.decode(errors="replace")
        log(f"[ERROR] No se pudieron instalar los paquetes de TeX Live:\n{salida[-3000:]}")
        return False
    except (OSError, subprocess.TimeoutExpired) as error:
        log(f"[ERROR] No se pudieron instalar los paquetes de TeX Live: {error}")
        return False


def compilar_latex(comando, ejecutar, miktex, log, **opciones):
    comando = list(comando)
    comando.insert(1, "-halt-on-error")
    opciones.update(check=True, timeout=1800, stdin=subprocess.DEVNULL)
    if not miktex:
        return ejecutar(comando, **opciones)

    try:
        return ejecutar([comando[0], "--disable-installer", *comando[1:]], **opciones)
    except subprocess.CalledProcessError as error:
        salidas = (error.stdout, error.stderr)
        detalle = "\n".join(salida.decode(errors="replace") if isinstance(salida, bytes) else salida
                            for salida in salidas if salida)
        falta_archivo = re.search(
            r"LaTeX Error: File\s+[`'\"][^`'\"]+[`'\"]\s+not found|"
            r"I can't find file\s+[`'\"]|"
            r"(?:Font|Metric)[^\r\n]*(?:not loadable|file not found)|"
            r"Package babel Error:\s*Unknown option\s+[`'\"]?spanish",
            detalle, re.IGNORECASE,
        )
        if not falta_archivo:
            raise
        log("La compilación necesita componentes adicionales; MiKTeX intentará instalar los faltantes.")
        return ejecutar([comando[0], "--enable-installer", *comando[1:]], **opciones)


def verificar(log, al_generar=None):
    if not verificar_python(log):
        return 1
    log("[OK] tkinter")

    pdflatex = encontrar_pdflatex()
    if not pdflatex:
        pdflatex = instalar_miktex(log)
    if pdflatex:
        log(f"[OK] pdflatex: {pdflatex}")
    else:
        return 1

    import pandas as pd
    import generar_mi_practica as practica

    ejecutar = subprocess.run
    opciones_ventana = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
    try:
        version = ejecutar([pdflatex, "--version"], capture_output=True, text=True, timeout=30, check=True,
                           **opciones_ventana)
        miktex = "miktex" in version.stdout.lower()
        if not miktex and "tex live" in version.stdout.lower() and not instalar_paquetes_texlive(log):
            return 1

        def compilar_verificado(comando, **opciones):
            opciones.update(opciones_ventana)
            return compilar_latex(comando, ejecutar, miktex, log, **opciones)

        with tempfile.TemporaryDirectory() as temporal:
            carpeta = Path(temporal)
            if miktex:
                log("Comprobando los paquetes LaTeX instalados.")
            requisitos = carpeta / "requisitos.tex"
            requisitos.write_text(
                r"\documentclass{article}" "\n"
                r"\usepackage[spanish]{babel}" "\n"
                r"\usepackage[utf8]{inputenc}" "\n"
                r"\usepackage[T1]{fontenc}" "\n"
                r"\usepackage{amsmath,longtable,array,pdflscape,fancyhdr,siunitx,lastpage,geometry,xcolor,tikz,pgfplots,enumitem}" "\n"
                r"\begin{document}OK\end{document}" "\n",
                encoding="utf-8",
            )
            compilar_verificado([pdflatex, "-interaction=nonstopmode", "-output-directory", str(carpeta), str(requisitos)],
                                capture_output=True)
            log("[OK] Paquetes LaTeX")
            log("[PRUEBA] Ejecutando generar_mi_practica.py con estudiantes ficticios...")
            excel = carpeta / "lista.xlsx"
            nombres = ["Ana_Perez & 100%", "Luis"]
            pd.DataFrame({"Nombre": nombres}).to_excel(excel, index=False)
            carpeta_practicas = Path(practica.OUTPUT_DIR)
            carpeta_practicas.mkdir(parents=True, exist_ok=True)
            salida = Path(tempfile.mkdtemp(prefix="prueba_", dir=carpeta_practicas))
            log(f"Carpeta de resultados: {salida}")
            if al_generar is not None:
                al_generar(salida)
            with patch.object(practica, "OUTPUT_DIR", str(salida)), patch.object(
                practica.subprocess, "run", side_effect=compilar_verificado
            ):
                resultado = practica.procesar(str(excel), log, semilla=2026)
            if resultado != str(salida):
                raise ValueError("El generador no completó la práctica.")

            practica.random.seed(2026)
            estudiantes = [practica.datos_estudiante(indice, nombre) for indice, nombre in enumerate(nombres)]
            for modo in ("practicas", "soluciones"):
                base = salida / f"{modo}_mi_practica"
                texto = base.with_suffix(".tex").read_text(encoding="utf-8")
                instrucciones = "\n".join(linea for linea in texto.splitlines() if not linea.lstrip().startswith("%"))
                if instrucciones.count(r"\begin{document}") != 1 or instrucciones.count(r"\end{document}") != 1:
                    raise ValueError(f"El documento de {modo} no está completo.")
                if ("Hoja de respuestas:" in texto) != (modo == "soluciones"):
                    raise ValueError(f"La hoja de respuestas de {modo} no es correcta.")
                for datos in estudiantes:
                    if datos["estudiante"] not in texto or str(datos["total"]) not in texto or str(datos["k"]) not in texto:
                        raise ValueError(f"Faltan datos de un estudiante en {modo}.")
                    if modo == "soluciones":
                        porcentaje = practica.num(datos["k"] * 100 / datos["total"])
                        complemento = practica.num(100 - datos["k"] * 100 / datos["total"])
                        if (porcentaje != datos["porcentaje"] or porcentaje not in texto
                                or complemento.replace(",", "{,}") != datos["complemento_tex"]
                                or datos["complemento_tex"] not in texto):
                            raise ValueError("El porcentaje calculado no coincide con la solución.")
                with base.with_suffix(".pdf").open("rb") as pdf:
                    if pdf.read(5) != b"%PDF-":
                        raise ValueError(f"El PDF de {modo} no es válido.")
                log(f"[OK] {modo}: datos y PDF generados")
            log("[OK] Mi práctica funciona: práctica y soluciones compiladas correctamente.")
    except subprocess.CalledProcessError as error:
        detalles = []
        for salida in (error.stdout, error.stderr):
            if salida:
                detalles.append(salida.decode(errors="replace") if isinstance(salida, bytes) else salida)
        log(f"[ERROR] Falló LaTeX:\n{(' '.join(detalles) or str(error))[-6000:]}")
        return 1
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        log(f"[ERROR] No se pudo comprobar Mi práctica: {error}")
        return 1

    log("[OK] Instalación y generación de Mi práctica verificadas.")
    return 0


class VentanaVerificacion:
    def __init__(self, root):
        self.root = root
        self.cola = queue.Queue()
        self.carpeta_resultados = None
        root.title("Verificador e instalador de requisitos")
        root.geometry("680x480")
        root.minsize(480, 320)

        contenido = ttk.Frame(root, padding=16)
        contenido.pack(fill="both", expand=True)
        ttk.Label(contenido, text="Verificación e instalación", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        aviso = "Solo se instalarán requisitos faltantes. Si falta MiKTeX, se aceptarán los acuerdos de winget. Se necesita Internet para instalar."
        ttk.Label(contenido, text=aviso, wraplength=620).pack(anchor="w", pady=(6, 0))
        self.estado = ttk.Label(contenido, text="Preparando verificación...")
        self.estado.pack(anchor="w", pady=(6, 8))
        self.progreso = ttk.Progressbar(contenido, mode="indeterminate")
        self.progreso.pack(fill="x", pady=(0, 10))
        self.detalles = scrolledtext.ScrolledText(contenido, wrap="word", height=14, state="disabled")
        self.detalles.pack(fill="both", expand=True)
        acciones = ttk.Frame(contenido)
        acciones.pack(fill="x", pady=(12, 0))
        self.boton = ttk.Button(acciones, text="Volver a comprobar", command=self.iniciar)
        self.boton.pack(side="left")
        self.boton_carpeta = ttk.Button(acciones, text="Abrir carpeta", command=self.abrir_carpeta, state="disabled")
        self.boton_carpeta.pack(side="left", padx=(8, 0))
        ttk.Button(acciones, text="Cerrar", command=root.destroy).pack(side="right")
        self.iniciar()
        root.after(100, self.actualizar)

    def iniciar(self):
        self.boton.config(state="disabled")
        self.boton_carpeta.config(state="disabled")
        self.carpeta_resultados = None
        self.detalles.config(state="normal")
        self.detalles.delete("1.0", "end")
        self.detalles.config(state="disabled")
        self.estado.config(text="Comprobando e instalando requisitos; después se generarán PDF de prueba...")
        self.progreso.start(12)
        threading.Thread(target=self.trabajar, daemon=True).start()

    def trabajar(self):
        try:
            resultado = verificar(lambda mensaje: self.cola.put(("mensaje", mensaje)),
                                  lambda carpeta: self.cola.put(("carpeta", carpeta)))
        except Exception as error:
            self.cola.put(("mensaje", f"[ERROR] No se pudo completar la verificación: {error}"))
            resultado = 1
        self.cola.put(("fin", resultado))

    def abrir_carpeta(self):
        if self.carpeta_resultados is None:
            return
        try:
            if sys.platform == "win32":
                os.startfile(str(self.carpeta_resultados))
            else:
                comando = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.Popen([comando, str(self.carpeta_resultados)])
        except OSError as error:
            messagebox.showerror("No se pudo abrir la carpeta", str(error), parent=self.root)

    def actualizar(self):
        try:
            while True:
                tipo, valor = self.cola.get_nowait()
                if tipo == "mensaje":
                    self.detalles.config(state="normal")
                    self.detalles.insert("end", valor + "\n")
                    self.detalles.see("end")
                    self.detalles.config(state="disabled")
                elif tipo == "carpeta":
                    self.carpeta_resultados = valor
                    self.boton_carpeta.config(state="normal")
                else:
                    self.progreso.stop()
                    self.estado.config(text="Verificación completada." if valor == 0 else "Verificación con errores.")
                    self.boton.config(state="normal")
        except queue.Empty:
            pass
        self.root.after(100, self.actualizar)


def main():
    root = tk.Tk()
    VentanaVerificacion(root)
    root.mainloop()


if __name__ == "__main__":
    main()