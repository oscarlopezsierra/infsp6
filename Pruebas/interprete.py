"""Juega una partida en Emglken, sin RegTest. Lo usan comparador.py y textos.py."""

import json
import os
import select
import subprocess
import tempfile

RESPUESTA_ARCHIVO = "{f} "


class Error(Exception):
    """Impide seguir con la prueba; el mensaje es para quien lanza la batería."""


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
        """Da el texto con el que responde el juego."""
        try:
            self.proceso.stdin.write(json.dumps(mensaje).encode() + b"\n")
        except BrokenPipeError:
            raise Error("el intérprete ha terminado")
        novedades = self.recibir()
        self.turno = novedades.get("gen")
        self.ventanas.update((v["id"], v["type"]) for v in novedades.get("windows", []))
        self.entrada = novedades.get("input", self.entrada)
        self.pide_archivo = "specialinput" in novedades
        return extraer_texto(novedades, self.ventanas)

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
