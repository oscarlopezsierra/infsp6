# Batería de pruebas

Una sola orden prepara lo necesario, compila los juegos de esta carpeta y los
juega en Z5, Z8 y Glulx, con y sin `DEBUG`:

```sh
python3 Pruebas/probar.py
```

Funciona en macOS y Linux. Necesita Python 3.12 o posterior, Node 22.9 o
posterior (o 20.17 en la rama 20), un compilador de C (`cc`) y Git. La primera
vez descarga el compilador Inform 6, la biblioteca inglesa y los intérpretes,
en las versiones fijas de `dependencias.json`, y comprueba su suma SHA-256.

## Qué se prueba

```sh
python3 Pruebas/probar.py partida-corta                  # solo ese juego
python3 Pruebas/probar.py inventario                     # solo el inventario
python3 Pruebas/probar.py --biblioteca ../otra/carpeta   # otra copia de INFSP6
python3 Pruebas/probar.py --biblioteca c3f7930           # la de un commit o rama
```

La orden termina con código 1 si un juego no compila, si aparece un aviso no
previsto (o falta uno previsto), si un texto no coincide, si una orden no hace lo
mismo en inglés y en español o si falta un dato esperado: el juego, su guion, sus
parejas o sus textos, los casos o lo que cada caso espera. También si una función de la
biblioteca inglesa no tiene estado en el inventario.

La biblioteca de `c3f7930` pasa `partida-corta` y falla en `regresiones`, que
reproduce sus errores.

Lo que escriben el compilador y cada partida queda en `Pruebas/.salida/`, que se
borra al empezar: no conviene lanzar dos veces la orden a la vez en la misma
copia. Lo descargado queda en `Pruebas/.cache/`; si se borra, se prepara de
nuevo.

## En GitHub Actions

`.github/workflows/pruebas.yml` lanza esa misma orden, sin opciones, en cada PR y
en cada subida a `desarrollo` o a `master`. En `desarrollo` es obligatoria: un
cambio entra con un PR y solo se fusiona si pasa. Si tarda más de cinco minutos,
falla.

GitHub usa el archivo de la rama que se sube o, en un PR, el de su fusión con la
rama de destino. Si ahí no está, no se prueba nada.

## Añadir un juego

En una carpeta de `Pruebas/`, con el mismo nombre y distinta extensión. La ruta,
sin extensión, se añade a `juegos.txt`: la orden falla si falta un juego de esa
lista o si hay alguno que no figura en ella.

- `juego.inf`: el juego. Su cabecera `!%` lleva `-Cu` y, salvo que tenga parejas,
  `+language_name=Spanish`, y no puede llevar `-D`, `-~D` ni `-w`, porque mandan
  sobre las opciones de la orden.
- `juego.regtest`: el guion, para
  [RegTest](https://eblong.com/zarf/plotex/regtest.html). Cada caso debe esperar
  al menos un texto propio. No valen como tal:
  - las negaciones (`!texto`), que también se cumplen si el juego no responde;
  - lo que ya aparece en la orden, porque el intérprete la repite;
  - lo que sigue a `>{include}`, porque RegTest no lo comprueba.
- `juego.parejas`, en lugar del guion: las órdenes que se comparan en inglés y en
  español (véase el apartado siguiente).
- `juego.textos`, en lugar del guion: lo que imprime la biblioteca (véase «Comparar
  todos los mensajes»).
- `juego.avisos`, solo si hace falta: los avisos previstos del compilador, uno por
  línea y sin número de línea. Con `#` se escribe el motivo.

## Comparar una orden en inglés y en español

`diferencial/` compila un mismo mundo con la biblioteca inglesa y con INFSP6,
juega cada caso en los dos idiomas y compara lo que hace cada orden: el estado del
mundo, las acciones y los errores del parser. Los textos no se comparan.

Los casos están en `diferencial/diferencial.parejas`. Cada uno es una partida
nueva:

```
* orden a un personaje: quitar con «quita»
sit 1
~ la orden la ejecuta el protagonista, no Ana (PR 7)
en: SOMBRERO.worn=no, acción orden a ANA Disrobe SOMBRERO -, acción ANA Disrobe SOMBRERO -
es: SOMBRERO.worn=sí, acción JUGADOR Take SOMBRERO -
ann, take off hat | ana, quita el sombrero
```

- `orden inglesa | orden española`: la pareja que se compara. Tienen que pedir lo
  mismo: «climb up» no equivale a «sube»; «go up», sí.
- `sit N`: prepara la situación N, definida en `PreparaSub` (`diferencial.inf`),
  sin usar la gramática que se prueba.
- `~ motivo`: la pareja siguiente, y solo ella, tiene una diferencia conocida. Las
  líneas `en:` y `es:` dicen cuál. Se copian del fallo que da la prueba sin la
  marca, tras comprobar que es la diferencia que explica el motivo. Si sale otra,
  la prueba falla; si desaparece, también, para que se quite la marca. Cuando
  cambia el estado, tiene que ser la última orden del caso, porque lo que siga ya
  no se puede comparar.
  Si la diferencia se va a corregir, el motivo acaba con el número de PR, de la lista
  «PR previstos» de `INVENTARIO.md`; si no, empieza por «adaptación» o «limitación
  conocida».
- `? motivo`: ningún idioma entiende la pareja siguiente, y es lo que se quiere
  probar. Sin la marca, el caso es inválido y la prueba falla. También la necesita
  lo que solo se le dice a un personaje, como «ana, hola».
- `{f} nombre`: responde a la petición del nombre de un archivo, al guardar o
  cargar.
- `#`: comentario.

`testigo.h` vuelca el estado cada vez que el juego pide una orden o hace una
pregunta de sí o no. Si falta un volcado, la prueba falla; por eso un caso no puede
terminar la partida. Un objeto nuevo necesita una `clave` en `diferencial.inf` y
su clase, con nombre y vocabulario, en `nombres-en.h` y en `nombres-es.h`. Si un
objeto del mundo no tiene clave, la prueba falla.

No se comparan los temas de conversación ni los números que se escriben: en las
acciones salen como `valor`.
Para ver si el juego los recibe bien, Ana cuenta en `ANA.cuenta` las veces que oye su
`tema` (está en `nombres-en.h` y `nombres-es.h`), y la lámpara guarda en `LAMPARA.cuenta` el valor al que se ajusta.

Las dos partidas de cada caso, con sus volcados y los números de los mensajes,
quedan en `Pruebas/.salida/diferencial/<configuración>/partidas.txt`.

## Comparar todos los mensajes

`mensajes/` imprime todos los mensajes numerados de la biblioteca y los compara con los de
`mensajes/mensajes.textos`, incluidos los espacios y los saltos de línea. La lista
se saca en cada prueba de las llamadas a `L__M` de la biblioteca inglesa: si aparece
un mensaje que no está en el archivo, la prueba falla.

Cada mensaje se prueba con el gorro y las botas en todas las voces, y con Ana, el
perro, el agua (sin artículo) y el propio protagonista en segunda persona del
singular. Si además depende de otra cosa, como que el objeto sea un soporte, se
prueba en varias situaciones, que se preparan en `Situa` (`mensajes.inf`).

También se comparan los textos no numerados (`mensajes/no-numerados.h`): números, horas,
direcciones, artículos y contracciones, respuestas de `DIALECTO` e infinitivos. Los
verbos se sacan del diccionario del juego: si la gramática tiene uno nuevo, la prueba
falla hasta que se guarda su infinitivo. Cada línea da lo que se pide y cómo sale:
`100 = ciento`. En el diccionario los verbos solo tienen nueve letras.

Hay infinitivos aprobados que no existen, como `perdon = perdonr` o `tree = treer`. Son de
insultos, de disculpas y de `lo`, que no se han visto al jugar, o de verbos de `DEBUG`, que
solo ve quien prueba un juego. Los que sí ve quien juega, como `exits = exitsr`, se marcan
como error.

Todo se imprime otra vez en dialecto sudamericano, pero solo se guarda lo que cambia,
detrás de lo demás y con un título acabado en «en sudamericano». Al final van los
mensajes que solo existen en algunas configuraciones, como los verbos de `DEBUG`. Si cambia algo no
previsto, o deja de cambiar algo previsto, la prueba falla. Un texto que tendría que
cambiar y no cambia no se detecta: hay que marcarlo al leerlo.

El archivo agrupa los textos por mensaje y no repite los iguales:

```
* Go 7 [pendiente]
todos: 1 2 3
- solo se usa cuando se marcha otro actor
todos: orco
|El orco se marcha.¶
! el verbo no concuerda con el plural
todos: elfas
|Las elfas se marcha.¶
```

- `* acción número (situación)`: el mensaje, o el título de un texto no numerado. `[pendiente]` indica que
  ninguna persona ha aprobado aún el mensaje entero; al aprobarlo, se quita. Si al leerlo
  se encuentra algún error, se conserva hasta que se corrija y se vuelva a leer.
- La línea anterior al texto dice cuándo sale: los objetos y, tras los dos puntos, las
  voces. `1`, `2` y `3` son las personas; `s` y `p`, el número; `m` y `f`, el género.
  Así, `2s` son dos voces, `2sm` y `2sf`. `orco` y `elfas` son otros actores. Sin
  voces, vale para todas las del objeto; `siempre` vale para todo.
- `|texto¶`: una línea que acaba con un salto; `|texto|`, una que acaba sin él.
- `- motivo`: el mensaje no imprime nada.
- `! motivo`: el texto siguiente tiene un error conocido. Quien lo corrige cambia el
  texto y quita la marca.
- `? motivo`: una sospecha, para quien lea los textos.
- `@ Glulx: motivo`: lo que sigue, hasta el final del mensaje, sustituye en Glulx al
  texto común. También vale con `Z5`, `Z8` y `DEBUG`, y con dos a la vez, como
  `Glulx con DEBUG`. Si no hay texto común, el mensaje solo existe ahí. Si la diferencia
  desaparece, la prueba falla.

Al acabar, la orden cuenta los errores conocidos, las sospechas y lo pendiente.

Si un cambio de texto es intencionado, el archivo se actualiza así:

```sh
python3 Pruebas/probar.py --escribir-textos mensajes
```

Lo que no cambia conserva sus marcas. Lo que cambia las pierde y su mensaje queda
pendiente de lectura: hay que revisarlo con `git diff`. Los motivos que falten se
escriben a mano, y hasta entonces la prueba falla.

## Inventario de equivalencia

`INVENTARIO.md` dice qué pasa en INFSP6 con cada función de la biblioteca inglesa. La
lista se saca en cada prueba de su código: los patrones de cada acción, los mensajes, los
puntos de extensión, las opciones de compilación, las propiedades y las rutinas de
idioma. Las sustituciones del núcleo se sacan de INFSP6. Si aparece una función sin
estado, o sobra una en la tabla, la prueba falla. Solo «Otros comportamientos» se escribe
a mano, sin nada con que compararlo.

Cada fila lleva una o varias funciones entre acentos graves, su estado y su prueba o
motivo:

```
| `Lock: lock noun 'with' held` | equivalente | `diferencial: cerradura` |
| `Take 1-13` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Wave: wave noun 'at' noun` | pendiente (PR 10) | «agita la llave a ana» no se entiende |
```

- Un patrón se escribe `Acción: verbos patrón`, con la primera palabra de cada verbo
  inglés que lo tiene. `Take 1-13` son trece mensajes.
- Estados: `equivalente`, `adaptación`, `limitación conocida` y `pendiente (PR N)`. El
  número es el de la lista «PR previstos» del principio de la tabla. Solo se admiten las
  limitaciones decididas, que están en `inventario.py`.
- `juego: caso`, entre acentos graves, cita una prueba de la batería. Si no existe, falla.
  También si una función equivalente cita un caso con una diferencia conocida.

La tabla describe la biblioteca de esta copia. Con `--biblioteca` y otra versión, falla si
no sustituye las mismas rutinas del núcleo: `c3f7930`, por ejemplo, no tiene `CDefart`.

Al acabar, la orden cuenta los estados y las funciones equivalentes que aún no citan la
prueba que necesitan. Con `--estricto` falla también si queda algo pendiente:

```sh
python3 Pruebas/probar.py --estricto inventario
```

## Comprobar la propia batería

```sh
python3 Pruebas/comprobar_probar.py
```

Provoca cada fallo y comprueba que la orden lo detecta. Una de las pruebas usa el
commit `c3f7930`, así que la copia debe tener el historial completo.

`regtest/regtest.py` es RegTest 1.13, de Andrew Plotkin, de dominio público y
copiado sin cambios.
