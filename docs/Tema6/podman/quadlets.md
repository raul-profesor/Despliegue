# Quadlets

Aquí empieza la parte **avanzada**. Los Quadlets son la forma más elegante y "correcta" de desplegar contenedores en un servidor Linux, y son **exclusivos de Podman**.

**El problema que resuelven**

Has desplegado tu aplicación con `podman compose up -d`. Funciona. Pero:

* ¿Qué pasa cuando **reinicias el servidor**? Los contenedores no arrancan solos.
* ¿Quién vigila que la aplicación siga viva? Nadie.
* ¿Cómo ves los logs de un contenedor de forma cómoda? `podman logs`, y ya.
* ¿Cómo integras tu contenedor con el resto de servicios del sistema (`nginx`, `postgresql`, tu cron...)? Con scripts hacks.

Los **Quadlets** resuelven **todo** eso de golpe, porque convierten tus contenedores en **servicios de `systemd`** de primera clase.

## `systemd`: el resumen que necesitas

Si no conoces `systemd`, no te preocupes: este es todo lo que necesitas saber.

`systemd` es el **gestor de servicios** de Linux. Es el programa que arranca cuando enciendes el ordenador y se encarga de:

* Arrancar servicios (los programas que trabajan en segundo plano: servidores web, bases de datos...).
* Reiniciarlos si se caen.
* Pararlos de forma ordenada al apagar.
* Recoger todos sus logs en un único sitio (el *journal*).
* Gestionar las **dependencias**: "el servicio B necesita que A esté listo".

### Unidades

Cada servicio de `systemd` se describe en un fichero llamado **unidad** (*unit*), que normalmente acaba en `.service`:

```ini
[Unit]
Description=Mi servidor web

[Service]
ExecStart=/usr/bin/mi-programa --puerto 8080
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

!!! info "El nombre de la unidad ES el nombre del fichero"
    Si el fichero se llama `mi-servicio.service`, el servicio se llama `mi-servicio`.

### Los comandos que usarás

!!! example "El día a día con `systemd`"
    ```sh
    systemctl status nginx        # ver el estado
    systemctl start nginx          # arrancar
    systemctl stop nginx           # parar
    systemctl restart nginx        # reiniciar
    systemctl enable nginx         # arrancar automáticamente al encender
    systemctl disable nginx        # no arrancar automáticamente
    systemctl daemon-reload        # releer los ficheros de configuración
    journalctl -u nginx -f         # ver los logs en vivo
    ```

!!! warning "La diferencia entre `enable` y `start`"
    * `start` → **ahora**.
    * `enable` → **de aquí en adelante**, en cada arranque.

Necesitas las dos: `systemctl enable --now nginx` hace las dos cosas.

**Servicios de usuario vs. del sistema**

Hay dos "niveles":

* **Servicios del sistema** → los que gestiona root. Ficheros en `/etc/systemd/system/`. Se controlan con `systemctl`.
* **Servicios de usuario** → los que gestiona un usuario normal. Ficheros en `~/.config/systemd/user/`. Se controlan con `systemctl --user`.

Los Quadlets de Podman usan **servicios de usuario**, porque Podman funciona sin root. Verás el `--user` en todos los comandos.

## ¿Qué es un Quadlet?

Un Quadlet es un **fichero de configuración** que describe un contenedor, escrito con **la sintaxis de `systemd`**, en una sección extra llamada `[Container]`.

El nombre viene de que hay varios tipos de ficheros, cada uno con una extensión:

| Extensión | Qué define | Servicio generado |
|--|--|--|
| `.container` | Un contenedor | `nombre.service` |
| `.volume` | Un volumen con nombre | `nombre-volume.service` |
| `.network` | Una red | `nombre-network.service` |
| `.pod` | Un pod | `nombre-pod.service` |
| `.build` | Una imagen a construir | `nombre-build.service` |
| `.image` | Una imagen a descargar | `nombre-image.service` |
| `.kube` | Recursos de Kubernetes | `nombre.service` |

!!! info "El nombre `Quadlet` viene de "quad" = cuatro"
    Hay cuatro tipos principales: **con**tainer, **vo**lume, **net**work y **po**d. Los demás se añadieron después.

Y así se relacionan entre sí, con un ejemplo real de una aplicación:

```mermaid
flowchart TD
    subgraph Quadlets["~/.config/containers/systemd/"]
        NET[("<b>app-net.network</b><br/>define la red")]
        VOL[("<b>db-data.volume</b><br/>define el volumen")]
        CONT["<b>db.container</b><br/>el contenedor"]
        API["<b>api.container</b><br/>el contenedor"]
    end

    NET -->|"<b>Network=</b><br/>app-net.network"| CONT
    NET -->|"<b>Network=</b><br/>app-net.network"| API
    VOL -->|"<b>Volume=</b><br/>db-data.volume"| CONT
    CONT -->|"<b>Requires=</b><br/>db.service"| API

    CONT --> C1["<b>db.service</b><br/>postgres"]
    API --> C2["<b>api.service</b><br/>mi-api"]

    classDef net fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef vol fill:#f7fafc,stroke:#52606d,stroke-width:2px,color:#2d3748
    classDef cont fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef svc fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d

    class NET net
    class VOL vol
    class CONT,API cont
    class C1,C2 svc
```

**Las referencias llevan la extensión**

Fíjate en `app-net.network` y `db-data.volume`: al referenciar otro Quadlet, **se pone su extensión**. Es lo que le dice al generador "esto no es un nombre de red, es otro Quadlet que genera ese recurso".

Y gracias a eso, `systemd` sabe que debe **arrancar la red antes que el contenedor**.

![Cómo funciona un Quadlet](./../img/podman/quadlet-flujo.png)

### El flujo, paso a paso

1. Escribes `~/.config/containers/systemd/web.container`.
2. Ejecutas `systemctl --user daemon-reload`.
3. `systemd` ejecuta el **generador de Quadlets** (un binario que viene con Podman).
4. El generador crea una unidad de servicio real: `web.service`.
5. Ya puedes hacer `systemctl --user start web`.

!!! warning "El paso 2 es obligatorio"
    Si editas un `.container` y no haces `daemon-reload`, `systemctl` seguirá usando la versión antigua. Es el equivalente a "recargar la configuración".

Y en cada **arranque del equipo**, `systemd` ejecuta el generador automáticamente. Por eso no necesitas hacer nada tras un reinicio.

### La diferencia con `podman generate systemd`

!!! warning "Método obsoleto"
    Antes de los Quadlets, la forma de hacerlo era:

    ```sh
    podman generate systemd --name web --restart-policy=always nginx > web.service
    ```

Este método está **obsoleto** y la propia ayuda de Podman lo dice:

    ```console
    $ podman generate systemd --help
    ...
    This command is deprecated. It is recommended to use Quadlets for running
    containers and pods under systemd.
    ```

¿Por qué? Porque el fichero generado era **enorme**, contenía el **ID concreto** del contenedor (irrepetible) y era muy difícil de mantener. Un Quadlet es corto, legible, y se regenera desde cero en cada arranque.

## Dónde van los ficheros

**Crear la carpeta de Quadlets**

```sh
mkdir -p ~/.config/containers/systemd
```

Las rutas que Podman busca, en orden:

| Tipo | Ruta |
|--|--|
| Usuario (rootless) | `~/.config/containers/systemd/` |
| Usuario (admin) | `/etc/containers/systemd/users/` |
| Sistema (root) | `/etc/containers/systemd/` |
| Distribución | `/usr/share/containers/systemd/` |

!!! tip "Truco: `podman quadlet install`"
    No tienes que crear la carpeta ni copiar ficheros a mano:

    ```sh
    podman quadlet install mi-web.container
    ```
    Esto **copia** el fichero a `~/.config/containers/systemd/` y recarga `systemd` automáticamente. Es lo más cómodo.

Otros comandos útiles:

    ```sh
    podman quadlet list           # listar los Quadlets y su estado
    podman quadlet print mi-web.container   # ver el contenido
    podman quadlet rm mi-web.container      # borrar (y recargar)
    podman quadlet rm --force mi-web.container  # borrar aunque esté en marcha
    ```

## Tu primer Quadlet

Vamos a crear el equivalente en Quadlets de nuestro servidor Nginx.

Antes de escribir nada, mira el flujo completo que vas a montar. Cada paso del tutorial corresponde a un bloque de este diagrama:

```mermaid
flowchart TD
    A["Escribes<br/><b>web.container</b><br/>~/.config/containers/systemd/"] --> B["<code>systemctl --user daemon-reload</code>"]

 B --> C[" systemd ejecuta el<br/><b>Quadlet generator</b><br/>(viene con Podman)"]
    C --> D["Genera <b>web.service</b><br/>en /run/user/1000/systemd/generator/"]
    D --> E["<code>systemctl --user start web</code>"]
    E --> F["systemd ejecuta<br/><code>podman run</code><br/>con los parámetros del Quadlet"]
    F --> G(["Contenedor en marcha<br/><b>web.service</b> en el journal"])

    G -.->|"si el contenedor muere"| H["systemd lo reinicia<br/><b>Restart=on-failure</b>"]
    H --> F

    G -.->|"al apagar el equipo"| I["systemd lo para<br/>de forma ordenada"]

    BOOT(["Arranque del equipo"]) -.->|"el generador se ejecuta<br/>SOLO, sin daemon-reload"| C

    classDef you fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef gen fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef sys fill:#faf5ff,stroke:#6b46c1,stroke-width:2px,color:#44337a
    classDef run fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d

    class A,B,E you
    class C,D gen
    class F,H,I sys
    class G,BOOT run
```

**Lo más importante de este diagrama**

Fíjate en la flecha punteada de abajo: **al encender el equipo, el generador se ejecuta solo**. No hace falta que nadie lance un `daemon-reload` a mano.

Eso es lo que distingue a Quadlets del método antiguo (`podman generate systemd`), donde tenías que crear el `.service` a mano y acordarte de copiarlo a `/etc/systemd/system/`.

### Paso 1: el fichero

**Crear `web.container`**

```sh
nano ~/.config/containers/systemd/web.container
```

Contenido:

```ini
[Unit]
Description=Servidor web Nginx
After=network-online.target
Wants=network-online.target

[Container]
Image=docker.io/library/nginx:1.29-alpine
ContainerName=web
PublishPort=8080:80

[Service]
Restart=on-failure
TimeoutStartSec=90

[Install]
WantedBy=default.target
```

### Paso 2: recargar y arrancar

!!! example "Activar el servicio"
    ```sh
    systemctl --user daemon-reload
    systemctl --user start web
    ```

Salida:

    ```console
    Created symlink /home/raul/.config/systemd/user/default.target.wants/web.service
    → /home/raul/.config/systemd/user/web.service
    ```

!!! tip "Fíjate en el nombre"
    El fichero `web.container` ha creado el servicio `web.service`. El nombre del **fichero** (sin la extensión) es el nombre del **servicio**.

### Paso 3: comprobar

!!! example "Ver el estado"
    ```sh
    systemctl --user status web
    ```

    ```console
    ● web.service - Servidor web Nginx
    Loaded: loaded (/home/raul/.config/systemd/user/web.service; generated)
    Active: active (running) since Tue 2026-12-15 10:22:31 CET; 8s ago
    Main PID: 28451 (nginx)
    Tasks: 2 (limit: 15930)
    Memory: 14.2M
    CGroup: /user.slice/user-1000.slice/user@1000.service/app.slice/web.service
    ```

!!! tip "`Loaded: ... (generated)`"
    La palabra **generated** te dice que esta unidad la creó el generador de Quadlets. Si la editaras a mano, se sobrescribiría en el próximo `daemon-reload`.

**Ver los logs**

Ahora los logs van al **journal**, con todo el sistema:

```sh
journalctl --user -u web -f
```

```console
Dec 15 10:22:31 raul systemd[28451]: web.service: Deactivated successfully.
Dec 15 10:22:31 raul containerd-shim[28452]: Starting container ...
Dec 15 10:22:31 raul nginx[28454]: /docker-entrypoint.sh: Configuration complete, ready to start
Dec 15 10:22:31 raul nginx[28455]: 1#1: Using the "epoll" event method
```

¡Y además los del contenedor están **intercalados** con los del sistema! Eso es una ventaja enorme frente a `podman logs`.

### Paso 4: que arranque solo

```sh
systemctl --user enable web
```

O de golpe, cuando lo creas:

```sh
systemctl --user enable --now web
```

!!! danger "El problema del `logout`"
    Por defecto, cuando **cierras sesión**, `systemd` para todos tus servicios de usuario. Tu contenedor se para.

La solución es el **linger** (permanencia):

    ```sh
    sudo loginctl enable-linger $USER
    ```

Esto mantiene tu sesión de `systemd` viva aunque no haya nadie con la sesión iniciada.

Comprueba:

    ```sh
    loginctl show-user $USER -p Linger
    ```

    ```console
    Linger=yes
    ```

**Qué es `linger`**

Con `linger` activado, `systemd` **no** destruye tu gestor de servicios de usuario al cerrar sesión. Como tus contenedores son servicios de usuario, siguen funcionando.

En un **servidor**, donde nunca hay sesión iniciada, esto es **imprescindible**.

## La anatomía de un `.container`

![Anatomía de un fichero Quadlet .container](./../img/podman/quadlet-anatomia.png)

Vamos a desglosar cada sección.

### `[Unit]`: metadatos y dependencias

Esta sección es **standard de `systemd`**. Escribes exactamente lo que escribirías en cualquier servicio.

!!! example "Opciones útiles de `[Unit]`"
    ```ini
    [Unit]
    Description=Lo que se ve en systemctl status
    Documentation=https://mi-web.example.com
    After=network-online.target      # arrancar DESPUÉS de
    Wants=network-online.target      # y querer que exista
    Requires=otra-unidad.service    # y necesitar que funcione
    PartOf=grupo.service            # pararse junto con
    ```

**Las dependencias ordenan el arranque**

Sin `After=network-online.target`, tu contenedor puede arrancar **antes** de que haya red, y fallar.

Con `Requires=db.service`, tu contenedor **no** arranca si el de la base de datos no ha arrancado, y **se para** si aquel se para.

**Dependencias entre Quadlets**

```ini
# db.container
[Unit]
Description=Base de datos
After=network-online.target

[Container]
Image=docker.io/library/postgres:16-alpine
ContainerName=db
Volume=db-data.volume:/var/lib/postgresql/data
Environment=POSTGRES_PASSWORD=secreto

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

```ini
# api.container
[Unit]
Description=API
After=db.service
Requires=db.service

[Container]
Image=mi-api:1.0
ContainerName=api
Network=app-net.network
PublishPort=8080:8000

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

Ahora `systemctl --user start api` arranca primero la base de datos.

### `[Container]`: la configuración del contenedor

Esta es la sección **específica de Podman**. Aquí es donde vive todo lo específico del contenedor.

Antes de ver las opciones una a una, esta es la idea mental que te llevas:

```mermaid
flowchart LR
    subgraph File["web.container"]
        direction TB
        U["<b>[Unit]</b><br/><i>metadatos y dependencias</i>"]
        C["<b>[Container]</b><br/><i>TODO lo del contenedor</i>"]
        S["<b>[Service]</b><br/><i>cómo lo trata systemd</i>"]
        I["<b>[Install]</b><br/><i>cuándo se arranca</i>"]
    end

    U -->|"se copia tal cual"| GU["<b>web.service</b><br/>sección [Unit]"]
    C -->|"se traduce a flags"| GC["<code>podman run --name=... --publish...</code>"]
    S -->|"se copia tal cual"| GS["<b>web.service</b><br/>sección [Service]"]
    I -->|"se aplica al generar"| GI["<b>web.service</b><br/>sección [Install]"]

    GU --> Final["<b>Unidad de systemd<br/>generada</b>"]
    GC --> Final
    GS --> Final
    GI --> Final

    classDef std fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef pod fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef amber fill:#fffaf0,stroke:#b7791f,stroke-width:2px,color:#7b341e
    classDef purple fill:#faf5ff,stroke:#6b46c1,stroke-width:2px,color:#44337a
    classDef out fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d

    class U,GU std
    class C,GC pod
    class S,GS amber
    class I,GI purple
    class Final out
```

**La diferencia clave**

`[Unit]`, `[Service]` e `[Install]` son **secciones estándar de `systemd`**: si vienes de configurar servicios a mano, ya las conoces.

`[Container]` es la **única sección nueva**, y es la de Podman. Es la que se **traduce** a flags de `podman run`.

**Mira la traducción**

```ini
[Container]
Image=docker.io/library/nginx:1.29-alpine
ContainerName=web
PublishPort=8080:80
```

Se convierte en esto en la unidad generada:

```console
ExecStart=/usr/bin/podman run --name=web --replace --rm \
  --publish 8080:80 docker.io/library/nginx:1.29-alpine
```

**Todas las opciones de `[Container]`**

```ini
[Container]
# --- Identidad ---
Image=docker.io/library/nginx:1.29-alpine
ContainerName=web
PodmanArgs=--memory=256m

# --- Red ---
Network=app-net.network
PublishPort=8080:80
HostName=web
DNS=8.8.8.8

# --- Almacenamiento ---
Volume=/srv/site:/usr/share/nginx/html:ro
Volume=db-data.volume:/var/lib/postgresql/data
Tmpfs=/tmp:size=64m

# --- Entorno ---
Environment=TZ=Europe/Madrid
Environment=DEBUG=1
EnvironmentFile=/home/raul/.config/mi-app.env
Secret=mi-secreto.secret

# --- Ejecución ---
User=1000
WorkingDir=/app
Exec=nginx -g "daemon off;"
Entrypoint=/docker-entrypoint.sh

# --- Salud y límites ---
HealthCmd=wget -qO- http://localhost/ || exit 1
HealthInterval=30s
HealthTimeout=3s
HealthRetries=3
HealthStartPeriod=10s
Notify=healthy

# --- Otros ---
Label=com.example.descripcion=Servidor web
AutoUpdate=registry
ReadOnly=true
```

Vamos a ver los que más se usan:

#### `Image`

!!! example "La imagen"
    ```ini
    Image=docker.io/library/nginx:1.29-alpine
    ```

Usa siempre el **nombre completo**. Y recuerda: una etiqueta mutable (`latest`) puede cambiar bajo tus pies. Fija la versión.

!!! tip "Referencia a otros Quadlets"
    En vez de una imagen de un registro, puedes referenciar otro Quadlet:

    ```ini
    Image=mi-app.image
    ```

...que se define en `mi-app.image`:

        ```ini
        [Image]
        ImageName=docker.io/library/nginx:1.29-alpine
        ```

Y se puede actualizar con `podman pull` automáticamente.

#### `ContainerName`

**El nombre**

```ini
ContainerName=web
```

Sin esta opción, el nombre sería `systemd-web` (prefijo `systemd-` + nombre de la unidad). **Ponerlo siempre** es mucho más cómodo.

#### `Network`

!!! example "La red"
    ```ini
    Network=app-net.network
    ```

Fíjate en el **`.network`**: eso es una **referencia a otro Quadlet**, no un nombre suelto.

Puedes tener varias redes, separadas por comas:

    ```ini
    Network=front-net.network,back-net.network
    ```

!!! tip "Redes en `systemd`"
    Un Quadlet de red crea un servicio propio. Si declaras `Network=app-net.network`, `systemd` **arranca la red antes** que el contenedor.

#### `PublishPort`

!!! example "Los puertos"
    ```ini
    PublishPort=8080:80
    PublishPort=127.0.0.1:9000:9000
    PublishPort=443:443/tcp
    ```

Igual que en `podman run`. El orden es **host:contenedor**.

!!! warning "¡Cuidado con el orden inverso!"
    En los Quadlets es un error muy fácil de cometer, porque `8080:80` se lee "de 8080 a 80". Si te equivocas, el puerto publicado **no** funcionará y no te darás cuenta.

#### `Volume`

**Los volúmenes**

```ini
# Bind mount
Volume=/srv/site:/usr/share/nginx/html:ro

# Volumen gestionado (referencia a un Quadlet .volume)
Volume=db-data.volume:/var/lib/postgresql/data

# Con opciones SELinux
Volume=/srv/datos:/datos:Z
```

Igual que `podman run -v`.

#### `Environment` y `EnvironmentFile`

!!! example "Variables de entorno"
    ```ini
    [Container]
    Environment=TZ=Europe/Madrid
    Environment=DEBUG=1
    EnvironmentFile=/home/raul/.config/mi-app.env
    ```

El fichero `.env`:

    ```text
    DB_PASSWORD=una-contrasena-larga
    API_KEY=abc123
    ```

!!! tip "Por qué `EnvironmentFile` es mejor"
    Los secretos **no** están en el fichero `.container` (que es texto plano y suele ir a Git). Están en un fichero aparte, con permisos restringidos:

    ```sh
    chmod 600 ~/.config/mi-app.env
    ```

Y lo puedes montar como `EnvironmentFile` de systemd, que tiene su propia gestión de permisos.

#### `Secret`

**Secretos gestionados por systemd**

```ini
[Container]
Secret=db-password.secret
```

El fichero `db-password.secret`:

```ini
[Secret]
SecretName=db-password
Secret=una-contrasena-larga
```

systemd lo monta dentro del contenedor como un fichero en `/run/secrets/`, con permisos de solo lectura.

#### `AutoUpdate`

!!! example "Actualización automática"
    ```ini
    [Container]
    Image=docker.io/library/nginx:1.29-alpine
    AutoUpdate=registry
    ```

Con `AutoUpdate=registry`, un **timer de systemd** comprueba periódicamente si hay una imagen más nueva y **recrea el contenedor** si la hay.

Hay que activar ese timer:

    ```sh
    systemctl --user enable --now podman-auto-update.timer
    ```

!!! warning "Cuidado con las actualizaciones automáticas"
    Es cómodo, pero también peligroso: una actualización puede romper tu aplicación a las 3 de la mañana sin que nadie lo haya pedido.

En producción, lo normal es **tú** controlar cuándo se actualiza. Úsalo en un servidor de pruebas o con imágenes muy estables.

Los valores posibles:

| Valor | Significado |
|--|--|
| `registry` | Actualizar si el registro tiene una versión nueva |
| `local` | Actualizar solo si la imagen se ha cambiado localmente |

Ver los contenedores que se pueden actualizar:

    ```sh
    podman auto-update --dry-run
    ```

    ```console
    UNIT          CONTAINER    IMAGE                       POLICY    UPDATED
    web.service   web          docker.io/library/nginx     registry  pending
    ```

#### `HealthCmd` y `Notify`

!!! example "Healthchecks"
    ```ini
    [Container]
    HealthCmd=wget -qO- http://localhost/ || exit 1
    HealthInterval=30s
    HealthTimeout=3s
    HealthRetries=3
    HealthStartPeriod=10s
    Notify=healthy
    ```

Con `Notify=healthy`, el contenedor **notifica a `systemd`** cuando está sano. Esto permite que `systemd` sepa si el servicio está realmente listo, no solo si el proceso ha arrancado.

Es la base del `Type=notify` en la unidad generada.

#### `ReadOnly` y `Tmpfs`

!!! example "Endurecer el contenedor"
    ```ini
    [Container]
    ReadOnly=true
    Tmpfs=/tmp:size=64m
    Tmpfs=/var/cache/nginx:size=16m
    ```

Con `ReadOnly=true`, el sistema de ficheros del contenedor es de **solo lectura**: la aplicación no puede escribir en él (salvo en los `Tmpfs` que le indiques). Esto reduce mucho la superficie de ataque.

#### `PodmanArgs`

!!! example "El comodín"
    ```ini
    [Container]
    PodmanArgs=--memory=512m --cpus=1.5 --security-opt=no-new-privileges
    ```

Cualquier opción de `podman run` que no tenga clave propia se pasa por aquí.

!!! tip "Úsalo con cabeza"
    Es una válvula de escape, no la forma normal de configurar. Si la usas mucho, es señal de que te falta una clave específica.

### `[Service]`: cómo lo trata `systemd`

Esta sección también es **standard de `systemd`**.

!!! example "Opciones habituales"
    ```ini
    [Service]
    Restart=on-failure
    RestartSec=5
    TimeoutStartSec=90
    TimeoutStopSec=30
    ```

| Opción | Significado |
|--|--|
| `Restart=always` | Reiniciar siempre, aunque el proceso termine bien |
| `Restart=on-failure` | Reiniciar solo si terminó con error |
| `Restart=on-abnormal` | Reiniciar si murió por señal o timeout |
| `Restart=no` | No reiniciar (por defecto) |
| `RestartSec=5` | Espera 5 segundos antes de reiniciar |
| `TimeoutStartSec=90` | Tiempo máximo para arrancar (si se pasa, se considera fallido) |
| `TimeoutStopSec=30` | Tiempo máximo para parar limpiamente |

**`Restart=on-failure` vs `always`**

* `on-failure` → solo reinicia si el contenedor **falló**. Si lo paras tú, se queda parado. **Es lo que quieres normalmente.**
* `always` → reinicia incluso si el proceso terminó con éxito. Útil para contenedores que deben estar siempre en marcha.

!!! warning "`TimeoutStartSec` es importante"
    Las imágenes que arrancan slowly (bases de datos, WordPress...) necesitan tiempo. Si el tiempo se agota, `systemd` mata el contenedor y lo reinicia, y esto entra en un **bucle**:

    ```console
    systemd[1]: web.service: Start request timed out. Killing.
    systemd[1]: web.service: Failed with result 'timeout'.
    ```

Pon siempre un valor holgado: `TimeoutStartSec=90` o más.

### `[Install]`: cuándo se arranca

**La sección de instalación**

```ini
[Install]
WantedBy=default.target
```

| Valor | Significado |
|--|--|
| `default.target` | Se activa con tu sesión de usuario normal |
| `multi-user.target` | Se activa con el arranque del sistema (para servicios rootful) |

Para un Quadlet de usuario, `default.target` es lo correcto.

!!! warning "Lo que `systemctl enable` hace realmente"
    Los servicios de Podman son **transitorios**: se crean y se destruyen. Por eso `systemctl enable` sobre ellos no funciona como con un servicio normal.

En su lugar, el **generador** lee la sección `[Install]` y aplica los enlaces por ti. Es decir: **la sección `[Install]` de tu `.container` es la que hace el trabajo**, y `systemctl --user enable` no es necesario.

En la práctica, `systemctl --user enable web` funciona (crea el enlace), pero lo importante es tener `[Install] WantedBy=default.target` en el fichero.

## Los otros tipos de Quadlet

### `.volume`: volúmenes gestionados

!!! example "Definir un volumen"
    ```sh
    nano ~/.config/containers/systemd/db-data.volume
    ```

    ```ini
    [Unit]
    Description=Volumen de datos de la base de datos

    [Volume]
    VolumeName=db-data
    ```

Y usarlo desde un contenedor:

    ```ini
    [Container]
    Volume=db-data.volume:/var/lib/postgresql/data
    ```

**Por qué usar un Quadlet de volumen**

Porque el volumen se crea **antes** que el contenedor y se queda aunque lo borres. Y `systemd` sabe que el contenedor depende de él.

Con `podman run -v misdatos:/ruta`, el volumen se crea en el momento, y si lo borras mientras el contenedor corre, todo se rompe.

### `.network`: redes gestionadas

**Definir una red**

```sh
nano ~/.config/containers/systemd/app-net.network
```

```ini
[Unit]
Description=Red de la aplicación

[Network]
NetworkName=app-net
```

Y usarla:

```ini
[Container]
Network=app-net.network
```

### `.pod`: un grupo de contenedores

**Definir un pod**

```sh
nano ~/.config/containers/systemd/mi-app.pod
```

```ini
[Unit]
Description=Pod de la aplicación

[Pod]
PodName=mi-app
PublishPort=8080:80

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

Los contenedores se meten dentro con `Pod=mi-app.pod`:

```ini
[Container]
Pod=mi-app.pod
Image=docker.io/library/nginx:alpine
ContainerName=web
```

### `.build`: construir una imagen al arrancar

!!! example "Construir una imagen"
    ```sh
    nano ~/.config/containers/systemd/mi-api.build
    ```

    ```ini
    [Unit]
    Description=Construir la imagen de la API

    [Build]
    ImageName=mi-api:1.0
    ContextDir=/home/raul/labs/mi-api
    Containerfile=Containerfile
    ```

Y referenciarla desde un contenedor:

    ```ini
    [Container]
    Image=mi-api.build
    ```

!!! warning "Esto reconstruye en cada arranque"
    Con `Image=mi-api.build`, `systemd` **construye la imagen cada vez que arranca el equipo**. Es lo que quieres en desarrollo, pero no en producción (ahí se compila en la pipeline de CI/CD y se publica en un registro).

### `.kube`: desplegar desde Kubernetes

**Un `.kube`**

```sh
nano ~/.config/containers/systemd/mi-app.kube
```

```ini
[Unit]
Description=Aplicación desde un YAML de Kubernetes

[Kube]
KubeYaml=/home/raul/labs/mi-app/k8s.yaml
```

Y un contenedor de ejemplo:

```sh
podman kube play ~/labs/mi-app/k8s.yaml
```

!!! tip "Podman y Kubernetes"
    Podman puede ejecutar **localmente** un YAML de Kubernetes:

    ```sh
    podman kube play k8s.yaml
    ```
    Y al revés, puede **generar** un YAML de Kubernetes desde contenedores que ya tienes en marcha:

    ```sh
    podman kube generate --service mi-contenedor > k8s.yaml
    ```

Esto es genial para el día a día de un alumno de DAW: practicas Kubernetes en tu portátil sin instalar un clúster.

## Ejemplo completo: una aplicación con Compose y Quadlets

Vamos a convertir nuestra aplicación de WordPress + MariaDB en Quadlets.

### Ficheros

`~/.config/containers/systemd/app-net.network`:

```ini
[Unit]
Description=Red de la aplicación

[Network]
NetworkName=app-net
```

`~/.config/containers/systemd/db-data.volume`:

```ini
[Unit]
Description=Datos de MariaDB

[Volume]
VolumeName=db-data
```

`~/.config/containers/systemd/wp-data.volume`:

```ini
[Unit]
Description=Datos de WordPress

[Volume]
VolumeName=wp-data
```

`~/.config/containers/systemd/db.container`:

```ini
[Unit]
Description=Base de datos MariaDB
After=network-online.target
Wants=network-online.target
Requires=app-net.network
After=app-net.network

[Container]
Image=docker.io/library/mariadb:11
ContainerName=db
Network=app-net.network
Volume=db-data.volume:/var/lib/mysql
Environment=MARIADB_ROOT_PASSWORD=secreto
Environment=MARIADB_DATABASE=wordpress
Environment=MARIADB_USER=wordpress
Environment=MARIADB_PASSWORD=secreto
HealthCmd=healthcheck.sh --connect --innodb_initialized
HealthInterval=10s
HealthTimeout=5s
HealthRetries=5
HealthStartPeriod=30s
Notify=healthy

[Service]
Restart=on-failure
TimeoutStartSec=120

[Install]
WantedBy=default.target
```

`~/.config/containers/systemd/web.container`:

```ini
[Unit]
Description=WordPress
After=network-online.target
Wants=network-online.target
Requires=app-net.network
After=app-net.network
After=db.service
Requires=db.service

[Container]
Image=docker.io/library/wordpress:6-apache
ContainerName=web
Network=app-net.network
Volume=wp-data.volume:/var/www/html
PublishPort=8080:80
Environment=WORDPRESS_DB_HOST=db
Environment=WORDPRESS_DB_NAME=wordpress
Environment=WORDPRESS_DB_USER=wordpress
Environment=WORDPRESS_DB_PASSWORD=secreto

[Service]
Restart=on-failure
TimeoutStartSec=120

[Install]
WantedBy=default.target
```

### Arrancar todo

**Un solo comando para todo**

```sh
systemctl --user daemon-reload
systemctl --user start web
```

¿Por qué `web` basta? Porque `web` **requiere** `db` y `app-net`, así que `systemd` arrastra las dependencias.

Comprueba:

```sh
systemctl --user status web db
```

```console
● web.service - WordPress
     Active: active (running)
● db.service - Base de datos MariaDB
     Active: active (running)
```

Y ya tienes WordPress en [http://localhost:8080](http://localhost:8080).

**Parar todo**

```sh
systemctl --user stop web db
```

!!! tip "Parar en orden inverso"
    `systemd` respeta las dependencias al parar: para `web` antes que `db`. No tienes que preocuparte.

## Inspecting the generated unit

!!! example "Ver la unidad que ha generado Podman"
    ```sh
    systemctl --user cat web
    ```

    ```console
    # /home/raul/.config/systemd/user/web.service
    # Automatically generated by Podman Quadlet
    [Unit]
    Description=Servidor web Nginx
    After=network-online.target
    Wants=network-online.target
    Requires=podman.socket

    [Service]
    Environment=PODMAN_SYSTEMD_UNIT=%n
    KillMode=mixed
    Delegate=yes
    Type=notify
    NotifyAccess=all
    ExecStart=/usr/bin/podman run --name=web --cidfile=%t/%N.cid --replace --rm \
    --cgroups=split --sdnotify=conmon -d --publish 8080:80 \
    docker.io/library/nginx:1.29-alpine
    ExecStop=/usr/bin/podman rm -v -f -i --cidfile=%t/%N.cid
    ```

!!! danger "No edites este fichero"
    Está **generado**. Cualquier cambio que hagas se pierde en el siguiente `daemon-reload`.

Para cambiar el comportamiento, edita el `.container` y recarga.
**Ver la unidad sin generarla**

Para ver qué **haría** el generador, sin tocar nada:

    ```sh
    podman quadlet print web.container
    ```

Y para una simulación completa:

    ```sh
    quadlet --dryrun
    ```

(El binario `quadlet` viene con Podman y es lo que usa el generador.)

## Diagnóstico

**Ver qué ha generado el generador**

```sh
systemctl --user daemon-reload
podman quadlet list
```

```console
NAME           STATE    GENERATED FILENAME
web.container  loaded   /run/user/1000/systemd/generator.late/web.service
```

**Los logs del propio systemd**

Si el servicio no arranca, mira primero lo que dice `systemd` (no el contenedor):

```sh
journalctl --user -u web --no-pager -n 50
```

Los errores típicos:

| Error | Causa |
|--|--|
| `Failed to generate unit` | Error de sintaxis en el `.container`. Mira el mensaje exacto. |
| `Unknown key name in section` | Has inventado una clave que no existe. |
| `Failed to start service: Unit not found` | No has hecho `daemon-reload`. |
| `permission denied` | El volumen necesita `:Z` (SELinux). |
| `Start request timed out` | `TimeoutStartSec` demasiado corto. |
| `exit-code: 125` | El contenedor no ha podido arrancar (mira `podman logs`). |

**Validar antes de arrancar**

Puedes simular la generación sin aplicarla:

```sh
quadlet --dryrun
```

Esto te dice si hay errores de sintaxis **antes** de recargar `systemd`.

## Resumen

| Quiero... | Dónde |
|--|--|
| Definir un contenedor | `~/.config/containers/systemd/nombre.container` |
| Definir un volumen | `nombre.volume` |
| Definir una red | `nombre.network` |
| Definir un pod | `nombre.pod` |
| Definir una imagen a construir | `nombre.build` |
| Recargar la configuración | `systemctl --user daemon-reload` |
| Arrancar | `systemctl --user start nombre` |
| Parar | `systemctl --user stop nombre` |
| Estado | `systemctl --user status nombre` |
| Logs | `journalctl --user -u nombre -f` |
| Instalar un Quadlet | `podman quadlet install fichero.container` |
| Listar Quadlets | `podman quadlet list` |
| Ver el contenido | `podman quadlet print nombre.container` |
| Que sobreviva al logout | `sudo loginctl enable-linger $USER` |
| Autoactualizar | `AutoUpdate=registry` + `podman-auto-update.timer` |

!!! next "Siguiente capítulo"
    Ya tienes todos los conceptos. En la **[Práctica guiada](./practice.md)** ponemos todo junto: un proyecto completo de principio a fin, paso a paso, y luego una batería de retos para que lo hagas tú solo y compruebes lo que has aprendido.
