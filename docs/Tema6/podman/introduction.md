# Introducción

Bienvenido. Este capítulo explica **qué es Podman**, qué problema resuelve y qué vocabulario necesitas para moverte con soltura. No hace falta que sepas nada de contenedores: empezaremos desde cero.

## ¿Por qué existen los contenedores?

### El problema clásico: "en mi máquina funciona"

Es lo más frustrante del desarrollo de software. Te pasa (o te ha pasado) así:

> *Ana* desarrolla una aplicación web en su portátil. Funciona perfecto. Se lo entrega a su compañero Luis para que lo pruebe. Luis tiene una versión distinta de PHP, otra de MySQL y le falta una extensión. La aplicación no arranca. Ana dice: *"Pero a mí me funciona!"*

El problema de Ana y Luis no es su código. Es que **cada máquina tiene su propio entorno**, con versiones distintas de cada librería, cada lenguaje y cada configuración.

### La solución clásica: las máquinas virtuales

Una **máquina virtual (VM)** es como un ordenador completo dentro de tu ordenador. El software de virtualización (VirtualBox, VMware, KVM...) reserva una parte de tu CPU y tu RAM para crear un "ordenador" que tiene su propio sistema operativo completo.

Es una solución muy buena y muy usada. Pero tiene un coste alto:
!!! tip "La regla del 90 %"
    El 90 % de tus comandos de Docker funcionan **exactamente igual** en Podman:

| Docker | Podman | ¿Funciona igual? |
|--|--|--|
* Cada VM necesita **su propio kernel** completo.
* Cada VM consume **gigabytes** de RAM.
* Arrancar una VM tarda **minutos**.
* Crear diez entornos de prueba = mucho disco y mucho tiempo.

### La solución ligera: los contenedores

Un **contenedor** es una forma de ejecutar un proceso aislado que **comparte el kernel del sistema anfitrión**.

![Contenedores frente a máquinas virtuales](../../img/podman/contenedor-vs-vm.png)

La diferencia clave:

| | Máquina virtual | Contenedor |
|--|--|--|
| Qué emula | Todo un ordenador | Solo un proceso |
| Sistema operativo | Uno completo por VM | El kernel compartido del host |
| Tamaño | GB | MB |
| Arranque | Minutos | Milisegundos |
| Aislamiento | Muy fuerte (hardware) | Menor (software), pero suficiente |

!!! warning "El contenedor NO es una máquina virtual"
    Mucha gente se confunde aquí. Un contenedor **no** tiene su propio kernel: usa el del host, con los *namespaces* de Linux para ocultar todo lo que no necesita ver y con los *cgroups* para limitar los recursos que puede consumir.

    Por eso los contenedores solo funcionan de forma nativa en Linux. En macOS o Windows, el motor de contenedores tiene que ejecutar una pequeña máquina virtual Linux por debajo para proporcionar ese kernel.

## ¿Qué es Podman?

**Podman** es un motor de contenedores de código abierto, mantenido por el proyecto *containers* (Red Hat, IBM, y otros). Está escrito en Go y su objetivo es ofrecer las mismas capacidades que Docker, pero con una filosofía diferente.

![Arquitectura de Docker frente a Podman](../../img/podman/docker-vs-podman-arquitectura.png)

### Las dos diferencias que lo definen

**1. No hay demonio**

En Docker hay un proceso central, `dockerd`, que vive siempre en tu máquina esperando órdenes. Ese proceso se ejecuta como `root`, y por eso hay que tener cuidado: quien puede hablar con el daemon, tiene control de la máquina.

En Podman **no existe ese proceso**. Cuando escribes `podman run`, el propio programa hace el trabajo y termina. Cuando escribes `podman ps`, otro programa nuevo hace ese trabajo y termina. No queda nada esperando.

Esto tiene dos consecuencias enormes:

* **Puedes ejecutar Podman como un usuario normal**, sin `sudo` y sin permisos especiales.
* **No hay un punto único de fallo ni de ataque.**

**2. Funciona en modo rootless (sin privilegios) por defecto**

Cuando ejecutas un contenedor con Docker, el proceso dentro del contenedor es `root` en el host. Con Podman, el proceso se ejecuta con **tus propios permisos**.

![Mapeo de UIDs en modo rootless](../../img/podman/rootless-uid-mapping.png)

El diagrama explica la idea: dentro del contenedor el proceso principal es `root` (UID 0), pero en el host ese `root` **eres tú**, con tu UID real (por ejemplo, 1000). El resto de UIDs del contenedor se mapean a un rango de UIDs "subordinados" reservados para ti.

**Un espacio de nombres de usuario (user namespace)**

Linux permite que un proceso vea un conjunto de UIDs completamente diferente al del resto del sistema. Podman usa esta característica para crear el "root" del contenedor sin necesidad de ser root en el host.

Por eso los contenedores rootless se consideran razonablemente seguros: un proceso dentro del contenedor no puede acceder a nada del host que tu propio usuario no pueda acceder.

### ¿Y qué ventaja me da a mí?

Veámoslo con casos reales de un alumno de DAW:

* **En clase**, el profesor dice "instalad esto y ejecutad este comando". Con Podman no necesitas ser root, así que no dependes de permisos de administrador del aula.
* **En tu portátil**, puedes tener 5 versiones de Python o de Node en 5 contenedores distintos, sin ensuciar el sistema.
* **En el servidor**, si un contenedor se rompe, con Docker tendrías que reiniciar el daemon y se caerían todos los demás. Con Podman, solo se cae ese contenedor.
* **Con `systemd`**, cada contenedor puede ser un servicio de verdad: se arranca al encender el ordenador, se reinicia solo si se muere, y sus logs están en el journal. Eso es lo que veremos en el capítulo de [Quadlets](./quadlets.md).

**Docker y Podman son compatibles**

Esto es importante y a menudo se malinterpreta:

* Usan **el mismo formato de imagen** (OCI). Una imagen descargada con Docker funciona con Podman.
* Usan **los mismos comandos**. `docker run` se convierte en `podman run` y funciona sin más.
* Incluso puedes usar `docker` como alias de `podman` en tu shell.

Lo que cambia es el **modelo de ejecución**, no el resultado.

## El vocabulario que necesitas

Antes de escribir un solo comando, conviene que estas palabras te resulten familiares.

### Imagen (*image*)

Una plantilla de **solo lectura** que contiene todo lo necesario para ejecutar una aplicación: el sistema base, las librerías, el intérprete del lenguaje y tu código.

Piensa en una imagen como en un **disco duro virtual ya preparado**: no tiene nada encendido, pero contiene todo.

```console
$ podman images
REPOSITORY         TAG         IMAGE ID       CREATED         SIZE
docker.io/library/nginx   latest      9f6d1d0a5f2c   3 weeks ago     187 MB
```

Una imagen **no se ejecuta**. Se usa para crear contenedores.

### Contenedor (*container*)

Una **instancia en ejecución** de una imagen. Es un proceso (o varios) aislado del resto del sistema, con su propio sistema de ficheros, su propia red y sus propios límites de recursos.

Si la imagen es el disco y el contenedor es el ordenador encendido, la analogía te servirá durante todo el curso.

![Flujo de ejecución de podman run](../../img/podman/podman-run-flujo.png)

Este diagrama es **clave**: te muestra exactamente qué pasa cuando escribes `podman run`. Repásalo las veces que haga falta.

### Registro (*registry*)

El sitio donde se almacenan las imágenes para que cualquiera pueda descargarlas. El principal es **Docker Hub** (`docker.io`), pero existen otros públicos y privados.

Cuando haces `podman pull nginx`, estás diciendo: *"ve a Docker Hub, búscame la imagen `nginx` y descárgala a mi almacén local"*.

### Volumen (*volume*)

Un sitio **fuera del ciclo de vida del contenedor** donde se guardan los datos. Si borras el contenedor, el volumen sigue ahí.

Piensa: el contenedor es el proceso, el volumen es el disco duro. Puedes tirar el proceso y volver a instalarlo sin perder los datos.

![Tipos de almacenamiento en contenedores](../../img/podman/volumenes-tipos.png)

### Red (*network*)

Un espacio virtual y aislado donde viven los contenedores y se hablan entre ellos **por nombre**.

### Pod (*pod*)

Un grupo de contenedores que comparten red y espacio de nombres. Es la forma que tiene Podman de parecerse a Kubernetes.

### Quadlet

Un fichero de configuración que le dice a `systemd` cómo ejecutar un contenedor. Es la forma "nativa" de desplegar contenedores en un servidor Linux sin Docker.

Lo veremos en detalle en [Quadlets](./quadlets.md).

## ¿Cómo se ejecuta un contenedor por dentro?

Esta parte la puedes saltar si te da igual, pero es la que explica por qué los contenedores son tan ligeros.

Linux ofrece dos mecanismos que Podman usa:

**Namespaces (espacios de nombres).** Aíslan lo que un proceso puede ver:

| Namespace | Aísla |
|--|--|
| `pid` | Los procesos (el contenedor solo ve los suyos) |
| `net` | La red (el contenedor tiene sus propias interfaces) |
| `mnt` | Los puntos de montaje (el contenedor tiene su propio sistema de ficheros) |
| `ipc` | La memoria compartida |
| `uts` | El nombre del host y el dominio |
| `user` | Los usuarios y grupos (esto es lo que hace posible el modo rootless) |

**Cgroups (grupos de control).** Limitan los recursos que puede consumir un proceso: CPU, memoria, número de procesos, E/S de disco.

**Demostración: el aislamiento de procesos**

Arranca un contenedor que se quede vivo:

```sh
podman run -d --nameforever alpine:latest sleep 3600
```

Y en otra terminal, mira los procesos del host:

```sh
podman top forever
```

Verás que el contenedor tiene **dos** procesos: el `sleep` y el `conmon` que lo supervisa. Ahora mira todos los procesos del sistema:

```sh
ps aux | grep sleep
```

Y ahora desde dentro del contenedor:

```sh
podman exec forever ps aux
```

Dentro solo aparece su propio `sleep`. **No puede ver ni matar los procesos del host.** Eso es el namespace `pid` haciendo su trabajo.

!!! note "Un contenedor, en el fondo, es un proceso normal"
    Puedes comprobarlo en cualquier momento:

    ```sh
    podman run -d --name prueba alpine:latest sleep 3600
    ps -ef | grep "sleep 3600"
    ```

Verás el proceso con el UID de tu usuario, en la lista normal de procesos del sistema. No hay nada mágico: es un proceso con namespaces.

## Docker o Podman: ¿cuál elijo?

![Tabla comparativa de Podman y Docker](../../img/podman/podman-vs-docker-tabla.png)

Respuesta corta: **usa Docker si ya lo conoces y tu empresa lo usa; usa Podman si empiezas de cero o quieres desplegar en un servidor Linux.**

En muchos casos puedes usar **los dos a la vez**, sin conflicto: son independientes, guardan sus datos en sitios distintos y no se molestan.

!!! tip "El alias mágico"
    Si vienes de Docker y quieres hacer la transición sin dolor, crea un alias en tu `~/.bashrc`:

    ```sh
    alias docker=podman
    ```

A partir de ese momento, todo lo que sabías de Docker sigue funcionando, pero por debajo hay Podman: sin demonio, sin `sudo` y con soporte nativo de `systemd`.

Ten en cuenta que hay unas pocas diferencias menores (`docker system df` no existe igual, `docker-compose` funciona a través del socket, etc.) que veremos en su momento.

## Lo que aprenderás en esta sección

Con lo que hemos visto ya puedes entender el *qué*. A partir de aquí será todo *cómo*:

1. **[Instalación](./installation.md)** — Poner Podman en tu sistema y dejarlo como rootless.
2. **[Comandos básicos](./basic-commands.md)** — El día a día: crear, ver, parar, borrar.
3. **[Imágenes y Containerfiles](./images.md)** — Construir tus propias imágenes.
4. **[Almacenamiento y redes](./storage-networks.md)** — Datos persistentes y comunicación entre contenedores.
5. **[Compose](./compose.md)** — Aplicaciones multi-contenedor con un fichero.
6. **[Quadlets](./quadlets.md)** — Contenedores como servicios de `systemd`.
7. **[Práctica guiada](./practice.md)** — Todo junto, de principio a fin.

!!! question "Para pensar"
    Si Podman no tiene demonio y funciona con tus permisos, ¿qué crees que pasaría si quisieras que **otro usuario** de tu equipo usara tus contenedores? ¿Y si quisieras que un contenedor se arrancara **solo** al encender el ordenador?

Las dos respuestas están en los capítulos de [Compose](./compose.md) y [Quadlets](./quadlets.md).
