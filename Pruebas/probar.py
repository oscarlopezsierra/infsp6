#!/usr/bin/env python3
"""Compila y juega la batería de pruebas en Z5, Z8 y Glulx, con y sin DEBUG.

    python3 Pruebas/probar.py [--biblioteca CARPETA_O_COMMIT] [--escribir-textos] [--estricto] [juego ...]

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
from pathlib import Path
from typing import NamedTuple

import comparador
import interprete
import inventario
import textos

PRUEBAS = Path(__file__).resolve().parent
RAIZ = PRUEBAS.parent
BIBLIOTECA = "Libreria INFSP6"
CACHE = PRUEBAS / ".cache"
SALIDA = PRUEBAS / ".salida"
INVENTARIO = "inventario"  # se pide como si fuera un juego
EXTENSIONES = (".inf", ".regtest", ".parejas", ".textos", ".avisos")
ESPERA_MAXIMA = 20  # segundos por respuesta del intérprete


class Configuracion(NamedTuple):
    nombre: str
    opciones: tuple
    extension: str

    @property
    def etiquetas(self):
        """Lo que la distingue en un archivo de textos: el formato y DEBUG."""
        return set(self.nombre.split()) - {"con"}


CONFIGURACIONES = [Configuracion(nombre + sufijo, (formato, debug), extension)
                   for debug, sufijo in (("-~D", ""), ("-D", " con DEBUG"))
                   for nombre, formato, extension in (("Z5", "-v5", "z5"),
                                                      ("Z8", "-v8", "z8"),
                                                      ("Glulx", "-G", "ulx"))]


class Entorno(NamedTuple):
    """Todo lo que hace falta para compilar y jugar."""
    biblioteca: Path
    biblioteca_inglesa: Path
    compilador: Path
    node_modules: Path

    @property
    def interprete(self):
        return ["node", self.node_modules / "emglken" / "bin" / "emglken.js", "--rem=1"]


class Juego(NamedTuple):
    carpeta: Path
    nombre: str

    @property
    def fuente(self):
        return self.carpeta / f"{self.nombre}.inf"

    @property
    def guion(self):
        return self.carpeta / f"{self.nombre}.regtest"

    @property
    def parejas(self):
        """Órdenes en inglés y en español; las lleva en lugar del guion."""
        return self.carpeta / f"{self.nombre}.parejas"

    @property
    def textos(self):
        """Mensajes de la biblioteca; los lleva en lugar del guion."""
        return self.carpeta / f"{self.nombre}.textos"

    @property
    def avisos(self):
        return self.carpeta / f"{self.nombre}.avisos"


class Fallo(Exception):
    """Algo impide dar la prueba por buena; el mensaje es para quien la lanza."""


# --- Preparación -----------------------------------------------------------

def en_cache(nombre, llenar):
    """Da la carpeta `nombre` de la caché; si no existe, la crea con `llenar`.

    Se llena aparte y solo recibe su nombre si todo va bien.
    """
    destino = CACHE / nombre
    if destino.exists():
        return destino
    CACHE.mkdir(exist_ok=True)
    temporal = Path(tempfile.mkdtemp(dir=CACHE))
    try:
        llenar(temporal)
        try:
            temporal.rename(destino)
        except OSError:
            if not destino.exists():  # si existe, otra ejecución acabó antes
                raise
    finally:
        shutil.rmtree(temporal, ignore_errors=True)
    return destino


def extraer_tar(archivo, carpeta):
    with tarfile.open(archivo) as comprimido:
        comprimido.extractall(carpeta, filter="data")
    archivo.unlink()


def ejecutar(orden, **opciones):
    return subprocess.run([str(x) for x in orden], stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8",
                          errors="replace", **opciones)


def descargar(url, suma):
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
    return datos


def obtener(nombre, dependencia):
    """Descarga y descomprime una dependencia, si no está ya en la caché."""
    url, suma = dependencia["url"], dependencia["sha256"]

    def llenar(carpeta):
        print(f"Descargando {nombre} {dependencia['version']}")
        archivo = carpeta / "descarga"
        archivo.write_bytes(descargar(url, suma))
        if url.endswith(".zip"):
            with zipfile.ZipFile(archivo) as comprimido:
                comprimido.extractall(carpeta)
            archivo.unlink()
        else:
            extraer_tar(archivo, carpeta)

    return en_cache(f"{nombre.replace(' ', '-')}-{suma}", llenar)


def preparar_compilador(fuentes):
    def llenar(carpeta):
        print("Construyendo el compilador")
        # Sin esta definición, rechaza las rutas de más de 127 caracteres.
        definicion = "-DMACOS" if platform.system() == "Darwin" else "-DLINUX"
        r = ejecutar(["cc", "-O2", definicion, "-o", carpeta / "inform",
                      *sorted(fuentes.glob("*/*.c"))])
        if r.returncode:
            raise Fallo(f"No se puede construir el compilador:\n{r.stdout}")

    # El sistema forma parte del nombre: la caché puede compartirse con Linux.
    sistema = f"{platform.system()}-{platform.machine()}"
    return en_cache(f"{fuentes.name}-{sistema}", llenar) / "inform"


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
    def llenar(carpeta):
        for nombre, descarga in descargas.items():
            shutil.copytree(descarga / "package", carpeta / "node_modules" / nombre)

    nombres = " ".join(d.name for d in descargas.values())
    suma = hashlib.sha256(nombres.encode()).hexdigest()
    return en_cache(f"interpretes-{suma}", llenar) / "node_modules"


def preparar_entorno(biblioteca):
    for programa, uso in (("cc", "construir el compilador"), ("node", "jugar las partidas")):
        if not shutil.which(programa):
            raise Fallo(f"Falta el programa «{programa}», necesario para {uso}.")
    dependencias = json.loads((PRUEBAS / "dependencias.json").read_text(encoding="utf-8"))
    descargas = {nombre: obtener(nombre, d) for nombre, d in dependencias.items()}
    return Entorno(
        biblioteca=biblioteca,
        biblioteca_inglesa=preparar_biblioteca_inglesa(descargas.pop("biblioteca inglesa")),
        compilador=preparar_compilador(descargas.pop("compilador")),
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

    def llenar(carpeta):
        archivo = carpeta / "biblioteca.tar"
        r = ejecutar(["git", "-C", RAIZ, "archive", "-o", archivo, commit, BIBLIOTECA])
        if r.returncode:
            raise Fallo(f"No se puede extraer la biblioteca de {commit}:\n{r.stdout}")
        extraer_tar(archivo, carpeta)

    return en_cache(f"infsp6-{commit}", llenar) / BIBLIOTECA


# --- Pruebas ---------------------------------------------------------------

def leer_lista(archivo):
    """Líneas de un archivo, sin las vacías ni los comentarios con #."""
    lineas = (x.strip() for x in archivo.read_text(encoding="utf-8").splitlines())
    return [x for x in lineas if x and not x.startswith("#")]


def buscar_juegos(pedidos):
    """Da los juegos pedidos, tras comprobar que están justo los de juegos.txt."""
    encontrados = set()
    for carpeta, subcarpetas, archivos in os.walk(PRUEBAS):
        subcarpetas[:] = [x for x in subcarpetas if not x.startswith(".")]
        encontrados |= {(Path(carpeta).relative_to(PRUEBAS) / Path(x).stem).as_posix()
                        for x in archivos if x.endswith(EXTENSIONES)}
    previstos = set(leer_lista(PRUEBAS / "juegos.txt"))
    problemas = [f"En {PRUEBAS} no está {x}, que figura en juegos.txt."
                 for x in sorted(previstos - encontrados)]
    problemas += [f"{x} no está en juegos.txt." for x in sorted(encontrados - previstos)]
    if problemas:
        raise Fallo("\n".join(problemas))
    if not previstos:
        raise Fallo("En juegos.txt no hay ningún juego.")

    juegos = {}
    for ruta in sorted(previstos):
        juego = Juego((PRUEBAS / ruta).parent, Path(ruta).name)
        if juego.nombre in juegos:
            raise Fallo(f"Dos juegos se llaman igual: {juego.nombre}.")
        juegos[juego.nombre] = juego
    for pedido in pedidos:
        if pedido not in juegos:
            raise Fallo(f"No existe el juego «{pedido}».")
    return [j for j in juegos.values() if not pedidos or j.nombre in pedidos]


def revisar_cabecera(fuente):
    """Las opciones de la cabecera «!%» mandan sobre las de la orden."""
    for linea in fuente.read_text(encoding="utf-8", errors="replace").splitlines():
        if not linea.startswith("!%"):
            break
        if re.search(r"(^!%|\s)-\S*[Dw]", linea):
            raise Fallo(f"{fuente.name}: «{linea.strip()}» anula la configuración "
                        "o los avisos; hay que quitarlo de la cabecera")


def es_negacion(comprobacion):
    return re.match(r"({[a-z]*})*(!|{invert})", comprobacion.replace(" ", "")) is not None


def se_cumple_siempre(comprobacion, orden):
    """Dice si basta con el eco de la orden, sea cual sea la respuesta del juego."""
    if re.match(r"{(status|graphics?)}", comprobacion):
        return False  # el eco no sale en esas ventanas
    texto = re.sub(r"^({vital}\s*)+", "", comprobacion)
    if texto.startswith("/"):
        expresion = texto[1:].strip()
        return any(re.search(expresion, eco) for eco in ("", orden, ">" + orden, "> " + orden))
    veces = re.match(r"{count=(\d+)}\s*", texto)
    if veces:
        return orden.count(texto[veces.end():]) >= int(veces.group(1))
    return texto in orden


def revisar_guion(guion):
    """Rechaza lo que RegTest da por bueno sin haber comprobado nada."""
    comprobaciones = Counter()
    casos = []
    orden = ""
    for linea in guion.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith(("#", "**")):
            continue
        if linea.startswith("*"):
            casos.append(linea[1:].strip())
            orden = ""
        elif linea.startswith(">"):
            orden = linea[1:].strip()
        elif not casos:
            raise Fallo(f"{guion.name}: hay algo antes del primer caso: {linea}")
        elif orden.startswith("{include}"):
            raise Fallo(f"{guion.name}: en «{casos[-1]}», RegTest no comprueba lo que "
                        f"sigue a {{include}}: {linea}")
        elif not es_negacion(linea):
            try:
                siempre = se_cumple_siempre(linea, orden)
            except re.error as error:
                raise Fallo(f"{guion.name}: en «{casos[-1]}», expresión no válida: "
                            f"{linea} ({error})")
            if siempre:
                raise Fallo(f"{guion.name}: en «{casos[-1]}», «{linea}» se cumple con "
                            "cualquier respuesta, por el eco de la orden")
            comprobaciones[casos[-1]] += 1
    # RegTest no juega los que empiezan por «-» o «_»: solo se incluyen en otros.
    jugados = [c for c in casos if not c.startswith(("-", "_"))]
    if not jugados:
        raise Fallo(f"{guion.name} no tiene casos")
    vacios = [c for c in jugados if not comprobaciones[c]]
    if vacios:
        raise Fallo(f"{guion.name}: casos que no dicen qué texto esperan: {', '.join(vacios)}")


def compilar(juego, destino, opciones, bibliotecas, entorno):
    r = ejecutar([entorno.compilador, *opciones,
                  "+include_path=" + ",".join(str(b) for b in bibliotecas),
                  juego.fuente, destino])
    (destino.parent / "compilacion.txt").write_text(r.stdout, encoding="utf-8")
    # Manda el código de salida: no todos los errores se anuncian con «Error:».
    if r.returncode:
        raise Fallo(f"no compila (código {r.returncode})\n{r.stdout.strip()}")
    avisos = Counter(x.strip() for x in re.findall(r"Warning:(.*)", r.stdout))
    previstos = Counter(leer_lista(juego.avisos) if juego.avisos.exists() else [])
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


def jugar(guion, archivo, entorno):
    # RegTest separa la orden del intérprete por espacios. Con un enlace en la
    # carpeta de la partida, da igual que la ruta del repositorio los tenga.
    (archivo.parent / "node_modules").symlink_to(entorno.node_modules)
    r = ejecutar([sys.executable, "-I", "-X", "utf8", PRUEBAS / "regtest" / "regtest.py",
                  "--rem", "-t", ESPERA_MAXIMA, "-v",
                  "-i", "node node_modules/emglken/bin/emglken.js --rem=1",
                  "-g", archivo.name, guion], cwd=archivo.parent)
    partida = archivo.parent / "partida.txt"
    partida.write_text(r.stdout, encoding="utf-8")
    if r.returncode:
        raise Fallo("\n".join(["la partida no da lo esperado", *resumir_partida(r.stdout),
                               f"Partida completa: {partida}"]))


def probar_guion(juego, compilado, configuracion, entorno):
    revisar_guion(juego.guion)
    compilar(juego, compilado, configuracion.opciones,
             (entorno.biblioteca, entorno.biblioteca_inglesa), entorno)
    jugar(juego.guion, compilado, entorno)


def probar_parejas(juego, compilado, configuracion, entorno):
    """Compila el juego en los dos idiomas y compara lo que hace cada orden."""
    ingles, espanol = (compilado.parent / idioma / compilado.name for idioma in ("en", "es"))
    for destino, opciones, bibliotecas in (
            (ingles, (), (entorno.biblioteca_inglesa,)),
            (espanol, ("+language_name=Spanish", "$#PRUEBA_ES=1"),
             (entorno.biblioteca, entorno.biblioteca_inglesa))):
        destino.parent.mkdir()
        try:
            compilar(juego, destino, configuracion.opciones + opciones, bibliotecas, entorno)
        except Fallo as fallo:
            raise Fallo(f"[{destino.parent.name}] {fallo}")
    problemas, partidas = comparador.comparar(juego.parejas, ingles, espanol,
                                              entorno.interprete, ESPERA_MAXIMA)
    registro = compilado.parent / "partidas.txt"
    registro.write_text(partidas, encoding="utf-8")
    if problemas:
        raise Fallo("\n".join([*problemas, f"Partidas completas: {registro}"]))


def obtener_textos(juego, compilado, configuracion, entorno):
    """Compila el juego con la lista de mensajes de la biblioteca inglesa y los da."""
    try:
        pares, _ = textos.listar_pares(entorno.biblioteca_inglesa)
        textos.escribir_pares(pares, compilado.parent / "pares.h")
        compilar(juego, compilado, configuracion.opciones,
                 (entorno.biblioteca, entorno.biblioteca_inglesa, compilado.parent), entorno)
        obtenidos = textos.jugar(compilado, entorno.interprete, ESPERA_MAXIMA)
        textos.comprobar_pares(pares, obtenidos)
    except interprete.Error as error:
        raise Fallo(str(error))
    return obtenidos


def probar_textos(juego, compilado, configuracion, entorno):
    obtenidos = obtener_textos(juego, compilado, configuracion, entorno)
    try:
        problemas = textos.comparar(juego.textos, obtenidos, configuracion.etiquetas)
    except interprete.Error as error:
        raise Fallo(str(error))
    if problemas:
        raise Fallo("\n".join(problemas))


def actualizar_textos(juego, entorno):
    """Guarda los textos que imprime el juego en todas las configuraciones."""
    def obtener_los_de(configuracion):
        compilado = preparar_salida(juego, configuracion)
        return configuracion.etiquetas, obtener_textos(juego, compilado, configuracion, entorno)

    with ThreadPoolExecutor(os.cpu_count()) as grupo:
        obtenidos = list(grupo.map(obtener_los_de, CONFIGURACIONES))
    try:
        cambian = textos.actualizar(juego.textos, obtenidos)
    except interprete.Error as error:
        raise Fallo(str(error))
    print(f"{juego.textos.name}: cambian {len(cambian)} mensajes, que quedan pendientes "
          "de lectura.")
    for titulo in cambian:
        print(f"  {titulo}")


def preparar_salida(juego, configuracion):
    """Crea la carpeta de una configuración. Da la ruta del juego compilado."""
    carpeta = SALIDA / juego.nombre / configuracion.nombre.replace(" ", "-")
    carpeta.mkdir(parents=True)
    return carpeta / f"juego.{configuracion.extension}"


def probar(juego, configuracion, entorno):
    """Compila y juega un juego en una configuración. Devuelve el fallo, o None."""
    compilado = preparar_salida(juego, configuracion)
    formas = ((juego.guion, probar_guion), (juego.parejas, probar_parejas),
              (juego.textos, probar_textos))
    nombres = " o ".join(archivo.name for archivo, _ in formas)
    try:
        if not juego.fuente.is_file():
            raise Fallo(f"falta {juego.fuente.name}")
        presentes = [probar_uno for archivo, probar_uno in formas if archivo.is_file()]
        if not presentes:
            raise Fallo(f"falta {nombres}")
        if len(presentes) > 1:
            raise Fallo(f"sobra {nombres}")
        revisar_cabecera(juego.fuente)
        [probar_uno] = presentes
        probar_uno(juego, compilado, configuracion, entorno)
    except Fallo as fallo:
        return str(fallo)
    return None


def listar_casos(juegos):
    """Da los casos de cada juego y si llevan alguna diferencia conocida.

    Sirve para comprobar los que cita el inventario.
    """
    casos = {}
    for juego in juegos:
        casos[juego.nombre] = suyos = {}
        if juego.parejas.is_file():
            for caso in comparador.leer_casos(juego.parejas):
                suyos[caso.nombre] = any(isinstance(p, comparador.Pareja) and p.conocida
                                         for p in caso.pasos)
        elif juego.textos.is_file():
            suyos.update(dict.fromkeys(textos.leer_archivo(juego.textos)[1], False))
        else:
            # RegTest no juega los que empiezan por «-» o «_».
            suyos.update(dict.fromkeys(
                re.findall(r"^\*\s*([^*\s_-].*?)\s*$",
                           juego.guion.read_text(encoding="utf-8"), re.MULTILINE), False))
    return casos


def probar_inventario(entorno, estricto):
    """Da si el inventario de equivalencia está completo, tras escribir el resultado."""
    resumen = ""
    try:
        problemas, resumen = inventario.comprobar(
            PRUEBAS / "INVENTARIO.md", listar_casos(buscar_juegos([])),
            entorno.biblioteca_inglesa, entorno.biblioteca, estricto)
    except interprete.Error as error:
        problemas = [str(error)]
    print(f"{'FALLA' if problemas else 'bien '}  {INVENTARIO}")
    for problema in problemas:
        print(f"    {problema}")
    if resumen:
        print(f"\n{resumen}")
    return not problemas


def main():
    analizador = argparse.ArgumentParser(
        description="Compila y juega la batería en Z5, Z8 y Glulx, con y sin DEBUG.")
    analizador.add_argument("--biblioteca", default=str(RAIZ / BIBLIOTECA),
                            metavar="CARPETA_O_COMMIT",
                            help="INFSP6 que se prueba (por defecto, la de esta copia)")
    analizador.add_argument("--escribir-textos", action="store_true",
                            help="guarda los mensajes que se imprimen, en lugar de probar")
    analizador.add_argument("--estricto", action="store_true",
                            help="el inventario falla también si queda algo pendiente")
    analizador.add_argument("juegos", nargs="*", metavar="juego",
                            help="juegos que se prueban, o «inventario» (por defecto, todo)")
    argumentos = analizador.parse_args()

    pedidos = [j for j in argumentos.juegos if j != INVENTARIO]
    con_inventario = not argumentos.juegos or INVENTARIO in argumentos.juegos
    if argumentos.estricto and (not con_inventario or argumentos.escribir_textos):
        raise Fallo("--estricto solo vale si se comprueba el inventario.")
    juegos = buscar_juegos(pedidos) if pedidos or not argumentos.juegos else []
    entorno = preparar_entorno(localizar_biblioteca(argumentos.biblioteca))
    print(f"Biblioteca: {entorno.biblioteca}")

    shutil.rmtree(SALIDA, ignore_errors=True)
    if argumentos.escribir_textos:
        con_textos = [j for j in juegos if j.textos.is_file()]
        if not con_textos:
            raise Fallo("Ninguno de esos juegos lleva un archivo .textos.")
        for juego in con_textos:
            actualizar_textos(juego, entorno)
        return 0
    tareas = [(j, c) for j in juegos for c in CONFIGURACIONES]
    with ThreadPoolExecutor(os.cpu_count()) as grupo:
        fallos = list(grupo.map(lambda t: probar(*t, entorno), tareas))
    for (juego, configuracion), fallo in zip(tareas, fallos):
        print(f"{'FALLA' if fallo else 'bien '}  {juego.nombre}, {configuracion.nombre}")
        if fallo:
            print("    " + fallo.replace("\n", "\n    "))
    for juego in juegos:
        if juego.textos.is_file():
            try:
                _, pares = textos.listar_pares(entorno.biblioteca_inglesa)
                print(f"\n{textos.resumir(juego.textos, pares)}")
            except interprete.Error:
                pass  # el archivo está mal escrito, y ya lo dice cada prueba
    malas, total = sum(1 for f in fallos if f), len(tareas)
    if con_inventario:
        total += 1
        malas += not probar_inventario(entorno, argumentos.estricto)
    print(f"\n{total - malas} de {total} pruebas pasan.")
    return 1 if malas else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    try:
        sys.exit(main())
    except Fallo as fallo:
        print(fallo)
        sys.exit(1)
