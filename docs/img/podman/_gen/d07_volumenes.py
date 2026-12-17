"""Diagrama 7: Los tres tipos de almacenamiento de contenedores."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W, H = 1000, 620
b = []

def panel(x, title, accent, accent_l):
    out = rect(x, 20, 300, 570, fill="#ffffff", stroke=C["line"], sw=1.5, rx=14)
    out += rect(x, 20, 300, 46, fill=accent, stroke="none", rx=14)
    out += rect(x, 52, 300, 14, fill=accent, stroke="none", rx=0)
    out += txt(x + 150, 51, title, size=17, color="#ffffff", weight="bold")
    return out

def box(x, y, w, h, lines, fill, stroke):
    out = rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.5, rx=8)
    yy = y + 24
    for s, sz, col, wt in lines:
        out += txt(x + w / 2, yy, s, size=sz, color=col, weight=wt)
        yy += 19
    return out

# ================= BIND MOUNT =================
b.append(panel(20, "BIND MOUNT", C["amber"], C["amber_l"]))
b.append(txt(170, 90, "El dato vive en el HOST", size=13, color=C["ink"], weight="bold"))
b.append(box(40, 108, 260, 66, [
    ("/home/raul/mi-app", 13, C["ink"], "bold"),
    ("carpeta real del usuario", 11, C["muted"], "normal"),
], C["amber_l"], C["amber"]))
b.append(path(f"M 170 174 L 170 214", stroke=C["amber"], sw=2.2, marker="arrow-dark"))
b.append(label(170, 194, "-v /home/raul/mi-app:/app", size=11, bg="#ffffff",
               color=C["amber"], family=MONO, weight="bold"))
b.append(box(40, 214, 260, 76, [
    ("CONTAINER", 12, C["muted"], "bold"),
    ("/app", 14, C["ink"], "bold"),
    ("apunta a la misma carpeta", 11, C["muted"], "normal"),
], C["gray_l"], C["line"]))
b.append(rect(40, 330, 260, 96, fill=C["amber_l"], stroke=C["amber"], rx=8))
b.append(txt(170, 352, "Úsalo cuando…", size=13, color=C["amber"], weight="bold"))
b.append(txt(170, 374, "• estás desarrollando", size=12, color=C["ink"]))
b.append(txt(170, 394, "• quieres editar el código", size=12, color=C["ink"]))
b.append(txt(170, 414, "• montas un fichero de config", size=12, color=C["ink"]))
b.append(rect(40, 446, 260, 92, fill=C["red_l"], stroke=C["red"], rx=8))
b.append(txt(170, 468, "OJO", size=13, color=C["red"], weight="bold"))
b.append(txt(170, 490, "Tus ficheros quedan", size=12, color=C["ink"]))
b.append(txt(170, 508, "accesibles desde el host", size=12, color=C["ink"]))
b.append(txt(170, 526, "y con los permisos del host", size=11, color=C["muted"]))
b.append(txt(170, 576, "Lo ves y lo tocas desde el host", size=12, color=C["muted"],
              style="italic"))

# ================= NAMED VOLUME =================
b.append(panel(350, "NAMED VOLUME", C["teal"], C["teal_l"]))
b.append(txt(500, 90, "El dato lo gestiona PODMAN", size=13, color=C["ink"], weight="bold"))
b.append(box(370, 108, 260, 66, [
    ("~/.local/share/containers", 12, C["ink"], "bold"),
    ("almacén local de Podman", 11, C["muted"], "normal"),
], C["teal_l"], C["teal"]))
b.append(path(f"M 500 174 L 500 214", stroke=C["teal"], sw=2.2, marker="arrow-teal"))
b.append(label(500, 194, "-v mi-datos:/var/lib/datos", size=11, bg="#ffffff",
               color=C["teal"], family=MONO, weight="bold"))
b.append(box(370, 214, 260, 76, [
    ("CONTAINER", 12, C["muted"], "bold"),
    ("/var/lib/datos", 14, C["ink"], "bold"),
    ("volumen gestionado", 11, C["muted"], "normal"),
], C["gray_l"], C["line"]))
b.append(rect(370, 330, 260, 96, fill=C["teal_l"], stroke=C["teal"], rx=8))
b.append(txt(500, 352, "Úsalo cuando…", size=13, color=C["teal"], weight="bold"))
b.append(txt(500, 374, "• guardas datos de una BBDD", size=12, color=C["ink"]))
b.append(txt(500, 394, "• el contenedor se recrea a menudo", size=12, color=C["ink"]))
b.append(txt(500, 414, "• quieres aislar los datos", size=12, color=C["ink"]))
b.append(rect(370, 446, 260, 92, fill=C["green_l"], stroke=C["green"], rx=8))
b.append(txt(500, 468, "VENTAJA", size=13, color=C["green"], weight="bold"))
b.append(txt(500, 490, "Sobrevive a que borres", size=12, color=C["ink"]))
b.append(txt(500, 508, "el contenedor", size=12, color=C["ink"]))
b.append(txt(500, 526, "y se gestiona con comandos", size=11, color=C["muted"]))
b.append(txt(500, 576, "No lo ves desde el host fácilmente", size=12, color=C["muted"],
              style="italic"))

# ================= TMPFS =================
b.append(panel(680, "TMPFS", C["purple"], C["purple_l"]))
b.append(txt(830, 90, "El dato vive en la RAM", size=13, color=C["ink"], weight="bold"))
b.append(box(700, 108, 260, 66, [
    ("MEMORIA RAM", 14, C["purple"], "bold"),
    ("se pierde al apagar", 11, C["muted"], "normal"),
], C["purple_l"], C["purple"]))
b.append(path(f"M 830 174 L 830 214", stroke=C["purple"], sw=2.2, marker="arrow-dark"))
b.append(label(830, 194, "--tmpfs /tmp:rw,size=64m", size=11, bg="#ffffff",
               color=C["purple"], family=MONO, weight="bold"))
b.append(box(700, 214, 260, 76, [
    ("CONTAINER", 12, C["muted"], "bold"),
    ("/tmp", 14, C["ink"], "bold"),
    ("en memoria, volátil", 11, C["muted"], "normal"),
], C["gray_l"], C["line"]))
b.append(rect(700, 330, 260, 96, fill=C["purple_l"], stroke=C["purple"], rx=8))
b.append(txt(830, 352, "Úsalo cuando…", size=13, color=C["purple"], weight="bold"))
b.append(txt(830, 374, "• necesita mucha velocidad", size=12, color=C["ink"]))
b.append(txt(830, 394, "• son ficheros temporales", size=12, color=C["ink"]))
b.append(txt(830, 414, "• no quieres tocar el disco", size=12, color=C["ink"]))
b.append(rect(700, 446, 260, 92, fill=C["red_l"], stroke=C["red"], rx=8))
b.append(txt(830, 468, "PELIGRO", size=13, color=C["red"], weight="bold"))
b.append(txt(830, 490, "TODO se pierde al", size=12, color=C["ink"]))
b.append(txt(830, 508, "parar el contenedor", size=12, color=C["ink"]))
b.append(txt(830, 526, "nunca pongas aquí una BBDD", size=11, color=C["red"], weight="bold"))
b.append(txt(830, 576, "Rápido, pero volátil", size=12, color=C["muted"], style="italic"))

# Nota inferior
b.append(txt(500, 606, "Regla práctica:  código → bind mount   ·   datos → named volume   "
              "·   caché → tmpfs", size=13, color=C["muted"], style="italic"))

out = svg(W, H, "".join(b), "Tipos de almacenamiento en contenedores")
write_svg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "volumenes-tipos.svg"), out)
print("OK volumenes-tipos.svg")
