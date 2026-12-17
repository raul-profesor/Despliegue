# Comandos básicos

Este capítulo es el **corazón** de Podman. Aquí vas a aprender el día a día: crear contenedores, verlos, entrar dentro, mirar sus logs, pararlos y borrarlos.

Si vienes de Docker, te darás cuenta de que todo es idéntico. Solo cambia `docker` por `podman`.

!!! tip "La regla del 90 %"
    El 90 % de tus comandos de Docker funcionan **exactamente igual** en Podman:

| Docker | Podman | ¿Funciona igual? |
|--|--|--|
| `docker run` | `podman run` | Sí |
| `docker ps` | `podman ps` | Sí |
| `docker images` | `podman images` | Sí |
| `docker exec` | `podman exec` | Sí |
| `docker logs` | `podman logs` | Sí |
| `docker stop` | `podman stop` | Sí |
| `docker rm` | `podman rm` | Sí |
| `docker build` | `podman build` | Sí |
| `docker compose` | `podman compose` | Casi (ver [Compose](./compose.md)) |
| `docker system prune` | `podman system prune` | Opciones distintas |

Los comandos que **no** tienen equivalente directo son los de la API de Docker (`docker login` → `podman login` sí existe, pero `docker swarm` no tiene sentido en Podman).

## `podman run`: crear y arrancar un contenedor

`run` es el comando más importante. En una sola orden hace **cuatro cosas**:

1. Busca la imagen (y la descarga si no está).
2. Crea un contenedor a partir de ella.
3. Configura el contenedor (puertos, volúmenes, variables...).
4. Arranca el proceso principal.

![Flujo de ejecución de podman run](./../img/podman/podman-run-flujo.png)

Y el mismo proceso, paso a paso:

```mermaid
flowchart TD
    A(["$ podman run -d --name web -p 8080:80 nginx"]) --> B{"¿La imagen<br/>existe localmente?"}

    B -->|"No"| C["Descargarla del registro<br/><i>docker.io/library/nginx</i>"]
    B -->|"Sí"| D["Crear el contenedor<br/><b>namespaces</b>: pid, net, mnt, ipc, uts, user"]
    C --> D

    D --> E["Configurarlo<br/>puertos · volúmenes · variables · red"]
    E --> F["Arrancar el proceso principal<br/><b>PID 1</b> dentro del contenedor"]
    F --> G["<b>conmon</b> lo supervisa<br/>y se ocupa de los logs"]
    G --> H(["Devuelve el ID del contenedor<br/><code>8f3a2b1c9d4e</code>"])

    classDef cmd fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef step fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef dec fill:#fffaf0,stroke:#b7791f,stroke-width:2px,color:#7b341e

    class A,H cmd
    class C,D,E,F,G step
    class B dec
```

Fíjate en que Podman **no crea nada** hasta tener la imagen. Si la descarga falla (sin red, nombre mal escrito), no queda ningún contenedor huérfano a medio crear.

### El ejemplo mínimo

Ejecutar un contenedor que hace un comando y termina:

```sh
podman run --rm docker.io/library/alpine:latest echo "Hola mundo"
```

```console
Trying to pull docker.io/library/alpine:latest...
...
Hola mundo
```

El flag `--rm` significa *remove*: cuando el contenedor termina, **se borra automáticamente**. Sin él, el contenedor se queda ahí parado esperando a que lo borres.

**Regla práctica:** pon siempre `--rm` a los contenedores que ejecutan un comando y terminan. A los contenedores "de servicio", que se quedan funcionando, ponles nombre.

### El ejemplo de servicio

Un servidor web se queda en ejecución, así que necesita nombre y no debe borrarse solo:

```sh
podman run -d --name web -p 8080:80 docker.io/library/nginx:alpine
```

```console
8f3a2b1c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f
```

Ese texto largo es el **ID del contenedor**. No necesitas memorizarlo: le has puesto nombre (`web`).

Ahora ábrelo en el navegador en [http://localhost:8080](http://localhost:8080) y verás la página de bienvenida de Nginx.

### Desglosando el comando

```sh
podman run -d --name web -p 8080:80 docker.io/library/nginx:alpine
```

| Parte | Significado |
|--|--|
| `podman run` | El comando |
| `-d` | **detach**: ejecuta en segundo plano y te devuelve el control |
| `--name web` | Le da nombre al contenedor (si no, genera uno aleatorio) |
| `-p 8080:80` | **publish**: puerto del host → puerto del contenedor |
| `docker.io/library/nginx:alpine` | La imagen: registro / repositorio / etiqueta |

!!! danger "El orden de los puertos en `-p` es crítico"
    `-p 8080:80` significa que el **8080** del host apunta al **80** del contenedor.

Si lo pones al revés (`-p 80:8080`), publicarás el 80 del host hacia el 8080 del contenedor, que es justo lo que no quieres. Y como los puertos por debajo de 1024 requieren privilegios, te dará un error de permisos.

Una regla que funciona: **el puerto del host primero, el del contenedor después**, porque el contenedor siempre habla por su puerto "natural" (80 para HTTP, 443 para HTTPS, 5432 para PostgreSQL...).

### Opciones más útiles de `run`

```sh
podman run -d \
  --name mi-app \
  -p 8080:80 \
  -e "MI_VAR=valor" \
  -v /home/raul/mis-datos:/datos \
  --restart=unless-stopped \
  docker.io/library/nginx:alpine
```

| Opción | Qué hace |
|--|--|
| `-d` | Segundo plano |
| `--name X` | Nombre del contenedor |
| `-p HOST:CONT` | Publica un puerto |
| `-e VAR=valor` | Variable de entorno |
| `-v HOST:CONT` | Monta un volumen |
| `--rm` | Borra el contenedor al terminar |
| `-it` | Terminal interactiva (para "entrar" en el contenedor) |
| `--restart=POLÍTICA` | Política de reinicio: `no`, `always`, `unless-stopped`, `on-failure` |
| `--network X` | Conecta a una red concreta |
| `--user UID` | Ejecuta como un usuario concreto |
| `--memory 512m` | Limita la memoria |
| `--cpus 1.5` | Limita la CPU |

Cada opción corta tiene su forma larga, y son **exactamente** la misma cosa:

| Corta | Larga |
|--|--|
| `-d` | `--detach` |
| `-p` | `--publish` |
| `-e` | `--env` |
| `-v` | `--volume` |
| `-it` | `--interactive` + `--tty` |
| `-h` | `--help` |

Y al revés: `--name` no tiene forma corta.

### Modo interactivo: `-it`

Para "entrar" en un contenedor necesitas una terminal interactiva:

```sh
podman run --rm -it docker.io/library/alpine:latest sh
```

```console
/ # whoami
root
/ # ls /
bin   dev  etc  home  lib  media  mnt  opt  proc  root  run  sbin  srv  sys  tmp  usr  var
/ # exit
```

Para salir, escribe `exit` o pulsa `Control+C`.

El `-i` (*interactive*) mantiene abierto el canal de entrada para que puedas escribir, y el `-t` (*tty*) asigna una terminal "falsa" para que el programa piense que tiene una consola. Sin `-t`, el shell no muestra un prompt y muchos programas se comportan de forma rara.

## `podman ps`: ver los contenedores

```sh
podman ps
```

```console
CONTAINER ID  IMAGE                            COMMAND             CREATED         STATUS         PORTS                     NAMES
8f3a2b1c9d4e  docker.io/library/nginx:alpine   "/docker-entrypo…"  2 minutes ago   Up 2 minutes   0.0.0.0:8080->80/tcp       web
```

| Columna | Qué significa |
|--|--|
| `CONTAINER ID` | Identificador corto (12 caracteres) |
| `IMAGE` | La imagen de la que salió |
| `COMMAND` | El proceso principal |
| `CREATED` | Cuándo se creó |
| `STATUS` | Su estado actual |
| `PORTS` | Los puertos publicados |
| `NAMES` | El nombre que le diste |

Para ver también los detenidos, que **siguen ahí** ocupando sitio hasta que los borres:

```sh
podman ps -a
```

Por defecto la tabla se parte en varias líneas si no hay sitio. Puedes pedir un formato concreto:

```sh
podman ps --format "{{.Names}}\t{{.Status}}\t{{.Ports}}"
```

```console
web     Up 2 minutes   0.0.0.0:8080->80/tcp
```

Otros formatos útiles: `{{.Image}}`, `{{.ID}}`, `{{.Command}}`, `{{.CreatedAt}}`.

## `podman logs`: ver la salida

Los contenedores escriben en dos sitios: **stdout** (lo que muestran por pantalla) y **stderr** (los mensajes de error).

```sh
podman logs web
```

```console
/docker-entrypoint.sh: Configuration complete, ready to start
2026/12/15 09:23:41 [notice] 1#1: Using the "epoll" event method
2026/12/15 09:23:41 [notice] 1#1: nginx/1.29.1
2026/12/15 09:23:41 [notice] 1#1: OS: Linux 6.8.0-45-generic
```

Con `-f` (*follow*) el comando se queda abierto y va mostrando lo nuevo según ocurre. Es lo que usarás para depurar. Para salir, `Control+C`.

Los logs de un contenedor que ya terminó también se conservan, y eso es muy útil:

```sh
podman run --name fallo docker.io/library/alpine:latest sh -c "echo 'Esperando...' ; sleep 2 ; echo '¡Error!' ; exit 1"
podman logs fallo
```

```console
Esperando...
¡Error!
```

Fíjate en que aunque el contenedor terminó con error, los logs se conservan.

## `podman exec`: entrar en un contenedor en marcha

`exec` ejecuta un comando **dentro** de un contenedor que ya está corriendo. Es la diferencia entre `run` (crea uno nuevo) y `exec` (usa uno existente).

```sh
podman exec -it web sh
```

```console
/ # ls /usr/share/nginx/html
50x.html  index.html
```

O un comando puntual, sin entrar:

```sh
podman exec web nginx -t
```

```console
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

Este es el comando que usarás el 90 % de las veces, para comprobar que el contenedor responde:

```sh
podman exec web wget -qO- http://localhost/
```

Si te devuelve el HTML de la página, el contenedor está funcionando.

!!! warning "No confundas `run` y `exec`"
    | | `podman run` | `podman exec` |

|--|--|--|
| Qué hace | Crea un contenedor **nuevo** | Usa un contenedor **existente** |
| Cuándo se usa | Para arrancar un servicio | Para inspeccionar o depurar |
| ¿Necesita que esté parado? | No | **Sí**, debe estar en marcha |
| Puerto y volúmenes | Se definen aquí | Los tiene ya |

Un error típico: `podman exec nginx wget ...` cuando el contenedor se llama `web`. El nombre no se deduce, hay que mirarlo con `podman ps`.

## `podman stop` y `podman start`

```sh
podman stop web
```

```console
web
```

Por defecto envía `SIGTERM` (terminación amable) y espera **10 segundos** antes de recurrir a `SIGKILL`. Puedes ajustar ese tiempo con `podman stop -t 30 web`.

Esos 10 segundos de espera existen para que la aplicación pueda **cerrar correctamente**: terminar las peticiones en curso, cerrar la base de datos, volcar los datos a disco. Si la matas de golpe con `podman kill`, puedes corromper datos. Por eso conviene **detener** en lugar de matar.

Para volver a arrancarlo:

```sh
podman start web
```

Esto es muy potente: **el contenedor conserva todo su estado**. Los ficheros que escribiste dentro siguen ahí, porque viven en la capa escribible del contenedor.

```sh
podman exec -it web sh -c "echo 'esto persiste' > /tmp/dato.txt"
podman stop web
podman start web
podman exec web cat /tmp/dato.txt
```

```console
esto persiste
```

Pero si lo **borras**, se pierde. `podman rm` elimina el contenedor y su capa escribible: todo lo que no esté en un volumen o montado desde el host desaparece para siempre. Por eso existen los [volúmenes](./storage-networks.md#la-solución-los-volúmenes).

### El ciclo de vida

Este es el ciclo de vida completo. Cada comando del capítulo es una de estas flechas:

```mermaid
stateDiagram-v2
    direction LR

    [*] --> Creado: podman run
    Creado --> EnMarcha: podman start
    EnMarcha --> Parado: podman stop
    Parado --> EnMarcha: podman start
    EnMarcha --> Terminado: muere el proceso
    EnMarcha --> Eliminado: podman rm -f
    Parado --> Eliminado: podman rm
    Terminado --> Eliminado: podman rm
    Terminado --> [*]: se borra solo (--rm)

    note right of EnMarcha
        Solo aquí funciona:
        podman logs
        podman exec
        podman top
        podman stats
    end note

    note right of Eliminado
        Se pierde la capa escribible.
        Los volúmenes sobreviven.
    end note
```

Estos son los estados que verás en `podman ps`:

| Estado | Significado | ¿Se puede ejecutar? |
|--|--|--|
| `Up` | En marcha | Sí |
| `Exited (0)` | Terminó bien | No, hay que hacer `start` |
| `Exited (1)` | Terminó con error | No, mira los logs |
| `Created` | Creado pero nunca arrancado | No, hay que hacer `start` |
| `Paused` | En pausa (congelado) | Parcialmente |

## `podman rm`: borrar

```sh
podman rm web
```

```console
web
```

Hay que pararlo primero, o usar `-f`, que hace un `stop` y un `rm` en una sola operación:

```sh
podman rm -f web
```

Para borrar todo lo parado de golpe:

```sh
podman rm $(podman ps -aq)
```

Conviene entender este comando: `podman ps -aq` lista los IDs de **todos** los contenedores, incluidos los parados (`-a` = *all*, `-q` = *quiet*, solo los IDs); `$(...)` hace que el shell sustituya eso por la lista de IDs; y `podman rm` los borra todos.

Con `-f` para los que estuvieran corriendo:

```sh
podman rm -f $(podman ps -aq)
```

!!! danger "Cuidado con `rm -f $(podman ps -aq)`"
    Borra **todos** los contenedores, incluidos los que tienen datos importantes. Es seguro porque el código está en el volumen, pero no lo ejecutes por costumbre: comprueba antes con `podman ps -a`.

## `podman inspect`: mirar dentro

`inspect` vuelca **toda la configuración** de un objeto en formato JSON. Es la herramienta para entender qué ha pasado realmente.

```sh
podman inspect web
```

```console
[
    {
        "Id": "8f3a2b1c9d4e5f6a...",
        "Name": "web",
        "State": {
            "Status": "running",
            "Running": true,
            "Pid": 24531,
            "ExitCode": 0,
            "StartedAt": "2026-12-15T09:23:41.123456789Z"
        },
        "Image": "8f3a2b1c9d4e...",
        "Config": {
            "Image": "docker.io/library/nginx:alpine",
            "Env": [
                "PATH=/usr/local/sbin:/usr/local/bin:...",
                "NGINX_VERSION=1.29.1"
            ],
            "Labels": {
                "io.container.manager": "libpod"
            }
        },
        "HostConfig": {
            "PortBindings": {
                "80/tcp": [{ "HostIp": "", "HostPort": "8080" }]
            }
        },
        "NetworkSettings": {
            "IPAddress": "10.89.0.2",
            "Ports": {
                "80/tcp": [{ "HostIp": "0.0.0.0", "HostPort": "8080" }]
            }
        }
    }
]
```

Es mucho, pero con `--format` te quedas con lo que necesitas:

```sh
# La IP del contenedor
podman inspect --format '{{.NetworkSettings.IPAddress}}' web
```

```console
10.89.0.2
```

```sh
# El PID del proceso en el host
podman inspect --format '{{.State.Pid}}' web
```

```console
24531
```

```sh
# Las variables de entorno
podman inspect --format '{{.Config.Env}}' web
```

```console
[PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin NGINX_VERSION=1.29.1]
```

Cuando algo no funciona como esperas, `podman inspect` casi siempre te dice por qué: el puerto publicado está en `PortBindings`, la IP en `NetworkSettings.IPAddress`, las variables en `Config.Env`, el directorio de trabajo en `Config.WorkingDir` y el usuario en `Config.User`.

## `podman cp`: copiar ficheros

```sh
podman cp web:/etc/nginx/nginx.conf ./nginx.conf
podman cp ./index.html web:/usr/share/nginx/html/index.html
```

La sintaxis es `ORIGEN DESTINO`, y la **barra `/` delante del nombre** indica "dentro del contenedor": `web:/etc/nginx/nginx.conf` está dentro del contenedor `web`, mientras que `./nginx.conf` está en tu máquina.

## `podman images`: ver tus imágenes

```sh
podman images
```

```console
REPOSITORY                         TAG         IMAGE ID       CREATED         SIZE
docker.io/library/nginx            alpine     8f3a2b1c9d4e   3 weeks ago     47.8 MB
docker.io/library/alpine           latest     a1b2c3d4e5f6   4 weeks ago     8.17 MB
docker.io/library/hello-world      latest     9f8e7d6c5b4a   2 months ago    23.2 kB
```

Cuando borras un tag pero la imagen sigue en uso, queda *colgante* (`dangling`). Se listing con `podman images --filter dangling=true` y se limpian con `podman image prune`.

## `podman pull` y `podman push`

```sh
podman pull docker.io/library/nginx:alpine
```

Puedes descargar **varias etiquetas** de una vez:

```sh
podman pull docker.io/library/nginx:alpine docker.io/library/nginx:latest
```

Para publicar una imagen en un registro:

```sh
podman login registry.example.com
podman tag mi-app:1.0 registry.example.com/mi-app:1.0
podman push registry.example.com/mi-app:1.0
```

Lo veremos en detalle en [Imágenes](./images.md).

## Otros comandos útiles del día a día

`podman top` muestra los procesos **de dentro** del contenedor:

```sh
podman top web
```

```console
PID   USER   COMMAND
1     root   nginx: master process /docker-entrypoint.sh nginx -g daemon off;
7     nginx  nginx: worker process
```

Fíjate: dentro del contenedor, Nginx es el **PID 1**. Por eso Nginx tiene código específico para ejecutarse como PID 1, y por eso en otros casos hay que usar `--init` o `tini`.

`podman stats` muestra el consumo de recursos, similar a `docker stats` y al `top` de Linux, pero solo de los contenedores:

```sh
podman stats
```

```console
NAME       CPU %   MEM USAGE / LIMIT   MEM %   NET I/O     BLOCK I/O     PIDS
web        0.02%   12.3MiB / 12.6GiB   0.10%   1.2kB / 0B   0B / 0B       2
```

`podman port` muestra los puertos publicados:

```sh
podman port web
```

```console
80/tcp -> 0.0.0.0:8080
```

`podman diff` dice qué ha cambiado dentro del contenedor:

```sh
podman diff web
```

```console
C /etc
C /etc/nginx
A /var/cache/nginx
```

`C` es *changed* (modificado), `A` es *added* (nuevo) y `D` es *deleted* (borrado). Es útil para saber qué ha escrito una aplicación.

Y si necesitas modificar algo dentro de un contenedor como si fueras `root` dentro de él:

```sh
podman unshare chown 1000:1000 ./mi-fichero
```

## Limitar los recursos

Una de las ventajas de los contenedores es poder decirles "no te pases". Esto es lo que hace `cgroups` por debajo.

```sh
podman run -d --name limitado \
  --memory 256m \
  --cpus 0.5 \
  --pids-limit 100 \
  docker.io/library/nginx:alpine
```

!!! warning "El límite de memoria por defecto es el de tu máquina"
    Si no limitas nada, un contenedor puede usar **toda** la RAM del sistema y dejar tu equipo inservible.

    ```sh
    podman info --format '{{.Host.MemTotal}}'
    ```

Multiplica ese valor por el número de contenedores que vayas a levantar y reserva margen para el sistema.

## Limpieza: `podman system prune`

Con el tiempo se acumulan imágenes, contenedores parados y volúmenes huérfanos. `prune` los limpia:

```sh
podman system prune
```

```console
WARNING! Removing unused containers...
WARNING! Removing unused images...
WARNING! Removing unused networks...
Total reclaimed space: 1.2GB
```

Te preguntará confirmación. Puedes añadir `-f` para no preguntar, y `--volumes` para incluir también los volúmenes.

!!! danger "`prune --volumes` borra datos"
    ```sh
    podman system prune --volumes
    ```

Esto **borra los volúmenes que no estén en uso**. Si un volumen tiene datos de tu base de datos y ningún contenedor lo está usando, se pierden.

Úsalo solo cuando sepas exactamente qué hay en tu máquina:

    ```sh
    podman volume ls
    podman system df
    ```

Para ver el espacio ocupado:

```sh
podman system df
```

```console
TYPE            TOTAL     ACTIVE     SIZE      RECLAIMABLE
Images          7         2          1.43 GB   1.29 GB (90%)
Containers      3         1          45.2 MB   22.6 MB (50%)
Local Volumes   2         1          128 MB    0B (0%)
```

## Resumen de comandos

| Quiero... | Comando |
|--|--|
| Crear y arrancar un contenedor | `podman run -d --name X -p 8080:80 imagen` |
| Ver los contenedores en marcha | `podman ps` |
| Ver también los parados | `podman ps -a` |
| Ver los logs | `podman logs -f X` |
| Entrar en un contenedor | `podman exec -it X sh` |
| Parar un contenedor | `podman stop X` |
| Reanudar un contenedor | `podman start X` |
| Borrar un contenedor | `podman rm -f X` |
| Ver la configuración | `podman inspect X` |
| Ver las imágenes | `podman images` |
| Descargar una imagen | `podman pull imagen` |
| Copiar ficheros | `podman cp X:/ruta ./local` |
| Ver procesos internos | `podman top X` |
| Ver consumo de recursos | `podman stats` |
| Limpiar basura | `podman system prune` |
