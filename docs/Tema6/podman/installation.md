# Instalación

En este capítulo vas a instalar Podman en tu sistema y a dejar el **modo rootless** correctamente configurado, que es la parte que más problemas da si no la entiendes.

## ¿Dónde instalo Podman?

Podman está disponible en la mayoría de distribuciones Linux. La instalación es trivial porque, a diferencia de Docker, **no hay que añadir repositorios externos ni instalar un daemon**.

**Linux primero.** Podman funciona **nativamente** en Linux. En macOS y Windows, la instalación incluye una máquina virtual ligera (una "Podman Machine") que hace el trabajo del kernel Linux.

Si usas macOS o Windows, puedes instalarlo también; en el capítulo de [comandos básicos](./basic-commands.md) veremos cómo inicializar esa máquina virtual.

## Instalación por distribución

### Fedora

Fedora es la distribución donde Podman está más actualizado y donde se desarrolla buena parte del proyecto.

```sh
sudo dnf install -y podman
```

### Ubuntu y Debian

Podman está en el repositorio `universe` de Ubuntu (desde la 20.10) y en el repositorio principal de Debian (desde la 11).

```sh
sudo apt update
sudo apt install -y podman
```

!!! warning "Cuidado con la versión en Ubuntu"
    Las versiones que trae Ubuntu LTS suelen ir **un par de versiones por detrás** de las de Fedora:

    | Distribución | Versión típica de Podman |
    |--|--|
    | Ubuntu 24.04 LTS | 4.9 |
    | Ubuntu 26.04 LTS | 5.7 |
    | Debian 12 | 4.x |
    | Fedora 42+ | 5.8+ / 6.x |

    Todo lo que verás en estos apuntes funciona desde la **4.4** en adelante. Los Quadlets, por ejemplo, se_queue en 4.4.

    Si tu versión es anterior a la 4.4, actualiza el sistema o busca una versión más nueva en la [documentación oficial](https://podman.io/docs/installation).

### Arch Linux

```sh
sudo pacman -S podman
```

### macOS y Windows

Descarga el instalador desde [podman.io/get-started](https://podman.io/get-started/installation) y ejecútalo. Luego inicializa la máquina virtual (lo vemos más adelante):

```sh
podman machine init
podman machine start
```

En Windows, el instalador incluye también Podman Desktop, que es una interfaz gráfica.

## Verificar la instalación

Una vez instalado, comprueba que todo está en su sitio:

```sh
podman --version
```

```console
podman version 5.7.0
```

Ahora la prueba de fuego: ejecutar un contenedor de ejemplo.

```sh
podman run --rm docker.io/library/hello-world
```

```console
Trying to pull docker.io/library/hello-world:latest...
Getting image source signatures:
Copying blob sha256:53ea1e57cd1cc2b0f9bee18e02567e2e0822b2256c6d72e3d2327f2016b1e69d...
Copying blob sha256:dd1e9e9d9d9b6a9e1e8d2b1c0f8e9d...
Writing manifest to image archive
Storing signatures
################################################################################
# This image is designed for use with the Podman CLI.
# ...
################################################################################

Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

He usado `docker.io/library/hello-world` en lugar de solo `hello-world`. Te explico el porqué en el capítulo de [Imágenes](./images.md), pero te adelanto que es la forma más **segura** de escribirlo: así no hay ninguna ambigüedad sobre de dónde sale la imagen.

Si prefieres la forma corta, funciona igual, pero necesitarás configurar `registries.conf` para que Podman sepa dónde buscar.

## Comprobar el estado: `podman info`

Este comando te da **toda la configuración** de tu Podman en un solo lugar. Es tu "`ifconfig` de los contenedores" y la primera herramienta cuando algo va mal.

```mermaid
flowchart LR
    subgraph Rootful["Modo rootful (no recomendado)"]
        R1["$ podman run ..."] --> R2["proceso root<br/>UID 0 real en el host"]
        R2 --> R3["Puede tocar<br/>TODO el sistema"]
    end

    subgraph Rootless["Modo rootless (el que queremos)"]
        L1["$ podman run ..."] --> L2["proceso de TU usuario<br/>UID 1000 en el host"]
        L2 --> L3["Solo ve lo que<br/>tú ves"]
    end

    Rootless -.->|"por eso"| L4["<b>sin sudo</b><br/>sin grupo docker<br/>almacén en tu home"]

    classDef bad fill:#fff5f5,stroke:#c53030,stroke-width:2px,color:#742a2a
    classDef good fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d
    classDef res fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a

    class R1,R2,R3 bad
    class L1,L2,L3 good
    class L4 res
```

Para ver el estado completo:

```sh
podman info
```

```console
host:
  arch: amd64
  cgroupManager: systemd
  cgroupVersion: 2
  ...
  security:
    apparmorEnabled: false
    rootless: true          <-- ¡esto es lo importante!
    seccompEnabled: true
    selinuxEnabled: false
store:
  graphDriverName: overlay
  graphRoot: /home/raul/.local/share/containers/storage
  ...
```

No hace falta leer 200 líneas. Con `--format` puedes pedir exactamente lo que te interesa:

```sh
podman info --format '{{.Host.Security.Rootless}} {{.Store.GraphRoot}} {{.Host.NetworkBackend}}'
```

```console
true /home/raul/.local/share/containers/storage netavark
```

Estos son los tres valores que hay que comprobar:

* **`rootless: true`** → Perfecto. Estás en modo rootless.
* **`graphRoot` dentro de tu home** → Tus datos están en tu usuario, no en el sistema.
* **`netavark`** → El backend de red moderno (el sustituto de CNI).

!!! danger "Si `rootless` sale `false`"
    Significa que estás ejecutando Podman como `root` (probablemente con `sudo`). En ese caso, los contenedores que crees serán de `root` y después no podrás gestionarlos sin `sudo` también.

    Solución: cierra la sesión de `sudo` y vuelve a ejecutar el comando **sin** `sudo`.

## El modo rootless en detalle

Esta sección es importante. Si algo no te funciona después de instalar, el problema **está aquí**.

### ¿Qué necesita el modo rootless?

Para poder crear contenedores sin ser `root`, el kernel debe permitir dos cosas.

**1. Crear espacios de nombres de usuario sin privilegios.**

Comprobamos si está habilitado:

```sh
sysctl kernel.unprivileged_userns_clone
```

En la mayoría de distribuciones modernas:

```console
kernel.unprivileged_userns_clone = 1
```

Si sale `0`, hay que habilitarlo. En Debian (no Ubuntu) esto es necesario a veces:

```sh
echo 'kernel.unprivileged_userns_clone=1' | sudo tee /etc/sysctl.d/99-userns.conf
sudo sysctl --system
```

**2. Tener un rango de UIDs "subordinados".**

Aquí está la clave, y es lo que más confunde. Piensa en lo que significa "rootless":

* El `root` del contenedor (UID 0) se mapea a **tu** UID en el host. Eso es 1 UID, y con 1 UID no vale: muchas imágenes tienen ficheros que pertenecen a *otros* usuarios dentro del contenedor (el usuario `nginx`, el usuario `mysql`...). Esos ficheros no se pueden ni leer ni escribir.
* Por eso el kernel permite **reservar un rango de UIDs** para cada usuario del sistema, para que los "root" de sus contenedores puedan tener un equipo de usuarios propios.

Ese rango se guarda en dos ficheros del sistema:

* **`/etc/subuid`** → rangos de UIDs subordinados
* **`/etc/subgid`** → rangos de GIDs subordinados

Para ver los rangos que tiene tu usuario:

```sh
grep "^$USER:" /etc/subuid /etc/subgid
```

```console
/etc/subuid:raul:100000:65536
/etc/subgid:raul:100000:65536
```

Esto significa: "el usuario `raul` puede usar los UIDs del 100000 al 165535 para sus contenedores". Es **una línea por usuario**, y los rangos **no pueden solaparse** entre usuarios.

!!! tip "Por qué 65536"
    Es el tamaño por defecto que el kernel permite (`/proc/sys/kernel/subuid`). Es más que suficiente para cualquier imagen que vayas a usar.

### Si tu usuario NO tiene rango asignado

Es más común de lo que parece, especialmente en cuentas de directorio corporativo (LDAP, SSSD, FreeIPA) o en cuentas creadas a mano.

Para asignar un rango a tu usuario:

```sh
sudo usermod --add-subuids 100000-165535 --add-subgids 100000-165535 $USER
```

**Cierra la sesión y vuelve a entrar** (o reinicia). Los rangos se leen al iniciar sesión, así que no se aplican en caliente.

Después, haz que Podman relea su configuración:

```sh
podman system migrate
```

!!! warning "Cuidado con los rangos que ya existen"
    Antes de asignar, comprueba que no hay solapamientos:

    ```sh
    cat /etc/subuid /etc/subgid
    ```

    Si otro usuario ya tiene el rango `100000-165535`, usa otro distinto (por ejemplo `200000-265535`). **Un solapamiento permite que un usuario acceda a ficheros de otro contenedor que no le corresponden**, lo que es un problema grave de seguridad.

### El error típico

Si te falta el rango, verás algo así:

```console
ERRO[0000] cannot find UID/GID for user raul: ...
ERRO[0000] insufficient subuid ranges for user "raul"
```

La solución es la de arriba: `usermod` + cerrar sesión + `podman system migrate`.

!!! tip "Caso especial: `newuidmap` no encontrado"
    Para usar rangos subordinados, Podman necesita dos utilidades que vienen en el paquete `uidmap`:

    ```sh
    sudo apt install -y uidmap         # Ubuntu / Debian
    sudo dnf install -y shadow-utils   # Fedora
    ```

    Si ves este error:

    ```console
    Error: command required for rootless mode with multiple IDs: exec: "newuidmap": executable file not found in $PATH
    ```

    ...es que ese paquete no está instalado.

## Verificación completa del entorno

Vamos a hacer una comprobación de extremo a extremo para asegurarnos de que **todo** está bien.

```sh
# 1. Versión
podman --version

# 2. Modo rootless
podman info --format 'rootless={{.Host.Security.Rootless}}'

# 3. Rango de UIDs
grep -c "^$USER:" /etc/subuid

# 4. Contenedor efímero
podman run --rm alpine:latest echo "Todo funciona"

# 5. Identidad dentro del contenedor
podman run --rm alpine:latest id
```

La orden 5 es la más reveladora:

```console
uid=0(root) gid=0(root) groups=0(root)
```

Dentro del contenedor eres `root` (UID 0)... pero en el host **eres tú**. Eso es el modo rootless funcionando.

## Configuración permanente: tu shell

Hay un ajuste que vas a necesitar sí o sí: **registrar el socket de Podman** para que otras herramientas (Docker Compose, IDEs, Testcontainers) puedan hablar con él.

```sh
echo 'export DOCKER_HOST=unix://${XDG_RUNTIME_DIR}/podman/podman.sock' >> ~/.bashrc
```

Recarga la configuración:

```sh
source ~/.bashrc
```

Lo veremos con detalle en el capítulo de [Compose](./compose.md).

Si vienes de Docker, puedes añadir también un alias en tu `~/.bashrc`:

```sh
alias docker=podman
```

## ¿Necesito desinstalar Docker?

**No.** Docker y Podman conviven sin problema:

* Binarios en sitios distintos (`/usr/bin/docker` y `/usr/bin/podman`).
* Almacenes de datos distintos (`/var/lib/docker` y `~/.local/share/containers`).
* El socket de Docker (`/var/run/docker.sock`) y el de Podman son distintos.

!!! warning "Una excepción: el grupo `docker`"
    Si estás en el grupo `docker`, tienes acceso root sobre el daemon de Docker. Sigue siendo una mala idea por seguridad, pero **no afecta a Podman**: Podman no necesita ese grupo en absoluto.

    Si quieres, puedes quitarte del grupo para ganar seguridad:

    ```sh
    sudo gpasswd -d $USER docker
    ```

## Problemas frecuentes de instalación

!!! tip "Antes de nada: `podman system migrate`"
    Ante cualquier problema raro de Podman, **lo primero** que deberías intentar es:

    ```sh
    podman system migrate
    ```

    Recalcula y reorganiza el almacén local. Es inofensivo y arregla muchos problemas, especialmente tras actualizar de versión.

Aquí tienes el árbol de diagnóstico. **Empieza siempre por arriba** y baja hasta el síntoma que tienes:

```mermaid
flowchart TD
    Start(["Algo no funciona"]) --> Q1{"¿Qué comando<br/>has ejecutado?"}

    Q1 -->|"podman run"| Q2{"¿Qué error?"}
    Q1 -->|"podman info"| Q3{"¿rootless = true?"}
    Q1 -->|"podman compose"| Q4{"¿El servicio<br/>arranca?"}

    Q2 -->|"short-name did not resolve"| F1["Usa el nombre completo<br/><code>docker.io/library/nginx</code><br/>o configura registries.conf"]
    Q2 -->|"cannot find UID/GID"| F2["Añade el rango:<br/><code>usermod --add-subuids</code><br/>+ reinicia sesión + migrate"]
    Q2 -->|"newuidmap not found"| F3["Instala <code>uidmap</code><br/>(o shadow-utils)"]
    Q2 -->|"permission denied"| F4["Añade <code>:Z</code> al volumen<br/>(SELinux en Fedora)"]
    Q2 -->|"port is already allocated"| F5["Otro contenedor usa ese puerto<br/>: <code>podman ps</code> y para el otro"]

    Q3 -->|"false"| F6["Estás usando sudo<br/>sal del root y repite"]
    Q3 -->|"true"| F7["Modo rootless correcto"]

    Q4 -->|"no such file or directory"| F8["Falta el proveedor:<br/><code>pipx install podman-compose</code>"]
    Q4 -->|"failed to connect to the docker API"| F9["Activa el socket:<br/><code>systemctl --user enable --now podman.socket</code><br/>y exporta DOCKER_HOST"]
    Q4 -->|"container exited"| F10["Mira los logs:<br/><code>podman compose logs</code>"]

    classDef bad fill:#fff5f5,stroke:#c53030,stroke-width:2px,color:#742a2a
    classDef good fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d
    classDef q fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365

    class Start bad
    class Q1,Q2,Q3,Q4 q
    class F1,F2,F3,F4,F5,F7,F8,F9,F10 good
```

### "short-name did not resolve to an alias"

```console
Error: short-name "nginx" did not resolve to an alias and no unqualified-search registries are defined
```

Podman no sabe de dónde descargar la imagen `nginx` sin más datos. Hay dos soluciones.

**Opción A (la recomendada): usa siempre el nombre completo.**

```sh
podman run docker.io/library/nginx:latest
```

**Opción B: configura los registros donde buscar.**

```sh
sudo mkdir -p /etc/containers
sudo tee /etc/containers/registries.conf > /dev/null <<'EOF'
unqualified-search-registries = ["docker.io"]
EOF
```

A partir de ese momento, `podman pull nginx` funciona.

!!! tip "Por qué Docker no tenía este problema"
    Docker trae un valor fijo de `docker.io` en su configuración. Podman es más estricto a propósito: **obligarte a saber de dónde viene cada imagen** es una medida de seguridad que evita que alguien te cuele una imagen con el mismo nombre pero de otro registro.

### "permission denied" al crear redes

```console
Error: error initializing network: ... permission denied
```

Suele indicar un problema de permisos en `/run/user/<tu-uid>`. Comprueba:

```sh
ls -ld /run/user/$(id -u)
```

Ese directorio debe existir y ser de tu usuario. Si no, es que tu sesión de `systemd` de usuario no está bien. Cierra la sesión y vuelve a entrar.

### "cannot clone: Operation not permitted" al usar `--privileged`

Los contenedores rootless no pueden ser `--privileged` en el sentido de Docker: no pueden cargar módulos del kernel ni acceder a dispositivos físicos.

Para casos equivalentes, existen las **capacidades** (`--cap-add`), que son mucho menos peligrosas:

```sh
podman run --rm --cap-add=NET_ADMIN alpine:latest ip link
```

### Puertos por debajo del 1024

Un usuario normal no puede "escuchar" en puertos por debajo de 1024 (son reservados para `root`). Es la política estándar de Linux.

Hay dos formas de publicar el puerto 80 sin ser root.

**Opción 1:** usa un puerto alto en el host.

```sh
podman run -d -p 8080:80 nginx
```

**Opción 2:** permite a los usuarios sin privilegios usar puertos bajos.

```sh
sudo sysctl net.ipv4.ip_unprivileged_port_start=80
```

Para que sea permanente:

```sh
echo 'net.ipv4.ip_unprivileged_port_start=80' | sudo tee /etc/sysctl.d/99-ports.conf
sudo sysctl --system
```

### Podman no arranca tras una actualización de versión mayor

Si actualizaste de Podman 4 a 5 (o similar), el almacén local puede tener un formato incompatible:

```sh
podman system migrate
```

## Checklist final

Antes de pasar al siguiente capítulo, verifica que tienes esto:

- [ ] `podman --version` responde sin errores.
- [ ] `podman info` muestra `rootless: true`.
- [ ] `grep "^$USER:" /etc/subuid /etc/subgid` devuelve líneas.
- [ ] `podman run --rm alpine:latest echo "ok"` funciona.
- [ ] Sabes que **nunca** debes poner `sudo` delante de `podman`.

!!! warning "El `sudo` es el enemigo"
    Conviene ser muy claro con esto, porque es el error más habitual:

    ```sh
    sudo podman run -d --name web nginx     # MAL
    podman run -d --name web nginx          # BIEN
    ```

    Con `sudo`, los contenedores que crees pertenecerán a `root`. Después, `podman ps` (sin `sudo`) no los mostrará y `podman rm` no podrá borrarlos. Acabarás con un montón de contenedores huérfanos que solo `sudo` puede gestionar.

    La regla es simple: **si un comando de Podman te pide `sudo`, algo está mal en tu configuración.**
