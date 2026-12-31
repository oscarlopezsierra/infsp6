"""Comprueba la propia orden: que pasa cuando debe y que falla cuando debe.

    python3 Pruebas/comprobar_probar.py

Cada prueba lanza probar.py sobre una copia temporal de Pruebas/ que solo
contiene la partida corta, estropeada de una manera concreta.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PRUEBAS = Path(__file__).resolve().parent
BIBLIOTECA = PRUEBAS.parent / "Libreria INFSP6"
CONFIGURACIONES = [f"{f}{d}" for f in ("Z5", "Z8", "Glulx") for d in ("", " con DEBUG")]


def lanzar(pruebas, *argumentos):
    r = subprocess.run([sys.executable, str(pruebas / "probar.py"), *argumentos],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       encoding="utf-8")
    return r.returncode, r.stdout


class PartidaCorta(unittest.TestCase):
    def comprobar_que_pasa(self, *argumentos):
        codigo, salida = lanzar(PRUEBAS, *argumentos, "partida-corta")
        self.assertEqual(codigo, 0, salida)
        lineas = salida.splitlines()
        for configuracion in CONFIGURACIONES:
            self.assertIn(f"bien   partida-corta, {configuracion}", lineas)

    def test_pasa_con_la_biblioteca_de_esta_copia(self):
        self.comprobar_que_pasa()

    def test_pasa_con_la_biblioteca_de_una_carpeta(self):
        self.comprobar_que_pasa("--biblioteca", str(BIBLIOTECA))

    def test_pasa_con_la_biblioteca_de_un_commit(self):
        self.comprobar_que_pasa("--biblioteca", "c3f7930")


class Fallos(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.pruebas = Path(temporal.name) / "Pruebas"
        self.pruebas.mkdir()
        for nombre in ("probar.py", "dependencias.json"):
            shutil.copy(PRUEBAS / nombre, self.pruebas)
        for nombre in ("regtest", "partida-corta"):
            shutil.copytree(PRUEBAS / nombre, self.pruebas / nombre)
        # Comparte lo ya descargado, para no pedirlo en cada prueba.
        (PRUEBAS / ".cache").mkdir(exist_ok=True)
        (self.pruebas / ".cache").symlink_to(PRUEBAS / ".cache")
        self.juego = self.pruebas / "partida-corta" / "partida-corta.inf"
        self.guion = self.juego.with_suffix(".regtest")
        self.lista = self.pruebas / "juegos.txt"
        self.lista.write_text("partida-corta/partida-corta\n", encoding="utf-8")
        self.avisos = self.juego.with_suffix(".avisos")

    def lanzar_copia(self, *argumentos):
        return lanzar(self.pruebas, "--biblioteca", str(BIBLIOTECA), *argumentos)

    def agregar(self, archivo, texto):
        with archivo.open("a", encoding="utf-8") as f:
            f.write(texto)

    def comprobar_que_falla(self, motivo, *argumentos):
        codigo, salida = self.lanzar_copia(*argumentos)
        self.assertEqual(codigo, 1, salida)
        self.assertIn(motivo, salida)
        self.assertNotIn("Traceback", salida)
        return salida

    def test_la_copia_sin_estropear_pasa(self):
        codigo, salida = self.lanzar_copia()
        self.assertEqual(codigo, 0, salida)

    def test_falla_si_no_compila(self):
        self.agregar(self.juego, "\n[ Rota; esto_no_existe(); ];\n")
        self.comprobar_que_falla("no compila")

    def test_falla_si_el_compilador_se_detiene_sin_escribir_Error(self):
        self.agregar(self.juego, '\nInclude "no_existe";\n')
        salida = self.comprobar_que_falla("no compila")
        self.assertNotIn("Error:", salida)

    def test_falla_si_aparece_un_aviso_no_previsto(self):
        self.agregar(self.juego, "\n[ Avisa x; ];\n")
        self.comprobar_que_falla('Local variable "x" declared but not used')

    def test_pasa_si_el_aviso_esta_previsto(self):
        fuente = self.juego.read_text(encoding="utf-8")
        self.juego.write_text(fuente.replace("location = Desvan;", "location = Desvan; Avisa();")
                              + "\n[ Avisa x; ];\n", encoding="utf-8")
        self.agregar(self.avisos,
                     '# Motivo: se provoca aquí.\nLocal variable "x" declared but not used\n')
        codigo, salida = self.lanzar_copia()
        self.assertEqual(codigo, 0, salida)

    def test_falla_si_desaparece_un_aviso_previsto(self):
        self.agregar(self.avisos, 'Local variable "x" declared but not used\n')
        self.comprobar_que_falla("no aparece el aviso previsto")

    def test_falla_si_no_coincide_el_texto(self):
        self.agregar(self.guion, "\n* otro\n> examina baúl\nUn baúl de cartón.\n")
        self.comprobar_que_falla("Un baúl de cartón.")

    def test_falla_si_falta_el_guion(self):
        self.guion.unlink()
        self.comprobar_que_falla("falta partida-corta.regtest")

    def test_falla_si_falta_el_juego(self):
        self.juego.unlink()
        self.comprobar_que_falla("falta partida-corta.inf")

    def test_falla_si_el_guion_no_tiene_casos(self):
        self.guion.write_text("# vacío\n", encoding="utf-8")
        self.comprobar_que_falla("no tiene casos")

    def test_falla_si_un_caso_no_dice_que_espera(self):
        self.agregar(self.guion, "\n* sin_esperado\n> mira\n")
        self.comprobar_que_falla("sin_esperado")

    def test_falla_si_un_caso_espera_algo_tras_incluir_otro(self):
        self.agregar(self.guion, "\n* -base\n> mira\nDesván\n"
                                 "\n* incluye\n>{include} -base\nTEXTO QUE NO EXISTE\n")
        self.comprobar_que_falla("{include}")

    def test_falla_si_se_espera_una_expresion_vacia(self):
        self.agregar(self.guion, "\n* vacia\n> mira\n/\n")
        self.comprobar_que_falla("vacia")

    def test_falla_si_la_cabecera_del_juego_fija_DEBUG_o_calla_los_avisos(self):
        fuente = self.juego.read_text(encoding="utf-8")
        for opcion in ("-D", "-~D", "-w"):
            with self.subTest(opcion):
                self.juego.write_text(f"!% {opcion}\n{fuente}", encoding="utf-8")
                self.comprobar_que_falla(f"!% {opcion}")

    def test_falla_si_el_juego_termina_antes_de_tiempo(self):
        self.agregar(self.guion, "\n* se_acaba\n> abandonar\n> sí\n> mira\nDesván\n")
        self.comprobar_que_falla("se_acaba")

    def test_falla_si_un_caso_solo_tiene_negaciones(self):
        self.agregar(self.guion, "\n* solo_niega\n> mira\n!unicornio\n{invert}dragón\n")
        self.comprobar_que_falla("solo_niega")

    def test_falla_si_el_eco_de_la_orden_basta_para_cumplir_lo_esperado(self):
        fuente = self.guion.read_text(encoding="utf-8")
        for esperado in ("unicornio", "{vital}unicornio", "{count=1}unicornio",
                         "/unicornio$", "/^>?examina"):
            with self.subTest(esperado):
                self.guion.write_text(f"{fuente}\n* eco\n> examina unicornio\n{esperado}\n",
                                      encoding="utf-8")
                self.comprobar_que_falla("«eco»")

    def test_falla_si_se_borra_un_juego(self):
        shutil.rmtree(self.juego.parent)
        self.comprobar_que_falla("no está partida-corta/partida-corta")

    def test_falla_si_un_juego_no_esta_en_la_lista(self):
        for carpeta in (self.pruebas, self.pruebas / "a" / "b"):
            with self.subTest(carpeta):
                carpeta.mkdir(parents=True, exist_ok=True)
                perdido = carpeta / "perdido.inf"
                shutil.copy(self.juego, perdido)
                self.comprobar_que_falla("perdido no está en juegos.txt")
                perdido.unlink()

    def test_falla_si_dos_juegos_se_llaman_igual(self):
        shutil.copytree(self.juego.parent, self.pruebas / "otra")
        self.agregar(self.lista, "otra/partida-corta\n")
        self.comprobar_que_falla("se llaman igual")

    def test_falla_si_la_lista_de_juegos_esta_vacia(self):
        shutil.rmtree(self.juego.parent)
        self.lista.write_text("", encoding="utf-8")
        self.comprobar_que_falla("no hay ningún juego")

    def test_falla_si_se_pide_un_juego_que_no_existe(self):
        self.comprobar_que_falla("no-existe", "no-existe")

    def test_falla_si_no_existe_la_biblioteca(self):
        codigo, salida = lanzar(self.pruebas, "--biblioteca", "no-existe")
        self.assertEqual(codigo, 1, salida)
        self.assertIn("no-existe", salida)

    def test_se_detiene_si_la_suma_prevista_difiere_en_un_digito(self):
        archivo = self.pruebas / "dependencias.json"
        dependencias = json.loads(archivo.read_text(encoding="utf-8"))
        minimist = dependencias["minimist"]
        ultimo = "0" if minimist["sha256"][-1] != "0" else "1"
        minimist["sha256"] = minimist["sha256"][:-1] + ultimo
        archivo.write_text(json.dumps(dependencias), encoding="utf-8")
        self.comprobar_que_falla("SHA-256")

    def test_se_detiene_si_una_descarga_tiene_otra_suma(self):
        archivo = self.pruebas / "dependencias.json"
        dependencias = json.loads(archivo.read_text(encoding="utf-8"))
        falsa = self.pruebas / "falsa.zip"
        falsa.write_bytes(b"otro contenido")
        # Otra suma que la guardada en caché, para que tenga que descargar.
        dependencias["biblioteca inglesa"].update(url=falsa.as_uri(), sha256="0" * 64)
        archivo.write_text(json.dumps(dependencias), encoding="utf-8")
        salida = self.comprobar_que_falla("SHA-256")
        self.assertNotIn("partida-corta", salida)


if __name__ == "__main__":
    unittest.main()
