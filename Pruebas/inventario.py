"""Comprueba el inventario de equivalencia, INVENTARIO.md. Lo usa probar.py.

La lista de funciones sale del código de la biblioteca inglesa y, las sustituciones, de
INFSP6. Cada una tiene que estar en la tabla de su apartado, con un estado y con una
prueba o un motivo. El formato está en LEEME.md.
"""

import re
from collections import Counter
from typing import NamedTuple

import textos
from interprete import Error

EQUIVALENTE, ADAPTACION = "equivalente", "adaptación"
LIMITACION, PENDIENTE = "limitación conocida", "pendiente"
# Añadir una es una decisión del proyecto, no una forma de cerrar un pendiente.
LIMITACIONES = {"articles", "narrative_tense"}

# --- Funciones de la biblioteca inglesa --------------------------------------

# Símbolos que dependen del compilador o que usa la biblioteca para sí: no los elige
# quien escribe el juego. EnglishNaturalLanguage la define el propio english.h.
INTERNOS = re.compile(r"TARGET_\w+|VN_\w+|LIBRARY_\w+|WORDSIZE|sys_statusline_flag|"
                      r"EnglishNaturalLanguage|infix__watching")
CONDICION = re.compile(r"^\s*#?(?:Ifdef|Ifndef|Default)\s+(\w+)", re.MULTILINE | re.IGNORECASE)


def listar_ordenes(grammar):
    """Da «Acción: verbos patrón» por cada patrón distinto de cada acción.

    De cada directiva Verb solo se da la primera palabra: las demás son sinónimos.
    """
    verbos = {}
    for directiva in re.findall(r"^\s*(?:Verb|Extend)\b(.*?);", grammar, re.DOTALL | re.MULTILINE):
        palabras, *lineas = re.split(r"\s\*", directiva)
        palabra = re.match(r"\s*(?:meta\s+)?'([^']+)'", palabras)
        if not palabra or not lineas:
            raise Error(f"no se entiende una directiva de grammar.h: Verb{palabras}")
        for linea in lineas:
            patron, flecha, accion = linea.partition("->")
            if not flecha:
                raise Error(f"no se entiende una línea de grammar.h: *{linea}")
            accion, *reverse = accion.split()
            clave = accion, " ".join(patron.split() + reverse)
            verbos.setdefault(clave, []).append(palabra.group(1).removesuffix("//"))
    return [f"{accion}: {'/'.join(dict.fromkeys(v))} {patron}".strip()
            for (accion, patron), v in verbos.items()]


def listar_propiedades(linklpa, parser):
    """Propiedades y atributos de la biblioteca, y las propiedades del protagonista."""
    nombres = re.findall(r"^\s*(?:Property|Attribute)\s+(?:additive\s+)?(\w+)", linklpa,
                         re.MULTILINE)
    protagonista = re.search(r"^Class\s+SelfClass\s+with(.*?)^\s*has\b", parser,
                             re.DOTALL | re.MULTILINE)
    if not protagonista:
        raise Error("no se encuentra SelfClass en parser.h")
    return nombres + re.findall(r"(?:\A|^)\s*([a-z]\w*)\s", protagonista.group(1), re.MULTILINE)


def listar_funciones(biblioteca_inglesa, biblioteca):
    """Da las funciones que debe recoger cada apartado de la tabla."""
    fuentes = {nombre: textos.sin_comentarios(biblioteca_inglesa / f"{nombre}.h")
               for nombre in ("parser", "verblib", "english", "grammar", "linklpa")}
    pares, _ = textos.listar_pares(biblioteca_inglesa)
    simbolos = [s for fuente in fuentes.values() for s in CONDICION.findall(fuente)
                if not INTERNOS.fullmatch(s)]
    # Las opciones van en mayúsculas; lo demás son rutinas y objetos del juego.
    extension = [s for s in simbolos if not s.isupper()]
    extension += re.findall(r"^\s*Stub\s+(\w+)", fuentes["grammar"], re.MULTILINE)
    extension += [s.lower() for s in re.findall(r"\bext_[A-Za-z]+\b", fuentes["parser"])]
    sustituidas = [s for archivo in sorted(biblioteca.glob("*.h"))
                   for s in re.findall(r"^\s*Replace\s+(\w+)", textos.sin_comentarios(archivo),
                                       re.MULTILINE)]
    return {
        "Acciones y patrones": listar_ordenes(fuentes["grammar"]),
        "Mensajes": list(dict.fromkeys(
            accion if accion == "RunTimeError" else f"{accion} {n}" for accion, n in pares)),
        "Puntos de extensión": extension,
        "Opciones de compilación": [s for s in simbolos if s.isupper()],
        "Propiedades y atributos": listar_propiedades(fuentes["linklpa"], fuentes["parser"]),
        "Rutinas de idioma": re.findall(r"^\[\s*(\w+)", fuentes["english"], re.MULTILINE),
        "Núcleo": ["parser.h", "verblib.h", *sustituidas],
    }


# Comportamientos que no se pueden sacar del código; los escribe una persona.
A_MANO = "Otros comportamientos"

# Los que necesitan una prueba por función; en los demás basta el motivo.
NECESITAN_PRUEBA = ("Acciones y patrones", "Puntos de extensión", "Opciones de compilación")

# --- Tabla -------------------------------------------------------------------


class Fila(NamedTuple):
    funcion: str
    estado: str
    numero_pr: int  # el que la resuelve, si está pendiente
    con_prueba: bool


def desplegar(texto):
    """«Take 1-3» son tres mensajes."""
    rango = re.fullmatch(r"(\w+) (\d+)-(\d+)", texto)
    if not rango:
        return [texto]
    accion, primero, ultimo = rango.groups()
    if int(primero) >= int(ultimo):
        raise Error(f"el rango «{texto}» va al revés")
    return [f"{accion} {n}" for n in range(int(primero), int(ultimo) + 1)]


def leer_tabla(archivo, casos):
    """Da las filas de cada apartado. 

    `casos` da, por cada juego de la batería, sus casos y si llevan una diferencia conocida.
    """
    if not archivo.is_file():
        raise Error(f"falta {archivo.name}")
    apartados, previstos, apartado = {}, set(), None
    for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
        def rechazar(problema):
            raise Error(f"{archivo.name}, línea {numero}: {problema}")

        if linea.startswith("## "):
            apartado = linea[3:].strip()
            if apartado in apartados:
                rechazar(f"el apartado «{apartado}» está repetido")
            apartados[apartado] = []
        pr = re.match(r"- PR (\d+): \S", linea)
        if pr:
            previstos.add(int(pr.group(1)))
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if celdas[0] == "Función" or set(linea) <= set("|-: "):
            continue
        if apartado is None or len(celdas) != 3:
            rechazar("una fila lleva función, estado y prueba o motivo, y va en un apartado")
        if not re.fullmatch(r"`[^`]+`(, `[^`]+`)*", celdas[0]):
            rechazar("las funciones van entre acentos graves y separadas por comas")
        try:
            funciones = [f for x in re.findall(r"`([^`]+)`", celdas[0]) for f in desplegar(x)]
        except Error as error:
            rechazar(error)
        estado, motivo = celdas[1:]
        pendiente = re.fullmatch(rf"{PENDIENTE} \(PR (\d+)\)", estado)
        if pendiente:
            estado = PENDIENTE
            if int(pendiente.group(1)) not in previstos:
                rechazar(f"el PR {pendiente.group(1)} no está en la lista de PR previstos")
        elif estado not in (EQUIVALENTE, ADAPTACION, LIMITACION):
            rechazar(f"«{estado}» no es un estado. Valen «{EQUIVALENTE}», «{ADAPTACION}», "
                     f"«{LIMITACION}» y «{PENDIENTE} (PR N)»")
        if not motivo:
            rechazar("falta la prueba o el motivo")
        citas = [x for x in re.findall(r"`([^`]+)`", motivo) if ":" in x]
        for cita in citas:
            juego, separador, caso = cita.partition(": ")
            if not separador:
                rechazar(f"«{cita}» no es una cita: se escribe «juego: caso»")
            if caso not in casos.get(juego, {}):
                rechazar(f"no existe la prueba «{cita}»")
            if estado == EQUIVALENTE and casos[juego][caso]:
                rechazar(f"no es equivalente: «{cita}» tiene una diferencia conocida")
        apartados[apartado] += [
            Fila(f, estado, int(pendiente.group(1)) if pendiente else 0, bool(citas))
            for f in funciones]
    return apartados


def comparar(funciones, apartados):
    """Da los problemas: lo que falta, lo que sobra, lo repetido y las limitaciones."""
    problemas = [f"«{a}» no es un apartado del inventario"
                 for a in apartados if a not in funciones and a != A_MANO
                 and apartados[a]]
    for apartado, nombres in funciones.items():
        en_la_tabla = [f.funcion for f in apartados.get(apartado, [])]
        problemas += [f"{apartado}: «{f}» no tiene estado"
                      for f in dict.fromkeys(nombres) if f not in en_la_tabla]
        problemas += [f"{apartado}: «{f}» ya no existe"
                      for f in dict.fromkeys(en_la_tabla) if f not in nombres]
    for apartado, filas in apartados.items():
        problemas += [f"{apartado}: «{f}» está repetida"
                      for f, veces in Counter(x.funcion for x in filas).items() if veces > 1]
        problemas += [f"{apartado}: «{x.funcion}» no es una de las limitaciones decididas"
                      for x in filas if x.estado == LIMITACION
                      and x.funcion not in LIMITACIONES]
    return problemas


def resumir(funciones, apartados):
    filas = [f for lista in apartados.values() for f in lista]
    cuenta = Counter(f.estado for f in filas)
    acciones = {f.partition(":")[0] for f in funciones["Acciones y patrones"]}
    por_pr = Counter(f.numero_pr for f in filas if f.estado == PENDIENTE)
    sin_prueba = sum(f.estado == EQUIVALENTE and not f.con_prueba
                     for apartado in NECESITAN_PRUEBA for f in apartados.get(apartado, []))
    lineas = [f"Inventario: {len(filas)} funciones, con {len(acciones)} acciones y "
              f"{len(funciones['Mensajes'])} mensajes.",
              f"  {cuenta[EQUIVALENTE]} equivalentes ({sin_prueba} aún sin la "
              f"prueba que necesitan), {cuenta[ADAPTACION]} adaptaciones, "
              f"{cuenta[LIMITACION]} limitaciones conocidas y {cuenta[PENDIENTE]} pendientes."]
    if por_pr:
        lineas.append("  Pendientes por PR: "
                      + ", ".join(f"PR {n}, {v}" for n, v in sorted(por_pr.items())) + ".")
    return "\n".join(lineas)


def comprobar(archivo, casos, biblioteca_inglesa, biblioteca, estricto):
    """Da los problemas y el resumen del inventario."""
    funciones = listar_funciones(biblioteca_inglesa, biblioteca)
    apartados = leer_tabla(archivo, casos)
    problemas = comparar(funciones, apartados)
    if estricto:
        problemas += [f"{apartado}: «{f.funcion}» sigue pendiente (PR {f.numero_pr})"
                      for apartado, filas in apartados.items() for f in filas
                      if f.estado == PENDIENTE]
    return problemas, resumir(funciones, apartados)
