# Regresiones de la sincronización con la 6.12.8

Juego mínimo y guion que reproducen los textos que se estropearon al pasar a la
biblioteca inglesa 6.12.8. Con la biblioteca de `c3f7930` fallan 25
comprobaciones; con las correcciones pasan todas.

- `regresiones.inf`: el juego. Se compila en Z5 (`-v5`), Z8 (`-v8`) o Glulx (`-G`).
- `regresiones.regtest`: el guion, para [RegTest](https://eblong.com/zarf/plotex/regtest.html).

Forma parte de la batería de pruebas (véase `../LEEME.md`):

```sh
python3 Pruebas/probar.py regresiones
```

Para jugarlo a mano:

```sh
inform -v5 "+include_path=Libreria INFSP6,<biblioteca inglesa>" \
  Pruebas/regresiones-6.12.8/regresiones.inf regresiones.z5
python3 regtest.py -i <intérprete> -g regresiones.z5 \
  Pruebas/regresiones-6.12.8/regresiones.regtest
```

El caso `transcripcion` crea un archivo: conviene jugar en una carpeta vacía. Con
un intérprete RemGlk hay que añadir `--rem`.
