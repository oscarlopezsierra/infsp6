#!/usr/bin/env python3
"""Compila y juega la batería de pruebas en Z5, Z8 y Glulx, con y sin DEBUG.

    python3 Pruebas/probar.py [--biblioteca CARPETA_O_COMMIT] [juego ...]

Termina con código 0 solo si todo compila sin avisos imprevistos y todas las
partidas dan lo esperado. Véase LEEME.md.
"""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from typing import NamedTuple

PRUEBAS = Path(__file__).resolve().parent
RAIZ = PRUEBAS.parent
BIBLIOTECA = "Libreria INFSP6"
CACHE = PRUEBAS / ".cache"
SALIDA = PRUEBAS / ".salida"
ESPERA_MAXIMA = 20  # segundos por respuesta del intérprete

FORMATOS = [("Z5", "-v5", "z5"), ("Z8", "-v8", "z8"), ("Glulx", "-G", "ulx")]
CONFIGURACIONES = [(nombre + sufijo, [formato, debug], extension)
                   for debug, sufijo in (("-~D", ""), ("-D", " con DEBUG"))
                   for nombre, formato, extension in FORMATOS]


class Herramientas(NamedTuple):
    compilador: Path
    biblioteca_inglesa: Path
    node_modules: Path


class Fallo(Exception):
    """Algo impide dar la prueba por buena; el mensaje es para quien la lanza."""


# --- Preparación -----------------------------------------------------------

@contextmanager
def carpeta_nueva(destino):
    """Da una carpeta temporal que pasa a ser `destino` solo si todo va bien."""
    CACHE.mkdir(exist_ok=True)
    temporal = Path(tempfile.mkdtemp(dir=CACHE))
    try:
        yield temporal
        try:
            temporal.rename(destino)
        except OSError:
            if not destino.exists():  # si existe, otra ejecución acabó antes
                raise
    finally:
        shutil.rmtree(temporal, ignore_errors=True)


def ejecutar(orden, **opciones):
    return subprocess.run([str(x) for x in orden], stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8",
                          errors="replace", **opciones)


def obtener(nombre, dependencia):
    """Descarga y descomprime una dependencia, si no está ya en la caché."""
    suma = dependencia["sha256"]
    destino = CACHE / f"{nombre.replace(' ', '-')}-{suma}"
    if destino.exists():
        return destino
    url = dependencia["url"]
    print(f"Descargando {nombre} {dependencia['version']}")
    # IF Archive rechaza el identificador que Python envía por defecto.
    peticion = urllib.request.Request(url, headers={"User-Agent": "bateria-de-pruebas"})
    try:
        with urllib.request.urlopen(peticion, timeout=60) as respuesta:
            datos = respuesta.read()
    except OSError as error:
        raise Fallo(f"No se puede descargar {url}: {error}")
    obtenida = hashlib.sha256(datos).hexdigest()
    if obtenida != suma:
        raise Fallo(f"La suma SHA-256 de {url} no es la prevista.\n"
                    f"  prevista: {suma}\n  obtenida: {obtenida}")
    with carpeta_nueva(destino) as temporal:
        archivo = temporal / "descarga"
        archivo.write_bytes(datos)
        if url.endswith(".zip"):
            with zipfile.ZipFile(archivo) as comprimido:
                comprimido.extractall(temporal)
        else:
            with tarfile.open(archivo) as comprimido:
                comprimido.extractall(temporal, filter="data")
        archivo.unlink()
    return destino


def preparar_compilador(fuentes):
    # El sistema forma parte del nombre: la caché puede compartirse con Linux.
    sistema = f"{platform.system()}-{platform.machine()}"
    destino = CACHE / f"{fuentes.name}-{sistema}"
    if not destino.exists():
        print("Construyendo el compilador")
        # Sin esta definición, rechaza las rutas de más de 127 caracteres.
        definicion = "-DMACOS" if platform.system() == "Darwin" else "-DLINUX"
        with carpeta_nueva(destino) as temporal:
            r = ejecutar(["cc", "-O2", definicion, "-o", temporal / "inform",
                          *sorted(fuentes.glob("*/*.c"))])
            if r.returncode:
                raise Fallo(f"No se puede construir el compilador:\n{r.stdout}")
    return destino / "inform"


def preparar_biblioteca_inglesa(descarga):
    """Enlaza Parser.h, Verblib.h, English.h... con sus archivos en minúsculas.

    Los juegos los incluyen con mayúscula, y Linux distingue unas de otras.
    """
    [carpeta] = [x for x in descarga.iterdir() if x.is_dir()]
    for archivo in list(carpeta.glob("*.h")):
        nombres = [archivo.name.capitalize()]
        if archivo.name == "verblib.h":
            nombres.append("VerbLib.h")
        for nombre in nombres:
            enlace = carpeta / nombre
            if not enlace.exists():
                enlace.symlink_to(archivo.name)
    return carpeta


def preparar_interpretes(descargas):
    nombres = " ".join(d.name for d in descargas.values())
    destino = CACHE / f"interpretes-{hashlib.sha256(nombres.encode()).hexdigest()}"
    if not destino.exists():
        with carpeta_nueva(destino) as temporal:
            for nombre, descarga in descargas.items():
                shutil.copytree(descarga / "package", temporal / "node_modules" / nombre)
    return destino / "node_modules"


def preparar_herramientas():
    for programa, uso in (("cc", "construir el compilador"), ("node", "jugar las partidas")):
        if not shutil.which(programa):
            raise Fallo(f"Falta el programa «{programa}», necesario para {uso}.")
    dependencias = json.loads((PRUEBAS / "dependencias.json").read_text(encoding="utf-8"))
    descargas = {nombre: obtener(nombre, d) for nombre, d in dependencias.items()}
    return Herramientas(
        compilador=preparar_compilador(descargas.pop("compilador")),
        biblioteca_inglesa=preparar_biblioteca_inglesa(descargas.pop("biblioteca inglesa")),
        node_modules=preparar_interpretes(descargas))


def localizar_biblioteca(indicada):
    """Devuelve la carpeta de INFSP6 que se prueba: una carpeta o la de un commit."""
    carpeta = Path(indicada)
    if carpeta.is_dir():
        if not (carpeta / "SpanishG.h").is_file():
            raise Fallo(f"En la carpeta «{indicada}» no está SpanishG.h.")
        return carpeta.resolve()
    r = ejecutar(["git", "-C", RAIZ, "rev-parse", "--verify", "--quiet",
                  "--end-of-options", indicada + "^{commit}"])
    if r.returncode:
        raise Fallo(f"«{indicada}» no es una carpeta ni un commit de este repositorio.")
    commit = r.stdout.strip()
    destino = CACHE / f"infsp6-{commit}"
    if not destino.exists():
        with carpeta_nueva(destino) as temporal:
            archivo = temporal / "biblioteca.tar"
            r = ejecutar(["git", "-C", RAIZ, "archive", "-o", archivo, commit, BIBLIOTECA])
            if r.returncode:
                raise Fallo(f"No se puede extraer la biblioteca de {commit}:\n{r.stdout}")
            with tarfile.open(archivo) as comprimido:
                comprimido.extractall(temporal, filter="data")
    return destino / BIBLIOTECA


# --- Pruebas ---------------------------------------------------------------

def buscar_juegos(pedidos):
    """Cada juego es Pruebas/<carpeta>/<nombre>.inf, con su guion .regtest."""
    juegos = {archivo.with_suffix("")
              for extension in ("inf", "regtest")
              for archivo in PRUEBAS.glob(f"*/*.{extension}")
              if not archivo.parent.name.startswith(".")}
    if not juegos:
        raise Fallo(f"En {PRUEBAS} no hay ningún juego.")
    for pedido in pedidos:
        if pedido not in {j.name for j in juegos}:
            raise Fallo(f"No existe el juego «{pedido}».")
    return sorted(j for j in juegos if not pedidos or j.name in pedidos)


def revisar_cabecera(fuente):
    """Las opciones de la cabecera «!%» mandan sobre las de la orden."""
    for linea in fuente.read_text(encoding="utf-8", errors="replace").splitlines():
        if not linea.startswith("!%"):
            break
        if re.match(r"!%\s*-\S*[Dw]", linea):
            raise Fallo(f"{fuente.name}: «{linea.strip()}» anula la configuración "
                        "o los avisos; hay que quitarlo de la cabecera")


def revisar_guion(guion):
    """Rechaza lo que RegTest da por bueno sin haber comprobado nada."""
    esperados = {}
    caso = None
    tras_incluir = False
    for linea in guion.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith(("#", "**")):
            continue
        if linea.startswith(">"):
            tras_incluir = linea[1:].startswith("{include}")
        elif linea.startswith("*"):
            caso = linea[1:].strip()
            esperados[caso] = 0
            tras_incluir = False
        elif tras_incluir:
            raise Fallo(f"{guion.name}: en «{caso}», RegTest no comprueba lo que "
                        f"sigue a {{include}}: {linea}")
        elif caso is not None and linea != "/":
            esperados[caso] += 1
    # RegTest no juega los que empiezan por «-» o «_»: solo se incluyen en otros.
    esperados = {c: n for c, n in esperados.items() if not c.startswith(("-", "_"))}
    if not esperados:
        raise Fallo(f"{guion.name} no tiene casos")
    vacios = [c for c, n in esperados.items() if not n]
    if vacios:
        raise Fallo(f"{guion.name}: casos que no dicen qué esperan: {', '.join(vacios)}")


def leer_avisos_previstos(archivo):
    if not archivo.exists():
        return Counter()
    lineas = (x.strip() for x in archivo.read_text(encoding="utf-8").splitlines())
    return Counter(x for x in lineas if x and not x.startswith("#"))


def compilar(juego, destino, opciones, herramientas, biblioteca):
    r = ejecutar([herramientas.compilador, "-Cu", *opciones, "+language_name=Spanish",
                  f"+include_path={biblioteca},{herramientas.biblioteca_inglesa}",
                  juego.with_suffix(".inf"), destino])
    (destino.parent / "compilacion.txt").write_text(r.stdout, encoding="utf-8")
    # Manda el código de salida: no todos los errores se anuncian con «Error:».
    if r.returncode:
        raise Fallo(f"no compila (código {r.returncode})\n{r.stdout.strip()}")
    avisos = Counter(x.strip() for x in re.findall(r"Warning:(.*)", r.stdout))
    previstos = leer_avisos_previstos(juego.with_suffix(".avisos"))
    problemas = [f"aviso no previsto: {x}" for x in (avisos - previstos).elements()]
    problemas += [f"no aparece el aviso previsto: {x}" for x in (previstos - avisos).elements()]
    if problemas:
        raise Fallo("\n".join(problemas))


def resumir_partida(partida):
    """Deja los fallos de cada caso; si no hay, el final de lo que se escribió."""
    resumen = []
    caso = None
    for linea in partida.splitlines():
        if linea.startswith("*** "):
            if caso:
                resumen.append(caso)
                caso = None
            resumen.append("  " + linea[4:])
        elif linea.startswith("* "):
            caso = linea
    return resumen or partida.splitlines()[-20:]


def jugar(guion, archivo, herramientas):
    # RegTest separa la orden del intérprete por espacios. Con un enlace en la
    # carpeta de la partida, da igual que la ruta del repositorio los tenga.
    (archivo.parent / "node_modules").symlink_to(herramientas.node_modules)
    r = ejecutar([sys.executable, "-I", "-X", "utf8", PRUEBAS / "regtest" / "regtest.py",
                  "--rem", "-t", ESPERA_MAXIMA, "-v",
                  "-i", "node node_modules/emglken/bin/emglken.js --rem=1",
                  "-g", archivo.name, guion], cwd=archivo.parent)
    partida = archivo.parent / "partida.txt"
    partida.write_text(r.stdout, encoding="utf-8")
    if r.returncode:
        raise Fallo("\n".join(["la partida no da lo esperado", *resumir_partida(r.stdout),
                               f"Partida completa: {partida}"]))


def probar(juego, configuracion, herramientas, biblioteca):
    """Compila y juega un juego en una configuración. Devuelve el fallo, o None."""
    nombre, opciones, extension = configuracion
    carpeta = SALIDA / juego.name / nombre.replace(" ", "-")
    carpeta.mkdir(parents=True)
    guion = juego.with_suffix(".regtest")
    try:
        for archivo in (juego.with_suffix(".inf"), guion):
            if not archivo.is_file():
                raise Fallo(f"falta {archivo.name}")
        revisar_cabecera(juego.with_suffix(".inf"))
        revisar_guion(guion)
        archivo = carpeta / f"juego.{extension}"
        compilar(juego, archivo, opciones, herramientas, biblioteca)
        jugar(guion, archivo, herramientas)
    except Fallo as fallo:
        return str(fallo)
    return None


def main():
    analizador = argparse.ArgumentParser(
        description="Compila y juega la batería en Z5, Z8 y Glulx, con y sin DEBUG.")
    analizador.add_argument("--biblioteca", default=str(RAIZ / BIBLIOTECA),
                            metavar="CARPETA_O_COMMIT",
                            help="INFSP6 que se prueba (por defecto, la de esta copia)")
    analizador.add_argument("juegos", nargs="*", metavar="juego",
                            help="juegos que se prueban (por defecto, todos)")
    argumentos = analizador.parse_args()

    juegos = buscar_juegos(argumentos.juegos)
    biblioteca = localizar_biblioteca(argumentos.biblioteca)
    herramientas = preparar_herramientas()
    print(f"Biblioteca: {biblioteca}")

    shutil.rmtree(SALIDA, ignore_errors=True)
    tareas = [(j, c) for j in juegos for c in CONFIGURACIONES]
    with ThreadPoolExecutor(os.cpu_count()) as grupo:
        fallos = list(grupo.map(lambda t: probar(*t, herramientas, biblioteca), tareas))
    for (juego, configuracion), fallo in zip(tareas, fallos):
        print(f"{'FALLA' if fallo else 'bien '}  {juego.name}, {configuracion[0]}")
        if fallo:
            print("    " + fallo.replace("\n", "\n    "))
    malas = sum(1 for f in fallos if f)
    print(f"\n{len(tareas) - malas} de {len(tareas)} pruebas pasan.")
    return 1 if malas else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    try:
        sys.exit(main())
    except Fallo as fallo:
        print(fallo)
        sys.exit(1)
