# Almacenamiento y redes

Dos temas que separan un "juguete" de una aplicación real:

* **Almacenamiento**: que los datos **no se pierdan** cuando el contenedor muere.
* **Redes**: que los contenedores **se hablen** entre ellos.

![Tipos de almacenamiento en contenedores](./../img/podman/volumenes-tipos.png)

## Almacenamiento

### El problema

Cuando creates un contenedor, sus ficheros viven en la **capa escribible** del contenedor. Si lo borras, se van con él.

```console
$ podman run --name datos alpine:latest sh -c "echo 'mi nota' > /tmp/nota.txt"
$ podman exec datos cat /tmp/nota.txt
mi nota
$ podman rm datos
$ podman run --name datos2 alpine:latest cat /tmp/nota.txt
cat: can't open '/tmp/nota.txt': No such file or directory
```

La nota ha desaparecido. Para una base de datos, para los ficheros de un usuario o para un caché, eso es inaceptable.

### La solución: los volúmenes

Un volumen es **almacenamiento que vive fuera del contenedor**. El contenedor ve una "carpeta" normal, pero los datos de verdad están en otro sitio.

Hay tres formas de montarlo:

| Tipo | Se crea con | Los datos están en | ¿Sobrevive a `podman rm`? |
|--|--|--|--|
|**Bind mount**| `-v /ruta/host:/ruta/container`| En tu máquina, donde tú digas| Sí|
|**Named volume**| `-v nombre:/ruta/container`| En el almacén de Podman| Sí|
|**tmpfs**| `--tmpfs /ruta`| En la RAM| No|

### Bind mounts: montar una carpeta del host

La opción más útil en desarrollo: montas tu carpeta de código dentro del contenedor, y los cambios que hagas aparecen al instante en los dos sitios.

!!! example "Montar tu proyecto"
    ```sh
    podman run -d --name mi-app \
    -p 8080:8000 \
    -v ~/labs/mi-app:/app:ro \
    mi-app:1.0
    ```

Desglose del `-v`:

| Parte | Significado |
|--|--|
| `~/labs/mi-app` | Ruta en **tu máquina** |
| `/app` | Ruta **dentro del contenedor** |
| `:ro` | Solo lectura (opcional) |

!!! tip "El `~` funciona"
    La shell expande `~` a tu directorio home **antes** de que Podman lo vea. Puedes usar rutas absolutas si prefieres.

**Montar un fichero de configuración**

```sh
podman run -d --name mi-app \
  -v /etc/mi-app/config.ini:/etc/app/config.ini:ro \
  mi-app:1.0
```

**Montar un volumen del sistema**

Muy habitual en bases de datos:

```sh
podman run -d --name postgres \
  -v /var/lib/postgresql/data:/var/lib/postgresql/data \
  -e POSTGRES_PASSWORD=secreto \
  docker.io/library/postgres:16
```

!!! warning "Cuidado con los permisos"
    En un bind mount, los permisos y el propietario son **los del host**. Si el contenedor escribe como `root` (UID 0) en un bind mount, en tu máquina verás ficheros con `root:root` que luego no podrás borrar sin `sudo`.

**La solución: `--userns=keep-id`**

Con esta opción, el UID del contenedor se mapea al tuyo:

```sh
podman run -d --name mi-app \
  --userns=keep-id \
  -v ~/labs/mi-app:/app \
  mi-app:1.0
```

Es la forma más cómoda de trabajar con bind mounts en modo rootless.

!!! danger "Los bind mounts exponen tu sistema"
    Si montas `/` o `/etc` dentro del contenedor, le estás dando acceso a tu sistema. Cualquier vulnerabilidad de la aplicación podría leer o escribir ficheros del host.

Monta **solo lo que necesitas**.

### Named volumes: los que gestiona Podman

Cuando no quieres (o no puedes) elegir la ruta en el host, deja que Podman la ponga.

**Crear un volumen**

```sh
podman volume create datos-db
```

Salida:

```console
datos-db
```

**Ver los volúmenes**

```sh
podman volume ls
```

```console
NAME        DRIVER    VOLUME NAME
datos-db   local     datos-db
```

**Usarlo**

```sh
podman run -d --name postgres \
  -v datos-db:/var/lib/postgresql/data \
  -e POSTGRES_PASSWORD=secreto \
  docker.io/library/postgres:16
```

!!! example "Ver dónde está físicamente"
    ```sh
    podman volume inspect datos-db
    ```

    ```console
    [
    {
    "Name": "datos-db",
    "Driver": "local",
    "Mountpoint": "/home/raul/.local/share/containers/storage/volumes/datos-db/_data",
    "Labels": {
    "io.containers.volume.created-at": "..."
    }
    }
    ]
    ```

Fíjate en que está **dentro de tu home**: `/home/raul/.local/share/containers/storage/volumes/...`. Como estás en modo rootless, los datos son tuyos y no necesitas `sudo` para nada.

!!! tip "Montar el volumen en el host para inspeccionarlo"
    Puedes montarlo en otro contenedor para ver su contenido:

    ```sh
    podman run --rm -v datos-db:/datos docker.io/library/alpine:latest ls -la /datos
    ```

O directamente en tu máquina:

        ```sh
        podman unshare ls -la ~/.local/share/containers/storage/volumes/datos-db/_data
        ```
**Borrar un volumen**

```sh
podman volume rm datos-db
```

!!! danger "Se borran los datos"
    Y si el volumen está en uso, Podman se niega:

    ```console
    Error: volume datos-db is in use by container: ...
    ```

Primero hay que borrar el contenedor.

### tmpfs: en memoria y volátil

Para datos temporales que necesitan ir **muy rápido** (cachés, ficheros de sesión).

**Montar un tmpfs**

```sh
podman run --rm \
  --tmpfs /tmp:rw,size=64m \
  docker.io/library/alpine:latest sh -c "echo 'volátil' > /tmp/x && cat /tmp/x"
```

| Opción | Significado |
|--|--|
| `rw` | Lectura y escritura |
| `ro` | Solo lectura |
| `size=64m` | Tamaño máximo |
| `noexec` | No ejecutar ficheros |

!!! danger "Todo se pierde al parar"
    Y si te pasas de tamaño, el contenedor falla al escribir. Úsalo con cabeza.

### `VOLUME` en el `Containerfile`

También se puede declarar desde la imagen:

!!! example "Declarar un volumen en la imagen"
    ```dockerfile
    FROM docker.io/library/postgres:16
    VOLUME /var/lib/postgresql/data
    ```

Cuando se crea el contenedor, Podman **crea automáticamente** un volumen anónimo para ese punto de montaje.

**Volúmenes anónimos**

Son volúmenes sin nombre, que aparecen en `podman volume ls` como una secuencia de caracteres. Se pueden borrar con `podman volume prune`.

Para tener control, es mejor declarar el volumen **con nombre** en la línea de comandos (`-v datos-db:...`) que depender del anónimo.

## SELinux: el `:Z` que te va a salvar

!!! warning "Este es EL problema más frecuente con Podman en Fedora"
    Si al arrancar un contenedor en Fedora te aparece un error de permisos:

    ```console
    Error: mkdir /var/lib/postgresql/data: permission denied
    ```

...o si la aplicación funciona pero no puede escribir en sus ficheros, el culpable es **SELinux**.

### ¿Qué es SELinux?

SELinux es un sistema de **etiquetas de seguridad** que el kernel de Linux aplica a ficheros y procesos. Cada proceso tiene una etiqueta, y el kernel solo le deja tocar los ficheros cuya etiqueta "encaja".

Como el contenedor corre en un espacio de nombres diferente, sus etiquetas **no coinciden** con las del host. Por eso hay que "relajar" la etiqueta de la carpeta que montas.

Este esquema explica por qué es tan importante el `:Z`:

```mermaid
flowchart TD
    subgraph SinZ["SIN :Z — el contenedor no puede escribir"]
        S1["Proceso del contenedor<br/>etiqueta: <b>container_t</b>"]
        S2["Carpeta del host<br/>etiqueta: <b>default_t</b>"]
        S1 -->|" el kernel lo BLOQUEA"| S2
    end

    subgraph ConZ["CON :Z — Podman reetiqueta la carpeta"]
        C1["Proceso del contenedor<br/>etiqueta: <b>container_t</b>"]
        C2["Carpeta del host<br/>etiqueta reetiquetada<br/><b>container_file_t</b> (:Z)"]
        C1 -->|" coincidencia: puede escribir"| C2
    end

    Z["<code>:Z</code> = <b>privada</b><br/>solo este contenedor<br/><code>:z</code> = <b>compartida</b><br/>varios contenedores"]

    classDef bad fill:#fff5f5,stroke:#c53030,stroke-width:2px,color:#742a2a
    classDef good fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d
    classDef note fill:#fffaf0,stroke:#b7791f,stroke-width:2px,color:#7b341e

    class S1,S2 bad
    class C1,C2 good
    class Z note
```

**En resumen**

* **Fedora, RHEL, Rocky, AlmaLinux, OpenSUSE** → SELinux activo → **`:Z` es obligatorio**.
* **Ubuntu, Debian** → AppArmor en su lugar → el `:Z` se ignora, pero **ponlo igual** para que tu código funcione en ambos sistemas.

### La solución: el sufijo `:Z`

!!! example "Montar con la etiqueta correcta"
    ```sh
    podman run -d --name postgres \
    -v /var/lib/postgresql/data:/var/lib/postgresql/data:Z \
    -e POSTGRES_PASSWORD=secreto \
    docker.io/library/postgres:16
    ```

El `:Z` le dice a Podman: *"cambia la etiqueta SELinux de esa carpeta del host para que el contenedor pueda escribir en ella"*.

**`:z` vs `:Z`**

* **`:Z`** → etiqueta **privada**: solo este contenedor puede acceder a la carpeta. Es lo que quieres si la usas en un solo contenedor.
* **`:z`** → etiqueta **compartida**: varios contenedores pueden acceder a la misma carpeta.

En una aplicación con varios contenedores que comparten datos, usa `:z`.

!!! warning "`:Z` y `:ro` son incompatibles"
    No tiene sentido reetiquetar una carpeta que además es de solo lectura. Usa solo uno.

**En Ubuntu y Debian no hace falta**

La mayoría de distribuciones de la familia Debian no tienen SELinux activo por defecto (tienen AppArmor). El `:Z` **no hace daño** (se ignora), así que ponerlo siempre es una buena práctica portable.

En Fedora, RHEL, Rocky, AlmaLinux y OpenSUSE **es obligatorio**.

**Comprobar si SELinux está activo**

```sh
getenforce
```

```console
Enforcing
```

Los valores posibles:

| Valor | Significado |
|--|--|
| `Enforcing` | SELinux **aplica** las políticas (y bloquea) |
| `Permissive` | Solo registra, no bloquea (útil para depurar) |
| `Disabled` | Desactivado |

!!! tip "Depurar problemas de SELinux"
    Si no sabes qué está pasando, ponlo en modo permisivo temporalmente:

    ```sh
    sudo setenforce 0
    ```
    Y mira los logs de auditoría, que te dirán exactamente qué se está denegando:

    ```sh
    sudo ausearch -m avc -ts recent
    ```

**No dejes el sistema en modo permisivo.** Es solo para diagnóstico.

## Redes

### El modelo de red de Podman

Cada contenedor que creas se conecta **automáticamente** a una red. Por defecto hay dos:

| Red | Para qué sirve |
|--|--|
| `podman` | La red por defecto. Los contenedores de aquí se hablan entre sí. |
| `host` | El contenedor usa **directamente** la red del host. Sin aislamiento. |

!!! example "Ver las redes"
    ```sh
    podman network ls
    ```

    ```console
    NAME       DRIVER    NETWORK
    podman     bridge    podman
    host       host      host
    ```

!!! warning "La red `host` rompe el aislamiento"
    Con `--network host`, el contenedor ve **todas** las interfaces de tu máquina, incluida la de tu servidor web. Es útil para pruebas, pero en producción es un riesgo.

### El aislamiento entre redes

Cada red es una "burbuja" separada. Un contenedor de una red **no puede** ver a los de otra, salvo que esté en las dos:

```mermaid
flowchart TB
    subgraph N1["Red <b>front</b> (bridge)"]
        direction LR
        W["web<br/>nginx"]
        X["otro-web"]
    end

    subgraph N2["Red <b>back</b> (bridge)"]
        direction LR
        A["api"]
        D["db"]
    end

    subgraph N3["Red <b>host</b>"]
        direction LR
        H["contenedor con<br/>--network host"]
    end

    Host["Tu máquina<br/>localhost:8080"]

    Host -->|"puerto publicado"| W
    W -.->|"puede hablar con"| A
    A -.->|"puede hablar con"| D
    X -.->|" no ve la red back"| A

    H -->|" ve TODAS las interfaces"| Host

    classDef pub fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef net fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef priv fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d
    classDef danger fill:#fff5f5,stroke:#c53030,stroke-width:2px,color:#742a2a

    class Host,W pub
    class X net
    class A,D priv
    class H danger
```

**Por qué esto es una ventaja de seguridad**

Si el contenedor `web` de la red `front` quedara **comprometido** por un atacante, no podría nada con la base de datos de la red `back`: ni leerla, ni borrarla, ni siquiera verla en la lista de conexiones.

Separar en redes es la primera línea de defensa, y por eso la práctica de la [guía](./practice.md) usa dos redes.

### El DNS interno: hablad por nombre

Esta es la característica que más te va a gustar de Podman (y de Docker).

Dentro de una red, cada contenedor recibe un **nombre** con el que los demás lo pueden localizar. No necesitas saber la IP.

**Dos contenedores que se hablan**

Terminal 1 — la base de datos:

```sh
podman run -d --name db \
  -e POSTGRES_PASSWORD=secreto \
  -e POSTGRES_USER=app \
  -e POSTGRES_DB=appdb \
  docker.io/library/postgres:16
```

Terminal 2 — la aplicación, que se conecta con el **nombre** `db`:

```sh
podman run --rm -it docker.io/library/python:3.12-slim bash
```

Dentro:

```console
# pip install psycopg2-binary
# python
>>> import psycopg2
>>> conn = psycopg2.connect(host="db", user="app", password="secreto", dbname="appdb")
>>> cur = conn.cursor()
>>> cur.execute("SELECT version()")
>>> cur.fetchone()
('PostgreSQL 16.4 ...',)
```

Fíjate: `host="db"`. **Ese es el nombre del contenedor.** No hay IPs, no hay `localhost`, no hay números mágicos.

![Topología de redes de Podman y resolución por nombre](./../img/podman/redes-topologia.png)

**Comprobar el DNS desde dentro**

```sh
podman run --rm docker.io/library/alpine:latest sh -c "nslookup db"
```

```console
Server:    10.89.0.1
Address:   10.89.0.1:53

Name:      db
Address:   10.89.0.2
```

El servidor DNS es el propio Podman, en la dirección `10.89.0.1`.

!!! example "Ver la IP de un contenedor"
    ```sh
    podman inspect --format '{{.NetworkSettings.IPAddress}}' db
    ```

    ```console
    10.89.0.2
    ```

!!! warning "Nunca hardcodees IPs"
    La IP **cambia** cada vez que recreas el contenedor. Si pones `10.89.0.2` en tu código, dejarás de funcionar en cuanto reinicies el contenedor.

**Usa siempre nombres**

### Crear tus propias redes

**Crear una red para la aplicación**

```sh
podman network create app-net
```

```console
app-net
```

!!! example "Conectar contenedores a ella"
    ```sh
    podman run -d --name db --network app-net \
    -e POSTGRES_PASSWORD=secreto \
    -e POSTGRES_DB=appdb \
    docker.io/library/postgres:16

    podman run -d --name api --network app-net \
    -p 8080:8000 \
    mi-api:1.0
    ```

Ahora `api` puede conectarse a `db` por su nombre, y `db` **no** es visible desde la red `podman` (ni al revés).

!!! tip "Conectar un contenedor que ya está en marcha"
    ```sh
    podman network connect app-net mi-contenedor
    ```

Y desconectarlo:

        ```sh
        podman network disconnect app-net mi-contenedor
        ```
**Varias redes a la vez**

Un contenedor puede estar en varias redes simultáneamente:

    ```sh
    podman run -d --name api \
      --network app-net \
      --network front-net \
      mi-api:1.0
    ```

Esto es muy útil: un contenedor "de borde" que habla con el exterior por una red y con la base de datos por otra.

### Publicar puertos

Publicar un puerto es **exponer** un puerto del contenedor en tu máquina. Recorda el orden: **host primero, contenedor después**.

!!! example "Formas de publicar"
    ```sh
    # Host:contenedor
    -p 8080:80

    # Con IP concreta del host
    -p 127.0.0.1:8080:80

    # Rango de puertos
    -p 8080-8085:80-85

    # Con protocolo
    -p 8443:443/tcp
    ```

!!! tip "Publicar solo en localhost"
    ```sh
    -p 127.0.0.1:8080:80
    ```

Con esto, el puerto **solo** es accesible desde tu propia máquina, no desde la red. Es la opción más segura para servicios administrativos.

Si no especificas la IP, Podman publica en `0.0.0.0`, es decir, **en todas las interfaces** de tu máquina. En un servidor con IP pública, eso significa que tu servicio queda exposed a internet.
**Ver los puertos publicados**

```sh
podman port api
```

```console
8000/tcp -> 0.0.0.0:8080
```

### Los pods: un grupo de contenedores

Un **pod** es un grupo de contenedores que comparten:

* La **misma red** (se hablan por `localhost`).
* El **mismo espacio de nombres IPC**.
* Los **mismos puertos** (publicar uno publica el pod entero).

Es el concepto de Kubernetes, pero local.

**Crear un pod**

```sh
podman pod create --name mi-app -p 8080:80
```

```console
mi-app
```

!!! example "Meter contenedores en el pod"
    ```sh
    podman run -d --pod mi-app --name web docker.io/library/nginx:alpine
    podman run -d --pod mi-app --name api mi-api:1.0
    ```

Ahora, desde `web`, la `api` está en `localhost`:

    ```sh
    podman exec web wget -qO- http://localhost:8000/api
    ```

**¿Cuándo usar un pod?**

Cuando varios contenedores **son la misma aplicación** y necesitan un ciclo de vida conjunto. Por ejemplo:
* WordPress + MariaDB + Redis.
* Un proxy inverso + la aplicación + la base de datos.

Y **no** los uses si son servicios independientes: cada uno con su propio ciclo de vida.

**Ver los pods**

```sh
podman pod ps
```

```console
NAME     Cidr     Containers
mi-app   10.89.0.0/24  web, api
```

**Borrar un pod**

Borra también los contenedores que contiene:

```sh
podman pod rm -f mi-app
```

## Resumen

| Quiero... | Comando |
|--|--|
| Montar una carpeta del host | `-v /ruta/host:/ruta/container` |
| Montar con SELinux | `-v /ruta/host:/ruta/container:Z` |
| Crear un volumen gestionado | `podman volume create nombre` |
| Montar un volumen | `-v nombre:/ruta/container` |
| Ver los volúmenes | `podman volume ls` |
| Montar en memoria | `--tmpfs /tmp:size=64m` |
| Crear una red | `podman network create nombre` |
| Conectar a una red | `--network nombre` |
| Publicar un puerto | `-p 8080:80` |
| Publicar solo en local | `-p 127.0.0.1:8080:80` |
| Crear un pod | `podman pod create --name nombre` |
| Meter un contenedor en un pod | `--pod nombre` |

!!! next "Siguiente capítulo"
    Ya sabes persistir datos y comunicar contenedores. En **[Compose](./compose.md)** veremos cómo **describir una aplicación completa** (varios contenedores, redes, volúmenes, variables) en **un solo fichero YAML**, y levantarla con un comando.
