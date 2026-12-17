"""Diagrama 4: Capas de una imagen y creación del contenedor."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 900, 640
b = []

# ---------- REGISTRY ----------
b.append(rect(280, 18, 340, 66, fill=C["blue"], stroke="none", rx=10))
b.append(txt(450, 44, "REGISTRO  ·  docker.io", size=15, color="#ffffff", weight="bold"))
b.append(txt(450, 66, "almacena las imágenes para que todos las usen", size=11,
              color="#e6f0ff"))

b.append(line(450, 84, 450, 128, stroke=C["blue"], sw=2.2, marker="arrow-blue"))
b.append(label(450, 106, "pull", size=11, bg="#ffffff", color=C["blue"], weight="bold"))

# ---------- PILA DE CAPAS (IMAGEN) ----------
b.append(txt(450, 150, "IMAGEN  =  pila de capas de solo lectura", size=15,
              color=C["ink"], weight="bold"))

layers = [
    ("Capa 3", "Código de la aplicación", "COPY . /app", C["teal_l"], C["teal"]),
    ("Capa 2", "Dependencias", "RUN pip install -r req.txt", C["blue_l"], C["blue"]),
    ("Capa 1", "Sistema base", "FROM python:3.12-slim", C["gray_l"], C["line"]),
]
y = 168
for name, desc, cmd, fill, stroke in layers:
    b.append(rect(240, y, 420, 58, fill=fill, stroke=stroke, sw=1.5, rx=8))
    b.append(txt(262, y + 24, name, size=13, color=stroke if stroke != C["line"] else C["muted"],
                 weight="bold", anchor="start"))
    b.append(txt(640, y + 24, desc, size=13, color=C["ink"], anchor="end"))
    b.append(txt(450, y + 43, cmd, size=11, color=C["muted"], family=MONO))
    y += 64

# Etiqueta lateral
b.append(path(f"M 660 225 L 700 225 L 700 305 L 660 305", stroke=C["muted"], sw=1.5))
b.append(txt(710, 260, "capas", size=12, color=C["muted"], anchor="start"))
b.append(txt(710, 276, "compartidas", size=12, color=C["muted"], anchor="start"))

b.append(rect(240, 356, 420, 40, fill=C["green_l"], stroke=C["green"], rx=8))
b.append(txt(450, 381, "Solo se descarga UNA vez  →  se reutiliza en todos los contenedores",
              size=12, color=C["green"], weight="bold"))

# ---------- DEL IMAGEN AL CONTENEDOR ----------
b.append(line(450, 396, 450, 448, stroke=C["teal"], sw=2.2, marker="arrow-teal"))
b.append(label(450, 422, "podman run", size=12, bg="#ffffff", color=C["teal"], weight="bold"))

# ---------- CONTENEDOR ----------
b.append(txt(450, 470, "CONTENEDOR", size=15, color=C["ink"], weight="bold"))

# Capa escribible (arriba)
b.append(rect(240, 482, 420, 44, fill="#fffbe6", stroke=C["amber"], sw=2, rx=8))
b.append(txt(450, 502, "Capa escribible", size=13, color=C["amber"], weight="bold"))
b.append(txt(450, 518, "tus cambios  ·  desaparece al borrar el contenedor", size=11,
              color=C["muted"]))

# Capas de la imagen (abajo, solo lectura)
b.append(rect(240, 530, 420, 62, fill=C["gray_l"], stroke=C["line"], rx=8))
b.append(txt(450, 552, "Capas de la imagen (solo lectura)", size=13, color=C["muted"],
              weight="bold"))
b.append(txt(450, 570, "compartidas con todos los contenedores de esa imagen", size=11,
              color=C["muted"]))

# Etiqueta lateral derecha
b.append(path(f"M 660 504 L 700 504", stroke=C["amber"], sw=1.5))
b.append(txt(710, 508, "única", size=11, color=C["amber"], anchor="start"))
b.append(path(f"M 660 561 L 700 561", stroke=C["muted"], sw=1.5))
b.append(txt(710, 565, "compartida", size=11, color=C["muted"], anchor="start"))

# ---------- Nota inferior ----------
b.append(rect(60, 608, 780, 0.1, fill="none", stroke="none"))
b.append(txt(450, 618, "Por eso borrar un contenedor NO borra la imagen, y viceversa.",
              size=13, color=C["muted"], style="italic"))

out = svg(W, H, "".join(b), "Capas de una imagen y creación de un contenedor")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "imagen-capas.svg"), out)
print("OK imagen-capas.svg")
