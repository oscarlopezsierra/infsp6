"""Compara lo que hace la misma orden en inglés y en español. Lo usa probar.py.

Juega cada caso en los dos idiomas, en partidas separadas, y compara el estado que
vuelca el testigo del juego (diferencial/testigo.h) tras cada orden. Los textos no
se comparan. El formato de las parejas está en LEEME.md.
"""

import json
import os
import re
import select
import subprocess
import tempfile
from collections import Counter
from typing import NamedTuple

# Al cargar una partida, Bocfel repite lo ya escrito, con sus volcados. El nuevo es
# el último, y detrás solo lleva el indicador de entrada o la pregunta.
VOLCADO_FINAL = re.compile(r"^%%T(?:(?!^%%T).)*^%%F$(?=\s*[^\n]*\s*\Z)",
                           re.DOTALL | re.MULTILINE)
RESPUESTA_ARCHIVO = "{f} "
# Acciones propias de INFSP6 que se limitan a lanzar la acción inglesa.
INTERMEDIARIAS = {"Quitar", "Subir", "Bajar"}


class Error(Exception):
    """Impide comparar; el mensaje es para quien lanza la batería."""


# --- Parejas ---------------------------------------------------------------

class Pareja(NamedTuple):
    ingles: str
    espanol: str
    diferencia: str | None = None   # motivo de la diferencia conocida
    sin_entender: str | None = None  # motivo por el que nadie entiende la orden

    def __str__(self):
        return f"{self.ingles} | {self.espanol}"


class Situacion(NamedTuple):
    """Prepara el mundo con el verbo de prueba «zsit», igual en los dos idiomas."""
    ingles: str
    espanol: str
    diferencia = sin_entender = None

    def __str__(self):
        return self.ingles.removeprefix("z")


class Caso(NamedTuple):
    nombre: str
    pasos: list


MARCAS = {"~": "diferencia", "?": "sin_entender"}


def leer_casos(archivo):
    casos = []
    marcas = {}

    def comprobar_marcas():
        if marcas:
            raise Error(f"{archivo.name}: en «{casos[-1].nombre}», una marca «~» o «?» "
                        f"no va delante de una orden: {', '.join(marcas.values())}")

    for linea in archivo.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if linea.startswith("*"):
            comprobar_marcas()
            casos.append(Caso(linea[1:].strip(), []))
        elif not casos:
            raise Error(f"{archivo.name}: hay algo antes del primer caso: {linea}")
        elif linea[0] in MARCAS:
            motivo = linea[1:].strip()
            if not motivo:
                raise Error(f"{archivo.name}: en «{casos[-1].nombre}», falta el motivo "
                            f"de una marca «{linea[0]}»")
            if MARCAS[linea[0]] in marcas:
                comprobar_marcas()
            marcas[MARCAS[linea[0]]] = motivo
        elif re.fullmatch(r"sit \d+", linea):
            comprobar_marcas()
            casos[-1].pasos.append(Situacion("z" + linea, "z" + linea))
        else:
            ordenes = [x.strip() for x in linea.split("|")]
            if len(ordenes) != 2 or not all(ordenes):
                raise Error(f"{archivo.name}: en «{casos[-1].nombre}», no es una pareja "
                            f"«orden inglesa | orden española»: {linea}")
            casos[-1].pasos.append(Pareja(*ordenes, **marcas))
            marcas.clear()
    comprobar_marcas()

    if not casos:
        raise Error(f"{archivo.name} no tiene casos")
    for caso in casos:
        if not any(isinstance(p, Pareja) for p in caso.pasos):
            raise Error(f"{archivo.name}: «{caso.nombre}» no tiene órdenes")
    for nombre, veces in Counter(c.nombre for c in casos).items():
        if veces > 1:
            raise Error(f"{archivo.name}: dos casos se llaman «{nombre}»")
    return casos


# --- Partidas --------------------------------------------------------------

class Accion(NamedTuple):
    es_orden: bool  # dada a un personaje
    actor: str
    nombre: str
    objeto: str
    segundo: str

    def __str__(self):
        return ("orden a " if self.es_orden else "") + " ".join(self[1:])


class Volcado(NamedTuple):
    estado: dict
    acciones: list
    errores: list

    @property
    def sin_entender(self):
        """Dice si el juego no ha entendido nada de la orden."""
        acciones = {a.nombre for a in self.acciones}
        # Lo que no se entiende tras el nombre de un personaje se toma por algo que
        # se le dice: el núcleo lanza Answer después de NotUnderstood.
        if "NotUnderstood" in acciones:
            return acciones <= {"NotUnderstood", "Answer"}
        return bool(self.errores) and not acciones


class Respuesta(NamedTuple):
    texto: str
    volcado: Volcado | None  # None si lo que se pide es el nombre de un archivo


def leer_volcado(texto):
    if "SIN_CLAVE" in texto:
        raise Error("hay un objeto sin clave en el mundo compartido")
    estado, acciones, errores = {}, [], []
    for linea in texto.splitlines():
        marca, _, resto = linea.partition(" ")
        if marca == "%%T":
            estado.update(x.split("=") for x in resto.split())
        elif marca == "%%O":
            objeto, *datos = resto.split()
            for dato in datos:
                nombre, _, valor = dato.partition("=")
                estado[f"{objeto}.{nombre}"] = valor or "sí"
        elif marca in ("%%A", "%%R"):
            acciones.append(Accion(marca == "%%R", *resto.split()))
        elif marca == "%%X":
            errores.append(resto)
        elif marca == "%%D":
            raise Error("no caben todas las anotaciones: hay que subir MAX_ANOTACIONES "
                        "en testigo.h")
    acciones = [a for i, a in enumerate(acciones)
                if a.nombre not in INTERMEDIARIAS or i + 1 == len(acciones)]
    return Volcado(estado, acciones, errores)


def extraer_texto(novedades, ventanas):
    """Da el texto nuevo de la ventana principal, sin la línea de estado."""
    texto = ""
    for contenido in novedades.get("content", []):
        if ventanas.get(contenido["id"]) != "buffer":
            continue
        for parrafo in contenido.get("text", []):
            if not parrafo.get("append"):
                texto += "\n"
            # Cada trozo es un objeto, o bien un estilo seguido de su texto.
            trozos = iter(parrafo.get("content", []))
            for trozo in trozos:
                texto += trozo.get("text", "") if isinstance(trozo, dict) else next(trozos)
    return texto


class Partida:
    """Un juego en marcha, con su propia carpeta para los archivos que guarde."""

    def __init__(self, juego, interprete, espera):
        self.espera = espera
        self.ventanas = {}
        self.entrada = []
        self.pide_archivo = False
        self.carpeta = tempfile.TemporaryDirectory()
        self.proceso = subprocess.Popen([str(x) for x in (*interprete, juego)],
                                        cwd=self.carpeta.name, bufsize=0,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.proceso.kill()
        self.proceso.communicate()
        self.carpeta.cleanup()

    def empezar(self):
        medidas = {"width": 800, "height": 480, "gridcharwidth": 10, "gridcharheight": 12,
                   "buffercharwidth": 10, "buffercharheight": 12}
        return self.enviar({"type": "init", "gen": 0, "support": [], "metrics": medidas})

    def ordenar(self, orden):
        es_archivo = orden.startswith(RESPUESTA_ARCHIVO)
        if es_archivo != self.pide_archivo:
            raise Error("el juego pide el nombre de un archivo" if self.pide_archivo
                        else "el juego no pide el nombre de un archivo")
        if es_archivo:
            return self.enviar({"type": "specialresponse", "gen": self.turno,
                                "response": "fileref_prompt",
                                "value": orden.removeprefix(RESPUESTA_ARCHIVO)})
        return self.enviar({"type": "line", "gen": self.turno,
                            "window": self.entrada[0]["id"], "value": orden})

    def enviar(self, mensaje):
        try:
            self.proceso.stdin.write(json.dumps(mensaje).encode() + b"\n")
        except BrokenPipeError:
            raise Error("el intérprete ha terminado")
        novedades = self.recibir()
        self.turno = novedades.get("gen")
        self.ventanas.update((v["id"], v["type"]) for v in novedades.get("windows", []))
        self.entrada = novedades.get("input", self.entrada)
        self.pide_archivo = "specialinput" in novedades
        texto = extraer_texto(novedades, self.ventanas)
        if self.pide_archivo:
            return Respuesta(texto, None)
        volcado = VOLCADO_FINAL.search(texto)
        if not volcado:
            raise Error("falta el volcado del estado, o la partida ha terminado. "
                        f"Lo último que dice el juego: {' '.join(texto.split())[-200:]}")
        return Respuesta(texto, leer_volcado(volcado.group()))

    def recibir(self):
        """Lee del intérprete hasta completar un objeto JSON."""
        datos = b""
        while select.select([self.proceso.stdout], [], [], self.espera)[0]:
            trozo = os.read(self.proceso.stdout.fileno(), 65536)
            if not trozo:
                raise Error("el intérprete ha terminado")
            datos += trozo
            try:
                return json.loads(datos)
            except ValueError:
                pass  # aún no ha llegado entero
        raise Error(f"el intérprete no responde en {self.espera} segundos")


# --- Comparación -----------------------------------------------------------

def describir(valores):
    return ", ".join(str(v) for v in valores) or "(nada)"


def diferencia_de_efecto(ingles, espanol):
    if ingles is None or espanol is None:
        if ingles is espanol:
            return None
        return ("efecto distinto: solo pide un archivo el juego en "
                + ("inglés" if ingles is None else "español"))
    claves = sorted(k for k in ingles.estado.keys() | espanol.estado.keys()
                    if ingles.estado.get(k) != espanol.estado.get(k))
    if not claves:
        return None
    lados = (describir(f"{k}={v.estado.get(k, 'no')}" for k in claves)
             for v in (ingles, espanol))
    return "efecto distinto\n  en: {}\n  es: {}".format(*lados)


def otras_diferencias(ingles, espanol):
    if ingles is None:
        return
    for titulo, en, es in (
            ("acción distinta", ingles.acciones, espanol.acciones),
            ("error del parser distinto", ingles.errores, espanol.errores)):
        if en != es:
            yield f"{titulo}\n  en: {describir(en)}\n  es: {describir(es)}"


def revisar_paso(paso, ingles, espanol, es_ultimo):
    """Compara los volcados de un paso. Da sus problemas y si se puede seguir."""
    nadie = all(v is not None and v.sin_entender for v in (ingles, espanol))
    if nadie and isinstance(paso, Situacion):
        return ["no existe la situación"], False
    if nadie and not paso.sin_entender:
        return ["caso inválido: ningún idioma entiende la orden\n"
                f"  en: error {describir(ingles.errores)}\n"
                f"  es: error {describir(espanol.errores)}"], False
    if paso.sin_entender and not nadie:
        return [f"se declara que nadie entiende la orden, pero sí se entiende: "
                f"{paso.sin_entender}"], False

    efecto = diferencia_de_efecto(ingles, espanol)
    diferencias = [efecto] if efecto else list(otras_diferencias(ingles, espanol))
    if paso.diferencia:
        if not diferencias:
            return [f"ya no hay diferencia; hay que quitar la marca: {paso.diferencia}"], True
        if efecto and not es_ultimo:
            return ["tras una diferencia conocida de efecto no se compara nada: "
                    "lo que sigue va en otro caso"], False
        diferencias = []
    # Tras un efecto distinto, lo que sigue sería arrastre.
    return diferencias, not efecto


def comparar_caso(caso, ingles, espanol, registro):
    """Juega un caso y da sus problemas. Apunta en `registro` todo lo que pasa."""
    problemas = []

    def pedir(idioma, accion, *argumentos):
        try:
            respuesta = accion(*argumentos)
        except Error as error:
            raise Error(f"[{idioma}] {error}")
        registro.append(f"[{idioma}] {respuesta.texto.strip()}")
        return respuesta.volcado

    paso = "(inicio)"
    try:
        registro.append(f"\n> {paso}")
        efecto = diferencia_de_efecto(pedir("en", ingles.empezar), pedir("es", espanol.empezar))
        if efecto:
            raise Error(efecto)
        for numero, paso in enumerate(caso.pasos, 1):
            registro.append(f"\n> {paso}")
            nuevos, seguir = revisar_paso(paso, pedir("en", ingles.ordenar, paso.ingles),
                                          pedir("es", espanol.ordenar, paso.espanol),
                                          numero == len(caso.pasos))
            problemas += [f"«{caso.nombre}», {paso}: {x}" for x in nuevos]
            if not seguir:
                return problemas
        if ingles.pide_archivo:
            raise Error("el caso acaba sin dar el nombre del archivo")
    except Error as error:
        problemas.append(f"«{caso.nombre}», {paso}: {error}")
    return problemas


def comparar(archivo, juego_ingles, juego_espanol, interprete, espera):
    """Juega las parejas de `archivo`. Devuelve los problemas y las partidas."""
    try:
        casos = leer_casos(archivo)
    except Error as error:
        return [str(error)], ""
    problemas, registro = [], []
    for caso in casos:
        registro.append(f"\n\n* {caso.nombre}")
        with (Partida(juego_ingles, interprete, espera) as ingles,
              Partida(juego_espanol, interprete, espera) as espanol):
            problemas += comparar_caso(caso, ingles, espanol, registro)
    return problemas, "\n".join(registro)
