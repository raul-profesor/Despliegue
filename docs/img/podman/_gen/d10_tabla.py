"""Diagrama 10: Tabla comparativa Podman vs Docker."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 960, 640
b = []

b.append(txt(480, 34, "Podman  vs  Docker", size=24, color=C["ink"], weight="bold"))

X0, X1, X2 = 40, 320, 640
COLW = 280
ROWH = 52
TOP = 68

# Cabeceras
b.append(rect(X0, TOP, COLW, 46, fill=C["ink"], stroke="none", rx=8))
b.append(txt(X0 + COLW / 2, TOP + 31, "Docker", size=18, color="#ffffff", weight="bold"))

b.append(rect(X1, TOP, COLW, 46, fill=C["teal"], stroke="none", rx=8))
b.append(txt(X1 + COLW / 2, TOP + 31, "Podman", size=18, color="#ffffff", weight="bold"))

b.append(rect(X2, TOP, COLW, 46, fill=C["muted"], stroke="none", rx=8))
b.append(txt(X2 + COLW / 2, TOP + 31, "Qué cambia para ti", size=15, color="#ffffff",
              weight="bold"))

ROWS = [
    ("Arquitectura", "Cliente-servidor", "Cliente-servicio",
     "No hay demonio central"),
    ("Privilegios", "El daemon es root", "Tú, con tus permisos",
     "No necesitas sudo nunca"),
    ("Instalación", "Un daemon que arranca", "Un binario y listo",
     "Instalar es instalar"),
    ("systemd", "Unidades a mano", "Quadlets nativos",
     "Los contenedores son servicios"),
    ("Kubernetes", "Herramientas extra", "kube play de serie",
     "Migrar es exportar un YAML"),
    ("Dockerfiles", "Dockerfile", "Containerfile",
     "Sintaxis idéntica"),
]

y = TOP + 46
for i, (row, d, p, chg) in enumerate(ROWS):
    fill = "#ffffff" if i % 2 == 0 else C["gray_l"]
    b.append(rect(X0, y, COLW, ROWH, fill=fill, stroke=C["line"], sw=1))
    b.append(rect(X1, y, COLW, ROWH, fill=C["teal_l"], stroke=C["line"], sw=1))
    b.append(rect(X2, y, COLW, ROWH, fill=fill, stroke=C["line"], sw=1))

    b.append(txt(X0 + 16, y + 32, row, size=13, color=C["ink"], weight="bold",
                 anchor="start"))
    b.append(txt(X1 + 16, y + 32, p, size=13, color=C["teal"], weight="bold",
                 anchor="start"))
    b.append(txt(X2 + 16, y + 32, chg, size=12, color=C["muted"], anchor="start"))
    y += ROWH

# Fila Docker (la de la izquierda, atenuada)
b.append(rect(X0, TOP + 46, COLW, len(ROWS) * ROWH, fill=C["blue"], stroke="none",
              op=0.05, rx=0))

# Banner final
b.append(rect(40, y + 22, 880, 78, fill=C["green_l"], stroke=C["green"], sw=1.5, rx=10))
b.append(txt(480, y + 50, "Las mismas imágenes. El mismo formato OCI. "
              "Los mismos comandos.", size=16, color=C["green"], weight="bold"))
b.append(txt(480, y + 76, "Si vienes de Docker, en Podman casi todo lo que sabes "
              "sigue siendo válido.", size=13, color=C["muted"]))

# Nota
b.append(txt(480, y + 124, "La diferencia está en el modelo de ejecución, "
              "no en el resultado.", size=13, color=C["muted"], style="italic"))

out = svg(W, H, "".join(b), "Tabla comparativa de Podman y Docker")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "podman-vs-docker-tabla.svg"), out)
print("OK podman-vs-docker-tabla.svg")
