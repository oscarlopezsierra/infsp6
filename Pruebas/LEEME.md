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
python3 Pruebas/probar.py --biblioteca ../otra/carpeta   # otra copia de INFSP6
python3 Pruebas/probar.py --biblioteca c3f7930           # la de un commit o rama
```

La orden termina con código 1 si un juego no compila, si aparece un aviso no
previsto (o falta uno previsto), si un texto no coincide o si falta un dato
esperado: el juego, su guion, los casos o lo que cada caso espera.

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

- `juego.inf`: el juego. Su cabecera `!%` lleva `-Cu` y
  `+language_name=Spanish`, y no puede llevar `-D`, `-~D` ni `-w`, porque mandan
  sobre las opciones de la orden.
- `juego.regtest`: el guion, para
  [RegTest](https://eblong.com/zarf/plotex/regtest.html). Cada caso debe esperar
  al menos un texto propio. No valen como tal:
  - las negaciones (`!texto`), que también se cumplen si el juego no responde;
  - lo que ya aparece en la orden, porque el intérprete la repite;
  - lo que sigue a `>{include}`, porque RegTest no lo comprueba.
- `juego.avisos`, solo si hace falta: los avisos previstos del compilador, uno por
  línea y sin número de línea. Con `#` se escribe el motivo.

## Comprobar la propia batería

```sh
python3 Pruebas/comprobar_probar.py
```

Provoca cada fallo y comprueba que la orden lo detecta. Una de las pruebas usa el
commit `c3f7930`, así que la copia debe tener el historial completo.

`regtest/regtest.py` es RegTest 1.13, de Andrew Plotkin, de dominio público y
copiado sin cambios.
