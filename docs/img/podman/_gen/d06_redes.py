"""Diagrama 6: Topología de redes y resolución DNS por nombre."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 1000, 480
b = []

# ---------- HOST ----------
b.append(rect(20, 20, 150, 90, fill=C["gray_l"], stroke=C["muted"], sw=1.5, rx=10))
b.append(txt(95, 50, "HOST", size=16, color=C["ink"], weight="bold"))
b.append(txt(95, 72, "tu equipo", size=12, color=C["muted"]))
b.append(txt(95, 94, "curl localhost:8080", size=10, color=C["purple"], family=MONO))

# ---------- RED ----------
b.append(rect(190, 20, 600, 470, fill="#fbfefe", stroke=C["teal"], sw=2, rx=14))
b.append(txt(490, 48, "red podman:  app-net   (bridge)", size=15, color=C["teal"],
              weight="bold"))
b.append(badge(760, 46, "DNS por nombre", C["teal"], size=11))

# Contenedores
def ctr(x, name, img, fill, stroke, tcol, ip, port):
    out = rect(x, 120, 170, 110, fill=fill, stroke=stroke, sw=1.8, rx=10)
    out += txt(x + 85, 150, name, size=18, color=tcol, weight="bold")
    out += txt(x + 85, 172, img, size=10, color=C["muted"], family=MONO)
    out += txt(x + 85, 194, ip, size=11, color=C["muted"], family=MONO)
    out += rect(x + 50, 204, 70, 18, fill="#ffffff", stroke=stroke, rx=4)
    out += txt(x + 85, 217, port, size=10, color=stroke)
    return out

b.append(ctr(220, "web", "nginx:alpine", C["blue_l"], C["blue"], C["blue"],
             "10.89.0.2", "puerto 80"))
b.append(ctr(410, "api", "python:3.12", C["purple_l"], C["purple"], C["purple"],
             "10.89.0.3", "puerto 5000"))
b.append(ctr(600, "db", "postgres:16", C["green_l"], C["green"], C["green"],
             "10.89.0.4", "puerto 5432"))

# Flechas de comunicación
b.append(path("M 390 175 L 410 175", stroke=C["teal"], sw=2.4, marker="arrow-teal"))
b.append(label(400, 158, "http://api:5000", size=10, bg="#fbfefe", color=C["teal"],
               weight="bold"))

b.append(path("M 580 175 L 600 175", stroke=C["teal"], sw=2.4, marker="arrow-teal"))
b.append(label(590, 158, "db:5432", size=10, bg="#fbfefe", color=C["teal"], weight="bold"))

# Puerto publicado
b.append(path("M 95 110 L 95 135 L 220 135", stroke=C["purple"], sw=2.4,
              marker="arrow-dark"))
b.append(label(160, 122, "puerto publicado  8080 → 80", size=10, bg="#ffffff",
               color=C["purple"], weight="bold"))

# Contenedor externo (aislado)
b.append(rect(810, 150, 170, 110, fill=C["red_l"], stroke=C["red"], sw=1.8, rx=10))
b.append(txt(895, 180, "otro contenedor", size=13, color=C["red"], weight="bold"))
b.append(txt(895, 202, "en otra red", size=11, color=C["muted"]))
b.append(txt(895, 224, "NO es visible", size=12, color=C["red"], weight="bold"))
b.append(line(810, 200, 790, 200, stroke=C["red"], sw=2, dash="6 5"))
b.append(path("M 802 192 L 792 200 L 802 208", stroke=C["red"], sw=2.4, fill="none"))

# Cómo se habla por nombre
b.append(rect(190, 280, 600, 92, fill=C["teal_l"], stroke=C["teal"], rx=10))
b.append(txt(490, 304, "Dentro de una red, cada contenedor tiene un NOMBRE", size=14,
              color=C["teal"], weight="bold"))
b.append(txt(490, 328, "web   ·   api   ·   db", size=15, color=C["ink"], family=MONO))
b.append(txt(490, 352, "Podman incluye un servidor DNS que resuelve esos nombres "
              "dentro de la red.", size=11, color=C["muted"]))

# Nota inferior
b.append(rect(190, 400, 600, 44, fill=C["purple_l"], stroke=C["purple"], rx=8))
b.append(txt(490, 427, "El puerto publicado es la ÚNICA puerta al exterior. "
              "Todo lo demás está aislado.", size=12, color=C["purple"], weight="bold"))

out = svg(W, H, "".join(b), "Topología de redes de Podman y resolución por nombre")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "redes-topologia.svg"), out)
print("OK redes-topologia.svg")
