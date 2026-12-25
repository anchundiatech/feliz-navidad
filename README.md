# Árbol navideño en Python

Un árbol de Navidad que se dibuja solo en la terminal, con nieve, luces que parpadean, regalos y un mensaje que se escribe letra a letra.

## Requisitos

- Python 3.6 o superior. No hay que instalar nada más.
- Una terminal de al menos 50x32 con soporte para color de 24 bits y emojis. Si es más pequeña, el programa te pide agrandarla.

## Descarga

```bash
git clone https://github.com/anchundiatech/feliz-navidad.git
cd feliz-navidad
```

Si no usas Git, pulsa **Code > Download ZIP** en la página del repositorio, descomprime el archivo y abre una terminal en esa carpeta.

## Uso

```bash
python3 feliz_navidad.py
```

Para salir, pulsa `Ctrl+C`.

## Opciones

| Opción | Qué hace |
| --- | --- |
| `--nombre "Ana"` | Dedica el título a alguien (máximo 20 caracteres). |
| `--segundos 20` | Cierra la animación tras ese tiempo. Sin esta opción, no termina. |
| `--mensaje carta.txt` | Muestra tu propio mensaje debajo del árbol. |
| `--sachi` | Muestra el mensaje de Sachi a Kirito, de *Sword Art Online*. |
| `--help` | Muestra la ayuda. |

`--mensaje` y `--sachi` no se pueden usar a la vez. Las demás se combinan:

```bash
python3 feliz_navidad.py --nombre "Ana" --mensaje carta.txt --segundos 60
```

## Tu propio mensaje

Escribe un archivo de texto en UTF-8. Las líneas de más de 46 caracteres se dividen solas y las líneas vacías se ignoran. El mensaje avanza línea por línea y la última se queda en pantalla.

El mensaje de `--sachi` está en `sachi.txt` y puedes editarlo. Si borras ese archivo, se usa una versión incluida en el código.

## Archivos

- `feliz_navidad.py`: el programa.
- `sachi.txt`: el mensaje de `--sachi`.
