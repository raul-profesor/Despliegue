# Generadores de diagramas

Esta carpeta contiene el código que genera los diagramas SVG/PNG de los apuntes de Podman
(`docs/Tema6/podman/`).

Los diagramas **no** se han hecho con una herramienta de diseño: son **SVG generados por
código Python**, lo que permite regenerarlos de forma determinista cuando cambie el
contenido de los apuntes.

## Requisitos

* Python 3
* `rsvg-convert` (para convertir SVG → PNG)

```sh
# Debian / Ubuntu
sudo apt install librsvg2-bin

# Fedora
sudo dnf install librsvg2-tools
```

## Regenerar todo

```sh
cd docs/img/podman/_gen

# 1. Generar los SVG
for f in d*.py; do python3 "$f"; done

# 2. Convertir a PNG (1600 px de ancho, alta resolución)
cd ..
for f in *.svg; do rsvg-convert -w 1600 -p 96 "$f" -o "${f%.svg}.png"; done
```

## Ficheros

| Script | Diagrama generado |
|--|--|
| `d01_arquitectura.py` | `docker-vs-podman-arquitectura` — Docker vs Podman |
| `d02_vm_vs_contenedor.py` | `contenedor-vs-vm` — VM vs contenedor |
| `d03_rootless.py` | `rootless-uid-mapping` — Mapeo de UIDs en modo rootless |
| `d04_capas.py` | `imagen-capas` — Capas de una imagen y creación del contenedor |
| `d05_run.py` | `podman-run-flujo` — Qué ocurre al ejecutar `podman run` |
| `d06_redes.py` | `redes-topologia` — Topología de redes y DNS por nombre |
| `d07_volumenes.py` | `volumenes-tipos` — Bind mount vs named volume vs tmpfs |
| `d08_quadlet_flujo.py` | `quadlet-flujo` — Cómo funciona un Quadlet |
| `d09_quadlet_anatomia.py` | `quadlet-anatomia` — Anatomía de un `.container` |
| `d10_tabla.py` | `podman-vs-docker-tabla` — Tabla comparativa |

## `common.py`

Módulo auxiliar con la paleta de colores, las funciones de dibujo (`rect`, `txt`, `line`,
`path`, `badge`, `label`...) y el envoltorio SVG.

```python
from common import C, txt, rect, line, path, badge, label, num_badge, svg, write_svg
```

## Nota

Los PNG son los que se usan en los apuntes (compatibilidad con MkDocs Material).
Los SVG se conservan como fuente vectorial: son más nítidos si se necesitan para
imprimir o para escalar.
