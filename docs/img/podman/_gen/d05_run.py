"""Diagrama 5: Qué pasa cuando ejecutas podman run."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 940, 700
b = []

b.append(txt(470, 30, "¿Qué ocurre cuando ejecutas un comando?", size=19,
              color=C["ink"], weight="bold"))

b.append(rect(190, 48, 560, 40, fill=C["gray_l"], stroke=C["ink"], sw=1.5, rx=8))
b.append(txt(470, 73, "podman run -d --name web -p 8080:80 nginx:latest", size=14,
              color=C["ink"], family=MONO))

steps = [
    ("Buscar la imagen",
     "Está en mi almacén local?",
     "Si NO → descargar del registro",
     C["blue_l"], C["blue"]),
    ("Descargar la imagen",
     "Del registro (docker.io) al almacén local",
     "Solo si no estaba ya",
     C["blue_l"], C["blue"]),
    ("Crear el contenedor",
     "Reservar espacio y crear los espacios de nombres",
     "mount · PID · network · IPC · UTS",
     C["teal_l"], C["teal"]),
    ("Configurar el contenedor",
     "Puertos, variables de entorno, volúmenes, red",
     "y fijar el proceso principal (PID 1)",
     C["teal_l"], C["teal"]),
    ("Arrancar el proceso",
     "El proceso dentro del contenedor pasa a primer plano",
     "conmon se encarga de supervisarlo",
     C["green_l"], C["green"]),
]

y = 108
for i, (title, sub, note, fill, stroke) in enumerate(steps, 1):
    h = 82
    b.append(rect(120, y, 700, h, fill=fill, stroke=stroke, sw=1.5, rx=10))
    b.append(num_badge(152, y + h / 2, i, stroke))
    b.append(txt(190, y + 30, title, size=16, color=stroke, weight="bold", anchor="start"))
    b.append(txt(190, y + 52, sub, size=12, color=C["ink"], anchor="start"))
    b.append(txt(190, y + 70, note, size=11, color=C["muted"], anchor="start", family=MONO))

    if i < len(steps):
        b.append(line(470, y + h, 470, y + h + 14, stroke=C["muted"], marker="arrow-dark"))
    y += h + 14

# Ejemplo de puerto publicado a la derecha
b.append(rect(830, 300, 100, 100, fill=C["purple_l"], stroke=C["purple"], rx=10))
b.append(txt(880, 330, "8080", size=17, color=C["purple"], weight="bold"))
b.append(txt(880, 352, "host", size=11, color=C["muted"]))
b.append(txt(880, 376, "80", size=17, color=C["purple"], weight="bold"))
b.append(txt(880, 392, "contenedor", size=11, color=C["muted"]))
b.append(path(f"M 822 350 L 830 350", stroke=C["purple"], sw=2, marker="arrow-dark"))

out = svg(W, H, "".join(b), "Flujo de ejecución de podman run")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "podman-run-flujo.svg"), out)
print("OK podman-run-flujo.svg")
