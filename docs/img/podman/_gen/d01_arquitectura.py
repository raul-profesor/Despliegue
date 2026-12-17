"""Diagrama 1: Anatomía de la arquitectura de Docker vs Podman."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 1000, 560
b = []

# ---------- Títulos de las dos columnas ----------
b.append(rect(40, 70, 430, 440, fill="#ffffff", stroke=C["line"], sw=1.5, rx=14))
b.append(rect(530, 70, 430, 440, fill="#ffffff", stroke=C["line"], sw=1.5, rx=14))

b.append(rect(40, 70, 430, 46, fill=C["blue"], stroke="none", rx=14))
b.append(rect(40, 102, 430, 14, fill=C["blue"], stroke="none", rx=0))
b.append(txt(255, 101, "DOCKER", size=21, color="#ffffff", weight="bold"))

b.append(rect(530, 70, 430, 46, fill=C["teal"], stroke="none", rx=14))
b.append(rect(530, 102, 430, 14, fill=C["teal"], stroke="none", rx=0))
b.append(txt(745, 101, "PODMAN", size=21, color="#ffffff", weight="bold"))

# ---------- COLUMNA DOCKER ----------
# Cliente
b.append(rect(150, 138, 210, 40, fill=C["blue_l"], stroke=C["blue"], rx=8))
b.append(txt(255, 164, "Docker CLI", size=15, color=C["blue"], weight="bold"))

# Demonio
b.append(rect(115, 210, 280, 66, fill="#ffffff", stroke=C["red"], sw=2, rx=10))
b.append(txt(255, 236, "dockerd", size=17, color=C["red"], weight="bold"))
b.append(txt(255, 258, "demonio  ·  siempre activo  ·  root", size=12, color=C["muted"]))

b.append(line(255, 178, 255, 208, stroke=C["muted"], marker="arrow-dark"))
b.append(label(255, 192, "socket API", size=11, bg="#ffffff"))

# Contenedores
for i, (cx, name) in enumerate([(58, "Cont. 1"), (196, "Cont. 2"), (334, "Cont. 3")]):
    b.append(rect(cx, 318, 130, 54, fill=C["gray_l"], stroke=C["line"], rx=8))
    b.append(txt(cx + 65, 341, name, size=13, color=C["ink"], weight="bold"))
    b.append(txt(cx + 65, 359, "contenido", size=10, color=C["muted"]))
    b.append(line(cx + 65, 276, cx + 65, 316, stroke=C["muted"], marker="arrow-dark"))

b.append(rect(115, 396, 280, 46, fill=C["red_l"], stroke=C["red"], rx=8))
b.append(txt(255, 414, "El daemon vive siempre", size=13, color=C["red"], weight="bold"))
b.append(txt(255, 432, "necesita root para arrancar", size=11, color=C["muted"]))

# ---------- COLUMNA PODMAN ----------
# CLI
b.append(rect(640, 138, 210, 40, fill=C["teal_l"], stroke=C["teal"], rx=8))
b.append(txt(745, 164, "Podman CLI", size=15, color=C["teal"], weight="bold"))

# Sin demonio
b.append(rect(600, 210, 290, 66, fill="#ffffff", stroke=C["green"], sw=2, rx=10, dash="7 5"))
b.append(txt(745, 236, "SIN demonio", size=17, color=C["green"], weight="bold"))
b.append(txt(745, 258, "no hay ningún proceso en espera", size=12, color=C["muted"]))

b.append(line(745, 178, 745, 208, stroke=C["muted"], marker="arrow-dark"))
b.append(label(745, 192, "fork / exec", size=11, bg="#ffffff"))

# Contenedores
for i, (cx, name) in enumerate([(548, "Cont. 1"), (686, "Cont. 2"), (824, "Cont. 3")]):
    b.append(rect(cx, 318, 130, 54, fill=C["gray_l"], stroke=C["line"], rx=8))
    b.append(txt(cx + 65, 341, name, size=13, color=C["ink"], weight="bold"))
    b.append(txt(cx + 65, 359, "conmon", size=10, color=C["muted"]))
    b.append(line(cx + 65, 276, cx + 65, 316, stroke=C["teal"], marker="arrow-teal"))

b.append(rect(600, 396, 290, 46, fill=C["green_l"], stroke=C["green"], rx=8))
b.append(txt(745, 414, "Cada contenedor es un proceso", size=13, color=C["green"], weight="bold"))
b.append(txt(745, 432, "del usuario normal, sin privilegios", size=11, color=C["muted"]))

# ---------- Piezas comunes ----------
b.append(rect(40, 8, 430, 44, fill=C["gray_l"], stroke=C["line"], rx=10))
b.append(txt(255, 27, "Cliente-servidor", size=14, color=C["ink"], weight="bold"))
b.append(txt(255, 44, "un daemon central para todos", size=11, color=C["muted"]))

b.append(rect(530, 8, 430, 44, fill=C["gray_l"], stroke=C["line"], rx=10))
b.append(txt(745, 27, "Cliente-servicio", size=14, color=C["ink"], weight="bold"))
b.append(txt(745, 44, "el cliente hace el trabajo", size=11, color=C["muted"]))

# Sistema operativo / systemd abajo
b.append(rect(300, 468, 400, 62, fill=C["purple_l"], stroke=C["purple"], rx=10))
b.append(txt(500, 490, "systemd", size=15, color=C["purple"], weight="bold"))
b.append(txt(500, 510, "supervisa el proceso de cada contenedor", size=12, color=C["muted"]))
b.append(line(255, 442, 380, 468, stroke=C["muted"], marker="arrow-dark"))
b.append(line(745, 442, 620, 468, stroke=C["teal"], marker="arrow-teal"))

# Mismo resultado
b.append(rect(330, 540, 340, 0.1, fill="none", stroke="none"))
b.append(txt(500, 552, "Mismo resultado: contenedores idénticos. Distinto motor.",
              size=13, color=C["muted"], style="italic"))

out = svg(W, H, "".join(b), "Anatomía de la arquitectura de Docker frente a Podman")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "docker-vs-podman-arquitectura.svg"), out)
print("OK docker-vs-podman-arquitectura.svg")
