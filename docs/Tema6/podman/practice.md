# Práctica guiada

Aquí es donde todo lo aprendido cobra sentido. Vamos a construir una aplicación real, paso a paso, y luego te dejo una batería de retos para que lo hagas tú.

**Cómo usar esta práctica**

* Los **pasos 1 a 7** son guiados: están pensados para que los sigas tal cual y veas cómo encaja cada pieza.
* La sección **Retos** es para que trabajes con autonomía. Intenta hacerlos **sin mirar** los apuntes y vuelve a ellos si te atascas.

Al final tienes un **checklist de comprobación** para verificar que lo has hecho todo bien.

## El proyecto: una tienda online

Vamos a desplegar una aplicación de ejemplo con esta arquitectura:

```mermaid
graph LR
    Cliente["Navegador<br/>http://localhost:8080"]

    subgraph FRONT["Red front · red pública"]
        Proxy["proxy<br/><b>nginx:alpine</b><br/>:80 → :8000"]
    end

    subgraph BACK["Red back · red interna (aislada)"]
        API["api<br/><b>tienda-api:1.0</b><br/>Flask :8000"]
        DB[("db<br/><b>postgres:16-alpine</b><br/>:5432")]
        REDIS[("redis<br/><b>redis:7-alpine</b><br/>:6379")]
    end

    Cliente -->|"HTTP :8080"| Proxy
    Proxy -->|"/api/ → api:8000"| API
    API -->|"SQL · db:5432"| DB
    API -->|"caché · redis:6379"| REDIS

    DB --- V1[("volumen<br/>pgdata")]
    REDIS --- V2[("volumen<br/>redisdata")]

    classDef exp fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef dat fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d
    classDef vol fill:#f7fafc,stroke:#52606d,stroke-dasharray: 4 3,color:#2d3748
    classDef cli fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365

    class Proxy,API exp
    class DB,REDIS dat
    class V1,V2 vol
    class Cliente cli
```

Los contenedores en detalle:

| Servicio | Imagen | Puerto interno | Puerto publicado | Función |
|--|--|--|--|--|
| `proxy` | `nginx:alpine` | 80 | **8080** | Único punto de entrada. Filtra y reparte. |
| `api` | `tienda-api:1.0` | 8000 | — | Lógica de negocio. Consulta la BBDD y la caché. |
| `db` | `postgres:16-alpine` | 5432 | — | Base de datos. Persistida en el volumen `pgdata`. |
| `redis` | `redis:7-alpine` | 6379 | — | Caché de consultas. Persistida en el volumen `redisdata`. |

!!! danger "La regla de oro de este diseño"
    **Solo `proxy` publica un puerto hacia el host.** Los otros tres servicios viven en la red `back` y **no son accesibles desde fuera** ni desde la red `front`.

    Esto significa que aunque alguien compromise la aplicación Flask, **no puede alcanzar la base de datos** directamente. Solo puede usar lo que la API expone.

    Lo comprobarás en el [Paso 11](#paso-11-comprobar-el-aislamiento).

**Por qué dos redes y no una**

Si los cuatro estuvieran en la misma red, un contenedor comprometido podría hablar con la base de datos **saltándose la API**, y así saltarse toda la lógica de negocio y de validación.

Separarlas es lo que se llama **segmentación** y es una práctica básica de seguridad.

---

# Fase 1: Preparación

## Paso 1: Comprobar el entorno

Antes de empezar, verifica que todo está en su sitio:

**Comprobación del entorno**

```sh
# Versión de Podman
podman --version

# Modo rootless
podman info --format 'rootless={{.Host.Security.Rootless}}'

# Rango de UIDs
grep "^$USER:" /etc/subuid
```

Todo debe salir bien. Si algo falla, vuelve al capítulo de [Instalación](./installation.md).

## Paso 2: Crear la estructura del proyecto

**Crear las carpetas**

```sh
mkdir -p ~/labs/tienda/{api,proxy}
cd ~/labs/tienda
```

Estructura final:

```text
~/labs/tienda/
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

## Paso 3: Descargar las imágenes por adelantado

Descargar las imágenes **antes** de crear los contenedores ahorra mucho tiempo y evita sorpresas.

**Descargar todas las imágenes**

```sh
podman pull docker.io/library/nginx:alpine
podman pull docker.io/library/postgres:16-alpine
podman pull docker.io/library/redis:7-alpine
podman pull docker.io/library/python:3.12-slim
```

Comprueba:

```sh
podman images
```

```console
REPOSITORY                          TAG         IMAGE ID       CREATED         SIZE
docker.io/library/nginx             alpine     a1b2c3d4e5f6   3 weeks ago     47.8 MB
docker.io/library/postgres          16-alpine  b2c3d4e5f6a7   2 weeks ago     243 MB
docker.io/library/python            3.12-slim  c3d4e5f6a7b8   4 weeks ago     125 MB
docker.io/library/redis             7-alpine   d4e5f6a7b8c9   3 weeks ago     13.1 MB
```

---

# Fase 2: La aplicación

## Paso 4: Escribir la API

### `api/requirements.txt`

**Dependencias**

```text
flask==3.1.0
psycopg2-binary==2.9.10
redis==5.2.1
```

### `api/app.py`

**El código de la API**

```python
import os
import time
from flask import Flask, jsonify, request
import psycopg2
import redis as redis_lib

app = Flask(__name__)

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "port": os.environ.get("DB_PORT", "5432"),
    "user": os.environ.get("DB_USER", "tienda"),
    "password": os.environ.get("DB_PASSWORD", "secreto"),
    "dbname": os.environ.get("DB_NAME", "tienda"),
}

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")

def get_db():
    return psycopg2.connect(**DB_CONFIG)

def get_cache():
    return redis_lib.from_url(REDIS_URL, decode_responses=True)

@app.route("/")
def index():
    return jsonify(servicio="api", version="1.0")

@app.route("/api/productos")
def productos():
    cache = get_cache()
    cached = cache.get("productos")
    if cached:
        return jsonify(products=json.loads(cached), cache="HIT")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, precio FROM productos ORDER BY id")
    filas = cur.fetchall()
    conn.close()

    resultado = [
        {"id": f[0], "nombre": f[1], "precio": float(f[2])} for f in filas
    ]
    cache.setex("productos", 60, json.dumps(resultado))
    return jsonify(products=resultado, cache="MISS")

@app.route("/api/productos/<int:pid>")
def producto(pid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, precio FROM productos WHERE id = %s", (pid,))
    fila = cur.fetchone()
    conn.close()
    if fila is None:
        return jsonify(error="no encontrado"), 404
    return jsonify(id=fila[0], nombre=fila[1], precio=float(fila[2]))

@app.route("/api/health")
def health():
    estado = {"api": "ok"}
    try:
        conn = get_db()
        conn.close()
        estado["db"] = "ok"
    except Exception as e:
        estado["db"] = f"error: {e}"
    try:
        get_cache().ping()
        estado["redis"] = "ok"
    except Exception as e:
        estado["redis"] = f"error: {e}"
    return jsonify(estado)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
```

### `api/Containerfile`

**La imagen de la API**

```dockerfile
FROM docker.io/library/python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Primero las dependencias (aprovecha la caché)
COPY requirements.txt .
RUN pip install -r requirements.txt

# Después el código
COPY . .

# Usuario sin privilegios
RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/')" || exit 1

CMD ["python", "app.py"]
```

**Construir la imagen y probarla**

```sh
cd ~/labs/tienda/api
podman build -t tienda-api:1.0 .
```

Salida:

```console
STEP 1/8: FROM docker.io/library/python:3.12-slim
STEP 2/8: ENV PYTHONUNBUFFERED=1 ...
STEP 3/8: WORKDIR /app
STEP 4/8: COPY requirements.txt .
STEP 5/8: RUN pip install -r requirements.txt
STEP 6/8: COPY . .
STEP 7/8: RUN useradd --create-home --uid 1000 appuser
STEP 8/8: USER appuser
STEP 9/9: EXPOSE 8000
STEP 9/9: HEALTHCHECK ...
STEP 9/9: CMD ["python", "app.py"]
--> 7d3f2e1a0b9c
Successfully tagged localhost/tienda-api:1.0
```

Pruébala rápido:

```sh
podman run --rm -p 8080:8000 tienda-api:1.0
```

Y en otra terminal:

```sh
curl http://localhost:8080/
```

```console
{"servicio":"api","version":"1.0"}
```

Perfecto. La API funciona (aunque sin base de datos todavía).

## Paso 5: Escribir el proxy inverso

### `proxy/nginx.conf`

**La configuración de Nginx**

```nginx
server {
    listen 80;
    server_name _;

    # La API
    location /api/ {
        proxy_pass http://api:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # La página de estado
    location = /salud {
        proxy_pass http://api:8000/api/health;
        proxy_set_header Host $host;
    }

    # El frontend (por ahora, un HTML estático)
    location / {
        root /usr/share/nginx/html;
        index index.html;
    }
}
```

### El HTML del frontend

**Crear el frontend estático**

```sh
cat > ~/labs/tienda/proxy/index.html <<'EOF'
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Tienda</title>
    <style>
        body { font-family: system-ui, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }
        h1 { color: #0d9488; }
        table { border-collapse: collapse; width: 100%; margin-top: 20px; }
        th, td { border: 1px solid #cbd2d9; padding: 8px 12px; text-align: left; }
        th { background: #f7fafc; }
        .cache { color: #52606d; font-size: 0.9em; }
    </style>
</head>
<body>
 <h1> Tienda</h1>
    <p>Productos del catálogo:</p>
    <table id="tabla">
        <thead><tr><th>ID</th><th>Nombre</th><th>Precio (€)</th></tr></thead>
        <tbody></tbody>
    </table>
    <p class="cache" id="cache"></p>

    <script>
    async function cargar() {
        const r = await fetch('/api/productos');
        const d = await r.json();
        const tbody = document.querySelector('#tabla tbody');
        tbody.innerHTML = d.products.map(p =>
            `<tr><td>${p.id}</td><td>${p.nombre}</td><td>${p.precio.toFixed(2)}</td></tr>`
        ).join('');
        document.getElementById('cache').textContent =
            `Respuesta servida desde: ${d.cache}`;
    }
    cargar();
    </script>
</body>
</html>
EOF
```

## Paso 6: Configurar el inicio de la base de datos

PostgreSQL necesita un script que cree la tabla y los datos iniciales. Lo montamos desde el host.

**Crear el script de inicialización**

```sh
mkdir -p ~/labs/tienda/db-init
cat > ~/labs/tienda/db-init/01-init.sql <<'EOF'
CREATE TABLE IF NOT EXISTS productos (
    id      SERIAL PRIMARY KEY,
    nombre  VARCHAR(100) NOT NULL,
    precio  NUMERIC(10,2) NOT NULL,
    creado  TIMESTAMP DEFAULT NOW()
);

INSERT INTO productos (nombre, precio) VALUES
    ('Teclado mecánico', 89.90),
    ('Ratón ergonómico', 34.50),
    ('Monitor 27"', 249.00),
    ('Auriculares ANC', 179.99),
    ('Portátil 14"', 1199.00)
ON CONFLICT DO NOTHING;
EOF
```

## Paso 7: Escribir el `compose.yaml`

**El fichero Compose completo**

```sh
cat > ~/labs/tienda/compose.yaml <<'EOF'
services:
  proxy:
    image: docker.io/library/nginx:alpine
    container_name: tienda-proxy
    ports:
      - "8080:80"
    volumes:
      - ./proxy/nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./proxy/index.html:/usr/share/nginx/html/index.html:ro
    depends_on:
      - api
    networks:
      - front
      - back
    restart: unless-stopped

  api:
    build: ./api
    image: tienda-api:1.0
    container_name: tienda-api
    environment:
      DB_HOST: db
      DB_PORT: "5432"
      DB_USER: ${DB_USER}
      DB_PASSWORD: ${DB_PASSWORD}
      DB_NAME: ${DB_NAME}
      REDIS_URL: redis://redis:6379/0
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_started
    networks:
      - back
    restart: unless-stopped

  db:
    image: docker.io/library/postgres:16-alpine
    container_name: tienda-db
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./db-init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER} -d ${DB_NAME}"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s
    networks:
      - back
    restart: unless-stopped

  redis:
    image: docker.io/library/redis:7-alpine
    container_name: tienda-redis
    command: ["redis-server", "--appendonly", "yes"]
    volumes:
      - redisdata:/data
    networks:
      - back
    restart: unless-stopped

volumes:
  pgdata:
  redisdata:

networks:
  front:
  back:
EOF
```

### Las variables de entorno

**Crear el `.env`**

```sh
cat > ~/labs/tienda/.env <<'EOF'
DB_NAME=tienda
DB_USER=tienda
DB_PASSWORD=una-contrasena-mas-larga
EOF
```

Y el `.env.example` (sin secretos, para Git):

```sh
cat > ~/labs/tienda/.env.example <<'EOF'
DB_NAME=tienda
DB_USER=tienda
DB_PASSWORD=cambia-esto
EOF
```

!!! danger "No subas el `.env` a Git"

    ```sh
    cat > ~/labs/tienda/.gitignore <<'EOF'
    .env
    __pycache__/
    *.pyc
    .git/
    EOF
    ```

---

# Fase 3: Desplegar

Antes de lanzar nada, ten claro el orden en el que `systemd` (o Compose) va a levantar las piezas. Las dependencias son el motivo por el que hay que esperar a la base de datos:

```mermaid
graph TD
    Start(["podman compose up -d --build"]) --> Build["Construir imagen<br/><b>tienda-api:1.0</b>"]
    Build --> Net["Crear redes<br/><b>front</b> · <b>back</b>"]
    Net --> Vol["Crear volúmenes<br/><b>pgdata</b> · <b>redisdata</b>"]
    Vol --> Redis["Levantar <b>redis</b><br/>6379"]
    Vol --> DB["Levantar <b>db</b><br/>PostgreSQL 16"]
    DB --> Init["Ejecutar <b>01-init.sql</b><br/>crea tabla + datos"]
    Init --> Health{"healthcheck<br/>pg_isready"}
    Health -->|"OK"| API["Levantar <b>api</b><br/>Flask :8000"]
    Health -->|"FALLO"| Retry["Reintentar"]
    Retry --> DB
    API --> Proxy["Levantar <b>proxy</b><br/>nginx :80"]
    Proxy --> Ready(["Aplicación lista<br/>http://localhost:8080"])

    classDef ok fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d
    classDef wait fill:#fffaf0,stroke:#b7791f,stroke-width:2px,color:#7b341e
    classDef start fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef err fill:#fff5f5,stroke:#c53030,stroke-width:2px,color:#742a2a

    class Ready,Init ok
    class Health wait
    class Start,Build start
    class Retry err
```

**Fíjate en el healthcheck**

La base de datos se lanza **antes** que la API, pero eso no basta: PostgreSQL tarda unos segundos en aceptar conexiones. Por eso usamos `condition: service_healthy` en `depends_on`, que espera a que el healthcheck (`pg_isready`) devuelva OK.

Sin esa condición, la API arrancaría, intentaría conectar y **fallaría**.

## Paso 8: Levantar la aplicación

**Construir y arrancar**

```sh
cd ~/labs/tienda
podman compose up -d --build
```

Salida:

```console
Creating network tienda_front
Creating network tienda_back
Creating volume "tienda_pgdata" with local driver
Creating volume "tienda_redisdata" with local driver
Creating tienda_proxy_1 ... done
Creating tienda_api_1 ... done
Creating tienda_db_1 ... done
Creating tienda_redis_1 ... done
```

## Paso 9: Verificar que todo está en pie

**Comprobar el estado**

```sh
podman compose ps
```

```console
NAME              IMAGE                                   COMMAND                  SERVICE    CREATED          STATUS          PORTS
tienda_db_1       docker.io/library/postgres:16-alpine   "docker-entrypoint.s…"    db         20 seconds ago   Up 20 seconds
tienda_redis_1    docker.io/library/redis:7-alpine       "docker-entrypoint.s…"    redis      18 seconds ago   Up 18 seconds
tienda_api_1      localhost/tienda-api:1.0                "python app.py"           api        15 seconds ago   Up 15 seconds
tienda_proxy_1    docker.io/library/nginx:alpine         "nginx -g daemon off;"    proxy      10 seconds ago   Up 10 seconds   0.0.0.0:8080->80/tcp
```

**Comprobar los logs de la base de datos**

```sh
podman compose logs db
```

```console
tienda_db_1  | /usr/local/bin/docker-entrypoint.sh: ignoring /docker-entrypoint-initdb.d/*
tienda_db_1  | /usr/local/bin/docker-entrypoint.sh: running /docker-entrypoint-initdb.d/01-init.sql
tienda_db_1  | /usr/local/bin/docker-entrypoint.sh: 2026-12-16 10:15:33.123 UTC [1] LOG:  database system is ready to accept connections
```

Fíjate en que ha ejecutado nuestro `01-init.sql`.

## Paso 10: Probar la aplicación

**La página principal**

```sh
curl http://localhost:8080/
```

```console
<!DOCTYPE html>
<html lang="es">
...
```

Y en el navegador: [http://localhost:8080](http://localhost:8080)

Deberías ver la tabla con los 5 productos.

!!! example "La API a través del proxy"
    ```sh
    curl http://localhost:8080/api/productos
    ```

    ```console
    {"products":[{"id":1,"nombre":"Teclado mecánico","precio":89.9},{"id":2,"nombre":"Ratón ergonómico","precio":34.5},{"id":3,"nombre":"Monitor 27\"","precio":249.0},{"id":4,"nombre":"Auriculares ANC","precio":179.99},{"id":5,"nombre":"Portátil 14\"","precio":1199.0}],"cache":"MISS"}
    ```

!!! tip "Fíjate en el campo `cache`"
    La primera vez dice `MISS` (ha ido a la base de datos). La segunda debería decir `HIT` (servido desde Redis):

    ```sh
    curl http://localhost:8080/api/productos
    ```

    ```console
    {"products":[...],"cache":"HIT"}
    ```

¡La caché funciona!
Este es el recorrido completo de una petición, y de dónde sale el campo `cache`:

```mermaid
sequenceDiagram
    autonumber
    participant N as Navegador
    participant P as proxy<br/>(nginx)
    participant A as api<br/>(Flask)
    participant R as redis
    participant D as db<br/>(PostgreSQL)

    N->>P: GET /api/productos
    P->>A: proxy_pass → api:8000
    A->>R: GET productos
    alt Caché vacía (MISS)
        R-->>A: nil
        A->>D: SELECT id, nombre, precio
        D-->>A: 5 filas
        A->>R: SETEX productos 60
        A-->>P: productos + cache:MISS
    else Caché válida (HIT)
        R-->>A: productos en JSON
        A-->>P: productos + cache:HIT
    end
    P-->>N: respuesta HTTP 200
```

**Por qué la caché se invalida sola**

El `SETEX productos 60` guarda el resultado con **60 segundos de caducidad**. Así, cuando cambias un producto en la base de datos, en un minuto la web muestra el dato nuevo sin necesidad de borrar nada a mano.

Es el patrón **cache-aside**, el más habitual en aplicaciones reales.

**El endpoint de salud**

```sh
curl http://localhost:8080/salud
```

```console
{"api":"ok","db":"ok","redis":"ok"}
```

**Un producto concreto**

```sh
curl http://localhost:8080/api/productos/3
```

```console
{"id":3,"nombre":"Monitor 27\"","precio":249.0}
```

Y uno que no existe:

```sh
curl http://localhost:8080/api/productos/999
```

```console
{"error":"no encontrado"}
```

## Paso 11: Comprobar el aislamiento

Esta es la parte importante: **la base de datos no debe ser accesible desde fuera**.

**Intentar acceder a la BBDD desde el host**

```sh
podman run --rm --network host docker.io/library/postgres:16-alpine \
  pg_isready -h localhost -p 5432
```

```console
localhost:5432 - no response
```

¡Perfecto! No se puede llegar. La base de datos está **aislada** en la red `back`.

**Comprobar que desde la red back sí se puede**

```sh
podman run --rm --network tienda_back docker.io/library/postgres:16-alpine \
  pg_isready -h db -U tienda -d tienda
```

```console
db:5432 - accepting connections
```

Dentro de la red `back`, por nombre, funciona.

## Paso 12: Guardar y restaurar los datos

**Ver los volúmenes**

```sh
podman volume ls
```

```console
NAME                VOLUME NAME
tienda_pgdata       tienda_pgdata
tienda_redisdata    tienda_redisdata
```

**Una copia de seguridad**

```sh
podman run --rm -v tienda_pgdata:/datos:ro \
  -v ~/labs/tienda/backups:/backup \
  docker.io/library/postgres:16-alpine \
  tar czf /backup/pgdata.tar.gz -C /datos .
```

!!! warning "¡Cuidado con los volúmenes y SELinux!"
    En Fedora puede hacer falta el `:Z`. Si falla, prueba con:

    ```sh
    -v tienda_pgdata:/datos:ro,Z
    ```

Comprueba la copia:

```sh
ls -lh ~/labs/tienda/backups/
```

```console
-rw-r--r-- 1 raul raul 12K dic 16 10:20 pgdata.tar.gz
```

**Restaurar**

```sh
podman compose down -v      # esto BORRA los datos
podman compose up -d db
podman run --rm -v tienda_pgdata:/datos \
  -v ~/labs/tienda/backups:/backup:ro \
  docker.io/library/postgres:16-alpine \
  sh -c "cd /datos && tar xzf /backup/pgdata.tar.gz"
```

Y comprueba que los datos han vuelto:

```sh
podman compose up -d
curl http://localhost:8080/api/productos
```

---

# Fase 4: De Compose a Quadlets

La misma aplicación, pero **sin Compose**, como servicios de `systemd`. Esto es lo que harás en un servidor real.

!!! info "Qué vamos a conseguir"
    Vamos a convertir el `compose.yaml` en **8 ficheros Quadlet**. El resultado es equivalente, pero con una diferencia fundamental:

| | Compose | Quadlets |
|--|--|--|
| ¿Cómo arranca? | `podman compose up -d` (manual) | `systemctl --user start` |
| ¿Arranca solo al encender? | No, hay que lanzarlo | **Sí** |
| ¿Reinicia si se cae? | Con `restart:` | **Sí**, nativo |
| ¿Dónde están los logs? | `podman compose logs` | **En el journal** de systemd |
| ¿Se integra con otras unidades? | No | **Sí**, con `Requires=` y `After=` |

En la práctica, para **desarrollar** usarás Compose. Para **desplegar en un servidor**, Quadlets.
**El equivalente archivo a archivo**

| `compose.yaml` | Quadlet |
|--|--|
| `services.db` | `tienda-db.container` |
| `services.proxy` | `tienda-proxy.container` |
| `volumes.pgdata` | `tienda-pgdata.volume` |
| `networks.front` | `tienda-front.network` |
| `networks.back` | `tienda-back.network` |
| `depends_on` | `Requires=` + `After=` en `[Unit]` |
| `restart: unless-stopped` | `Restart=on-failure` en `[Service]` |
| `environment:` | `Environment=` en `[Container]` |
| `ports:` | `PublishPort=` en `[Container]` |

## Paso 13: Crear los Quadlets

**La carpeta**

```sh
mkdir -p ~/.config/containers/systemd
cd ~/.config/containers/systemd
```

### `tienda-front.network`

```ini
[Unit]
Description=Red pública de la tienda

[Network]
NetworkName=tienda-front
```

### `tienda-back.network`

```ini
[Unit]
Description=Red interna de la tienda

[Network]
NetworkName=tienda-back
```

### `tienda-pgdata.volume`

```ini
[Unit]
Description=Datos de PostgreSQL

[Volume]
VolumeName=tienda-pgdata
```

### `tienda-redisdata.volume`

```ini
[Unit]
Description=Datos de Redis

[Volume]
VolumeName=tienda-redisdata
```

### `tienda-db.container`

```ini
[Unit]
Description=Base de datos de la tienda
After=network-online.target
Wants=network-online.target
Requires=tienda-back.network
After=tienda-back.network

[Container]
Image=docker.io/library/postgres:16-alpine
ContainerName=tienda-db
Network=tienda-back.network
Volume=tienda-pgdata.volume:/var/lib/postgresql/data
Volume=/home/raul/labs/tienda/db-init:/docker-entrypoint-initdb.d:ro
Environment=POSTGRES_USER=tienda
Environment=POSTGRES_PASSWORD=una-contrasena-mas-larga
Environment=POSTGRES_DB=tienda
HealthCmd=pg_isready -U tienda -d tienda
HealthInterval=10s
HealthTimeout=5s
HealthRetries=5
HealthStartPeriod=10s
Notify=healthy

[Service]
Restart=on-failure
TimeoutStartSec=120

[Install]
WantedBy=default.target
```

### `tienda-redis.container`

```ini
[Unit]
Description=Caché Redis de la tienda
After=network-online.target
Requires=tienda-back.network
After=tienda-back.network

[Container]
Image=docker.io/library/redis:7-alpine
ContainerName=tienda-redis
Network=tienda-back.network
Volume=tienda-redisdata.volume:/data
Exec=redis-server --appendonly yes

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

### `tienda-api.container`

```ini
[Unit]
Description=API de la tienda
After=network-online.target
Requires=tienda-back.network
After=tienda-back.network
After=tienda-db.service
Requires=tienda-db.service

[Container]
Image=localhost/tienda-api:1.0
ContainerName=tienda-api
Network=tienda-back.network
PublishPort=127.0.0.1:8000:8000
Environment=DB_HOST=db
Environment=DB_PORT=5432
Environment=DB_USER=tienda
Environment=DB_PASSWORD=una-contrasena-mas-larga
Environment=DB_NAME=tienda
Environment=REDIS_URL=redis://redis:6379/0
HealthCmd=python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/')"
HealthInterval=15s
HealthTimeout=5s
HealthStartPeriod=20s
HealthRetries=3
Notify=healthy

[Service]
Restart=on-failure
TimeoutStartSec=120

[Install]
WantedBy=default.target
```

!!! tip "¿Por qué `PublishPort=127.0.0.1:8000:8000`?"
    En el Quadlet de la API publicamos el puerto **solo en localhost**, porque el proxy es el único que debe estar expuesto. Esta es una práctica de seguridad que conviene adquirir.

### `tienda-proxy.container`

```ini
[Unit]
Description=Proxy inverso de la tienda
After=network-online.target
Requires=tienda-front.network
After=tienda-front.network
After=tienda-api.service
Requires=tienda-api.service

[Container]
Image=docker.io/library/nginx:alpine
ContainerName=tienda-proxy
Network=tienda-front.network,tienda-back.network
PublishPort=8080:80
Volume=/home/raul/labs/tienda/proxy/nginx.conf:/etc/nginx/conf.d/default.conf:ro
Volume=/home/raul/labs/tienda/proxy/index.html:/usr/share/nginx/html/index.html:ro

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

## Paso 14: Arrancar con systemd

**Recargar y arrancar**

```sh
systemctl --user daemon-reload
systemctl --user start tienda-proxy
```

¿Por qué solo `tienda-proxy`? Porque `systemd` ve las dependencias (`Requires=`) y arrastra el resto.

!!! example "Ver el estado de todo"
    ```sh
    systemctl --user status tienda-proxy tienda-api tienda-db tienda-redis
    ```

    ```console
    ● tienda-proxy.service - Proxy inverso de la tienda
    Active: active (running) since Wed 2026-12-16 10:30:12 CET; 12s ago
    ● tienda-api.service - API de la tienda
    Active: active (running) since Wed 2026-12-16 10:30:11 CET; 13s ago
    ● tienda-db.service - Base de datos de la tienda
    Active: active (running) since Wed 2026-12-16 10:30:09 CET; 15s ago
    ● tienda-redis.service - Caché Redis de la tienda
    Active: active (running) since Wed 2026-12-16 10:30:09 CET; 15s ago
    ```

!!! tip "Mira el orden de arranque"
    `db` y `redis` primero, luego `api`, luego `proxy`. Exactamente el orden que definimos con `After=` y `Requires=`.
    Este es el **grafo de dependencias** que has construido sin dibujarlo. `systemd` lo lee y lo respeta:

```mermaid
graph TD
    Cmd(["systemctl --user start<br/>tienda-proxy"]) --> Proxy["tienda-proxy.service<br/><i>nginx:alpine</i>"]

    Proxy -->|"Requires + After"| API["tienda-api.service<br/><i>tienda-api:1.0</i>"]
    Proxy -->|"Requires + After"| FRONT["tienda-front.network"]

    API -->|"Requires + After"| DB["tienda-db.service<br/><i>postgres:16-alpine</i>"]
    API -->|"Requires + After"| BACK["tienda-back.network"]

    DB -->|"Requires + After"| PGDATA["tienda-pgdata.volume"]
    REDIS["tienda-redis.service<br/><i>redis:7-alpine</i>"] -->|"Requires + After"| BACK
    REDIS -->|"Requires + After"| REDISDATA["tienda-redisdata.volume"]
    DB -->|"Requires + After"| BACK

    Boot(["Arranque del equipo"]) -.->|"generador automático"| Proxy

    classDef svc fill:#e6fffb,stroke:#0d9488,stroke-width:2px,color:#134e4a
    classDef res fill:#f7fafc,stroke:#52606d,stroke-width:2px,color:#2d3748
    classDef act fill:#ebf4ff,stroke:#2b6cb0,stroke-width:2px,color:#2a4365
    classDef boot fill:#e6fffa,stroke:#2f855a,stroke-width:2px,color:#22543d

    class Proxy,API,DB,REDIS svc
    class FRONT,BACK,PGDATA,REDISDATA res
    class Cmd act
    class Boot boot
```

!!! danger "Fíjate en `tienda-api.service`"
    La API **depende** de la base de datos (`Requires=tienda-db.service`). Eso significa dos cosas:

* Al arrancar, la BBDD se levanta **antes**.
* Si paras la BBDD, **la API se para también**. No tiene sentido una API sin base de datos.

Por eso el orden en que los declaraste en el fichero es irrelevante: lo que manda son las dependencias, no la posición en el texto.

**Probar**

```sh
curl http://localhost:8080/api/productos
```

La misma aplicación, pero gestionada por `systemd`.

**Los logs, ahora en el journal**

```sh
journalctl --user -u tienda-api -f
```

Y todos los servicios a la vez:

```sh
journalctl --user -u tienda-api -u tienda-db -u tienda-proxy -f
```

## Paso 15: El linger

**Comprobar si está activo**

```sh
loginctl show-user $USER -p Linger
```

```console
Linger=no
```

**Activar el linger**

```sh
sudo loginctl enable-linger $USER
loginctl show-user $USER -p Linger
```

```console
Linger=yes
```

A partir de ahora, tus contenedores **siguen funcionando aunque cierres sesión**, y arrancarán solos al encender el equipo.

## Paso 16: Comprobar que sobrevive a un reinicio

**La prueba definitiva**

```sh
sudo reboot
```

Después de volver a iniciar sesión:

```sh
podman ps
```

```console
CONTAINER ID  IMAGE                                   STATUS         PORTS                    NAMES
a1b2c3d4e5f6  docker.io/library/nginx:alpine          Up 2 minutes  0.0.0.0:8080->80/tcp     tienda-proxy
b2c3d4e5f6a7  localhost/tienda-api:1.0                 Up 2 minutes  127.0.0.1:8000->8000/tcp tienda-api
c3d4e5f6a7b8  docker.io/library/postgres:16-alpine    Up 3 minutes                            tienda-db
d4e5f6a7b8c9  docker.io/library/redis:7-alpine        Up 3 minutes                            tienda-redis
```

Y comprueba que los datos siguen ahí:

```sh
curl http://localhost:8080/api/productos
```

Los contenedores arrancan solos y los datos persisten. Eso es todo lo que tenías que demostrar.

---

# Fase 5: Retos

Ahora te toca a ti. Cada reto tiene una dificultad indicada y su solución al final.

## Reto 1 — Añadir un servicio (fácil)

Añade un servicio `mailhog` (un servidor de correo de pruebas) a la aplicación:

* Imagen: `docker.io/library/mailhog/mailhog:latest`
* Debe estar en la red `back`.
* Accesible desde la API por el nombre `mailhog`.
* **No** debe publicarse en el host.

!!! example "Pista"
    Añade un servicio nuevo al `compose.yaml` y un `.container` en `~/.config/containers/systemd/`.

Recuerda: en el Quadlet, para que `api` encuentre a `mailhog`, los dos deben estar en la **misma red** (`tienda-back.network`).

## Reto 2 — Variables de entorno con `EnvironmentFile` (fácil)

La contraseña de la base de datos está escrita en texto plano dentro del `.container`. **Muévela** a un fichero de entorno con permisos restringidos.

**Pista**

```ini
[Container]
EnvironmentFile=/home/raul/.config/tienda.env
```

```sh
chmod 600 ~/.config/tienda.env
```

## Reto 3 — Healthcheck en la API (media)

La API expone un endpoint `/api/health`. Configura el Quadlet para que `systemd` lo use como healthcheck, de modo que si la API deja de responder, `systemd` la reinicie.

**Pista**

```ini
[Container]
HealthCmd=wget -qO- http://localhost:8000/api/health || exit 1
HealthInterval=15s
HealthTimeout=5s
HealthRetries=3
Notify=healthy
```

!!! tip "Wget no está en la imagen"
    La imagen `python:3.12-slim` **no** tiene `wget`. Usa Python:

    ```ini
    HealthCmd=python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1
    ```

## Reto 4 — Límites de recursos (media)

Limita la API a **256 MB** de RAM y **0.5 CPU**. Hazlo de las dos formas: con `PodmanArgs` y con las claves específicas.

**Pista**

```ini
[Container]
PodmanArgs=--memory=256m --cpus=0.5
```

Y comprueba:

```sh
podman stats tienda-api
```

## Reto 5 — Actualización automática (media)

Configura el servicio `tienda-redis` para que se actualice automáticamente cuando haya una versión nueva en el registro, y activa el timer correspondiente.

**Pista**

```ini
[Container]
AutoUpdate=registry
```

```sh
systemctl --user enable --now podman-auto-update.timer
podman auto-update --dry-run
```

## Reto 6 — Imagen multipaso (media)

Construye la imagen de la API en **dos etapas**: una que compile las dependencias y otra final que solo contenga el entorno virtual y el código.

**Pista**

```dockerfile
FROM docker.io/library/python:3.12-slim AS builder
RUN python -m venv /venv
ENV PATH="/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install -r requirements.txt

FROM docker.io/library/python:3.12-slim
COPY --from=builder /venv /venv
ENV PATH="/venv/bin:$PATH"
COPY . .
USER 1000
CMD ["python", "app.py"]
```

Compara los tamaños:

```sh
podman images | grep tienda-api
```

## Reto 7 — Autenticación (avanzado)

Protege la API con un **API key**. Solo las peticiones con la cabecera `X-API-Key` correcta deben pasar.

**Pista**

En Flask, un decorador para comprobar la cabecera:

```python
from functools import wraps

API_KEY = os.environ.get("API_KEY", "")

def requiere_api_key(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if request.headers.get("X-API-Key") != API_KEY:
            return jsonify(error="no autorizado"), 401
        return f(*args, **kwargs)
    return wrapper
```

Y en Nginx, para que también filtre:

```nginx
location /api/ {
    if ($http_x_api_key != "mi-clave-secreta") {
        return 403;
    }
    proxy_pass http://api:8000/api/;
}
```

## Reto 8 — Backup automático con systemd (media)

Crea un **timer de systemd** que haga una copia de seguridad de PostgreSQL todos los días a las 3 de la mañana, y que limpie las copias de más de 7 días.

!!! example "Pista"
    Necesitas dos ficheros:

`backup-tienda.service`:

    ```ini
    [Unit]
    Description=Copia de seguridad de la base de datos de la tienda
    Requires=tienda-db.service
    After=tienda-db.service

    [Service]
    Type=oneshot
    ExecStart=/bin/bash -c 'podman run --rm -v tienda-pgdata:/datos:ro -v /home/raul/backups:/backup docker.io/library/postgres:16-alpine tar czf /backup/pgdata-$(date +%%Y%%m%%d).tar.gz -C /datos . && find /home/raul/backups -name "pgdata-*.tar.gz" -mtime +7 -delete'
    ```

`backup-tienda.timer`:

    ```ini
    [Unit]
    Description=Copia de seguridad diaria de la tienda

    [Timer]
    OnCalendar=*-*-* 03:00:00
    Persistent=true

    [Install]
    WantedBy=timers.target
    ```

Actívalo:

    ```sh
    systemctl --user enable --now backup-tienda.timer
    systemctl --user list-timers
    ```

!!! warning "El `%%` en el `ExecStart`"
    En los ficheros de unidad de systemd, los `%` tienen un significado especial (especificadores). Para escribir un `%` literal hay que doblarlo: `%%`.

## Reto 9 — Escalar la API (media)

Haz que la API pueda correr en **dos instancias** a la vez detrás del proxy.

!!! example "Pista"
    * La API **no** debe publicar puertos directamente (o debe publicar un rango).
    * El proxy debe ser el que balancea. Usa `upstream` de Nginx:

    ```nginx
    upstream api_backend {
        server tienda-api-1:8000;
        server tienda-api-2:8000;
    }
    ```

!!! tip "Con systemd, ¿cómo?"
    Crea **dos** ficheros Quadlet: `tienda-api1.container` y `tienda-api2.container`, con nombres de contenedor distintos (`tienda-api-1` y `tienda-api-2`) y `ContainerName` diferente.

## Reto 10 — Kubernetes sin clúster (avanzado)

Exporta tu aplicación a un YAML de Kubernetes y ejecútala **localmente** con `podman kube play`.

!!! example "Pista"
    ```sh
    podman kube generate --service tienda-api tienda-db tienda-redis > tienda-k8s.yaml
    ```

Edita el YAML para cambiar los nombres de los hosts (por ejemplo, `db` → `tienda-db`) y para que el proxy apunte a `api`.

Luego:

    ```sh
    podman kube play tienda-k8s.yaml
    ```

!!! tip "¿Por qué `kube generate`?"
    Es una de las cosas más útiles de Podman: **practicas Kubernetes en tu portátil** sin instalar minikube ni ningún clúster. El YAML generado es un punto de partida, pero hay que retocarlo.

---

# Soluciones

!!! info "Antes de mirar"
    Intenta cada reto al menos una vez. Mirar la solución sin intentarlo es la forma más rápida de no aprender nada.

## Reto 1 — Servicio `mailhog`

**En `compose.yaml`:**

```yaml
  mailhog:
    image: docker.io/library/mailhog/mailhog:latest
    container_name: tienda-mailhog
    networks:
      - back
    restart: unless-stopped
```

**En `~/.config/containers/systemd/tienda-mailhog.container`:**

```ini
[Unit]
Description=Servidor de correo de pruebas
After=network-online.target
Requires=tienda-back.network
After=tienda-back.network

[Container]
Image=docker.io/library/mailhog/mailhog:latest
ContainerName=tienda-mailhog
Network=tienda-back.network

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

Para comprobarlo desde la API:

```python
import urllib.request
urllib.request.urlopen("http://mailhog:8025")
```

!!! warning "No publiques el puerto de mailhog"
    Si lo publicas, cualquiera que llegue al servidor puede leer los correos de prueba. En un entorno real, publícalo solo en `127.0.0.1`.

## Reto 2 — `EnvironmentFile`

**Crear el fichero:**

```sh
cat > ~/.config/tienda.env <<'EOF'
DB_USER=tienda
DB_PASSWORD=una-contrasena-mas-larga
DB_NAME=tienda
API_KEY=mi-clave-secreta
EOF

chmod 600 ~/.config/tienda.env
```

**En el `.container`:**

```ini
[Container]
EnvironmentFile=/home/raul/.config/tienda.env
```

Y **elimina** las líneas `Environment=DB_PASSWORD=...` del fichero.

!!! danger "El fichero sigue en texto plano"
    `EnvironmentFile` mejora la separación, pero el fichero sigue siendo legible. Para contraseñas de verdad, lo mejor es un gestor de secretos (`systemd-creds`, Vault, o un servicio de secretos de tu cloud).

Lo importante es que **no esté en el mismo fichero** que el resto de la configuración, para que no acabe en Git por accidente.

## Reto 3 — Healthcheck en la API

```ini
[Container]
HealthCmd=python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1
HealthInterval=15s
HealthTimeout=5s
HealthStartPeriod=20s
HealthRetries=3
Notify=healthy
```

Comprueba que `systemd` lo ve:

```sh
systemctl --user status tienda-api
```

```console
● tienda-api.service - API de la tienda
     Active: active (running) since Wed 2026-12-16 10:45:01 CET; 30s ago
```

Y para ver el healthcheck en detalle:

```sh
podman healthcheck run tienda-api
```

## Reto 4 — Límites de recursos

**Con `PodmanArgs`:**

```ini
[Container]
PodmanArgs=--memory=256m --cpus=0.5
```

**Con claves específicas** (equivalente, más legible):

```ini
[Container]
Memory=256m
CPUs=0.5
```

Comprueba:

```sh
podman stats tienda-api
```

```console
NAME         CPU %   MEM USAGE / LIMIT   MEM %   PIDS
tienda-api   0.01%   23.4MiB / 256MiB     9.14%   2
```

!!! tip "Comprueba que el límite se aplica"
    ```sh
    podman inspect --format '{{.HostConfig.Memory}}' tienda-api
    ```

    ```console
    268435456
    ```

(268435456 bytes = 256 MiB.)

## Reto 5 — Actualización automática

```ini
[Container]
AutoUpdate=registry
```

```sh
systemctl --user enable --now podman-auto-update.timer
```

Comprueba qué se actualizaría:

```sh
podman auto-update --dry-run
```

```console
UNIT                CONTAINER      IMAGE                                POLICY    UPDATED
tienda-redis.service  tienda-redis  docker.io/library/redis:7-alpine    registry  pending
```

Aplica:

```sh
podman auto-update
```

!!! warning "Recuerda"
    Con `AutoUpdate=registry`, el servicio se **recrea** cuando hay una versión nueva. Eso significa que se pierde el estado en memoria del contenedor. Para Redis con `--appendonly yes` no pasa nada (los datos están en el volumen), pero para un servicio con estado en RAM sí.

## Reto 6 — Imagen multipaso

```dockerfile
FROM docker.io/library/python:3.12-slim AS builder

RUN python -m venv /venv
ENV PATH="/venv/bin:$PATH"

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM docker.io/library/python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/venv/bin:$PATH"

WORKDIR /app

COPY --from=builder /venv /venv
COPY . .

RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000
CMD ["python", "app.py"]
```

Compara los tamaños:

```sh
podman build -t tienda-api:multipaso ./api
podman images | grep tienda-api
```

```console
REPOSITORY         TAG          IMAGE ID       CREATED          SIZE
localhost/tienda-api  1.0       7d3f2e1a0b9c   10 minutes ago   168 MB
localhost/tienda-api  multipaso  9a8b7c6d5e4f   5 minutes ago    152 MB
```

La diferencia es menor de lo que parece porque `python:3.12-slim` ya es pequeña. **El multipaso brilla más** cuando la etapa de compilación es grande (Go, Rust, Java...). Pruébalo con una imagen `golang` y verás la diferencia real.

## Reto 7 — Autenticación

**En `api/app.py`:**

```python
from functools import wraps

API_KEY = os.environ.get("API_KEY", "")

def requiere_api_key(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if request.headers.get("X-API-Key") != API_KEY:
            return jsonify(error="no autorizado"), 401
        return f(*args, **kwargs)
    return wrapper

@app.route("/api/productos")
@requiere_api_key
def productos():
    ...

@app.route("/api/productos/<int:pid>")
@requiere_api_key
def producto(pid):
    ...
```

**En `proxy/nginx.conf`:**

```nginx
location /api/ {
    if ($http_x_api_key != "mi-clave-secreta") {
        return 403;
    }
    proxy_pass http://api:8000/api/;
    ...
}
```

**Prueba:**

```sh
# Sin clave → 403
curl -i http://localhost:8080/api/productos

# Con clave → 200
curl -i -H "X-API-Key: mi-clave-secreta" http://localhost:8080/api/productos
```

**Por qué filtrar en los dos sitios**

Filtrar en Nginx es una medida de **defensa en profundidad**: si alguien salta el proxy y llega a la API directamente, la API **también** rechaza la petición.

La clave nunca viaja por la URL, así que no queda en los logs del servidor web.

## Reto 8 — Backup automático

**`~/.config/systemd/user/backup-tienda.service`:**

```ini
[Unit]
Description=Copia de seguridad de la base de datos de la tienda
Requires=tienda-db.service
After=tienda-db.service

[Service]
Type=oneshot
ExecStart=/bin/bash -c 'mkdir -p /home/raul/backups && podman run --rm -v tienda-pgdata:/datos:ro -v /home/raul/backups:/backup docker.io/library/postgres:16-alpine tar czf /backup/pgdata-$(date +%%Y%%m%%d).tar.gz -C /datos . && find /home/raul/backups -name "pgdata-*.tar.gz" -mtime +7 -delete'
```

**`~/.config/systemd/user/backup-tienda.timer`:**

```ini
[Unit]
Description=Copia de seguridad diaria de la tienda

[Timer]
OnCalendar=*-*-* 03:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

**Activar:**

```sh
systemctl --user daemon-reload
systemctl --user enable --now backup-tienda.timer
systemctl --user list-timers
```

```console
NEXT                        LEFT     LAST                        PASSED  UNIT                ACTIVATES
Wed 2026-12-17 03:00:00 CET  15h 33m  Wed 2026-12-16 03:00:02 CET  7h ago   backup-tienda.timer  backup-tienda.service
```

**Probarlo sin esperar a la noche:**

```sh
systemctl --user start backup-tienda.service
journalctl --user -u backup-tienda -n 20
ls -lh ~/backups/
```

!!! tip "`Persistent=true`"
    Esta opción hace que el servicio se ejecute **aunque el equipo estuviera apagado** a la hora programada. Si tu portátil estaba cerrado a las 3 de la mañana, el backup se hace al abrirlo.

## Reto 9 — Escalar la API

**Dos Quadlets**, `tienda-api1.container` y `tienda-api2.container`:

```ini
# tienda-api1.container
[Unit]
Description=API de la tienda (instancia 1)
After=network-online.target
Requires=tienda-back.network
After=tienda-back.network
After=tienda-db.service
Requires=tienda-db.service

[Container]
Image=localhost/tienda-api:1.0
ContainerName=tienda-api-1
Network=tienda-back.network
Environment=DB_HOST=db
Environment=DB_USER=tienda
Environment=DB_PASSWORD=una-contrasena-mas-larga
Environment=DB_NAME=tienda
Environment=REDIS_URL=redis://redis:6379/0

[Service]
Restart=on-failure

[Install]
WantedBy=default.target
```

El segundo es idéntico pero con `ContainerName=tienda-api-2` y otro nombre de fichero.

**En `nginx.conf`:**

```nginx
upstream api_backend {
    server tienda-api-1:8000;
    server tienda-api-2:8000;
}

server {
    listen 80;
    server_name _;

    location /api/ {
        proxy_pass http://api_backend/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        root /usr/share/nginx/html;
        index index.html;
    }
}
```

!!! warning "Cuidado con la caché"
    Con dos instancias, la caché de Redis es compartida, así que no hay inconsistencias. Pero si usaras una caché **en memoria** (como `cachelib`), cada instancia tendría la suya.

Y fíjate en que las instancias **no** publican puertos: solo el proxy lo hace. Por eso pueden convivir en el mismo puerto interno.

## Reto 10 — Kubernetes

**Generar el YAML:**

```sh
podman kube generate --service tienda-api tienda-db tienda-redis tienda-proxy > tienda-k8s.yaml
```

**Retocar el YAML.** Lo más importante:

* Los nombres de host deben coincidir con los `containerName` (`tienda-db`, `tienda-redis`, `tienda-api`).
* El `WORDPRESS`-style: las variables de entorno que usaba la API deben estar en el YAML (`DB_HOST: tienda-db`, etc.).
* Los puertos del proxy.

Un fragmento del resultado esperado:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: tienda
spec:
  containers:
    - name: tienda-api
      image: localhost/tienda-api:1.0
      env:
        - name: DB_HOST
          value: tienda-db
        - name: DB_USER
          value: tienda
      ports:
        - containerPort: 8000
    - name: tienda-db
      image: docker.io/library/postgres:16-alpine
      env:
        - name: POSTGRES_USER
          value: tienda
      ports:
        - containerPort: 5432
```

**Ejecutarlo localmente:**

```sh
podman kube play tienda-k8s.yaml
podman kube play --replace tienda-k8s.yaml
```

**Ver el estado:**

```sh
podman pod ps
podman kube play --help
```

**Lo más valioso de este reto**

`podman kube play` es tu **entorno de prácticas de Kubernetes**. Puedes escribir un manifiesto de Kubernetes (Deployment, Service, ConfigMap, Secret...) y probarlo en tu portátil en segundos, sin un clúster.

Y `podman kube generate` es el camino inverso: Describes tu aplicación con Compose y la conviertes a Kubernetes para desplegarla en un clúster real.

Cuando en el módulo de Despliegue veas Kubernetes, ya te habrás tropezado con esto.

---

# Checklist final

Marca cada punto según lo hayas conseguido:

## Fundamentos

- [ ] Sé explicar qué es Podman y en qué se diferencia de Docker.
- [ ] Sé explicar qué es un contenedor y en qué se diferencia de una VM.
- [ ] He instalado Podman y `podman info` muestra `rootless: true`.
- [ ] Sé por qué existen los rangos de UIDs subordinados.

## Día a día

- [ ] Creo un contenedor con `podman run -d --name ... -p ...`.
- [ ] Veo los contenedores con `podman ps` y `podman ps -a`.
- [ ] Miro los logs con `podman logs -f`.
- [ ] Entro en un contenedor con `podman exec -it`.
- [ ] Paro, reanudo y borro contenedores.
- [ ] Uso `podman inspect` para entender qué está pasando.

## Imágenes

- [ ] Descargo imágenes con nombre completo (`docker.io/library/...`).
- [ ] Construyo una imagen con un `Containerfile`.
- [ ] Entiendo la caché de construcción y por qué importa el orden de las instrucciones.
- [ ] Sé la diferencia entre `CMD` y `ENTRYPOINT`.
- [ ] Sé qué hace (y qué no hace) `EXPOSE`.
- [ ] Publico una imagen en un registro.

## Almacenamiento y redes

- [ ] Creo un named volume y lo uso en un contenedor.
- [ ] Hago un bind mount para desarrollo.
- [ ] Sé cuándo usar `:Z` (SELinux).
- [ ] Creo una red y conecto contenedores.
- [ ] Sé que los contenedores se hablan **por nombre**.

## Aplicaciones completas

- [ ] Escribo un `compose.yaml` con varios servicios.
- [ ] Uso `depends_on` con `condition: service_healthy`.
- [ ] Uso un `.env` para los secretos y lo excluyo de Git.
- [ ] Entiendo el papel del socket de la API de Docker.

## Nivel avanzado

- [ ] Sé qué es `systemd` y cómo se gestionan servicios.
- [ ] Creo un Quadlet `.container` y lo arranco con `systemctl --user`.
- [ ] Entiendo las cuatro secciones (`Unit`, `Container`, `Service`, `Install`).
- [ ] He visto la unidad generada con `systemctl --user cat`.
- [ ] Sé para qué sirve el `linger` y lo he activado.
- [ ] Sé que `podman generate systemd` está obsoleto.
- [ ] He convertido mi aplicación de Compose a Quadlets.

## Extra

- [ ] He hecho una copia de seguridad de un volumen y la he restaurado.
- [ ] He generado un YAML de Kubernetes con `podman kube generate`.
- [ ] He ejecutado un manifiesto con `podman kube play`.

**Si has llegado hasta aquí**

Ya sabes más de Podman que la mayoría de la gente que lo usa a diario. Lo que te queda por delante es la práctica real: desplegar, monitorizar, automatizar.

Y cuando este temario avance hacia **Kubernetes**, recuerda que Podman ya te ha dado las bases: contenedores, imágenes OCI, redes, volúmenes, DNS por nombre y `kube play`. Todo lo que aprendas de Kubernetes tiene un equivalente aquí.
