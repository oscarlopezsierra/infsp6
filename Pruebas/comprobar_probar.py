"""Comprueba la propia orden: que pasa cuando debe y que falla cuando debe.

    python3 Pruebas/comprobar_probar.py

Cada prueba lanza probar.py sobre una copia temporal de Pruebas/ que solo
contiene un juego, estropeado de una manera concreta.
"""

import json
import re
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


class CopiaDeUnJuego(unittest.TestCase):
    """Base: una copia de Pruebas/ con un solo juego, que está en su carpeta."""
    nombre = None

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.pruebas = Path(temporal.name) / "Pruebas"
        self.pruebas.mkdir()
        for nombre in ("probar.py", "comparador.py", "interprete.py", "inventario.py",
                       "textos.py", "dependencias.json"):
            shutil.copy(PRUEBAS / nombre, self.pruebas)
        for nombre in ("regtest", self.nombre):
            shutil.copytree(PRUEBAS / nombre, self.pruebas / nombre)
        # Comparte lo ya descargado, para no pedirlo en cada prueba.
        (PRUEBAS / ".cache").mkdir(exist_ok=True)
        (self.pruebas / ".cache").symlink_to(PRUEBAS / ".cache")
        self.juego = self.pruebas / self.nombre / f"{self.nombre}.inf"
        self.lista = self.pruebas / "juegos.txt"
        self.lista.write_text(f"{self.nombre}/{self.nombre}\n", encoding="utf-8")

    def lanzar_con(self, biblioteca, *argumentos):
        """Prueba solo su juego: el inventario cita casos que la copia no tiene."""
        return lanzar(self.pruebas, "--biblioteca", str(biblioteca), *argumentos, self.nombre)

    def lanzar_copia(self, *argumentos):
        return self.lanzar_con(BIBLIOTECA, *argumentos)

    def agregar(self, archivo, texto):
        with archivo.open("a", encoding="utf-8") as f:
            f.write(texto)

    def comprobar_que_falla(self, motivo, *argumentos):
        codigo, salida = self.lanzar_copia(*argumentos)
        self.assertEqual(codigo, 1, salida)
        self.assertIn(motivo, salida)
        self.assertNotIn("Traceback", salida)
        return salida


class Fallos(CopiaDeUnJuego):
    nombre = "partida-corta"

    def setUp(self):
        super().setUp()
        self.guion = self.juego.with_suffix(".regtest")
        self.avisos = self.juego.with_suffix(".avisos")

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


class Diferencial(CopiaDeUnJuego):
    nombre = "diferencial"

    def setUp(self):
        super().setUp()
        self.parejas = self.juego.with_suffix(".parejas")
        self.testigo = self.juego.with_name("testigo.h")

    def escribir(self, *lineas):
        self.parejas.write_text("\n".join(["* caso", *lineas, ""]), encoding="utf-8")

    def comprobar_que_pasa(self):
        codigo, salida = self.lanzar_copia()
        self.assertEqual(codigo, 0, salida)
        for configuracion in CONFIGURACIONES:
            self.assertIn(f"bien   diferencial, {configuracion}", salida.splitlines())

    def comprobar_que_falla_en_todas(self, motivo):
        salida = self.comprobar_que_falla(motivo)
        self.assertEqual(salida.count(motivo), len(CONFIGURACIONES), salida)
        return salida

    def test_la_copia_sin_estropear_pasa(self):
        self.comprobar_que_pasa()

    def test_no_compara_los_textos(self):
        nombres = self.juego.with_name("nombres-es.h")
        nombres.write_text(nombres.read_text(encoding="utf-8").replace('"llave"', '"ganzúa"'),
                           encoding="utf-8")
        self.escribir("take key | coge la llave", "inventory | inventario")
        self.comprobar_que_pasa()

    def test_falla_si_difiere_el_efecto(self):
        self.escribir("take key | coge la caja")
        self.comprobar_que_falla_en_todas("efecto distinto")

    def test_falla_si_solo_difiere_la_accion(self):
        self.escribir("examine box | examina la llave")
        self.comprobar_que_falla_en_todas("acción distinta")

    def test_falla_si_solo_difiere_el_error_del_parser(self):
        self.escribir("? prueba los errores", "take unicorn | xyzzy la llave")
        self.comprobar_que_falla_en_todas("error del parser distinto")

    # Volcados que faltan.

    def estropear(self, archivo, antes, despues):
        texto = archivo.read_text(encoding="utf-8")
        self.assertIn(antes, texto)
        archivo.write_text(texto.replace(antes, despues, 1), encoding="utf-8")

    def test_falla_si_falta_el_volcado_inicial(self):
        self.estropear(self.testigo, "Prompt:\n        Vuelca();", "Prompt:")
        self.escribir("wait | espera")
        self.comprobar_que_falla_en_todas("(inicio): [en] falta el volcado")

    def test_falla_si_falta_un_volcado_a_mitad_en_los_dos_idiomas(self):
        self.estropear(self.testigo, "Prompt:\n        Vuelca();",
                       "Prompt:\n        if (turns < 2) Vuelca();")
        self.escribir("wait | espera", "wait | espera", "wait | espera")
        self.comprobar_que_falla_en_todas("falta el volcado")

    def test_falla_si_falta_el_volcado_en_una_pregunta(self):
        self.estropear(self.testigo, "lm_n);\n        Vuelca();", "lm_n);")
        self.escribir("quit | abandonar", "no | no")
        self.comprobar_que_falla_en_todas("quit | abandonar: [en] falta el volcado")

    def test_no_toma_por_nuevo_un_volcado_que_repite_el_interprete(self):
        self.estropear(self.testigo, "Prompt:\n        Vuelca();",
                       "Prompt:\n        if (~~cargada) Vuelca();")
        self.estropear(self.testigo, "Object LibraryMessages", "Global cargada;\nObject LibraryMessages")
        self.estropear(self.testigo, "      default:\n",
                       "      default:\n        if (action == ##Restore) cargada = true;\n")
        self.escribir("save | guardar", "{f} partida | {f} partida",
                      "restore | cargar", "{f} partida | {f} partida")
        self.comprobar_que_falla_en_todas("falta el volcado")

    def test_falla_si_la_partida_termina(self):
        self.escribir("quit | abandonar", "yes | sí")
        self.comprobar_que_falla_en_todas("yes | sí: [en]")

    def test_falla_si_las_anotaciones_no_caben_en_el_volcado(self):
        self.estropear(self.testigo, "MAX_ANOTACIONES = 60", "MAX_ANOTACIONES = 1")
        self.escribir("take key | coge la llave")
        self.comprobar_que_falla_en_todas("MAX_ANOTACIONES")

    def test_falla_si_el_caso_acaba_sin_responder_a_la_peticion_de_un_archivo(self):
        self.escribir("save | guardar")
        self.comprobar_que_falla_en_todas("sin dar el nombre del archivo")

    def test_distingue_las_acciones_de_control(self):
        self.escribir("score | breve")
        self.comprobar_que_falla_en_todas("acción distinta")

    def test_distingue_una_pregunta_del_parser_de_un_rechazo_o_de_otra_pregunta(self):
        for pareja in ("take | lalve, espera", "take ball | coge"):
            with self.subTest(pareja):
                self.escribir(pareja)
                self.comprobar_que_falla_en_todas(f"{pareja}: acción distinta")

    def test_falla_si_un_objeto_no_tiene_clave(self):
        self.estropear(self.juego, 'class N_BolaRoja\n  with clave "BOLA_ROJA"', "class N_BolaRoja")
        self.escribir("wait | espera")
        self.comprobar_que_falla_en_todas("sin clave")

    # Órdenes que nadie entiende.

    def test_falla_si_ningun_idioma_entiende_la_orden(self):
        for pareja in ("take kye | coge la lalve", "ann, tkae key | ana, cgoe la llave",
                       "table, wait | mesa, espera", "kye, wait | lalve, espera"):
            with self.subTest(pareja):
                self.escribir(pareja)
                self.comprobar_que_falla_en_todas("caso inválido")

    def test_una_diferencia_conocida_no_da_por_valida_una_orden_que_nadie_entiende(self):
        self.escribir("~ motivo", "en: error 1", "es: error 11", "take kye | xyzzy")
        self.comprobar_que_falla_en_todas("caso inválido")

    def test_pasa_si_el_caso_declara_que_nadie_entiende_la_orden(self):
        self.escribir("? no está a la vista", "take unicorn | coge el unicornio")
        self.comprobar_que_pasa()

    def test_falla_si_alguien_entiende_la_orden_que_se_declara_sin_entender(self):
        self.escribir("? no es verdad", "take key | coge la llave")
        self.comprobar_que_falla_en_todas("sí se entiende")

    def test_la_declaracion_solo_vale_para_su_orden(self):
        self.escribir("? no está a la vista", "take unicorn | coge el unicornio",
                      "take kye | coge la lalve")
        self.comprobar_que_falla_en_todas("take kye | coge la lalve: caso inválido")

    def test_falla_si_no_existe_la_situacion(self):
        self.escribir("sit 99", "wait | espera")
        self.comprobar_que_falla_en_todas("no existe la situación")

    # Diferencias conocidas.

    EXAMINAR = ("~ se provoca aquí",
                "en: acción JUGADOR Examine LAMPARA -",
                "es: acción JUGADOR Examine LLAVE -",
                "examine lamp | examina la llave")
    COGER = ("~ se provoca aquí",
             "en: LLAVE.en=JUGADOR, LLAVE.moved=sí, acción JUGADOR Take LLAVE -",
             "es: LLAVE.en=COCINA, LLAVE.moved=no, acción JUGADOR Take MESA -",
             "take key | coge la mesa")

    def test_pasa_si_la_diferencia_es_la_declarada(self):
        self.escribir(*self.EXAMINAR, "wait | espera", *self.COGER)
        self.comprobar_que_pasa()

    def test_falla_si_la_diferencia_no_es_la_declarada(self):
        for pareja in ("take key | examina la mesa", "take key | xyzzy", "take coin | coge la mesa"):
            with self.subTest(pareja):
                self.escribir(*self.COGER[:-1], pareja)
                self.comprobar_que_falla_en_todas("la diferencia no es la declarada")

    def test_el_fallo_da_la_diferencia_como_se_declara(self):
        self.escribir(self.COGER[-1])
        salida = self.comprobar_que_falla_en_todas("efecto distinto")
        for linea in self.COGER[1:3]:
            self.assertEqual(salida.count(linea + "\n"), len(CONFIGURACIONES), salida)

    def test_falla_si_desaparece_la_diferencia_conocida(self):
        self.escribir(*self.COGER[:-1], "take key | coge la llave")
        salida = self.comprobar_que_falla_en_todas("ya no hay diferencia")
        self.assertIn("se provoca aquí", salida)

    def test_la_diferencia_conocida_solo_vale_para_su_orden(self):
        self.escribir(*self.EXAMINAR, "take key | coge la caja")
        self.comprobar_que_falla_en_todas("take key | coge la caja: efecto distinto")

    def test_falla_si_hay_ordenes_tras_una_diferencia_conocida_de_efecto(self):
        self.escribir(*self.COGER, "wait | espera")
        self.comprobar_que_falla_en_todas("no se compara")

    # Formato de las parejas.

    def test_falla_si_las_parejas_estan_mal_escritas(self):
        for texto, motivo in (
                ("", "no tiene casos"),
                ("* vacío\n", "«vacío» no tiene órdenes"),
                ("* solo_prepara\nsit 1\n", "«solo_prepara» no tiene órdenes"),
                ("wait | espera\n", "antes del primer caso"),
                ("* a\nwait | espera\n* a\nwait | espera\n", "dos casos"),
                ("* a\nwait\n", "no es una pareja"),
                ("* a\nwait |\n", "no es una pareja"),
                ("* a\nwait | espera | aguarda\n", "no es una pareja"),
                ("* a\n~\nwait | espera\n", "falta el motivo"),
                ("* a\n?\nwait | espera\n", "falta el motivo"),
                ("* a\nwait | espera\n~ motivo\n", "no va delante de una orden"),
                ("* a\n~ motivo\n* b\nwait | espera\n", "no va delante de una orden"),
                ("* a\n~ motivo\nsit 1\nwait | espera\n", "no va delante de una orden"),
                ("* a\n~ uno\n~ dos\nwait | espera\n", "no va delante de una orden"),
                ("* a\n~ motivo\nwait | espera\n", "falta la diferencia esperada"),
                ("* a\n~ motivo\nen: x\nwait | espera\n", "falta la diferencia esperada"),
                ("* a\n~ motivo\nen: x\nes:\nwait | espera\n", "falta la diferencia esperada"),
                ("* a\n~ motivo\nen: x\nen: y\nes: z\nwait | espera\n", "repetida"),
                ("* a\nen: x\nwait | espera\n", "no sigue a una marca «~»")):
            with self.subTest(texto):
                self.parejas.write_text(texto, encoding="utf-8")
                self.comprobar_que_falla_en_todas(motivo)

    def test_falla_si_faltan_las_parejas(self):
        self.parejas.unlink()
        self.comprobar_que_falla_en_todas("diferencial.parejas")

    def test_falla_si_hay_parejas_y_guion(self):
        self.juego.with_suffix(".regtest").write_text("* a\n> mira\nCocina\n", encoding="utf-8")
        self.comprobar_que_falla_en_todas("sobra")


class Mensajes(CopiaDeUnJuego):
    nombre = "mensajes"

    def setUp(self):
        super().setUp()
        self.textos = self.juego.with_suffix(".textos")

    def leer(self):
        return self.textos.read_text(encoding="utf-8")

    def cambiar(self, antes, despues, archivo):
        texto = archivo.read_text(encoding="utf-8")
        self.assertIn(antes, texto)
        archivo.write_text(texto.replace(antes, despues), encoding="utf-8")

    def copiar_biblioteca(self, antes, despues, archivo="Spanish.h"):
        """Da una copia de INFSP6 con un cambio en un archivo."""
        copia = self.pruebas.parent / "biblioteca"
        shutil.rmtree(copia, ignore_errors=True)
        shutil.copytree(BIBLIOTECA, copia)
        self.cambiar(antes, despues, copia / archivo)
        return str(copia)

    def comprobar_que_lo_detecta(self, motivo, *cambio):
        """Con ese cambio en la biblioteca, falla por `motivo` en todas."""
        codigo, salida = self.lanzar_con(self.copiar_biblioteca(*cambio))
        self.assertEqual(codigo, 1, salida)
        self.assertEqual(salida.count(motivo), len(CONFIGURACIONES), salida)
        return salida

    def quitar_mensaje(self, titulo):
        """Quita un mensaje del archivo de textos."""
        secciones = self.leer().split("\n* ")
        quedan = [s for s in secciones if not s.startswith(titulo + "\n")
                  and not s.startswith(titulo + " [")]
        self.assertEqual(len(quedan), len(secciones) - 1)
        self.textos.write_text("\n* ".join(quedan), encoding="utf-8")

    def test_la_copia_sin_estropear_pasa_y_cuenta_lo_que_falta_por_revisar(self):
        codigo, salida = self.lanzar_copia()
        self.assertEqual(codigo, 0, salida)
        for configuracion in CONFIGURACIONES:
            self.assertIn(f"bien   mensajes, {configuracion}", salida.splitlines())
        self.assertIn("347 pares de acción y número", salida)
        self.assertRegex(salida, r"\d+ con errores conocidos")
        self.assertRegex(salida, r"\d+ con sospechas")
        self.assertRegex(salida, r"\d+ mensajes pendientes de lectura")

    def test_falla_si_cambia_un_mensaje(self):
        copia = self.copiar_biblioteca("fuera de lo común.", "fuera de lo normal.")
        codigo, salida = self.lanzar_con(copia)
        self.assertEqual(codigo, 1, salida)
        self.assertEqual(salida.count("«Listen 1»"), len(CONFIGURACIONES), salida)
        self.assertIn("fuera de lo normal.", salida)

    def test_falla_si_cambia_un_espacio_o_un_salto_de_linea(self):
        for antes, despues in (("No escuch\", (as_)", "No  escuch\", (as_)"),
                               ("Pasa el tiempo...\";", "Pasa el tiempo... \";"),
                               ("Pasa el tiempo...\";", "Pasa el tiempo...^\";")):
            with self.subTest(despues):
                copia = self.copiar_biblioteca(antes, despues)
                codigo, salida = self.lanzar_con(copia)
                self.assertEqual(codigo, 1, salida)

    def test_falla_si_un_mensaje_no_tiene_texto_ni_motivo(self):
        self.quitar_mensaje("Listen 1")
        self.comprobar_que_falla("«Listen 1»: no está en mensajes.textos")

    def test_falla_si_la_biblioteca_inglesa_tiene_un_mensaje_nuevo(self):
        cache = self.pruebas / ".cache"
        cache.unlink()
        cache.mkdir()
        for carpeta in (PRUEBAS / ".cache").iterdir():
            if carpeta.name.startswith("biblioteca-inglesa"):
                shutil.copytree(carpeta, cache / carpeta.name, symlinks=True)
            else:
                (cache / carpeta.name).symlink_to(carpeta)
        [verblib] = cache.glob("biblioteca-inglesa-*/*/verblib.h")
        self.cambiar("[ YesSub; L__M(##Yes); ];",
                     "[ YesSub; L__M(##Yes); if (noun) L__M(##Yes, 2, noun); ];", verblib)
        self.comprobar_que_falla("«Yes 2»: no está en mensajes.textos")

    def test_falla_si_sobra_un_mensaje(self):
        self.agregar(self.textos, "\n* Listen 99\nsiempre\n|Nada.¶\n")
        self.comprobar_que_falla("«Listen 99»: ya no existe")

    def test_falla_si_un_mensaje_guardado_esta_vacio(self):
        for resto in ("", "\n* Listen 98\nsiempre\n|Nada.¶\n"):
            with self.subTest(resto):
                self.agregar(self.textos, "\n* Listen 99\n" + resto)
                self.comprobar_que_falla("«Listen 99» no tiene textos")

    def test_falla_si_un_texto_vacio_no_tiene_motivo(self):
        self.agregar(self.textos, "\n* Listen 99\nsiempre\n-\n")
        self.comprobar_que_falla("falta el motivo")

    def test_falla_si_un_error_conocido_no_tiene_motivo(self):
        self.agregar(self.textos, "\n* Listen 99\n!\nsiempre\n|Nada.¶\n")
        self.comprobar_que_falla("falta el motivo")

    def test_falla_si_una_diferencia_entre_formatos_no_tiene_motivo(self):
        self.agregar(self.textos, "\n* Listen 99\nsiempre\n|Nada.¶\n@ Glulx:\nsiempre\n|Algo.¶\n")
        self.comprobar_que_falla("falta el motivo")

    def test_falla_si_desaparece_una_diferencia_entre_formatos(self):
        texto = "siempre\n|Pasa el tiempo...¶\n"
        self.cambiar(texto, texto + "@ Glulx: motivo\n" + texto, self.textos)
        self.comprobar_que_falla("ya no hay diferencia")

    def test_falla_si_el_juego_no_llega_al_final(self):
        self.cambiar("print \"^%%F^\";", "", self.juego)
        self.comprobar_que_falla("no ha terminado")

    def comprobar_que_pide_el_motivo(self, antes, despues):
        """Tras guardar los textos de otra biblioteca, falta escribir un motivo."""
        copia = self.copiar_biblioteca(antes, despues)
        codigo, salida = self.lanzar_con(copia, "--escribir-textos")
        self.assertEqual(codigo, 0, salida)
        codigo, salida = self.lanzar_con(copia)
        self.assertEqual(codigo, 1, salida)
        self.assertIn("falta el motivo", salida)

    def test_un_texto_que_desaparece_no_hereda_el_motivo_de_otro(self):
        self.comprobar_que_pide_el_motivo(
            'print_ret (The) actor, " te entrega ", (the) x1, ".";',
            'if (actor has pluralname) rtrue; '
            'print_ret (The) actor, " te entrega ", (the) x1, ".";')

    def test_una_diferencia_nueva_no_hereda_el_motivo_de_otra(self):
        self.comprobar_que_pide_el_motivo(
            '2: if (actor == player) "No ", (puedes_) " salir ", (del) x1,',
            '2:\n#Ifdef TARGET_GLULX;\nif (x1 has pluralname) "Solo en Glulx.";\n#Endif;\n'
            'if (actor == player) "No ", (puedes_) " salir ", (del) x1,')

    def test_escribe_los_textos_sin_perder_las_marcas_ni_dar_nada_por_aprobado(self):
        aprobado = self.leer().replace(" [pendiente]\n", "\n")
        self.textos.write_text(aprobado, encoding="utf-8")
        copia = self.copiar_biblioteca("fuera de lo común.", "fuera de lo normal.")
        codigo, salida = self.lanzar_con(copia, "--escribir-textos")
        self.assertEqual(codigo, 0, salida)
        self.assertIn("Listen 1", salida)
        esperado = (aprobado.replace("fuera de lo común.", "fuera de lo normal.")
                    .replace("\n* Listen 1\n", "\n* Listen 1 [pendiente]\n"))
        self.assertEqual(self.leer(), esperado)

    # Dialecto sudamericano.

    def test_falla_si_en_dialecto_sudamericano_cambia_un_mensaje_no_previsto(self):
        self.comprobar_que_lo_detecta(
            "«Listen 1 en sudamericano»: no está en mensajes.textos",
            'Listen: if (actor == player) "No escuch"',
            'Listen: if (dialecto_sudamericano) "Nada."; if (actor == player) "No escuch"')

    def test_falla_si_un_mensaje_deja_de_cambiar_en_dialecto_sudamericano(self):
        self.comprobar_que_lo_detecta(
            "«Take 1 en sudamericano»: ya no existe", 'print "Tomad";', 'print "Cogid";')

    def test_falla_si_cambia_un_mensaje_solo_en_dialecto_sudamericano(self):
        salida = self.comprobar_que_lo_detecta(
            "«Take 1 en sudamericano»: el texto no es el guardado",
            'print "Tomad";', 'print "Agarrad";')
        self.assertIn("previsto: |Tomado.¶", salida)
        self.assertIn("obtenido: |Agarrado.¶", salida)

    # Textos no numerados.

    def test_falla_si_cambia_un_texto_no_numerado(self):
        cambios = (
            ("números de 100 a 109", "100 = cien¶", 'print "ciento"', 'print "cien"'),
            ("centenas", "500 = cinco cientos¶", "quinientos", "cinco cientos"),
            ("millares", "1000 = un mil¶", 'print "mil"', 'print "un mil"'),
            ("números negativos", "-1 = negativo un¶", '"menos "', '"negativo "'),
            ("horas de la tarde", "13:00 =  1:00 p. m.¶", '" pm"', '" p. m."'),
            ("direcciones", " = al noreste¶", "al nordeste", "al noreste"),
            ("artículos y contracciones (las botas)", "(del) = d' las botas¶",
             'print "e "; } ! si NO ES', 'print "\' "; } ! si NO ES'),
            ("infinitivos de abre", "abre = abrirr¶",
             '"abrir" with', '"abrirr" with', "SpanishG.h"),
            ("respuestas de DIALECTO", "Dialecto castellano.¶",
             "Elegido dialecto CASTELLANO", "Dialecto castellano", "SpanishG.h"))
        copia = self.copiar_biblioteca(*cambios[0][2:])
        for _, _, antes, despues, *archivo in cambios[1:]:
            self.cambiar(antes, despues, Path(copia, *(archivo or ["Spanish.h"])))
        codigo, salida = self.lanzar_con(copia)
        self.assertEqual(codigo, 1, salida)
        for titulo, obtenido, *_ in cambios:
            with self.subTest(titulo):
                self.assertEqual(salida.count(f"«{titulo}»: el texto no es el guardado"),
                                 len(CONFIGURACIONES), salida)
                self.assertIn(obtenido, salida)

    def test_falla_si_la_gramatica_tiene_un_verbo_nuevo(self):
        self.comprobar_que_lo_detecta(
            "«infinitivos de tararea»: no está en mensajes.textos",
            "Verb 'canta'", "Verb 'tararea' * -> Sing;\nVerb 'canta'", "SpanishG.h")

    def test_falla_si_desaparece_un_verbo_de_la_gramatica(self):
        self.comprobar_que_lo_detecta(
            "«infinitivos de canta»: ya no existe",
            "Verb 'canta'\n    *                    -> Sing;", "", "SpanishG.h")

    def test_un_verbo_de_DEBUG_solo_se_espera_con_DEBUG(self):
        codigo, salida = self.lanzar_con(self.copiar_biblioteca(
            "Verb meta 'xlista'", "Verb meta 'xlistado'", "SpanishG.h"))
        self.assertEqual(codigo, 1, salida)
        for motivo in ("«infinitivos de xlista»: ya no existe",
                       "«infinitivos de xlistado»: no está en mensajes.textos"):
            self.assertEqual(salida.count(motivo), len(CONFIGURACIONES) / 2, salida)


class Inventario(unittest.TestCase):
    """Una copia de Pruebas/ con todos los juegos, porque la tabla cita sus casos."""

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.pruebas = Path(temporal.name) / "Pruebas"
        shutil.copytree(PRUEBAS, self.pruebas,
                        ignore=shutil.ignore_patterns(".cache", ".salida", "__pycache__"))
        self.cache = self.pruebas / ".cache"
        self.cache.symlink_to(PRUEBAS / ".cache")
        self.tabla = self.pruebas / "INVENTARIO.md"
        self.biblioteca = BIBLIOTECA

    def lanzar_inventario(self, *argumentos):
        return lanzar(self.pruebas, "--biblioteca", str(self.biblioteca), *argumentos,
                      "inventario")

    def test_la_copia_sin_estropear_pasa_y_cuenta_los_estados(self):
        codigo, salida = self.lanzar_inventario()
        self.assertEqual(codigo, 0, salida)
        self.assertIn("bien   inventario", salida.splitlines())
        self.assertIn("131 acciones", salida)
        self.assertIn("347 mensajes", salida)
        self.assertRegex(salida, r"\d+ pendientes")

    def cambiar(self, archivo, antes, despues):
        texto = archivo.read_text(encoding="utf-8")
        self.assertEqual(texto.count(antes), 1, antes)
        archivo.write_text(texto.replace(antes, despues), encoding="utf-8")

    def cambiar_inglesa(self, archivo, antes, despues):
        """Cambia un archivo de la biblioteca inglesa, en una copia de la caché."""
        self.cache.unlink()
        self.cache.mkdir()
        for carpeta in (PRUEBAS / ".cache").iterdir():
            if carpeta.name.startswith("biblioteca-inglesa"):
                shutil.copytree(carpeta, self.cache / carpeta.name, symlinks=True)
            else:
                (self.cache / carpeta.name).symlink_to(carpeta)
        [ruta] = self.cache.glob(f"biblioteca-inglesa-*/*/{archivo}")
        self.cambiar(ruta, antes, despues)

    def comprobar_que_falla(self, motivo, *argumentos):
        codigo, salida = self.lanzar_inventario(*argumentos)
        self.assertEqual(codigo, 1, salida)
        self.assertIn(motivo, salida)
        self.assertIn("FALLA  inventario", salida.splitlines())
        self.assertNotIn("Traceback", salida)

    def test_falla_si_la_biblioteca_inglesa_tiene_una_accion_nueva(self):
        self.cambiar_inglesa("grammar.h", "Verb 'think'",
                             "Verb 'whistle'\n    * noun -> Whistle;\n\nVerb 'think'")
        self.comprobar_que_falla("«Whistle: whistle noun» no tiene estado")

    def test_falla_si_una_accion_tiene_un_patron_nuevo(self):
        self.cambiar_inglesa("grammar.h", "-> Think;", "-> Think\n    * 'about' topic -> Think;")
        self.comprobar_que_falla("«Think: think 'about' topic» no tiene estado")

    def test_falla_si_desaparece_un_patron(self):
        self.cambiar_inglesa("grammar.h", "-> Think;", "-> Sing;")
        self.comprobar_que_falla("«Think: think» ya no existe")

    def test_falla_si_hay_un_mensaje_nuevo(self):
        self.cambiar_inglesa("verblib.h", "[ YesSub; L__M(##Yes); ];",
                             "[ YesSub; L__M(##Yes); if (noun) L__M(##Yes, 2, noun); ];")
        self.comprobar_que_falla("«Yes 2» no tiene estado")

    def test_falla_si_hay_un_punto_de_extension_nuevo(self):
        self.cambiar_inglesa("grammar.h", "Stub Amusing           0;",
                             "Stub Amusing           0;\nStub AfterTurn 0;")
        self.comprobar_que_falla("«AfterTurn» no tiene estado")

    def test_falla_si_hay_una_opcion_de_compilacion_nueva(self):
        self.cambiar_inglesa("verblib.h", "Default MAX_CARRIED         100;",
                             "Default MAX_CARRIED         100;\nDefault MAX_WEIGHT 9;")
        self.comprobar_que_falla("«MAX_WEIGHT» no tiene estado")

    def test_falla_si_INFSP6_sustituye_otra_rutina_del_nucleo(self):
        self.biblioteca = self.pruebas.parent / "biblioteca"
        shutil.copytree(BIBLIOTECA, self.biblioteca)
        self.cambiar(self.biblioteca / "Spanish.h", "Replace AskPlayer;",
                     "Replace AskPlayer;\nReplace Achieved;")
        self.comprobar_que_falla("«Achieved» no tiene estado")

    def test_falla_si_se_borra_una_fila(self):
        fila = [x for x in self.tabla.read_text(encoding="utf-8").splitlines()
                if x.startswith("| `Sing: sing` |")]
        self.assertEqual(len(fila), 1)
        self.cambiar(self.tabla, fila[0] + "\n", "")
        self.comprobar_que_falla("«Sing: sing» no tiene estado")

    def test_falla_si_una_fila_esta_mal(self):
        for despues, motivo in (
                ("| `Sing: sing` |  | «canta» |", "«» no es un estado"),
                ("| `Sing: sing` | hecho | «canta» |", "«hecho» no es un estado"),
                ("| `Sing: sing` | pendiente | «canta» |", "«pendiente» no es un estado"),
                ("| `Sing: sing` | pendiente (PR 99) | «canta» |",
                 "el PR 99 no está en la lista de PR previstos"),
                ("| `Sing: sing` | equivalente |  |", "falta la prueba o el motivo"),
                ("| `Sing: sing` | equivalente | `diferencial: cantar` |",
                 "no existe la prueba «diferencial: cantar»"),
                ("| `Sing: sing` | equivalente | `diferencial:cerradura` |",
                 "«diferencial:cerradura» no es una cita"),
                ("| `Sing: sing` | equivalente | `diferencial: ponerse varias prendas` |",
                 "«diferencial: ponerse varias prendas» tiene una diferencia conocida"),
                ("| `Sing: sing` `Sing 1` | equivalente | «canta» |", "separadas por comas"),
                ("| `Sing: sing`, `Sing 3-1` | equivalente | «canta» |",
                 "«Sing 3-1» va al revés"),
                ("| `Sing: sing` | limitación conocida | no se canta |",
                 "«Sing: sing» no es una de las limitaciones decididas"),
                ("| `Sing: sing`, `Sing: sing` | equivalente | «canta» |",
                 "«Sing: sing» está repetida")):
            with self.subTest(motivo):
                original = self.tabla.read_text(encoding="utf-8")
                [fila] = [x for x in original.splitlines() if x.startswith("| `Sing: sing` |")]
                self.cambiar(self.tabla, fila, despues)
                self.comprobar_que_falla(motivo)
                self.tabla.write_text(original, encoding="utf-8")

    def test_falla_si_falta_la_tabla(self):
        self.tabla.unlink()
        self.comprobar_que_falla("falta INVENTARIO.md")

    def test_la_opcion_estricta_falla_mientras_quede_algo_pendiente(self):
        self.comprobar_que_falla("«AskPlayer» sigue pendiente (PR 13)", "--estricto")
        texto = self.tabla.read_text(encoding="utf-8")
        self.tabla.write_text(re.sub(r"\| pendiente \(PR \d+\) \|", "| adaptación |", texto),
                              encoding="utf-8")
        codigo, salida = self.lanzar_inventario("--estricto")
        self.assertEqual(codigo, 0, salida)

    def test_la_opcion_estricta_exige_comprobar_el_inventario(self):
        codigo, salida = lanzar(self.pruebas, "--estricto", "partida-corta")
        self.assertEqual(codigo, 1, salida)
        self.assertIn("--estricto solo vale si se comprueba el inventario", salida)


if __name__ == "__main__":
    unittest.main()
