"""Diagrama 8: Cómo funciona un Quadlet."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 1180, 470
b = []

b.append(txt(590, 32, "Cómo funciona un Quadlet", size=21, color=C["ink"], weight="bold"))
b.append(txt(590, 55, "De un fichero de texto a un contenedor gestionado por systemd",
              size=13, color=C["muted"], style="italic"))

stages = [
    (20,  "TÚ", "web.container",
     "Escribes un fichero\nde texto con la\nconfiguración del contenedor",
     C["gray_l"], C["line"], C["ink"]),
    (255, "PODMAN", "Quadlet\ngenerator",
     "Un programa que\nsystemd ejecuta en cada\narranque y en cada\ndaemon-reload",
     C["teal_l"], C["teal"], C["teal"]),
    (490, "SYSTEMD", "web.service",
     "Se genera una unidad\nde servicio real, que es\nlo que systemd sabe\ngestionar de verdad",
     C["purple_l"], C["purple"], C["purple"]),
    (725, "SYSTEMD", "systemctl start",
     "systemd arranca la\nunidad, la para, la\nreinicia y recoge\nsus logs en el journal",
     C["blue_l"], C["blue"], C["blue"]),
    (960, "PODMAN", "podman run",
     "Por debajo, el\ncontenedor se crea\nexactamente igual que\ncon podman run",
     C["green_l"], C["green"], C["green"]),
]

for x, kicker, title, desc, fill, stroke, tcol in stages:
    b.append(rect(x, 90, 200, 250, fill=fill, stroke=stroke, sw=1.8, rx=12))
    b.append(txt(x + 100, 116, kicker, size=11, color=tcol, weight="bold"))
    b.append(rect(x + 20, 132, 160, 52, fill="#ffffff", stroke=stroke, rx=8))
    yy = 154
    for l in title.split("\n"):
        b.append(txt(x + 100, yy, l, size=14, color=tcol, weight="bold", family=MONO))
        yy += 18
    yy = 212
    for l in desc.split("\n"):
        b.append(txt(x + 100, yy, l, size=11, color=C["muted"]))
        yy += 16

# Flechas entre etapas
for i in range(4):
    x1 = 220 + i * 235
    b.append(line(x1 + 2, 215, x1 + 33, 215, stroke=C["muted"], sw=2.2, marker="arrow-dark"))

# Etiquetas sobre las flechas
b.append(label(237, 196, "daemon-reload", size=10, bg="#ffffff", color=C["muted"]))
b.append(label(472, 196, "genera", size=10, bg="#ffffff", color=C["muted"]))
b.append(label(707, 196, "start", size=10, bg="#ffffff", color=C["muted"]))
b.append(label(942, 196, "exec", size=10, bg="#ffffff", color=C["muted"]))

# Banner inferior: arranque automático
b.append(rect(20, 368, 1140, 74, fill=C["green_l"], stroke=C["green"], sw=1.5, rx=10))
b.append(txt(590, 394, "EN CADA ARRANQUE DEL EQUIPO", size=13, color=C["green"], weight="bold"))
b.append(txt(590, 418, "systemd ejecuta el generador automáticamente y el contenedor "
              "arranca solo, sin que nadie ejecute un comando.", size=13, color=C["ink"]))
b.append(path(f"M 355 360 L 355 344", stroke=C["green"], sw=2, marker="arrow-dark"))
b.append(path(f"M 355 344 L 355 336", stroke=C["green"], sw=2))

out = svg(W, H, "".join(b), "Flujo de funcionamiento de un Quadlet")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "quadlet-flujo.svg"), out)
print("OK quadlet-flujo.svg")
