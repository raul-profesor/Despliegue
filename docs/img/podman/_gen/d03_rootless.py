"""Diagrama 3: Mapeo de UIDs en modo rootless."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 1000, 540
b = []

# Cabeceras
b.append(rect(40, 20, 400, 42, fill=C["muted"], stroke="none", rx=10))
b.append(txt(240, 48, "HOST  ·  el sistema real", size=15, color="#ffffff", weight="bold"))
b.append(rect(560, 20, 400, 42, fill=C["teal"], stroke="none", rx=10))
b.append(txt(760, 48, "CONTENEDOR  ·  espacio de nombres", size=15, color="#ffffff", weight="bold"))

# ---------- LADO HOST ----------
# Usuario
b.append(rect(120, 90, 240, 62, fill=C["blue_l"], stroke=C["blue"], rx=10))
b.append(txt(240, 116, "tu usuario  ·  UID 1000", size=15, color=C["blue"], weight="bold"))
b.append(txt(240, 136, "no necesitas ser root", size=11, color=C["muted"]))

# Rango subordinado
b.append(rect(60, 330, 360, 110, fill=C["gray_l"], stroke=C["line"], rx=10))
b.append(txt(240, 353, "RANGO DE UIDs SUBORDINADOS", size=13, color=C["ink"], weight="bold"))
b.append(txt(240, 372, "/etc/subuid  y  /etc/subgid", size=11, color=C["muted"]))
for i in range(9):
    x = 78 + i * 38
    b.append(rect(x, 386, 32, 38, fill="#ffffff", stroke=C["line"], rx=4))
    b.append(txt(x + 16, 410, str(100000 + i * 7000), size=8, color=C["muted"]))
b.append(txt(240, 436, "… hasta 165535  (65 536 IDs)", size=10, color=C["muted"]))

# Flechas de mapeo
b.append(path(f"M 240 152 L 240 328", stroke=C["blue"], sw=2.2, marker="arrow-blue"))
b.append(label(240, 240, "mapeo 1 : 1", size=11, bg="#ffffff", color=C["blue"], weight="bold"))

# ---------- LADO CONTENEDOR ----------
# Root del contenedor
b.append(rect(640, 90, 240, 62, fill=C["teal_l"], stroke=C["teal"], rx=10))
b.append(txt(760, 116, "root  ·  UID 0", size=15, color=C["teal"], weight="bold"))
b.append(txt(760, 136, "root DENTRO del contenedor", size=11, color=C["muted"]))

# UIDs del contenedor
b.append(rect(580, 330, 360, 110, fill=C["gray_l"], stroke=C["line"], rx=10))
b.append(txt(760, 353, "UIDs INTERNOS DEL CONTENEDOR", size=13, color=C["ink"], weight="bold"))
b.append(txt(760, 372, "los que usan tus procesos", size=11, color=C["muted"]))
for i in range(9):
    x = 598 + i * 38
    b.append(rect(x, 386, 32, 38, fill="#ffffff", stroke=C["line"], rx=4))
    b.append(txt(x + 16, 410, str(i), size=10, color=C["muted"]))
b.append(txt(760, 436, "… hasta 65535", size=10, color=C["muted"]))

b.append(path(f"M 760 152 L 760 328", stroke=C["teal"], sw=2.2, marker="arrow-teal"))
b.append(label(760, 240, "mapeo 1 : N", size=11, bg="#ffffff", color=C["teal"], weight="bold"))

# Flecha horizontal de equivalencia
b.append(path(f"M 360 121 L 636 121", stroke=C["muted"], sw=2, dash="8 6",
              marker="arrow-dark"))
b.append(label(498, 103, "son el MISMO usuario", size=12, bg="#ffffff",
               color=C["muted"], weight="bold"))

b.append(path(f"M 420 385 L 576 385", stroke=C["muted"], sw=2, dash="8 6",
              marker="arrow-dark"))
b.append(label(498, 368, "rango subordinado", size=11, bg="#ffffff", color=C["muted"]))

# ---------- Explicación inferior ----------
b.append(rect(40, 462, 920, 62, fill=C["green_l"], stroke=C["green"], rx=10))
b.append(txt(500, 486, "El root del contenedor es TU usuario en el host", size=16,
              color=C["green"], weight="bold"))
b.append(txt(500, 508, "Por eso nadie de fuera puede tocar el contenedor, y tú "
              "tampoco necesitas sudo para gestionarlo.", size=12, color=C["muted"]))

out = svg(W, H, "".join(b), "Mapeo de UIDs en modo rootless")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "rootless-uid-mapping.svg"), out)
print("OK rootless-uid-mapping.svg")
