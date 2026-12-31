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

class Diferencia(NamedTuple):
    """Lo que no coincide de una orden, descrito para cada idioma."""
    ingles: str
    espanol: str

    def __str__(self):
        return f"  en: {self.ingles}\n  es: {self.espanol}"


class Conocida(NamedTuple):
    motivo: str
    diferencia: Diferencia


class Pareja(NamedTuple):
    ingles: str
    espanol: str
    conocida: Conocida | None = None
    sin_entender: str | None = None  # motivo por el que nadie entiende la orden

    def __str__(self):
        return f"{self.ingles} | {self.espanol}"


class Situacion(NamedTuple):
    """Prepara el mundo con el verbo de prueba «zsit», igual en los dos idiomas."""
    ingles: str
    espanol: str
    conocida = sin_entender = None

    def __str__(self):
        return self.ingles.removeprefix("z")


class Caso(NamedTuple):
    nombre: str
    pasos: list


MARCAS = {"~": "conocida", "?": "sin_entender"}


def leer_casos(archivo):
    casos = []
    marcas = {}  # las que esperan su pareja, con su motivo
    esperado = {}  # lo que declara la marca «~» para «en» y para «es»

    def rechazar(problema):
        raise Error(f"{archivo.name}: en «{casos[-1].nombre}», {problema}")

    def comprobar_marcas():
        if marcas:
            rechazar("una marca «~» o «?» no va delante de una orden: "
                     + ", ".join(marcas.values()))

    def tomar_marcas():
        """Da los datos de la pareja que salen de las marcas, y las olvida."""
        datos = dict(marcas)
        if "conocida" in datos:
            if not (esperado.get("en") and esperado.get("es")):
                rechazar("falta la diferencia esperada (líneas «en:» y «es:») de una "
                         f"marca «~»: {datos['conocida']}")
            datos["conocida"] = Conocida(datos["conocida"],
                                         Diferencia(esperado["en"], esperado["es"]))
        marcas.clear()
        esperado.clear()
        return datos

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
                rechazar(f"falta el motivo de una marca «{linea[0]}»")
            if MARCAS[linea[0]] in marcas:
                comprobar_marcas()
            marcas[MARCAS[linea[0]]] = motivo
        elif linea.startswith(("en:", "es:")):
            idioma, _, descripcion = linea.partition(":")
            if "conocida" not in marcas:
                rechazar(f"no sigue a una marca «~»: {linea}")
            if idioma in esperado:
                rechazar(f"línea «{idioma}:» repetida: {linea}")
            esperado[idioma] = descripcion.strip()
        elif re.fullmatch(r"sit \d+", linea):
            comprobar_marcas()
            casos[-1].pasos.append(Situacion("z" + linea, "z" + linea))
        else:
            ordenes = [x.strip() for x in linea.split("|")]
            if len(ordenes) != 2 or not all(ordenes):
                rechazar(f"no es una pareja «orden inglesa | orden española»: {linea}")
            casos[-1].pasos.append(Pareja(*ordenes, **tomar_marcas()))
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

EFECTO = "efecto distinto"

def comparar_volcados(ingles, espanol):
    """Da qué clases de diferencia hay y la diferencia, o ([], None) si no hay."""
    if ingles is None or espanol is None:
        if ingles is espanol:
            return [], None
        return [EFECTO], Diferencia(*("pide un archivo" if v is None else "no pide un archivo"
                                      for v in (ingles, espanol)))
    clases, lados = [], ([], [])
    claves = sorted(k for k in ingles.estado.keys() | espanol.estado.keys()
                    if ingles.estado.get(k) != espanol.estado.get(k))
    if claves:
        clases.append(EFECTO)
        for lado, volcado in zip(lados, (ingles, espanol)):
            lado += [f"{k}={volcado.estado.get(k, 'no')}" for k in claves]
    for clase, nombre, en, es in (
            ("acción distinta", "acción", ingles.acciones, espanol.acciones),
            ("error del parser distinto", "error", ingles.errores, espanol.errores)):
        if en != es:
            clases.append(clase)
            for lado, valores in zip(lados, (en, es)):
                lado += [f"{nombre} {v}" for v in valores]
    if not clases:
        return [], None
    return clases, Diferencia(*(", ".join(lado) or "(nada)" for lado in lados))


def revisar_paso(paso, ingles, espanol, es_ultimo):
    """Compara los volcados de un paso. Da sus problemas y si se puede seguir."""
    nadie = all(v is not None and v.sin_entender for v in (ingles, espanol))
    if nadie and isinstance(paso, Situacion):
        return ["no existe la situación"], False
    if nadie and not paso.sin_entender:
        return ["caso inválido: ningún idioma entiende la orden\n"
                f"  en: error {', '.join(ingles.errores) or '(ninguno)'}\n"
                f"  es: error {', '.join(espanol.errores) or '(ninguno)'}"], False
    if paso.sin_entender and not nadie:
        return [f"se declara que nadie entiende la orden, pero sí se entiende: "
                f"{paso.sin_entender}"], False

    clases, diferencia = comparar_volcados(ingles, espanol)
    seguir = EFECTO not in clases  # tras un efecto distinto, lo demás sería arrastre
    if not paso.conocida:
        return [f"{', '.join(clases)}\n{diferencia}"] if clases else [], seguir
    motivo, declarada = paso.conocida
    if not clases:
        return [f"ya no hay diferencia; hay que quitar la marca: {motivo}"], seguir
    if diferencia != declarada:
        return [f"la diferencia no es la declarada: {motivo}\n"
                f"declarada:\n{declarada}\nobtenida:\n{diferencia}"], seguir
    if not seguir and not es_ultimo:
        return ["tras una diferencia conocida de efecto no se compara nada: "
                "lo que sigue va en otro caso"], seguir
    return [], seguir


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
        clases, diferencia = comparar_volcados(pedir("en", ingles.empezar),
                                               pedir("es", espanol.empezar))
        if clases:
            raise Error(f"{', '.join(clases)}\n{diferencia}")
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
