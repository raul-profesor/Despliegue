"""Diagrama 9: Anatomía de un fichero .container de Quadlet."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 1080, 600
b = []

b.append(txt(540, 30, "Anatomía de un fichero  web.container", size=20,
              color=C["ink"], weight="bold"))

# ---------- FICHERO ----------
FX, FY, FW = 40, 60, 500
b.append(rect(FX, FY, FW, 450, fill="#ffffff", stroke=C["ink"], sw=2, rx=10))
b.append(rect(FX, FY, FW, 34, fill=C["ink"], stroke="none", rx=10))
b.append(rect(FX, FY + 20, FW, 14, fill=C["ink"], stroke="none", rx=0))
b.append(txt(FX + 16, FY + 23, "~/.config/containers/systemd/web.container", size=12,
              color="#ffffff", family=MONO, anchor="start"))

SECTIONS = [
    ("[Unit]", C["blue"], C["blue_l"], [
        ("Description=Mi aplicación web", C["ink"], 12),
    ]),
    ("[Container]", C["teal"], C["teal_l"], [
        ("Image=docker.io/library/nginx:alpine", C["ink"], 12),
        ("ContainerName=web", C["ink"], 12),
        ("PublishPort=8080:80", C["ink"], 12),
        ("Volume=/srv/site:/usr/share/nginx/html:ro", C["ink"], 12),
        ("Environment=TZ=Europe/Madrid", C["ink"], 12),
    ]),
    ("[Service]", C["amber"], C["amber_l"], [
        ("Restart=always", C["ink"], 12),
        ("TimeoutStartSec=90", C["ink"], 12),
    ]),
    ("[Install]", C["purple"], C["purple_l"], [
        ("WantedBy=default.target", C["ink"], 12),
    ]),
]

y = FY + 48
for name, scolor, sfill, lines in SECTIONS:
    h = 30 + len(lines) * 19
    b.append(rect(FX + 14, y, FW - 28, h, fill=sfill, stroke=scolor, sw=1.2, rx=7))
    b.append(rect(FX + 14, y, 6, h, fill=scolor, stroke="none", rx=3))
    b.append(txt(FX + 32, y + 21, name, size=14, color=scolor, weight="bold",
                 family=MONO, anchor="start"))
    yy = y + 40
    for s, col, sz in lines:
        b.append(txt(FX + 34, yy, s, size=sz, color=col, family=MONO, anchor="start"))
        yy += 19
    y += h + 8

# ---------- ANOTACIONES ----------
AX = 600
ANNOT = [
    (C["blue"], "[Unit]",
     "Sección estándar de systemd.",
     "Metadatos, descripción y dependencias.\nEscribes esto como con cualquier\nservicio de systemd."),
    (C["teal"], "[Container]",
     "Sección propia de Podman.",
     "Aquí vive lo específico del contenedor:\nimagen, nombre, puertos, volúmenes,\nvariables de entorno, red, usuario…"),
    (C["amber"], "[Service]",
     "Lo que systemd hace con él.",
     "Política de reinicio, tiempos de espera\ny cómo debe comportarse el servicio\nsi el contenedor muere."),
    (C["purple"], "[Install]",
     "Cuándo se arranca.",
     "WantedBy=default.target significa que\nse activa con tu sesión de usuario,\nigual que el resto de servicios."),
]

y = 78
for scolor, name, title, desc in ANNOT:
    b.append(path(f"M {AX - 20} {y + 18} L {AX} {y + 18}", stroke=scolor, sw=2,
                  marker="arrow-dark"))
    b.append(rect(AX, y, 440, 108, fill="#ffffff", stroke=scolor, sw=1.5, rx=10))
    b.append(rect(AX, y, 440, 26, fill=scolor, stroke="none", rx=10))
    b.append(rect(AX, y + 14, 440, 12, fill=scolor, stroke="none", rx=0))
    b.append(txt(AX + 14, y + 19, name, size=13, color="#ffffff", weight="bold",
                 family=MONO, anchor="start"))
    b.append(txt(AX + 14, y + 46, title, size=13, color=scolor, weight="bold",
                 anchor="start"))
    yy = y + 66
    for l in desc.split("\n"):
        b.append(txt(AX + 14, yy, l, size=11, color=C["muted"], anchor="start"))
        yy += 15
    y += 120

# Nota inferior
b.append(rect(40, 560, 1000, 0.1, fill="none", stroke="none"))
b.append(txt(540, 578, "El nombre del fichero determina el nombre del servicio:  "
              "web.container  →  web.service", size=13, color=C["muted"], style="italic"))

out = svg(W, H, "".join(b), "Anatomía de un fichero Quadlet .container")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "quadlet-anatomia.svg"), out)
print("OK quadlet-anatomia.svg")
