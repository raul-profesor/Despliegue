# Compose

Crear una aplicación con varios contenedores a mano es tedioso: muchos `podman run` larguísimos, redes que crear, volúmenes que montar, el orden de arranque...

**Compose** es la solución: describes toda la aplicación en **un fichero YAML** y la levantas con un comando.

## El problema que resuelve

Imagina que tu aplicación tiene WordPress + MariaDB. Con comandos manuales:

```sh
# 1. Crear la red
podman network create app-net

# 2. Crear el volumen
podman volume create wp-data
podman volume create db-data

# 3. Levantar la base de datos
podman run -d --name db --network app-net \
  -v db-data:/var/lib/mysql \
  -e MARIADB_ROOT_PASSWORD=secreto \
  -e MARIADB_DATABASE=wordpress \
  docker.io/library/mariadb:11

# 4. Levantar WordPress
podman run -d --name web --network app-net \
  -v wp-data:/var/www/html \
  -e WORDPRESS_DB_HOST=db \
  -e WORDPRESS_DB_USER=wordpress \
  -e WORDPRESS_DB_PASSWORD=secreto \
  -p 8080:80 \
  docker.io/library/wordpress:6
```

Funciona, pero:

* Si quieres cambiar una variable, hay que recrear el contenedor.
* Si quieres añadir un servicio más, hay que reescribir el comando.
* **El orden importa**: si WordPress arranca antes que MariaDB, falla.
* No hay forma de saber "qué forma parte de mi aplicación" y qué no.

Con Compose, todo eso vive en un fichero.

## Cómo funciona `podman compose`

!!! warning "Un detalle importante que confunde mucho"
    `podman compose` **no es una implementación de Compose**. Es un **envoltorio** (wrapper) que delega el trabajo en una herramienta externa:

* Si encuentra `docker-compose` (el de Docker), lo usa.
* Si no, usa `podman-compose` (un proyecto de Python).

Puedes forzar cuál se usa:

    ```sh
    export PODMAN_COMPOSE_PROVIDER=podman-compose
    ```

O configurarlo permanentemente en `~/.config/containers/containers.conf`:

    ```toml
    [engine]
    compose_providers = ["podman-compose"]
    ```

!!! tip "¿Cuál uso?"
    | Proveedor | Ventaja | Requisito |

|--|--|--|
| `docker-compose` (v2+) | Sigue la especificación Compose al detalle | Necesita el socket de Podman |
| `podman-compose` | No necesita socket, funciona en rootless puro | Python instalado |

Para empezar, `podman-compose` es lo más sencillo. Veremos el socket en la sección siguiente.

## Instalar un proveedor

**Opción A: `podman-compose` (Python)**

```sh
pipx install podman-compose
```

o con `pip`:

```sh
pip install --user podman-compose
```

Comprueba que está:

```sh
podman-compose --version
```

!!! example "Opción B: `docker-compose` v2 (el oficial)"
    Descárgalo del [repositorio oficial de Docker](https://github.com/docker/compose/releases) o instálalo con tu gestor de paquetes.

Este es el que necesitas si tu `compose.yaml` usa características avanzadas.

## El socket de la API de Docker

**¿Por qué esto es importante?**

Muchas herramientas **no ejecutan el comando `docker`**: hablan directamente con el motor a través de una **API REST** sobre un socket Unix.

Ejemplos: `docker compose` (v2), plugins de IDE (VS Code, IntelliJ), Testcontainers, Jenkins, GitLab CI...

Podman puede **hablar el idioma de Docker** en ese socket. Es lo que se llama la **API compatible con Docker**.

Este es el flujo cuando una herramienta externa habla con Podman:

```mermaid
flowchart LR
    subgraph Tools["Herramientas que hablan la API de Docker"]
        IDE["Plugins de IDE<br/>VS Code · IntelliJ"]
        TC["Testcontainers"]
        DC["docker compose v2"]
    end

    Env["Variable de entorno<br/><code>DOCKER_HOST=unix://$XDG_RUNTIME_DIR/<br/>podman/podman.sock</code>"]

    Socket["<b>podman.socket</b><br/>systemd mantiene el socket<br/><i>activación por socket</i>"]

    Svc["<b>podman system service</b><br/>API REST compatible con Docker<br/><i>se arranca SOLO si alguien llama</i>"]

    Store[("Almacén local de Podman<br/>~/.local/share/containers")]

    Tools -->|"leen DOCKER_HOST"| Env
    Env --> Socket
    Socket -->|"alguien conecta → systemd lo arranca"| Svc
    Svc --> Store

    classDef tool fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef pod fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef store fill:#f7fafc,stroke:#52606d,stroke-width:2px,color:#2d3748

    class IDE,TC,DC,Env tool
    class Socket,Svc pod
    class Store store
```

**Fíjate en "activación por socket"**

**No hay ningún proceso corriendo** hasta que una herramienta se conecta. Es lo que se llama *socket activation*:

1. `systemd` mantiene el socket abierto (es lo único que está siempre activo).
2. Cuando una herramienta se conecta, `systemd` arranca `podman system service`.
3. Cuando pasa un rato sin peticiones, el servicio se cierra solo.

Así consigues la compatibilidad con la API de Docker **sin tener un demonio permanente**. Es lo mejor de los dos mundos.

### Activar el socket

En modo rootless, el socket es de tu usuario:

**Activar el socket de usuario**

```sh
systemctl --user enable --now podman.socket
```

Salida:

```console
Created symlink /home/raul/.config/systemd/user/default.target.wants/podman.socket → /usr/lib/systemd/user/podman.socket.
```

Comprueba que está escuchando:

```sh
systemctl --user is-active podman.socket
```

```console
active
```

**Ver la ruta del socket**

```sh
podman info --format '{{.Host.RemoteSocket.Path}}'
```

```console
/run/user/1000/podman/podman.sock
```

**Apuntar las herramientas al socket**

```sh
export DOCKER_HOST=unix://${XDG_RUNTIME_DIR}/podman/podman.sock
```

Y comprueba que funciona:

```sh
curl -s --unix-socket "$XDG_RUNTIME_DIR/podman/podman.sock" http://d/_ping
```

```console
OK
```

!!! tip "Hazlo permanente"
    Añade la línea a tu `~/.bashrc`:

    ```sh
    echo 'export DOCKER_HOST=unix://${XDG_RUNTIME_DIR}/podman/podman.sock' >> ~/.bashrc
    source ~/.bashrc
    ```
    Con esto, `docker compose`, los plugins de tu IDE y Testcontainers hablarán con Podman sin que tengas que cambiar nada más.

!!! danger "El socket rootless es seguro"
    A diferencia del socket de Docker (que requiere el grupo `docker` = root), el socket rootless de Podman **solo lo puede usar tu usuario**. Es una ventaja real del modo rootless.

El equivalente con privilegios de root (`/run/podman/podman.sock`) sí es peligroso, porque quien lo use controla la máquina.

## El fichero `compose.yaml`

### Estructura

Un fichero Compose tiene tres secciones principales:

```yaml
services:      # los contenedores
volumes:       # los volúmenes con nombre
networks:      # las redes
```

Y así se relacionan entre sí:

```mermaid
flowchart TD
    subgraph File["compose.yaml"]
        S["<b>services:</b><br/>db · web<br/><i>cada una = un contenedor</i>"]
        V["<b>volumes:</b><br/>db-data · wp-data"]
        N["<b>networks:</b><br/>app-net"]
    end

    S -->|"volumes: db-data:/var/lib/mysql"| V
    S -->|"networks: app-net"| N
    S -->|"depends_on: db"| S

    Out["<b>podman compose up -d</b>"] --> C1["contenedor<br/><b>miapp_db_1</b>"]
    Out --> C2["contenedor<br/><b>miapp_web_1</b>"]
    Out --> Vol2["volumen<br/><b>miapp_db-data</b>"]
    Out --> Net2["red<br/><b>miapp_app-net</b>"]

    C1 --> Vol2
    C2 --> Net2
    C1 --> Net2

    Note["El nombre real lleva el prefijo<br/>del <b>proyecto</b> (= carpeta)<br/><code>-p miapp</code> lo cambia"]

    classDef sec fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef res fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef note fill:#fffaf0,stroke:#b7791f,stroke-width:2px,color:#7b341e

    class S,V,N sec
    class C1,C2,Vol2,Net2,Out res
    class Note note
```

!!! tip "El nombre del proyecto"
    Compose usa el **nombre del directorio** donde está el fichero como nombre de proyecto, y le pone ese prefijo a todos los recursos.

Si el directorio se llama `miapp`, los contenedores serán `miapp_db_1` y `miapp_web_1`, y el volumen `miapp_db-data`.

Puedes fijar el nombre tú:

    ```sh
    podman compose -p miproyecto up -d
    ```

### Un ejemplo completo y comentado

**`compose.yaml` de WordPress + MariaDB**

```yaml
services:
  db:
    image: docker.io/library/mariadb:11
    # Los datos viven en un volumen, no en el contenedor
    volumes:
      - db-data:/var/lib/mysql
    environment:
      MARIADB_ROOT_PASSWORD: ${DB_ROOT_PASSWORD}
      MARIADB_DATABASE: ${DB_NAME}
      MARIADB_USER: ${DB_USER}
      MARIADB_PASSWORD: ${DB_PASSWORD}
    # La base de datos NO se publica: solo la usa la red interna
    networks:
      - app-net
    healthcheck:
      test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  web:
    image: docker.io/library/wordpress:6-apache
    depends_on:
      db:
        condition: service_healthy
    ports:
      - "8080:80"
    environment:
      WORDPRESS_DB_HOST: db
      WORDPRESS_DB_NAME: ${DB_NAME}
      WORDPRESS_DB_USER: ${DB_USER}
      WORDPRESS_DB_PASSWORD: ${DB_PASSWORD}
    volumes:
      - wp-data:/var/www/html
    networks:
      - app-net
    restart: unless-stopped

volumes:
  db-data:
  wp-data:

networks:
  app-net:
```

### Las secciones, una a una

#### `services`

Cada entrada de `services` es un contenedor. La clave es el **nombre del servicio**, que se usa como:

* El prefijo del nombre del contenedor (`app-db-1`).
* El **nombre DNS** dentro de la red. Por eso `WORDPRESS_DB_HOST: db` funciona.

**Las opciones más usadas de un servicio**

```yaml
services:
  web:
    image: docker.io/library/nginx:1.29-alpine   # qué imagen
    container_name: mi-nginx                   # nombre exacto (opcional)
    command: ["nginx", "-g", "daemon off;"]    # sobrescribe el CMD
    entrypoint: ["/docker-entrypoint.sh"]       # sobrescribe el ENTRYPOINT
    working_dir: /app                          # directorio de trabajo
    user: "1000:1000"                          # usuario
    ports:                                     # puertos publicados
      - "8080:80"
    environment:                               # variables de entorno
      - DEBUG=1
    env_file:                                  # variables desde un fichero
      - .env
    volumes:                                   # montajes
      - ./html:/usr/share/nginx/html:ro
      - datos:/var/lib/data
    networks:
      - app-net
    depends_on:
      - db
    restart: unless-stopped                    # política de reinicio
    healthcheck:                               # comprobación de salud
      test: ["CMD", "curl", "-f", "http://localhost/"]
      interval: 30s
      timeout: 3s
      retries: 3
    deploy:                                    # límites (con swarm/compose)
      resources:
        limits:
          memory: 512M
    labels:
      com.example.descripcion: "Servidor web"
```

!!! tip "El `depends_on` con condición"
    ```yaml
    depends_on:
    db:
    condition: service_healthy
    ```

Esto es **mucho mejor** que un simple `depends_on: [db]`:

* `depends_on: [db]` → solo espera a que el contenedor **exista**, no a que la BBDD esté lista. La app fallará al arrancar.
* `condition: service_healthy` → espera a que el **healthcheck** de la BBDD devuelva OK.

Por eso en el ejemplo de arriba definimos un `healthcheck` en `db`.

!!! warning "En Podman rootless, los healthchecks necesitan systemd"
    En algunos sistemas, los healthchecks solo funcionan si el contenedor está bajo la supervisión de `systemd` (que es el caso de los contenedores de Compose gestionados por systemd, pero no siempre de los launched a mano).

Si tu `condition: service_healthy` se queda esperando eternamente, quítalo y usa solo `depends_on: [db]`.

#### `volumes`

Los volúmenes con nombre se declaran aquí. El nombre real que se crea lleva el prefijo del **nombre del proyecto** (el directorio donde está el fichero):

```yaml
volumes:
  db-data:      # se llamará "miapp_db-data"
  wp-data:
```

**Ver los volúmenes reales**

```sh
podman volume ls
```

```console
NAME                VOLUME NAME
miapp_db-data       miapp_db-data
miapp_wp-data       miapp_wp-data
```

#### `networks`

Igual que los volúmenes, las redes con nombre se declaran aquí:

```yaml
networks:
  app-net:
```

Se creará una red llamada `miapp_app-net`.

!!! tip "El nombre del proyecto"
    Compose usa el **nombre del directorio** como nombre de proyecto. Por eso los recursos se llaman `miapp_db-data`.

Puedes fijar el nombre explícitamente:

        ```sh
        podman compose -p mi-proyecto up -d
        ```

o con la variable de entorno `COMPOSE_PROJECT_NAME`.

### Variables de entorno: `${...}`

El fichero `compose.yaml` puede usar variables de entorno. Compose las lee de:

1. El entorno actual de tu shell.
2. Un fichero `.env` en el mismo directorio.

**El fichero `.env`**

```text
# .env
DB_ROOT_PASSWORD=secreto-root
DB_NAME=wordpress
DB_USER=wordpress
DB_PASSWORD=secreto
```

!!! example "Uso en el compose.yaml"
    ```yaml
    environment:
    MARIADB_ROOT_PASSWORD: ${DB_ROOT_PASSWORD}
    MARIADB_DATABASE: ${DB_NAME}
    MARIADB_USER: ${DB_USER}
    MARIADB_PASSWORD: ${DB_PASSWORD}
    ```

!!! danger "¡Cuidado con el fichero `.env` en Git!"
    Añade esto a tu `.gitignore`:

    ```text
    .env
    ```

Y si ya lo has subido, **cambia las contraseñas**. Git guarda el historial para siempre.

!!! tip "Valores por defecto"
    Puedes poner un valor por defecto:

    ```yaml
    MARIADB_ROOT_PASSWORD: ${DB_ROOT_PASSWORD:-secreto}
    ```

Si la variable no está definida, usa `secreto`.

### `build`: construir tus propias imágenes

Compose puede construir las imágenes por ti:

!!! example "Construir desde el `Containerfile`"
    ```yaml
    services:
    api:
    build:
    context: ./api
    dockerfile: Containerfile
    args:
    - VERSION=1.0
    image: mi-api:${VERSION:-latest}
    ports:
    - "8080:8000"
    ```

| Opción | Significado |
|--|--|
| `context` | La carpeta con el código |
| `dockerfile` | El nombre del fichero de construcción (por defecto busca `Dockerfile` o `Containerfile`) |
| `args` | Parámetros `ARG` del `Containerfile` |

!!! warning "Si usas `docker-compose` (v2), solo busca `Dockerfile`"
    La versión oficial de Docker Compose busca `Dockerfile` por defecto. Si tu fichero se llama `Containerfile`, indícalo **explícitamente** con la clave `dockerfile:` (como en el ejemplo).

`podman-compose` sí busca ambos.

## Los comandos de Compose

**Levantar la aplicación**

```sh
podman compose up -d
```

Salida:

```console
Creating network miapp_app-net
Creating volume "miapp_db-data" with local driver
Creating volume "miapp_wp-data" with local driver
Creating miapp_db_1 ... done
Creating miapp_web_1 ... done
```

El `-d` es el mismo "segundo plano" que en `podman run`.

!!! example "Ver el estado"
    ```sh
    podman compose ps
    ```

    ```console
    NAME           IMAGE                              COMMAND                 SERVICE   CREATED          STATUS          PORTS
    miapp_db_1     docker.io/library/mariadb:11        "docker-entrypoint.s…"   db        10 seconds ago   Up 10 seconds
    miapp_web_1    docker.io/library/wordpress:6-apache "apache2-foreground"    web       8 seconds ago    Up 8 seconds    0.0.0.0:8080->80/tcp
    ```

!!! tip "La diferencia con `podman ps`"
    * `podman ps` → **todos** los contenedores de tu usuario.
    * `podman compose ps` → **solo** los de esta aplicación.

Y fíjate en los nombres: `miapp_db_1` = `<proyecto>_<servicio>_<número>`.
!!! example "Ver los logs"
    ```sh
    podman compose logs -f
    ```

Ver los de un solo servicio:

    ```sh
    podman compose logs -f web
    ```

!!! tip "Sin `-f`"
    `podman compose logs` (sin `-f`) muestra todo y sale. Es lo que quieres para guardar la salida en un fichero o buscar un error concreto.

**Reconstruir y relanzar**

```sh
podman compose up -d --build
```

Esto **reconstruye las imágenes** y recrea los contenedores. Es lo que haces después de cambiar tu código.

**Parar**

```sh
podman compose stop
```

Los contenedores se quedan, pero parados.

**Borrar**

```sh
podman compose down
```

Esto borra los **contenedores** y las **redes** que creó, pero **NO** los volúmenes:

```console
Removing network miapp_app-net
```

!!! danger "Borrar también los volúmenes"

    ```sh
    podman compose down -v
    ```

Esto **borra los datos**. Tu base de datos desaparece.

**Regla:** `down` para parar, `down -v` solo cuando quieras empezar de cero.

**Ejecutar un comando en un servicio**

```sh
podman compose exec web bash
```

O un comando puntual:

```sh
podman compose exec db mariadb -u root -psecreto -e "SHOW DATABASES;"
```

!!! example "Escalar un servicio"
    Si tu servicio tiene un puerto **interno** (no publicado), puedes correr varias instancias:

    ```yaml
    services:
    worker:
    image: mi-worker:1.0
    command: ["python", "worker.py"]
    # sin 'ports:' para poder escalarlo
    ```

    ```sh
    podman compose up -d --scale worker=3
    ```

    ```console
    Scaling worker=3
    ```

!!! warning "No puedes escalar un servicio con puertos publicados"
    Si el servicio publica un puerto fijo (`-p 8080:80`), no puedes correr varias instancias: la segunda no podría usar el mismo puerto del host.

Para escalarlo, usa un **rango** de puertos:

        ```yaml
        ports:
          - "8080-8083:80"
        ```

### Comandos útiles de Compose

| Quiero... | Comando |
|--|--|
| Levantar en segundo plano | `podman compose up -d` |
| Levantar reconstruyendo | `podman compose up -d --build` |
| Ver el estado | `podman compose ps` |
| Ver los logs | `podman compose logs -f [servicio]` |
| Parar | `podman compose stop` |
| Borrar (conserva datos) | `podman compose down` |
| Borrar (incluye datos) | `podman compose down -v` |
| Entrar en un servicio | `podman compose exec web bash` |
| Escalar | `podman compose up -d --scale svc=N` |
| Configuración resuelta | `podman compose config` |

!!! tip "`podman compose config`: elDebugger del YAML"
    Este comando te muestra el fichero Compose **ya resuelto**: todas las variables sustituidas, los valores por defecto aplicados, todo expandido.

    ```sh
    podman compose config
    ```

Es **imprescindible** cuando algo no arranca: te dice exactamente qué valores ha usado de verdad.
**Construir sin arrancar**

Si solo quieres construir las imágenes sin levantar nada:

```sh
podman compose build
```

Útil en una pipeline de CI/CD.

## Un proyecto completo de ejemplo

Vamos a montar una aplicación completa con **tres servicios**: una API en Flask, una base de datos PostgreSQL y un proxy inverso Nginx.

### Estructura

```text
mi-proyecto/
├── compose.yaml
├── .env
├── .env.example
├── api/
│   ├── Containerfile
│   ├── app.py
│   └── requirements.txt
└── proxy/
    └── nginx.conf
```

### `compose.yaml`

**Aplicación de tres servicios**

```yaml
services:
  db:
    image: docker.io/library/postgres:16-alpine
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    networks:
      - back
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER} -d ${DB_NAME}"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  api:
    build: ./api
    image: mi-api:1.0
    environment:
      DATABASE_URL: postgresql://${DB_USER}:${DB_PASSWORD}@db:5432/${DB_NAME}
    depends_on:
      db:
        condition: service_healthy
    networks:
      - back
    restart: unless-stopped

  proxy:
    image: docker.io/library/nginx:alpine
    ports:
      - "8080:80"
    volumes:
      - ./proxy/nginx.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      - api
    networks:
      - front
      - back
    restart: unless-stopped

volumes:
  pgdata:

networks:
  front:
  back:
```

### `.env`

**Las variables**

```text
DB_NAME=miapp
DB_USER=miapp
DB_PASSWORD=una-contrasena-larga
```

### `proxy/nginx.conf`

**El proxy inverso**

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### `api/Containerfile`

**La imagen de la API**

```dockerfile
FROM docker.io/library/python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
USER 1000

EXPOSE 8000
CMD ["python", "app.py"]
```

### `api/app.py`

**La aplicación**

```python
import os
from flask import Flask, jsonify
import psycopg2

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(os.environ["DATABASE_URL"])

@app.route("/")
def index():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()[0]
    conn.close()
    return jsonify(status="ok", postgres=version)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
```

### Lanzarlo

**Todo el ciclo de vida**

```sh
cd ~/labs/mi-proyecto

# 1. Construir
podman compose build

# 2. Levantar
podman compose up -d

# 3. Ver el estado
podman compose ps

# 4. Ver los logs
podman compose logs -f

# 5. Probar
curl http://localhost:8080
```

```console
{
  "postgres": "PostgreSQL 16.4 ...",
  "status": "ok"
}
```

!!! tip "Parar y borrar"
    ```sh
    podman compose down       # para, conserva los datos
    podman compose down -v    # para y borra también los datos
    ```

## Docker Compose vs Podman Compose

| Tema | `docker compose` | `podman compose` |
|--|--|--|
| Implementación | La oficial de Docker | Wrapper que usa `docker-compose` o `podman-compose` |
| Motor | Docker | Podman |
| Ficheros de build | `Dockerfile` (por defecto) | `Dockerfile` o `Containerfile` |
| Socket | `/var/run/docker.sock` | `podman.sock` (hay que configurarlo) |
| Rootless | No (necesita el grupo `docker`) | **Sí, de serie** |

!!! tip "La migración es painless"
    Tu `docker-compose.yml` **funciona tal cual** en Podman. Lo único que cambia es el nombre del fichero de build (si usas `Containerfile`, indícalo con `dockerfile:`) y el socket.

## Resumen

| Quiero... | Comando |
|--|--|
| Levantar la aplicación | `podman compose up -d` |
| Reconstruir y relanzar | `podman compose up -d --build` |
| Ver el estado | `podman compose ps` |
| Ver logs | `podman compose logs -f` |
| Ver la config resuelta | `podman compose config` |
| Entrar en un servicio | `podman compose exec web bash` |
| Parar | `podman compose stop` |
| Borrar | `podman compose down` |
| Borrar con los datos | `podman compose down -v` |

!!! next "Siguiente capítulo"
    Ya puedes desplegar aplicaciones completas. En **[Quadlets](./quadlets.md)** entraremos en la parte más avanzada: convertir contenedores en **servicios nativos de `systemd`**, con autoarranque, reinicio automático, logs en el journal y actualizaciones automáticas de imagen.
