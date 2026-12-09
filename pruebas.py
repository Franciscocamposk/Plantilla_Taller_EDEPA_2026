# Pruebas de los dos generadores. Ejecutar con: python pruebas.py
import importlib.machinery
import importlib.util
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd

import generar_estadistica as ge
import generar_probabilidad as gp

REPETICIONES = 20_000


class Moda(unittest.TestCase):
    def test_sin_repeticiones(self):
        self.assertEqual(ge.estadisticos([3, 1, 2])["moda_texto"], "No hay moda")

    def test_una_moda(self):
        self.assertEqual(ge.estadisticos([7, 7, 7])["moda_texto"], "7")
        self.assertEqual(ge.estadisticos([4, 4, 5, 9])["moda_texto"], "4")

    def test_empate_parcial(self):
        self.assertEqual(ge.estadisticos([60, 63, 63, 64, 64, 82, 82])["moda_texto"], "63, 64, 82")

    def test_empate_total(self):
        self.assertEqual(ge.estadisticos([1, 1, 2, 2, 5, 5, 8, 8, 9, 9])["moda_texto"], "No hay moda")


class Medidas(unittest.TestCase):
    def test_ejemplo_del_articulo(self):
        e = ge.estadisticos([4920, 5414, 6596, 7150, 8022, 8121, 8396, 8403])
        self.assertEqual((e["suma"], e["media"], e["recorrido"], e["mediana"]), (57022, 7127.75, 3483, 7586))

    def test_mediana_impar_y_par(self):
        self.assertEqual(ge.estadisticos([82, 60, 64, 63, 64, 63, 82])["mediana"], 64)
        self.assertEqual(ge.estadisticos([1, 2, 3, 4])["mediana"], 2.5)

    def test_interpretacion_segun_los_datos(self):
        self.assertIn("mayor que la mediana", ge.interpretacion(ge.estadisticos([1, 2, 3, 4, 100])))
        self.assertIn("menor que la mediana", ge.interpretacion(ge.estadisticos([1, 97, 98, 99, 100])))
        self.assertIn("son cercanas", ge.interpretacion(ge.estadisticos([10, 20, 30, 40, 50])))


class Muestras(unittest.TestCase):
    def test_muestra_repetida_siempre_tiene_moda(self):
        random.seed(1)
        for _ in range(REPETICIONES):
            m = ge.muestra_repetida()
            self.assertTrue(5 <= len(m) <= 7)
            self.assertNotEqual(ge.estadisticos(m)["moda_texto"], "No hay moda")

    def test_muestra_en_rango_y_ordenada(self):
        random.seed(2)
        for _ in range(1000):
            m = ge.muestra(8, 18, 45)
            self.assertEqual(m, sorted(m))
            self.assertTrue(all(18 <= x <= 45 for x in m))


class Probabilidad(unittest.TestCase):
    def test_conteos_coherentes(self):
        random.seed(3)
        pares = [(i, j) for i in range(1, 7) for j in range(1, 7)]
        for _ in range(REPETICIONES):
            b = gp.prob_bolsa()
            self.assertEqual(b["p1_n"], b["p1_r"] + b["p1_a"] + b["p1_v"])
            self.assertGreaterEqual(b["p1_r"], 3)
            d = gp.prob_dados()
            self.assertEqual(d["p2_fav_s"], sum(1 for i, j in pares if i + j == d["p2_s"]))
            self.assertEqual(d["p2_fav_t"], sum(1 for i, j in pares if i + j > d["p2_t"]))
            t = gp.prob_tabla()
            self.assertEqual(t["p3_total"], t["p3_tsi"] + t["p3_tno"])
            self.assertEqual(t["p3_total"], t["p3_ta"] + t["p3_tb"])
            f = gp.prob_frecuencia()
            self.assertEqual(sum(f["p4_frec"]), f["p4_N"])
            self.assertEqual(f["p4_f"], f["p4_frec"][f["p4_cara"] - 1])

    def test_ejemplo_del_articulo(self):
        self.assertIn(r"\dfrac{20}{156} = \dfrac{5}{39}", gp.prob_tex(20, 156))
        self.assertEqual(Fraction(22, 42), Fraction(11, 21))
        self.assertEqual(Fraction(42, 84) * Fraction(45, 84), Fraction(15, 56))


class Archivos(unittest.TestCase):
    def test_generadores_funcionan_sin_archivos_del_proyecto(self):
        codigo = '''
import importlib.util
import pathlib
import sys

tipo, excel = sys.argv[1:]
archivo = pathlib.Path.cwd() / ("generar_" + tipo + ".py")
spec = importlib.util.spec_from_file_location("generador_aislado", archivo)
modulo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo)
modulo.compilar = lambda *args: None
assert modulo.procesar(excel, lambda mensaje: None, semilla=2026)
for modo in ("practicas", "soluciones"):
    salida = archivo.parent / ("practicas_" + tipo) / (modo + "_" + tipo + ".tex")
    texto = salida.read_text(encoding="utf-8")
    assert r"Ana\\_Perez \\& 100\\%" in texto and "Luis" in texto
    assert r"\\end{document}" in texto
    assert ("Hoja de respuestas:" in texto) == (modo == "soluciones")
'''
        with tempfile.TemporaryDirectory() as tmp:
            excel = os.path.join(tmp, "lista.xlsx")
            pd.DataFrame({"Nombre": ["Ana_Perez & 100%", "Luis"]}).to_excel(excel, index=False)
            for tipo in ("estadistica", "probabilidad", "mi_practica"):
                with self.subTest(tipo=tipo):
                    carpeta = os.path.join(tmp, tipo)
                    os.mkdir(carpeta)
                    nombre = f"generar_{tipo}.py"
                    shutil.copy(os.path.join(os.path.dirname(__file__), nombre), carpeta)
                    subprocess.run([sys.executable, "-I", "-c", codigo, tipo, excel],
                                   cwd=carpeta, check=True, capture_output=True, text=True)

    def test_encabezado_en_la_tercera_fila(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = os.path.join(tmp, "lista.xlsx")
            pd.DataFrame([["Lista del grupo", None], [None, None], ["Nombre", "Sección"],
                          ["Ana", "10-1"], [None, "10-1"], ["Luis", "10-2"]]).to_excel(ruta, header=False, index=False)
            df = ge.leer_excel(ruta)
            self.assertIn("Nombre", df.columns)
            nombres = [str(x) for x in df["Nombre"] if str(x).strip() and str(x).lower() != "nan"]
            self.assertEqual(nombres, ["Ana", "Luis"])

    def test_escape_latex(self):
        self.assertEqual(ge.esc("Ana_Perez & 100%"), r"Ana\_Perez \& 100\%")


class Reproducibilidad(unittest.TestCase):
    def test_misma_semilla_mismos_datos(self):
        random.seed(2026)
        a = ge.datos_estudiante(0, "X")
        random.seed(2026)
        self.assertEqual(a, ge.datos_estudiante(0, "X"))


class Verificador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ruta = os.path.join(os.path.dirname(__file__), "verificar_instalacion.pyw")
        loader = importlib.machinery.SourceFileLoader("verificador_pruebas", ruta)
        spec = importlib.util.spec_from_loader(loader.name, loader)
        cls.verificador = importlib.util.module_from_spec(spec)
        loader.exec_module(cls.verificador)

    def test_comprueba_generador_mi_practica_y_compila_ambos_pdf(self):
        import generar_mi_practica as practica

        comandos = []

        def ejecutar(comando, **opciones):
            comandos.append(comando)
            if "--version" in comando:
                return SimpleNamespace(stdout="MiKTeX")
            archivo = Path(comando[-1])
            if "-draftmode" not in comando:
                archivo.with_suffix(".pdf").write_bytes(b"%PDF-1.4\n")
            return SimpleNamespace(returncode=0)

        mensajes = []
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta_practicas = Path(carpeta) / "practicas_mi_practica"
            carpeta_practicas.mkdir()
            archivo_existente = carpeta_practicas / "practicas_mi_practica.pdf"
            archivo_existente.write_bytes(b"archivo anterior")
            salidas = []
            with patch.object(self.verificador, "verificar_python", return_value=True), \
                 patch.object(self.verificador, "encontrar_pdflatex", return_value="pdflatex"), \
                 patch.object(self.verificador.subprocess, "run", side_effect=ejecutar), \
                 patch.object(practica, "OUTPUT_DIR", str(carpeta_practicas)), \
                 patch.object(practica, "procesar", wraps=practica.procesar) as procesar:
                self.assertEqual(self.verificador.verificar(mensajes.append, salidas.append), 0)
                self.assertEqual(self.verificador.verificar(mensajes.append, salidas.append), 0)
            carpetas_prueba = list(carpeta_practicas.glob("prueba_*"))
            self.assertEqual(len(carpetas_prueba), 2)
            self.assertEqual(set(salidas), set(carpetas_prueba))
            self.assertEqual(archivo_existente.read_bytes(), b"archivo anterior")
            for carpeta_prueba in carpetas_prueba:
                for modo in ("practicas", "soluciones"):
                    self.assertTrue((carpeta_prueba / f"{modo}_mi_practica.pdf").is_file())
                    self.assertTrue((carpeta_prueba / f"{modo}_mi_practica.tex").is_file())
        self.assertEqual(procesar.call_count, 2)
        archivos = [Path(comando[-1]).name for comando in comandos if "--version" not in comando]
        self.assertEqual(archivos.count("practicas_mi_practica.tex"), 4)
        self.assertEqual(archivos.count("soluciones_mi_practica.tex"), 4)
        self.assertTrue(any("Mi práctica funciona" in mensaje for mensaje in mensajes))

    def test_no_instala_librerias_ya_disponibles(self):
        with patch.object(self.verificador.importlib, "import_module", return_value=SimpleNamespace()), \
             patch.object(self.verificador.subprocess, "run") as ejecutar:
            self.assertTrue(self.verificador.verificar_python(lambda mensaje: None))
        ejecutar.assert_not_called()

    def test_miktex_no_instala_si_compila_sin_instalador(self):
        mensajes = []
        with patch.object(self.verificador.subprocess, "run") as ejecutar:
            self.verificador.compilar_latex(["pdflatex", "prueba.tex"], ejecutar, True, mensajes.append)
        ejecutar.assert_called_once()
        self.assertIn("--disable-installer", ejecutar.call_args.args[0])
        self.assertNotIn("--enable-installer", ejecutar.call_args.args[0])
        self.assertFalse(mensajes)

    def test_miktex_intenta_instalar_si_falla_compilacion(self):
        error = subprocess.CalledProcessError(1, "pdflatex", output=b"! LaTeX Error: File `paquete.sty' not found.")
        mensajes = []
        with patch.object(self.verificador.subprocess, "run", side_effect=[error, SimpleNamespace()]) as ejecutar:
            self.verificador.compilar_latex(["pdflatex", "prueba.tex"], ejecutar, True, mensajes.append)
        self.assertEqual(ejecutar.call_count, 2)
        self.assertIn("--disable-installer", ejecutar.call_args_list[0].args[0])
        self.assertIn("--enable-installer", ejecutar.call_args_list[1].args[0])
        self.assertTrue(mensajes)

    def test_miktex_no_instala_por_error_de_latex(self):
        error = subprocess.CalledProcessError(1, "pdflatex", output=b"! Undefined control sequence.")
        with patch.object(self.verificador.subprocess, "run", side_effect=error) as ejecutar:
            with self.assertRaises(subprocess.CalledProcessError):
                self.verificador.compilar_latex(["pdflatex", "prueba.tex"], ejecutar, True, lambda mensaje: None)
        ejecutar.assert_called_once()
        self.assertIn("--disable-installer", ejecutar.call_args.args[0])

    def test_texlive_completo_no_necesita_gestor(self):
        def buscar(nombre):
            return "kpsewhich" if nombre == "kpsewhich" else None

        with patch.object(self.verificador.shutil, "which", side_effect=buscar), \
             patch.object(self.verificador.subprocess, "run", return_value=SimpleNamespace(returncode=0)) as ejecutar:
            self.assertTrue(self.verificador.instalar_paquetes_texlive(lambda mensaje: None))
        self.assertTrue(all(comando.args[0][0] == "kpsewhich" for comando in ejecutar.call_args_list))

    def test_instala_solo_librerias_faltantes(self):
        intentos = {}

        def importar(nombre):
            intentos[nombre] = intentos.get(nombre, 0) + 1
            if nombre == "openpyxl" and intentos[nombre] == 1:
                raise ModuleNotFoundError(nombre)
            return SimpleNamespace()

        mensajes = []
        with patch.object(self.verificador.importlib, "import_module", side_effect=importar), \
             patch.object(self.verificador.importlib.util, "find_spec", return_value=object()), \
             patch.object(self.verificador.site, "ENABLE_USER_SITE", False), \
             patch.object(self.verificador.subprocess, "run") as ejecutar:
            self.assertTrue(self.verificador.verificar_python(mensajes.append))
        comando = ejecutar.call_args.args[0]
        self.assertIn("pip", comando)
        self.assertEqual(comando[-1], "openpyxl")
        self.assertNotIn("pandas", comando)
        self.assertIn("[OK] openpyxl instalado", mensajes)

    def test_informa_error_de_pip(self):
        mensajes = []
        error = subprocess.CalledProcessError(1, "pip", stderr=b"sin conexion")
        with patch.object(self.verificador.importlib, "import_module", side_effect=ModuleNotFoundError("falta")), \
             patch.object(self.verificador.importlib.util, "find_spec", return_value=object()), \
             patch.object(self.verificador.subprocess, "run", side_effect=error):
            self.assertFalse(self.verificador.verificar_python(mensajes.append))
        self.assertTrue(any("sin conexion" in mensaje for mensaje in mensajes))

    def test_instala_miktex_para_usuario(self):
        with patch.object(self.verificador.sys, "platform", "win32"), \
             patch.object(self.verificador.subprocess, "CREATE_NO_WINDOW", 0, create=True), \
             patch.object(self.verificador.shutil, "which", return_value="winget"), \
             patch.object(self.verificador, "encontrar_pdflatex", return_value="pdflatex"), \
             patch.object(self.verificador.subprocess, "run") as ejecutar:
            self.assertEqual(self.verificador.instalar_miktex(lambda mensaje: None), "pdflatex")
        comando = ejecutar.call_args.args[0]
        self.assertEqual(comando[comando.index("--scope") + 1], "user")
        self.assertIn("--disable-interactivity", comando)

    def test_instala_solo_paquetes_faltantes_texlive(self):
        comandos = []
        with tempfile.TemporaryDirectory() as carpeta:
            def ejecutar(comando, **opciones):
                comandos.append(comando)
                if comando[-1] == "siunitx.sty":
                    return SimpleNamespace(returncode=1, stdout=b"")
                if comando[-1] == "-var-value=TEXMFHOME":
                    return SimpleNamespace(returncode=0, stdout=carpeta)
                return SimpleNamespace(returncode=0, stdout=b"")

            with patch.object(self.verificador.shutil, "which", side_effect=lambda nombre: nombre), \
                 patch.object(self.verificador.subprocess, "run", side_effect=ejecutar):
                self.assertTrue(self.verificador.instalar_paquetes_texlive(lambda mensaje: None))
        self.assertIn(["tlmgr", "init-usertree"], comandos)
        self.assertIn(["tlmgr", "--usermode", "install", "siunitx"], comandos)


if __name__ == "__main__":
    unittest.main(verbosity=2)
