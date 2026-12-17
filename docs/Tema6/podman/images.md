# Imágenes y Containerfiles

En este capítulo vas a aprender de dónde salen las imágenes, cómo gestionarlas y, lo más importante, **a construir las tuyas propias** con un `Containerfile`.

## ¿De dónde vienen las imágenes?

Las imágenes se guardan en los **registros**. El más conocido es **Docker Hub** (`docker.io`), que es donde viven las imágenes oficiales de Docker, pero hay muchos más:

| Registro | Dirección | Ejemplo |
|--|--|--|
| Docker Hub | `docker.io` | `docker.io/library/nginx` |
| Quay (Red Hat) | `quay.io` | `quay.io/prometheus/prometheus` |
| GitHub Container Registry | `ghcr.io` | `ghcr.io/organizacion/proyecto` |
| GitLab Registry | `registry.gitlab.com` | `registry.gitlab.com/grupo/proyecto` |
| Registro propio | `mi-registro.com` | `mi-registro.com/mi-app` |

### El nombre completo de una imagen

Una imagen se identifica por cuatro partes, separadas por `:` o `/`:

```text
docker.io  /  library  /  nginx  :  alpine
   │           │          │        │
registro   espacio     imagen    etiqueta
```

* **Registro**: dónde se busca. Si no lo pones, Podman usa `docker.io`.
* **Espacio de nombres** (owner): quién la publica. `library` es el espacio oficial de Docker Hub.
* **Nombre**: el nombre de la imagen.
* **Etiqueta** (*tag*): la versión. Si no la pones, se usa `latest`.

!!! warning "El problema de los nombres cortos"
    Si escribes solo `nginx`, Podman tiene que adivinar el registro y el espacio de nombres. Por seguridad, **no lo hace** salvo que se lo indiques:

    ```console
    Error: short-name "nginx" did not resolve to an alias and no unqualified-search registries are defined
    ```

La solución es escribir el nombre completo:

    ```sh
    podman pull docker.io/library/nginx:alpine
    ```

o configurar dónde buscar (lo vemos en [Instalación](./installation.md#problemas-frecuentes-de-instalación)):

    ```sh
    sudo tee -a /etc/containers/registries.conf > /dev/null <<'EOF'
    unqualified-search-registries = ["docker.io"]
    EOF
    ```

!!! tip "Buena costumbre"
    **Usa siempre el nombre completo.** Es más largo, pero te evita sorpresas y es lo que se hace en producción.

### Las etiquetas no son versiones de verdad

`nginx:alpine` y `nginx:1.29` son dos "versiones" de la imagen. Pero la etiqueta `latest` **no significa "la más reciente"**: significa "lo que el publishers decidió que era la versión por defecto".

!!! example "Ver las etiquetas disponibles"
    ```sh
    podman search nginx --limit 5
    ```

    ```console
    NAME              DESCRIPTION                                     STARS   OFFICIAL
    docker.io/nginx   Official build of the Nginx high performance...   25000   [OK]
    docker.io/nginxinc/nginx-oss   ...                                 800     [OK]
    ```

Y las etiquetas concretas de una imagen:

    ```sh
    podman pull --list-tags docker.io/library/nginx
    ```

    ```console
    docker.io/library/nginx:1.29.1
    docker.io/library/nginx:1.29
    docker.io/library/nginx:1.28-alpine
    docker.io/library/nginx:alpine
    ...
    ```

**En producción, fija siempre la versión**

`nginx:latest` puede cambiar en cualquier momento y romperte un despliegue. Usa `nginx:1.29.1-alpine` o, mejor, una etiqueta inmutable.

Una etiqueta **mutable** es la que el publisher puede reescribir. Una **inmutable** es la que no cambia jamás (normalmente con el digest).

### El digest: la referencia inmutable

Cada imagen tiene un hash que la identifica de forma **absoluta** y que **nunca cambia**:

```sh
podman pull docker.io/library/nginx:alpine
podman inspect --format '{{index .RepoDigests 0}}' $(podman images -q nginx | head -1)
```

```console
docker.io/library/nginx@sha256:8f3a2b1c9d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f
```

En un despliegue profesional, es lo normal referenciar las imágenes por digest. Pero para aprender, las etiquetas te bastan.

## Gestionar imágenes

Antes de gestionarlas, conviene entender **cómo están construidas por dentro**. Una imagen es una **pila de capas** (*layers*), y cada instrucción de un `Containerfile` añade una.

![Capas de una imagen y creación de un contenedor](./../img/podman/imagen-capas.png)

Las consecuencias prácticas son importantes y conviene que las tengas presentes:

* Las capas **superiores** (las últimas) solo se descargan si han cambiado. Si cambias una línea de tu código, solo se descarga esa capa.
* Las capas son **compartidas** entre todos los contenedores que usen esa imagen.
* Al crear un contenedor se añade una **capa escribible** encima. **Todo lo que escribas ahí desaparece cuando borres el contenedor.** Por eso existen los [volúmenes](./storage-networks.md#la-solución-los-volúmenes).

**Ver las capas de una imagen**

```sh
podman history docker.io/library/nginx:alpine
```

```console
IMAGE CREATED BY                                                        SIZE
8f3a2b1c9d4e   CMD ["nginx" "-g" "daemon off;"]                          0B
<missing>       ENV NGINX_VERSION=1.29.1                                0B
<missing>       RUN /docker-entrypoint.sh ...                            12.3MB
<missing>       ADD file:... in /                                         35.5MB
```

Cada línea es una capa. Las de `0B` son solo metadatos (instrucciones que no añaden ficheros).

**Descargar**

```sh
podman pull docker.io/library/postgres:16-alpine
```

Puedes descargar **varias en una sola orden**, que es muy útil para acelerar la puesta en marcha de una aplicación:

```sh
podman pull docker.io/library/postgres:16-alpine \
          docker.io/library/nginx:alpine \
          docker.io/library/redis:7-alpine
```

**Listar**

```sh
podman images
```

```console
REPOSITORY                       TAG         IMAGE ID       CREATED        SIZE
docker.io/library/postgres       16-alpine   a1b2c3d4e5f6   2 weeks ago    243 MB
docker.io/library/nginx          alpine     8f3a2b1c9d4e   3 weeks ago    47.8 MB
localhost/mi-app                 latest      9e8d7c6b5a4f   5 minutes ago  52.1 MB
```

Fíjate en `localhost/mi-app`: las imágenes que construyas tú aparecen con el prefijo `localhost`.

**Etiquetar (para publicar)**

`tag` crea una **nueva etiqueta** que apunta a una imagen que ya tienes. No copia nada: solo crea otra referencia.

```sh
podman tag localhost/mi-app:latest localhost/mi-app:1.0
podman images
```

```console
REPOSITORY        TAG       IMAGE ID       CREATED        SIZE
localhost/mi-app  1.0       9e8d7c6b5a4f   5 minutes ago  52.1 MB
localhost/mi-app  latest    9e8d7c6b5a4f   5 minutes ago  52.1 MB
```

Es lo que se hace **antes de publicar**, para no subir una etiqueta `latest` por error.

**Borrar**

```sh
podman rmi localhost/mi-app:1.0
```

```console
Untagged: localhost/mi-app:1.0
Deleted: sha256:9e8d7c6b5a4f...
```

!!! warning "No se puede borrar lo que está en uso"

    ```console
    Error: image used by container: cannot delete: image is in use by a container
    ```

Primero hay que borrar (o parar) el contenedor que la usa.

**Historial: cómo se construyó**

Cada imagen guarda **las instrucciones** con las que se construyó. Es muy útil para entender qué hace:

```sh
podman history docker.io/library/nginx:alpine
```

```console
IMAGE CREATED BY                                                        SIZE
8f3a2b1c9d4e   CMD ["nginx" "-g" "daemon off;"]                          0B
<missing>       ENV NGINX_VERSION=1.29.1                                0B
<missing>       RUN /docker-entrypoint.sh ...                            12.3MB
<missing>       ADD file:... in /                                         35.5MB
```

Cada línea es una **capa** (layer). Fíjate en que muchas son de `0B`: son solo metadatos.

## El `Containerfile`: construir tus propias imágenes

### ¿Qué es?

Un `Containerfile` es un fichero de texto con una **receta** que dice cómo construir una imagen. Es la alternativa de Podman al `Dockerfile` de Docker.

**Dockerfile vs Containerfile**

Son **lo mismo**. La diferencia es solo el nombre:

* Docker busca `Dockerfile` (o `Containerfile` en versiones recientes).
* Podman busca `Containerfile` **o** `Dockerfile`.

Si en clase vais a usar Docker, o si tu proyecto ya tiene un `Dockerfile`, **funciona tal cual** con Podman.

La comunidad ha elegido `Containerfile` como nombre estándar (es más neutral), y ambas herramientas lo soportan.

### El ejemplo mínimo

**Crear una imagen con un mensaje**

Crea una carpeta de trabajo:

```sh
mkdir -p ~/labs/mensaje && cd ~/labs/mensaje
```

Crea el fichero `Containerfile`:

```sh
nano Containerfile
```

Contenido:

```dockerfile
FROM docker.io/library/alpine:latest
RUN echo "Este contenedor dice hola" > /mensaje.txt
CMD ["cat", "/mensaje.txt"]
```

Y constrúyela:

```sh
podman build -t mensaje .
```

Salida:

```console
STEP 1/3: FROM docker.io/library/alpine:latest
STEP 2/3: RUN echo "Este contenedor dice hola" > /mensaje.txt
STEP 2/3: COMMIT mensaje:latest
STEP 3/3: CMD ["cat", "/mensaje.txt"]
--> abc123def456
Successfully tagged localhost/mensaje:latest
```

Ejecútala:

```sh
podman run --rm mensaje
```

```console
Este contenedor dice hola
```

### Las instrucciones disponibles

Estas son las que vas a usar:

| Instrucción | Qué hace |
|--|--|
| `FROM` | La imagen base. **Siempre es la primera.** |
| `RUN` | Ejecuta un comando durante la construcción. |
| `COPY` | Copia ficheros de tu máquina a la imagen. |
| `ADD` | Como `COPY`, pero además puede descomprimir `.tar` y descargar URLs. |
| `WORKDIR` | Establece el directorio de trabajo. |
| `ENV` | Define una variable de entorno. |
| `EXPOSE` | Documenta el puerto que usa la aplicación (no lo publica). |
| `CMD` | El comando por defecto. **Solo el últimoCMD cuenta.** |
| `ENTRYPOINT` | El ejecutable principal. No se puede sustituir easily. |
| `USER` | El usuario con el que se ejecuta. |
| `VOLUME` | Declara un punto de montaje. |
| `LABEL` | Metadatos. |
| `HEALTHCHECK` | Cómo comprobar si el contenedor está sano. |
| `ARG` | Parámetros de construcción (no disponibles en tiempo de ejecución). |
| `STOPSIGNAL` | La señal que se envía para parar el contenedor. |

### `FROM`: la imagen base

La primera línea decide de qué partimos. Elegir bien la base es **la decisión más importante** de un `Containerfile`.

!!! example "Bases habituales"
    | Imagen | Tamaño | Cuándo usarla |

|--|--|--|
| `alpine` | ~8 MB | La más ligera. Ideal para contenedores que ejecutan un binario. |
| `debian:stable-slim` | ~80 MB | Base general-purpose, muy estable. |
| `ubuntu:24.04` | ~80 MB | Si necesitas herramientas de Ubuntu. |
| `node:20-alpine` | ~130 MB | Para aplicaciones Node.js. |
| `python:3.12-slim` | ~150 MB | Para aplicaciones Python. |
| `nginx:alpine` | ~50 MB | Para servidores web. |

**Por qué `alpine` es tan popular**

Usa **musl libc** en lugar de glibc. Es más pequeño, pero algunas bibliotecas que esperan glibc no funcionan. Para un servicio web que solo necesita un binario, la diferencia (8 MB frente a 80 MB) es enorme.

!!! example "El `FROM` también admite tags y digests"
    ```dockerfile
    FROM docker.io/library/python:3.12-slim
    ```

Fíjate en el nombre **completo**. Dentro de un `Containerfile` es muy recomendable: si alguien construye tu imagen en otro sistema, tiene que ser reproducible.

### `RUN`: ejecutar comandos durante la construcción

!!! example "Instalar dependencias"
    ```dockerfile
    FROM docker.io/library/python:3.12-slim
    RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*
    ```

!!! warning "El `&&` es importante"
    En un `RUN`, si un comando falla, **la construcción se detiene**. Encadenar con `&&` y terminar con `rm -rf /var/lib/apt/lists/*` es la práctica estándar:

* `apt-get update && apt-get install` → si el `update` falla, no se intenta instalar (evita instalar con índices viejos).
* `rm -rf /var/lib/apt/lists/*` → borra la caché de paquetes, que puede pesar 100 MB.

### `COPY`: meter tus ficheros

!!! example "Copiar el código"
    ```dockerfile
    FROM docker.io/library/python:3.12-slim
    WORKDIR /app
    COPY requirements.txt .
    RUN pip install --no-cache-dir -r requirements.txt
    COPY . .
    ```

Fíjate en el **orden**: primero copiamos `requirements.txt` e instalamos las dependencias, y **después** copiamos el resto del código.

**Por qué ese orden es importante: la caché**

Cada instrucción de un `Containerfile` crea una **capa**, y Podman guarda esas capas. Si una capa no cambia, **no se vuelve a ejecutar**.

Si copias todo el código primero y luego instalas las dependencias, cada vez que cambies una línea de código se reinstalan todas las dependencias. Con el orden correcto, solo se reconstruye la capa final.

Esto se llama **build cache** y puede convertir una construcción de 3 minutos en una de 3 segundos.

!!! warning "Cuidado con `COPY . .`"
    Copia **todo** el directorio, incluido `.git`, `.venv`, `node_modules`... Para evitarlo, usa un `.dockerignore`:

    ```text
    # .dockerignore
    .git
    .venv
    __pycache__
    *.pyc
    node_modules
    .env
    ```

(El nombre del fichero es `.dockerignore` en ambos casos, aunque la imagen se llame `Containerfile`.)

### `ENV`: variables de entorno

!!! example "Configurar la aplicación"
    ```dockerfile
    ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    TZ=Europe/Madrid
    ```

Estas variables **quedan dentro de la imagen** y se pueden ver con `podman inspect`.

!!! danger "Nunca pongas secretos en un `ENV`"
    Cualquiera que tenga acceso a la imagen puede verlos:

    ```sh
    podman inspect --format '{{.Config.Env}}' mi-imagen
    ```

Para contraseñas y claves usa **variables en tiempo de ejecución** (`-e`) o, mejor, ficheros de entorno fuera de la imagen:

        ```sh
        podman run --env-file .env -e MI_VAR=dato mi-imagen
        ```

Veremos esto en detalle en [Compose](./compose.md).

### `CMD` y `ENTRYPOINT`: el proceso principal

Son las dos instrucciones más confusas. La clave está en entender **qué es el PID 1**.

**El PID 1 lo es todo**

En un contenedor Linux, el primer proceso que arranca es el **PID 1** dentro del contenedor. Es el proceso principal y **si muere, el contenedor muere**.

Esto tiene consecuencias importantes:

* El proceso principal debe quedarse en **primer plano** (no hacer `fork` y salir).
* Debe **gestionar las señales** correctamente (SIGTERM para parar).
* Los logs que escribe van a stdout, que es lo que vemos con `podman logs`.

!!! example "`CMD`: el comando por defecto"
    ```dockerfile
    FROM docker.io/library/alpine:latest
    CMD ["echo", "Hola"]
    ```

Se puede **sustituir** al ejecutar:

    ```sh
    podman run mensaje "Adiós"       # imprime "Adiós" en lugar de "Hola"
    podman run mensaje echo "Otra"    # imprime "Otra"
    ```

!!! warning "Forma JSON vs forma shell"
    ```dockerfile
    CMD ["echo", "Hola"]     # forma exec (recomendada): no pasa por el shell
    CMD echo "Hola"          # forma shell: el shell interpreta el comando
    ```

Usa siempre la **forma exec** (`[...]`). Con la forma shell, Podman no puede pasarle las señales correctamente y es más fácil que se comporte de forma inesperada.
**`ENTRYPOINT`: el ejecutable principal**

```dockerfile
FROM docker.io/library/nginx:alpine
ENTRYPOINT ["/docker-entrypoint.sh"]
```

A diferencia de `CMD`, el `ENTRYPOINT` **no se puede sustituir** desde la línea de órdenes. Solo se le pueden añadir argumentos:

```sh
podman run nginx -g "daemon off;"
```

Y `CMD` es el que **sí** se sustituye.

!!! example "Los dos juntos: el patrón habitual"
    ```dockerfile
    FROM docker.io/library/python:3.12-slim
    WORKDIR /app
    COPY . .
    RUN pip install --no-cache-dir -r requirements.txt
    ENTRYPOINT ["python", "-m", "miapp"]
    CMD ["--host", "0.0.0.0", "--port", "8000"]
    ```

Ahora el ejecutable es fijo (`python -m miapp`), pero los argumentos se pueden cambiar:

    ```sh
    podman run miapp --port 9000
    ```

!!! tip "La analogía"
    * `ENTRYPOINT` = el **programa** que ejecutas (el navegador).
    * `CMD` = los **argumentos** por defecto (la URL).

Puedes cambiar la URL (el `CMD`), pero no el navegador (el `ENTRYPOINT`).

### `USER`: no ejecutes como root

!!! example "Crear un usuario no privilegiado"
    ```dockerfile
    FROM docker.io/library/node:20-alpine
    RUN addgroup -S app && adduser -S app -G app
    WORKDIR /app
    COPY --chown=app:app . .
    USER app
    CMD ["node", "server.js"]
    ```

Buenas prácticas:

* Crea un usuario dedicado.
* Usa `COPY --chown=app:app` para que los ficheros tengan el propietario correcto.
* Pon `USER` **después** de los `RUN` que necesitan root (instalar paquetes).

!!! danger "Por qué es importante"
    Si un atacante explota una vulnerabilidad de tu aplicación y consigue ejecución de código, **dentro del contenedor** su proceso será el usuario `app`, no `root`. Eso limitaMUCHO el daño.

En modo rootless, esto se potencia: el `root` del contenedor es tu usuario del host, pero sin privilegios de sistema.

### `EXPOSE`: documentar el puerto

**Declarar el puerto**

```dockerfile
FROM docker.io/library/nginx:alpine
EXPOSE 80
```

!!! warning "`EXPOSE` no publica nada"
    `EXPOSE` es **solo documentación**. El puerto **no** se abre en el host hasta que uses `-p`:

    ```sh
    podman run -d -p 8080:80 mi-imagen
    ```

Mucha gente piensa que `EXPOSE` hace algo. No hace nada por sí solo.

### `HEALTHCHECK`: saber si la app está viva

**Un healthcheck real**

```dockerfile
FROM docker.io/library/nginx:alpine
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -qO- http://localhost/ || exit 1
```

Con esto, Podman sabe si la aplicación responde:

```console
$ podman ps
CONTAINER ID  IMAGE     STATUS
8f3a2b1c9d4e  nginx     Up 2 minutes (healthy)
```

Y si el healthcheck falla, el estado pasa a `unhealthy`:

```console
8f3a2b1c9d4e  nginx     Up 2 minutes (unhealthy)
```

Es la base para que un orquestador (o `systemd`) sepa si debe reiniciar el contenedor.

### Un `Containerfile` completo de ejemplo

Vamos a construir una imagen de una aplicación Flask real:

**Estructura del proyecto**

```text
mi-app/
├── Containerfile
├── .dockerignore
├── app.py
└── requirements.txt
```

`app.py`:

```python
from flask import Flask
app = Flask(__name__)

@app.route("/")
def hola():
    return "¡Hola desde el contenedor!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
```

`requirements.txt`:

```text
flask==3.1.0
```

`.dockerignore`:

```text
.git
.venv
__pycache__
*.pyc
```

`Containerfile`:

```dockerfile
FROM docker.io/library/python:3.12-slim

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Carpeta de trabajo
WORKDIR /app

# Primero las dependencias (para aprovechar la caché)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después el código
COPY . .

# Usuario sin privilegios
RUN useradd --create-home --uid 1000 appuser
USER appuser

# Puerto y healthcheck
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000')" || exit 1

# El proceso principal
CMD ["python", "app.py"]
```

!!! example "Construir y ejecutar"

    ```sh
    cd ~/labs/mi-app
    podman build -t mi-app:1.0 .
    podman run -d --name mi-app -p 8080:8000 mi-app:1.0
    podman logs -f mi-app
    ```

Y en el navegador: [http://localhost:8080](http://localhost:8080)

    ```console
    ¡Hola desde el contenedor!
    ```

### La construcción multipaso (*multi-stage build*)

Esta técnica produce imágenes **mucho más pequeñas**, porque el resultado final solo contiene lo que necesita para ejecutar, no las herramientas de compilación.

!!! example "Compilar en Go y ejecutar en Alpine"
    ```dockerfile
    # ---------- Etapa 1: compilar ----------
    FROM docker.io/library/golang:1.23-alpine AS builder

    WORKDIR /src
    COPY go.mod go.sum ./
    RUN go mod download

    COPY . .
    # Compilación estática: el binario no depende de la libc del sistema
    RUN CGO_ENABLED=0 GOOS=linux go build -o /server ./cmd/server

    # ---------- Etapa 2: ejecutar ----------
    FROM docker.io/library/alpine:latest

    # Solo copiamos el binario ya compilado
    COPY --from=builder /server /server

    USER 1000
    EXPOSE 8080
    ENTRYPOINT ["/server"]
    ```

¿Qué hemos ganado?

* La etapa final **no tiene Go**, ni el código fuente, ni el gestor de paquetes.
* La imagen final puede pesar **5 MB** en lugar de 300 MB.
* Menos superficie de ataque.

!!! tip "La sintaxis `AS builder` y `COPY --from=`"
    * `FROM ... AS builder` le **pone nombre** a una etapa.
    * `COPY --from=builder /server /server` copia un fichero **de otra etapa** en lugar de del contexto de construcción.

**Ejemplo en Python**

A veces multipaso se usa para instalar las dependencias en un "virtualenv" y copiar solo ese:

```dockerfile
FROM docker.io/library/python:3.12-slim AS builder
RUN python -m venv /venv
ENV PATH="/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM docker.io/library/python:3.12-slim
COPY --from=builder /venv /venv
ENV PATH="/venv/bin:$PATH"
COPY . .
CMD ["python", "app.py"]
```

## Publicar tus imágenes

Para que otras personas (o tú en otro servidor) usen tus imágenes, tienes que publicarlas en un registro.

**Autenticarse**

```sh
podman login quay.io
Username: mi-usuario
Password: ********
```

El token se guarda en `~/.config/containers/auth.json`. **Nunca** lo subas a un repositorio de código.

**Etiquetar y publicar**

```sh
podman tag localhost/mi-app:1.0 quay.io/mi-usuario/mi-app:1.0
podman push quay.io/mi-usuario/mi-app:1.0
```

Salida:

```console
Getting image source signatures
Copying blob sha256:...
Copying blob sha256:...
Writing manifest to image archive
Storing signatures
Writing manifest list to image archive
Storing signatures
```

!!! tip "Autenticarse con un token"
    Mejor que una contraseña:

    ```sh
    podman login --username mi-usuario --password-stdin quay.io < token.txt
    ```

Así la contraseña no queda en el historial de la shell.

## Resumen

| Quiero... | Comando |
|--|--|
| Descargar una imagen | `podman pull docker.io/library/nginx:alpine` |
| Ver imágenes locales | `podman images` |
| Crear otra etiqueta | `podman tag origen destino` |
| Publicar | `podman push registro/usuario/imagen:tag` |
| Construir | `podman build -t mi-imagen .` |
| Ver cómo se construyó | `podman history imagen` |
| Ver el contenido | `podman save imagen -o imagen.tar` |
| Cargar desde un fichero | `podman load -i imagen.tar` |

!!! next "Siguiente capítulo"
    Ya tienes tus propias imágenes. En **[Almacenamiento y redes](./storage-networks.md)** aprenderás a hacer que los datos **persistan** (volúmenes) y a que los contenedores **se hablen entre sí** (redes y DNS por nombre).
