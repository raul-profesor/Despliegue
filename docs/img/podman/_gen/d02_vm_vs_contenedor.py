"""Diagrama 2: Contenedor vs Máquina Virtual."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 1000, 620
b = []

def hardware(x, y, w):
    """Caja de hardware del host."""
    out = rect(x, y, w, 78, fill=C["gray_l"], stroke=C["muted"], sw=1.5, rx=8)
    out += txt(x + w / 2, y + 24, "HARDWARE FÍSICO", size=12, color=C["muted"], weight="bold")
    for i, lbl in enumerate(["CPU", "RAM", "DISCO"]):
        cx = x + 55 + i * ((w - 110) / 2)
        out += rect(cx - 42, y + 36, 84, 30, fill="#ffffff", stroke=C["line"], rx=6)
        out += txt(cx, y + 56, lbl, size=12, color=C["ink"], weight="bold")
    return out

def appbox(x, y, w, h, label_, sub, fill, stroke, tcol):
    out = rect(x, y, w, h, fill=fill, stroke=stroke, rx=8)
    out += txt(x + w / 2, y + h / 2 - 4, label_, size=14, color=tcol, weight="bold")
    if sub:
        out += txt(x + w / 2, y + h / 2 + 14, sub, size=11, color=C["muted"])
    return out

# ================= COLUMNA VM =================
b.append(rect(30, 60, 450, 530, fill="#ffffff", stroke=C["line"], sw=1.5, rx=14))
b.append(rect(30, 60, 450, 46, fill=C["amber"], stroke="none", rx=14))
b.append(rect(30, 92, 450, 14, fill=C["amber"], stroke="none", rx=0))
b.append(txt(255, 91, "MÁQUINA VIRTUAL", size=20, color="#ffffff", weight="bold"))

# Tres VMs apiladas
vm_x, vm_w = 60, 390
for i, (app, osname) in enumerate([("App A", "OS Guest 1"),
                                    ("App B", "OS Guest 2"),
                                    ("App C", "OS Guest 3")]):
    y = 122 + i * 78
    b.append(appbox(vm_x, y, vm_w, 34, app, None, C["blue_l"], C["blue"], C["blue"]))
    b.append(appbox(vm_x, y + 36, vm_w, 34, osname + "  (kernel completo)", None,
                    C["amber_l"], C["amber"], C["amber"]))
    if i < 2:
        b.append(line(vm_x + vm_w / 2, y + 70, vm_x + vm_w / 2, y + 76,
                      stroke=C["line"]))

b.append(hardware(vm_x, 360, vm_w))
b.append(line(vm_x + vm_w / 2, 348, vm_x + vm_w / 2, 358, stroke=C["muted"], marker="arrow-dark"))

b.append(rect(60, 460, 390, 56, fill=C["amber_l"], stroke=C["amber"], rx=8))
b.append(txt(255, 481, "Cada VM lleva SU propio sistema operativo", size=13,
              color=C["amber"], weight="bold"))
b.append(txt(255, 500, "GB de RAM por VM  ·  arranque lento  ·  mucho peso",
              size=11, color=C["muted"]))

b.append(txt(255, 548, " Aislamiento fuerte, pero caro", size=13,
              color=C["muted"], style="italic"))

# ================= COLUMNA CONTENEDOR =================
b.append(rect(520, 60, 450, 530, fill="#ffffff", stroke=C["line"], sw=1.5, rx=14))
b.append(rect(520, 60, 450, 46, fill=C["teal"], stroke="none", rx=14))
b.append(rect(520, 92, 450, 14, fill=C["teal"], stroke="none", rx=0))
b.append(txt(745, 91, "CONTENEDOR", size=20, color="#ffffff", weight="bold"))

c_x, c_w = 550, 390

# Tres apps lado a lado
for i, app in enumerate(["App A", "App B", "App C"]):
    x = c_x + i * 134
    b.append(appbox(x, 122, 124, 34, app, None, C["blue_l"], C["blue"], C["blue"]))

# Capa de motor
b.append(rect(c_x, 162, c_w, 40, fill=C["teal_l"], stroke=C["teal"], rx=8))
b.append(txt(745, 179, "Motor de contenedores (Podman / Docker)", size=14,
              color=C["teal"], weight="bold"))
b.append(txt(745, 194, "cgroups + namespaces", size=11, color=C["muted"]))
for i in range(3):
    x = c_x + i * 134 + 62
    b.append(line(x, 156, x, 160, stroke=C["teal"]))

# Kernel compartido
b.append(rect(c_x, 208, c_w, 44, fill=C["purple_l"], stroke=C["purple"], rx=8))
b.append(txt(745, 226, "KERNEL DEL HOST COMPARTIDO", size=14, color=C["purple"], weight="bold"))
b.append(txt(745, 242, "Linux: una sola copia para todos los contenedores", size=11,
              color=C["muted"]))

b.append(hardware(c_x, 268, c_w))
b.append(line(c_x + c_w / 2, 252, c_x + c_w / 2, 266, stroke=C["muted"], marker="arrow-dark"))

b.append(rect(550, 368, 390, 56, fill=C["teal_l"], stroke=C["teal"], rx=8))
b.append(txt(745, 389, "Los contenedores COMPARTEN el kernel", size=13,
              color=C["teal"], weight="bold"))
b.append(txt(745, 408, "MB de RAM por contenedor  ·  arranque instantáneo  ·  ligero",
              size=11, color=C["muted"]))

# Ventajas
b.append(rect(550, 440, 190, 92, fill=C["green_l"], stroke=C["green"], rx=8))
b.append(txt(645, 462, "CON", size=13, color=C["green"], weight="bold"))
b.append(txt(645, 482, "•Ligero y rápido", size=11, color=C["ink"]))
b.append(txt(645, 500, "•Mismo entorno siempre", size=11, color=C["ink"]))
b.append(txt(645, 518, "•Orquestable", size=11, color=C["ink"]))

b.append(rect(750, 440, 190, 92, fill=C["red_l"], stroke=C["red"], rx=8))
b.append(txt(845, 462, "CONTRA", size=13, color=C["red"], weight="bold"))
b.append(txt(845, 482, "•Comparte kernel", size=11, color=C["ink"]))
b.append(txt(845, 500, "•Menos aislamiento", size=11, color=C["ink"]))
b.append(txt(845, 518, "•Solo Linux", size=11, color=C["ink"]))

b.append(txt(745, 562, "Mismo lenguaje, coste muy distinto", size=13,
              color=C["muted"], style="italic"))

# Pie comparativo
b.append(rect(30, 600, 940, 0.1, fill="none", stroke="none"))
b.append(txt(500, 608, "Una VM emula hardware; un contenedor aísla procesos. Eso es todo.",
              size=13, color=C["muted"], style="italic"))

out = svg(W, H, "".join(b), "Comparación entre máquina virtual y contenedor")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "contenedor-vs-vm.svg"), out)
print("OK contenedor-vs-vm.svg")
