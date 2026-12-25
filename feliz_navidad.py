#!/usr/bin/env python3
"""Árbol de Navidad que se dibuja solo en la terminal. Salir: Ctrl+C.

Uso: python3 feliz_navidad.py [--nombre "Ana"] [--segundos 20]
     python3 feliz_navidad.py --sachi              (mensaje de Sachi a Kirito, SAO)
     python3 feliz_navidad.py --mensaje carta.txt  (tu propio mensaje)
"""
import argparse
import math
import os
import random
import shutil
import sys
import textwrap
import time

FPS = 20
ALTO = 21              # filas del árbol hasta la base (cada fila = 2 píxeles)
ANCHO_MIN, ALTO_MIN = 50, 32
LUCES = [(255, 70, 70), (255, 210, 60), (80, 170, 255), (255, 110, 220), (255, 150, 50)]
ESTRELLA = ["....#....", "....#....", "...###...", "#########",
            ".#######.", "..#####..", "..##.##..", ".#.....#."]
# Pisos de ramas: (y inicial, y final, medio ancho), en píxeles
PISOS = [(6, 16, 8), (12, 24, 12), (19, 32, 17), (27, 40, 21)]
DORADO = (255, 215, 70)
CRISTAL = (120, 220, 255)
LETRAS_SEG = 16        
PAUSA = 1.8            # segundos que se queda una línea al terminar la frase
PAUSA_CORTA = 0.8      # ídem si la frase sigue en la línea siguiente
ARCHIVO_SACHI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sachi.txt")

# Se usa si no existe sachi.txt. Versión propia inspirada en la escena de Sword Art Online (no es el diálogo literal).
SACHI = """\
Querido Kirito, Feliz Navidad.
Si acaso estas escuchando esto, es que seguramente yo ya no estoy.
Grabé este cristal porque no sabía decírtelo.
Siempre tuve miedo de salir a pelear.
Pero tú me decías que iba a sobrevivir...
y gracias a eso podía dormir tranquila.
Yo ya sabía lo fuerte que eras en realidad.
Nunca te culpé por ocultarlo. Me dio calma.
Pase lo que pase, no te culpes por mí.
Tú sigue viviendo, por favor.
Mira este mundo hasta el final,
y descubre por qué llegamos a él.
Conocerte fue mi mejor regalo.
Gracias, Kirito. Adiós.
— Sachi"""


def mezclar(a, b, k):
    return tuple(int(u + (v - u) * k) for u, v in zip(a, b))


def crear_arbol():
    """Píxeles (y, x, color, animación, fase) en orden de dibujo: hojas y adornos."""
    suelo, copa = {}, {}
    for x in range(-23, 24):                       # montículo de nieve
        for y in range(46 if abs(x) < 17 else 47, 48):
            suelo[y, x] = mezclar((235, 243, 255), (150, 175, 215), abs(x) / 26)
    for y in range(38, 47):                        # tronco con luz a la izquierda
        for x in range(-2, 3):
            suelo[y, x] = mezclar((150, 95, 50), (70, 40, 22), (x + 2) / 4)

    for y0, y1, medio in reversed(PISOS):          # el piso de arriba tapa al de abajo
        for x in range(-medio, medio + 1):
            # Borde inferior: puntas de rama y extremos un poco levantados
            fin = y1 - round(2.5 * (x / medio) ** 2) - (0, 1, 2, 1)[abs(x) % 4]
            for y in range(y0, fin + 1):
                ancho = 0.5 + medio * ((y - y0) / (y1 - y0)) ** 0.9
                if abs(x) > ancho + 0.5:
                    continue
                lado = (x / (ancho + 1) + 1) / 2   # 0 = izquierda iluminada
                color = mezclar((62, 178, 88), (10, 72, 44), lado)
                color = mezclar(color, (4, 45, 30), random.uniform(0, 0.35))
                if y == fin:
                    color = mezclar(color, (225, 245, 255), 0.7 - 0.3 * lado)  # escarcha
                elif y == fin - 1:
                    color = mezclar(color, (120, 220, 130), 0.3)
                copa[y, x] = color
            for y in range(fin + 1, fin + 4):      # sombra sobre el piso de abajo
                if (y, x) in copa:
                    copa[y, x] = mezclar(copa[y, x], (0, 25, 22), 0.75 - 0.2 * (y - fin))

    hojas = [(y, x, c, None, 0) for (y, x), c in sorted(suelo.items(), key=lambda p: -p[0][0])]
    hojas += [(y, x, c, None, 0) for (y, x), c in
              sorted(copa.items(), key=lambda p: (-p[0][0], p[0][1] * (-1) ** p[0][0]))]

    adornos, ocupados = [], set()
    for y0, y1, medio in PISOS:                    # guirnalda que cuelga en cada piso
        for x in range(-medio, medio + 1):
            y = round(y1 - 5 + x / medio * 1.5 - 2 * (x / medio) ** 2)
            if (y, x) in copa:
                adornos.append((y, x, DORADO, "brillo", x * 0.5))
                ocupados.add((y, x))
    puestos = []
    candidatos = sorted(copa)
    random.shuffle(candidatos)
    for y, x in candidatos:                        # esferas de 2x2 con reflejo
        celdas = [(y, x), (y, x + 1), (y + 1, x), (y + 1, x + 1)]
        if (len(puestos) < 22 and y > 9
                and all(c in copa and c not in ocupados for c in celdas)
                and all((y - v) ** 2 + (x - u) ** 2 >= 25 for v, u in puestos)):
            color = LUCES[len(puestos) % len(LUCES)]
            puestos.append((y, x))
            ocupados.update(celdas)
            tonos = (mezclar(color, (255, 255, 255), 0.65), color, color,
                     mezclar(color, (0, 0, 0), 0.4))
            adornos += [(v, u, c, None, 0) for (v, u), c in zip(celdas, tonos)]
    luces = []
    for y, x in candidatos:                        # lucecitas que parpadean
        if (len(luces) < 26 and (y, x) not in ocupados
                and all((y - v) ** 2 + (x - u) ** 2 >= 12 for v, u in luces)):
            luces.append((y, x))
            adornos.append((y, x, random.choice([(255, 244, 200)] + LUCES), "luz",
                            random.uniform(0, 6.28)))
    for izq, ancho, alto, caja, cinta in (         # regalos
            (-16, 9, 6, (205, 40, 60), DORADO),
            (-6, 5, 4, (245, 245, 250), (205, 40, 60)),
            (7, 8, 5, (50, 105, 215), (240, 245, 255))):
        for y in range(47 - alto, 47):
            for i in range(ancho):
                centro = i in (ancho // 2, (ancho - 1) // 2)
                c = cinta if centro or y == 47 - alto // 2 - 1 else mezclar(
                    caja, (0, 0, 0), 0.4 * i / ancho)
                adornos.append((y, izq + i, c, None, 0))
        for i in (ancho // 2 - 2, ancho // 2 - 1, ancho // 2 + 1, ancho // 2 + 2):
            adornos.append((46 - alto, izq + i, cinta, None, 0))   # moño
    for y, fila in enumerate(ESTRELLA):
        for x, car in enumerate(fila, -4):
            if car == "#":
                c = mezclar((255, 250, 200), (255, 185, 30), (abs(x) + abs(y - 3)) / 7)
                adornos.append((y, x, c, "estrella", 0))
    return hojas, adornos


def pintar(piezas, t, encendido):
    """Convierte las piezas en píxeles {(y, x): color} para el instante t."""
    pix, focos = {}, []
    for y, x, color, anim, fase in piezas:
        if encendido and anim == "luz":
            fuerza = 0.5 + 0.5 * math.sin(t * 4 + fase)
            focos.append((y, x, color, fuerza))
            color = mezclar(mezclar(color, (0, 0, 0), 0.65),
                            mezclar(color, (255, 255, 255), 0.35), fuerza)
        elif encendido and anim == "brillo":
            color = mezclar((165, 110, 20), (255, 240, 160), 0.5 + 0.5 * math.sin(t * 3 - fase))
        elif encendido and anim == "estrella":
            color = mezclar(color, (255, 255, 255), 0.25 + 0.25 * math.sin(t * 3))
        pix[y, x] = color
    for y, x, color, fuerza in focos:              # halo de cada luz sobre las hojas
        for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if (v, u) in pix:
                pix[v, u] = mezclar(pix[v, u], color, 0.4 * fuerza)
    return pix


def arcoiris(i, t):
    return tuple(int(165 + 90 * math.sin(t * 4 - i * 0.4 + f)) for f in (0, 2.1, 4.2))


def leer_mensaje(ruta):
    with open(ruta, encoding="utf-8") as f:
        return [l for parrafo in f for l in textwrap.wrap(parrafo, 46)]


def duracion(linea):
    fin = linea.endswith((".", "?", "!", "…"))
    return len(linea) / LETRAS_SEG + (PAUSA if fin else PAUSA_CORTA)


def linea_actual(lineas, t):
    """Texto visible del mensaje en el segundo t; la última línea se queda."""
    for n, linea in enumerate(lineas):
        dura = duracion(linea)
        if t < dura or n == len(lineas) - 1:
            return linea[:int(t * LETRAS_SEG)], linea
        t -= dura


def animar(nombre, segundos, mensaje=None):
    hojas, adornos = crear_arbol()
    arbol = hojas + adornos
    titulo = "✨ ¡FELIZ NAVIDAD! ✨"
    if nombre:
        titulo = f"✨ ¡FELIZ NAVIDAD, {nombre.upper()}! ✨"
    subtitulo = "Que la magia te acompañe todo el año"
    copos = []
    visibles = 0
    inicio = time.monotonic()
    fin_dibujo = None
    tamano = None

    while True:
        ahora = time.monotonic()
        t = ahora - inicio
        ancho, alto = shutil.get_terminal_size()
        if (ancho, alto) != tamano:
            tamano = (ancho, alto)
            sys.stdout.write("\033[2J")
            copos = [[random.randrange(ancho), random.uniform(0, alto),
                      random.uniform(0.1, 0.4), random.choice(".·*❄")]
                     for _ in range(ancho * alto // 45)]
        if ancho < ANCHO_MIN or alto < ALTO_MIN:
            sys.stdout.write(f"\033[H\033[2JAgranda la terminal a {ANCHO_MIN}x{ALTO_MIN}"
                             f" (ahora {ancho}x{alto})")
            sys.stdout.flush()
            time.sleep(0.3)
            inicio += time.monotonic() - ahora
            continue

        lienzo = {}
        for c in copos:
            c[1] += c[2]
            if c[1] >= alto - 1:
                c[0], c[1] = random.randrange(ancho), 0
            x = int(c[0] + 1.5 * math.sin(t + c[1] / 3)) % ancho
            lienzo[int(c[1]), x] = (c[3], (190, 215, 255))

        cx, arriba = ancho // 2, (alto - ALTO_MIN) // 2 + 1
        visibles = min(len(arbol), visibles + (16 if visibles < len(hojas) else 7))
        completo = visibles == len(arbol)
        if completo and fin_dibujo is None:
            fin_dibujo = t
        pix = pintar(arbol[:visibles], t, completo)
        if not completo:  # la punta del "lápiz"
            pix[arbol[visibles][:2]] = (255, 255, 255)
        # Dos píxeles por celda: el de arriba es el texto "▀" y el de abajo, el fondo
        for fila, dx in {(y // 2, x) for y, x in pix}:
            sup, inf = pix.get((fila * 2, dx)), pix.get((fila * 2 + 1, dx))
            lienzo[arriba + fila, cx + dx] = ("▀", sup, inf) if sup else ("▄", inf)
        if completo:
            if int(t * 3) % 2:  # destellos de la estrella
                for fila, dx in ((0, -4), (0, 4), (2, -7), (2, 7)):
                    lienzo[arriba + fila, cx + dx] = ("✦", DORADO)
            # El texto se escribe letra a letra
            letras = int((t - fin_dibujo) * 14)
            x0 = max(0, cx - len(titulo) // 2 - 1)
            for i, car in enumerate(titulo[:letras]):
                lienzo[arriba + ALTO + 5, x0 + i + (i > 0)] = (car, arcoiris(i, t))
            # ✨ ocupa dos columnas: se reserva la siguiente
            for i, car in enumerate(titulo[:letras]):
                if car == "✨":
                    lienzo[arriba + ALTO + 5, x0 + i + (i > 0) + 1] = ("", (0, 0, 0))
            if mensaje:
                t_msj = max(0, t - fin_dibujo - len(titulo) / 14 - 1)
                texto, completa = linea_actual(mensaje, t_msj)
                if t_msj:  # cristal de grabación
                    b = 0.65 + 0.35 * math.sin(t * 4)
                    lienzo[arriba + ALTO + 6, cx] = ("◆", tuple(int(v * b) for v in CRISTAL))
            else:
                texto, completa = subtitulo[:max(0, letras - len(titulo))], subtitulo
            x0 = cx - len(completa) // 2
            for x in range(x0 - 1, x0 + len(completa) + 1):  # sin nieve sobre el texto
                lienzo.pop((arriba + ALTO + 7, x), None)
            for i, car in enumerate(texto):
                lienzo[arriba + ALTO + 7, x0 + i] = (car, (235, 235, 235))

        salida = ["\033[H"]
        for y in range(alto - 1):
            ultimo = fondo = None
            for x in range(ancho - 1):
                car, color, *resto = lienzo.get((y, x), (" ", ultimo))
                nuevo = resto[0] if resto else None
                if nuevo != fondo:
                    salida.append("\033[48;2;%d;%d;%dm" % nuevo if nuevo else "\033[49m")
                    fondo = nuevo
                if color != ultimo:
                    salida.append("\033[38;2;%d;%d;%dm" % color)
                    ultimo = color
                salida.append(car)
            salida.append("\033[0m\033[K\n")
        sys.stdout.write("".join(salida))
        sys.stdout.flush()

        if segundos and t >= segundos:
            return
        time.sleep(max(0, 1 / FPS - (time.monotonic() - ahora)))


def main():
    p = argparse.ArgumentParser(description="Árbol de Navidad animado")
    p.add_argument("--nombre", default="", help="dedica el mensaje a alguien")
    p.add_argument("--segundos", type=float, default=0, help="duración (0 = sin fin)")
    grupo = p.add_mutually_exclusive_group()
    grupo.add_argument("--sachi", action="store_true",
                       help="mensaje grabado de Sachi para Kirito (SAO)")
    grupo.add_argument("--mensaje", metavar="ARCHIVO", help="archivo .txt con tu mensaje")
    args = p.parse_args()
    mensaje = None
    ruta = args.mensaje
    if args.sachi:
        args.nombre = args.nombre or "Kirito"
        mensaje = SACHI.splitlines()
        ruta = ARCHIVO_SACHI if os.path.exists(ARCHIVO_SACHI) else None
    if ruta:
        try:
            mensaje = leer_mensaje(ruta)
        except (OSError, UnicodeDecodeError) as e:
            p.error(f"no pude leer el mensaje: {e}")
        if not mensaje:
            p.error("el archivo del mensaje está vacío")
    args.nombre = args.nombre[:20]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write("\033[?1049h\033[?25l")  # pantalla alterna, sin cursor
    try:
        animar(args.nombre, args.segundos, mensaje)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")
        print("🎄 ¡Feliz Navidad! 🎄")


if __name__ == "__main__":
    main()
