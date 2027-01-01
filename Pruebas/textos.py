"""Compara lo que imprime la biblioteca con lo guardado. Lo usa probar.py.

La lista de mensajes numerados sale del código de la biblioteca inglesa. Un juego los
imprime todos, con varios objetos y en todas las voces, y también los textos no
numerados. Cada texto se compara con el del archivo .textos, incluidos los espacios y
los saltos de línea. El formato del archivo está en LEEME.md.
"""

import re
from collections import Counter
from typing import NamedTuple

from interprete import Error, Partida

# --- Mensajes de la biblioteca inglesa --------------------------------------

LLAMADA = re.compile(r"\bL__M\(\s*##(\w+)\s*(?:,\s*(\w+)[^)]*)?\)")


def sin_comentarios(archivo):
    """Da un fuente de Inform sin comentarios."""
    texto = archivo.read_text(encoding="latin-1")
    return re.sub(r'("[^"]*")|(\'[^\'\n]*\')|![^\n]*',
                  lambda m: m.group(1) or m.group(2) or "", texto)


def leer_casos_de(fuente, accion):
    """Números que `accion` distingue en la rutina LanguageLM inglesa."""
    rutina = fuente[fuente.index("[ LanguageLM "):]
    rutina = rutina[:rutina.index("\n];")]
    seccion = re.search(rf"^  {accion}:(.*?)(?=^  [A-Z]|\Z)", rutina, re.DOTALL | re.MULTILINE)
    casos = re.findall(r"^\s*(\d+(?:\s*,\s*\d+)*):", seccion.group(1) if seccion else "",
                       re.MULTILINE)
    return [int(n) for caso in casos for n in caso.split(",")]


def listar_pares(biblioteca_inglesa):
    """Da los pares (acción, número) que usa la biblioteca y cuántos son.

    Si el número es una variable, valen todos los que distingue LanguageLM. Los de
    RunTimeError, que solo es una llamada, cuentan como un par.
    """
    # glob() da también los enlaces con mayúscula que crea probar.py.
    archivos = {a.resolve() for a in biblioteca_inglesa.glob("*.h")}
    fuentes = {a.name: sin_comentarios(a) for a in archivos}
    pares = set()
    for fuente in fuentes.values():
        for accion, numero in LLAMADA.findall(fuente):
            if numero and not numero.isdigit():
                numeros = leer_casos_de(fuentes["english.h"], accion)
                if not numeros:
                    raise Error(f"no se sabe con qué números se usa el mensaje {accion}")
                pares |= {(accion, n) for n in numeros}
            else:
                pares.add((accion, int(numero or 1)))
    errores = sum(accion == "RunTimeError" for accion, _ in pares)
    return sorted(pares), len(pares) - max(errores - 1, 0)


def escribir_pares(pares, archivo):
    """Escribe la lista para el juego."""
    lineas = [f'    ##{accion} {numero} "{accion}"' for accion, numero in pares]
    archivo.write_text("Array pares table\n" + "\n".join(lineas) + ";\n", encoding="utf-8")


# --- Situaciones -----------------------------------------------------------

# Persona, número y género del protagonista; después, los otros actores. El orden es
# el de AsignaVoz en el juego.
VOCES = [p + n + g for p in "123" for n in "sp" for g in "mf"] + ["orco", "elfas"]
VOZ_HABITUAL = "2sm"
# Los nombres y el orden son los de «nombres» en el juego.
OBJETOS_BASE = ["gorro", "botas"]
OBJETOS_DIFICILES = ["ana", "perro", "agua", "yo"]  # solo con la voz habitual
OBJETOS = OBJETOS_BASE + OBJETOS_DIFICILES


def voces_de(objeto):
    return VOCES if objeto in OBJETOS_BASE else [VOZ_HABITUAL]


TODAS = frozenset((o, v) for o in OBJETOS for v in voces_de(o))


def leer_situaciones(texto):
    """Da el conjunto de (objeto, voz) que describe, por ejemplo, «gorro ana: 1 2s»."""
    if texto == "siempre":
        return TODAS
    situaciones = set()
    for parte in texto.split(";"):
        objetos, dos_puntos, voces = (x.strip() for x in parte.partition(":"))
        objetos, voces = objetos.split(), voces.split()
        if objetos == ["todos"]:
            objetos = OBJETOS
        # «2s» abarca «2sm» y «2sf»; los otros actores se escriben enteros.
        grupos = [{v for v in VOCES if v == x or x[0].isdigit() and v.startswith(x)}
                  for x in voces]
        elegidas = set().union(*grupos) if dos_puntos else VOCES
        nuevas = {(o, v) for o in objetos for v in elegidas} & TODAS
        if not nuevas or not all(grupos) or not set(objetos) <= set(OBJETOS):
            raise Error(f"no se entiende cuándo se da un texto: {texto}")
        situaciones |= nuevas
    return frozenset(situaciones)


def describir_voces(voces):
    """Resume las voces: «2» son las cuatro de la segunda persona; «2s», dos."""
    partes, quedan = [], [v for v in VOCES if v in voces]
    while quedan:
        voz = quedan[0]
        for prefijo in ([voz[:1], voz[:2]] if voz[0].isdigit() else []) + [voz]:
            grupo = [v for v in VOCES if v.startswith(prefijo)]
            if set(grupo) <= set(quedan):
                partes.append(prefijo)
                quedan = [v for v in quedan if v not in grupo]
                break
    return " ".join(partes)


def describir_situaciones(situaciones):
    """Lo contrario de leer_situaciones, de la forma más corta."""
    if situaciones == TODAS:
        return "siempre"
    voces = {o: {v for x, v in situaciones if x == o} for o in OBJETOS}
    union = set().union(*voces.values())
    if all(voces[o] == union & set(voces_de(o)) for o in OBJETOS):
        return "todos: " + describir_voces(union)
    grupos = []  # objetos que comparten voces
    for objeto in OBJETOS:
        if not voces[objeto]:
            continue
        for objetos, comunes in grupos:
            if voces[objeto] == comunes & set(voces_de(objeto)):
                objetos.append(objeto)
                break
        else:
            grupos.append(([objeto], voces[objeto]))
    return "; ".join(" ".join(objetos) + ("" if voces == set(voces_de(objetos[0]))
                                          else ": " + describir_voces(voces))
                     for objetos, voces in grupos)


def agrupar(textos):
    """De {situación: valor} a [(valor, situaciones)], en el orden de las situaciones."""
    grupos = {}
    for objeto in OBJETOS:
        for voz in VOCES:
            if (objeto, voz) in textos:
                grupos.setdefault(textos[objeto, voz], set()).add((objeto, voz))
    return [(valor, frozenset(s)) for valor, s in grupos.items()]


# --- Archivo de textos -------------------------------------------------------

PENDIENTE = " [pendiente]"
# Lo que distingue a una o varias configuraciones en las marcas «@».
ETIQUETAS = ("Z5", "Z8", "Glulx", "DEBUG", "Z5 con DEBUG", "Z8 con DEBUG", "Glulx con DEBUG")


class Texto(NamedTuple):
    texto: str  # vacío si el mensaje no imprime nada
    situaciones: frozenset
    sin_texto: str = ""  # motivo para no tenerlo
    errores: tuple = ()
    sospechas: tuple = ()
    etiqueta: str = ""  # configuraciones en las que sustituye al texto común
    diferencia: str = ""  # motivo de que sea distinto en ellas


class Mensaje(NamedTuple):
    titulo: str  # acción, número y, si hay varias, situación; o el de un texto no numerado
    pendiente: bool
    textos: list


def escribir_texto(texto):
    """Una línea por cada una del texto; «¶» es un salto y «|», el final sin salto."""
    *lineas, final = texto.split("\n")
    return [f"|{x}¶" for x in lineas] + ([f"|{final}|"] if final else [])


def leer_archivo(archivo):
    """Lee los mensajes guardados. Da también los comentarios del principio."""
    cabecera, mensajes = [], {}
    numero, etiqueta, diferencia = 0, "", ""
    marcas = {"!": [], "?": []}
    situaciones, lineas = None, []

    def rechazar(problema):
        raise Error(f"{archivo.name}, línea {numero}: {problema}")

    def cerrar(motivo=""):
        """Guarda el texto que se estaba leyendo."""
        nonlocal situaciones, lineas
        if situaciones is None:
            if any(marcas.values()):
                rechazar("una marca «!» o «?» no va delante de un texto")
            return
        if not lineas and not motivo:
            rechazar("falta el texto o, con «-», el motivo para no tenerlo")
        if any(x.endswith("|") for x in lineas[:-1]):
            rechazar("hay texto detrás de un final sin salto de línea")
        texto = "".join(x[1:-1] + ("\n" if x.endswith("¶") else "") for x in lineas)
        textos.append(Texto(texto, situaciones, motivo, tuple(marcas["!"]),
                            tuple(marcas["?"]), etiqueta, diferencia))
        situaciones, lineas = None, []
        marcas["!"], marcas["?"] = [], []

    def comprobar_que_tiene_textos():
        if mensajes and not textos:
            rechazar(f"«{titulo}» no tiene textos")

    for numero, linea in enumerate(archivo.read_text(encoding="utf-8").split("\n"), 1):
        tipo, resto = linea[:1], linea[1:].strip()
        if not linea.strip():
            continue
        if tipo == "#":
            if mensajes:
                rechazar("los comentarios solo pueden ir al principio")
            cabecera.append(linea)
        elif tipo == "*":
            cerrar()
            comprobar_que_tiene_textos()
            titulo, etiqueta, diferencia, textos = resto.removesuffix(PENDIENTE), "", "", []
            if titulo in mensajes:
                rechazar(f"«{titulo}» está repetido")
            mensajes[titulo] = Mensaje(titulo, resto.endswith(PENDIENTE), textos)
        elif not mensajes:
            rechazar("hay algo antes del primer mensaje")
        elif tipo == "|":
            if situaciones is None:
                rechazar("no se dice cuándo se da un texto")
            if len(linea) < 2 or linea[-1] not in "¶|":
                rechazar("la línea de un texto acaba en «¶» o en «|»")
            lineas.append(linea)
        elif tipo == "-":
            if situaciones is None or lineas:
                rechazar("«-» va en lugar de un texto, detrás de cuándo se da")
            if not resto:
                rechazar("falta el motivo para no tener texto")
            cerrar(resto)
        else:
            if situaciones is not None:
                cerrar()
            if tipo in marcas:
                if not resto:
                    rechazar(f"falta el motivo de una marca «{tipo}»")
                marcas[tipo].append(resto)
            elif tipo == "@":
                etiqueta, _, diferencia = (x.strip() for x in resto.partition(":"))
                if etiqueta not in ETIQUETAS:
                    rechazar(f"«{etiqueta}» no es ninguna de {', '.join(ETIQUETAS)}")
                if not diferencia:
                    rechazar("falta el motivo de una marca «@»")
            else:
                try:
                    situaciones = leer_situaciones(linea.strip())
                except Error as error:
                    rechazar(error)
    cerrar()
    comprobar_que_tiene_textos()
    return cabecera, mensajes


def escribir_archivo(archivo, cabecera, mensajes):
    lineas = list(cabecera)
    for mensaje in mensajes:
        lineas += ["", f"* {mensaje.titulo}{PENDIENTE if mensaje.pendiente else ''}"]
        marca = ("", "")
        for t in mensaje.textos:
            if (t.etiqueta, t.diferencia) != marca:
                marca = (t.etiqueta, t.diferencia)
                lineas.append(f"@ {t.etiqueta}: {t.diferencia}".rstrip())
            lineas += [f"! {x}" for x in t.errores] + [f"? {x}" for x in t.sospechas]
            lineas.append(describir_situaciones(t.situaciones))
            lineas += escribir_texto(t.texto) or [f"- {t.sin_texto}".rstrip()]
    archivo.write_text("\n".join(lineas) + "\n", encoding="utf-8")


# --- Comparación -----------------------------------------------------------

# Acaba así el título de lo que cambia en ese dialecto.
EN_SUDAMERICANO = " en sudamericano"


def imprimir_todo(partida):
    """Da {título: {situación: texto}} con lo que imprime el juego en todas las voces."""
    mensajes = {}
    for numero, voz in enumerate(VOCES):
        salida = partida.ordenar(f"zm {numero}")
        if "\n%%F\n" not in salida:
            raise Error(f"el juego no ha terminado de imprimir la voz {voz}. Lo último "
                        f"que dice: {' '.join(salida.split())[-200:]}")
        cuerpo = salida[:salida.index("\n%%F\n")]
        for bloque in cuerpo.split("\n%%M ")[1:]:
            clave, _, texto = bloque.partition("\n")
            titulo, _, objeto = clave.partition("|")
            if "[** " in texto or "** Library error" in texto:
                raise Error(f"«{titulo}», {objeto}: {voz}: error de ejecución: {texto}")
            # Con «todos», el texto no depende del objeto.
            objetos = OBJETOS if objeto == "todos" else [objeto]
            mensajes.setdefault(titulo, {}).update(
                {(o, voz): texto for o in objetos if voz in voces_de(o)})
    return mensajes


def jugar(juego, interprete, espera):
    """Da {título: {situación: texto}} con todo lo que imprime el juego.

    De lo que dice en dialecto sudamericano solo da lo que cambia, con otro título.
    """
    with Partida(juego, interprete, espera) as partida:
        partida.empezar()
        mensajes = imprimir_todo(partida)
        partida.ordenar("dialecto sudamericano")
        en_sudamericano = imprimir_todo(partida)
    cambian = {}
    for titulo, textos in en_sudamericano.items():
        distintos = {s: t for s, t in textos.items() if t != mensajes[titulo][s]}
        if distintos:
            cambian[titulo + EN_SUDAMERICANO] = distintos
    return mensajes | cambian


def quitar_situacion(titulo):
    """De «Enter 5 (soporte)» a «Enter 5»."""
    return " ".join(titulo.split()[:2])


def comprobar_pares(pares, obtenidos):
    """El juego tiene que haber impreso todos los mensajes de la lista."""
    faltan = {f"{a} {n}" for a, n in pares} - {quitar_situacion(t) for t in obtenidos}
    if faltan:
        raise Error(f"el juego no imprime {', '.join(sorted(faltan))}")


def afecta(etiqueta, etiquetas):
    """Dice si la marca «@» con esa etiqueta vale para una configuración."""
    return set(etiqueta.split(" con ")) <= etiquetas


def calcular_previstos(mensaje, etiquetas):
    """Da {situación: texto} para una configuración, o rechaza el mensaje."""
    comunes, propios = {}, {}
    for t in mensaje.textos:
        if t.etiqueta and not afecta(t.etiqueta, etiquetas):
            continue
        destino = propios if t.etiqueta else comunes
        if t.situaciones & destino.keys():
            raise Error(f"«{mensaje.titulo}»: dos textos para "
                        + describir_situaciones(t.situaciones & destino.keys()))
        destino.update(dict.fromkeys(t.situaciones, t.texto))
    iguales = {s for s in propios if propios[s] == comunes.get(s)}
    if iguales:
        raise Error(f"«{mensaje.titulo}»: ya no hay diferencia en "
                    f"{describir_situaciones(frozenset(iguales))}; hay que quitar la marca «@»")
    return comunes | propios


def comparar(archivo, obtenidos, etiquetas):
    """Da los problemas de una configuración, uno por mensaje."""
    problemas = []
    _, mensajes = leer_archivo(archivo)
    for titulo in obtenidos | mensajes:
        if titulo not in mensajes:
            problemas.append(f"«{titulo}»: no está en {archivo.name}")
            continue
        previstos = calcular_previstos(mensajes[titulo], etiquetas)
        # Un mensaje puede existir solo en otras configuraciones.
        if titulo not in obtenidos and previstos:
            problemas.append(f"«{titulo}»: ya no existe; hay que quitarlo de {archivo.name}")
            continue
        textos = obtenidos.get(titulo, {})
        distintos = {s: (previstos.get(s), textos.get(s)) for s in previstos.keys() | textos.keys()
                     if previstos.get(s) != textos.get(s)}
        if distintos:
            lineas = [f"«{titulo}»: el texto no es el guardado"]
            for (previsto, obtenido), situaciones in agrupar(distintos):
                lineas.append("  " + describir_situaciones(situaciones))
                for nombre, texto in (("previsto", previsto), ("obtenido", obtenido)):
                    escrito = (["(ninguno)"] if texto is None
                               else escribir_texto(texto) or ["(vacío)"])
                    lineas += [f"    {nombre}: {x}" for x in escrito]
            problemas.append("\n".join(lineas))
    return problemas


def resumir(archivo, pares):
    """Cuenta lo que falta por revisar."""
    _, mensajes = leer_archivo(archivo)
    textos = [t for m in mensajes.values() for t in m.textos]
    cuenta = Counter(errores=sum(bool(t.errores) for t in textos),
                     sospechas=sum(bool(t.sospechas) for t in textos),
                     pendientes=sum(m.pendiente for m in mensajes.values()))
    return (f"{archivo.name}: {pares} pares de acción y número, {len(textos)} textos. "
            f"{cuenta['errores']} con errores conocidos y {cuenta['sospechas']} con sospechas; "
            f"{cuenta['pendientes']} mensajes pendientes de lectura.")


# --- Actualización del archivo -----------------------------------------------

def conservar_marcas(nuevo, antiguos):
    """Da el texto nuevo con las marcas que tenía, en uno o en varios trozos.

    El motivo de un texto vacío o de una diferencia solo vale para las situaciones en
    las que se escribió; en las demás queda por escribir.
    """
    previos = [t for t in antiguos if (t.etiqueta, t.texto) == (nuevo.etiqueta, nuevo.texto)]
    if nuevo.texto and not nuevo.etiqueta:
        return [p._replace(situaciones=nuevo.situaciones) for p in previos[:1]] or [nuevo]
    trozos = [p._replace(situaciones=p.situaciones & nuevo.situaciones) for p in previos]
    resto = nuevo.situaciones.difference(*(p.situaciones for p in previos))
    return ([t for t in trozos if t.situaciones]
            + ([nuevo._replace(situaciones=resto)] if resto else []))


def actualizar(archivo, por_configuracion):
    """Guarda los textos obtenidos. Da los títulos de los mensajes que cambian.

    `por_configuracion` lleva pares (etiquetas, mensajes obtenidos); el primero es el
    texto común. Lo que no cambia conserva sus marcas; lo que cambia queda pendiente.
    """
    cabecera, guardados = leer_archivo(archivo) if archivo.exists() else ([], {})
    _, comunes = por_configuracion[0]
    # Detrás de los comunes, los que solo existen en otras configuraciones.
    titulos = list(dict.fromkeys(t for _, obtenidos in por_configuracion for t in obtenidos))
    nuevos = []
    for titulo in titulos:
        textos = comunes.get(titulo, {})
        antiguo = guardados.get(titulo, Mensaje(titulo, True, []))
        grupos = [("", textos)]
        for etiqueta in ETIQUETAS:
            # Lo que sale igual en todas las que llevan la etiqueta, y no en la común
            # ni con una etiqueta más general.
            suyos = [o.get(titulo, {}) for etiquetas, o in por_configuracion
                     if afecta(etiqueta, etiquetas)]
            generales = [g for e, g in grupos if e and afecta(e, set(etiqueta.split(" con ")))]
            propios = {s: t for s, t in suyos[0].items()
                       if t != textos.get(s) and all(x.get(s) == t for x in suyos)
                       and not any(s in g for g in generales)}
            if propios:
                grupos.append((etiqueta, propios))
        resultado = []
        for etiqueta, propios in grupos:
            for texto, situaciones in agrupar(propios):
                resultado += conservar_marcas(Texto(texto, situaciones, etiqueta=etiqueta),
                                              antiguo.textos)
        nuevo = Mensaje(titulo, antiguo.pendiente, resultado)
        if nuevo != antiguo:
            nuevo = nuevo._replace(pendiente=True)
        for etiquetas, obtenidos in por_configuracion:
            if calcular_previstos(nuevo, etiquetas) != obtenidos.get(titulo, {}):
                raise Error(f"«{titulo}»: la diferencia de {' con '.join(sorted(etiquetas))} "
                            "no se puede expresar con una marca «@»")
        nuevos.append(nuevo)
    escribir_archivo(archivo, cabecera, nuevos)
    return ([m.titulo for m in nuevos if guardados.get(m.titulo) != m]
            + [t for t in guardados if t not in titulos])
