# Podman: de cero a héroe

**Objetivo de estos apuntes**

Al terminar esta sección de apuntes serás capaz de:

* Explicar **qué es Podman** y en qué se diferencia de Docker.
* Instalarlo y configurarlo correctamente en tu equipo, incluyendo el modo **rootless**.
* Gestionar imágenes, contenedores, volúmenes y redes sin ayuda.
* Construir tus propias imágenes con `Containerfile`.
* Orquestar aplicaciones multi-contenedor con `podman compose`.
* Desplegar contenedores como **servicios de `systemd`** con **Quadlets**.

## ¿Por qué Podman?

Si ya has visto los apuntes de Docker, quizá te preguntes: *¿para qué quiero otra vez lo mismo?*

La respuesta corta: **Podman hace lo mismo que Docker pero de otra manera**, y esa manera tiene ventajas que en un entorno real importan mucho:

| | Docker | Podman |
|--|--|--|
| ¿Necesita un demonio? | Sí, `dockerd` | **No** |
| ¿Necesito ser root? | Sí (o pertenecer al grupo `docker`) | **No, funciona como tu usuario** |
| ¿Cómo se integra con `systemd`? | A mano | **Nativamente, con Quadlets** |
| ¿Entiendo Kubernetes? | Necesito herramientas extra | **Viene de serie** (`podman kube play`) |
| ¿Las imágenes son las mismas? | Sí, formato OCI | **Sí, exactamente las mismas** |

**La idea detrás de todo**

Docker es un programa que corre **siempre**, esperando órdenes, y por eso necesita privilegios de root.

Podman es un programa que **solo existe mientras trabaja**: cuando ejecutas `podman run`, arranca, hace su trabajo y desaparece. Eso significa que puede ejecutarse con tus propios permisos, sin ningún proceso privilegiado permanentemente abierto en la máquina.

Por eso `systemd` puede y debe encargarse de gestionar los contenedores: son simplemente procesos más del sistema.

![Arquitectura de Docker frente a Podman](./../img/podman/docker-vs-podman-arquitectura.png)

Este diagrama es **la idea central de todo el temario**. Si solo te quedas con una imagen de estos apuntes, que sea esta:

* **Docker** tiene un demonio central (`dockerd`) que vive siempre en la máquina, corre como `root` y es el punto único de fallo.
* **Podman** no tiene demonio. Cada contenedor es un proceso más, y el que lo lanza es el propio comando que ejecutas.

De ahí salen todas las diferencias: el modo rootless, la integración con `systemd`, la ausencia de un grupo `docker` peligroso y la compatibilidad con Kubernetes.

## Mapa del temario

Estos apuntes están pensados para leerse **en orden**. Cada capítulo da por sabido el anterior.

### 1. Fundamentos

1. **[Introducción](./introduction.md)** — Qué es un contenedor, qué cambia en Podman, el vocabulario que hay que dominar.
2. **[Instalación](./installation.md)** — Instalar Podman en tu sistema y dejar el modo rootless bien configurado.

### 2. Uso diario

3. **[Comandos básicos](./basic-commands.md)** — `run`, `ps`, `exec`, `logs`, `stop`, `rm`... el día a día.
4. **[Imágenes y Containerfiles](./images.md)** — Descargar, etiquetar, publicar y **construir** tus propias imágenes.
5. **[Almacenamiento y redes](./storage-networks.md)** — Volúmenes, permisos SELinux, redes y resolución por nombre.

### 3. Aplicaciones completas

6. **[Compose](./compose.md)** — Levantar WordPress + MariaDB (y cualquier otra cosa) con un solo fichero.

### 4. Nivel avanzado

7. **[Quadlets](./quadlets.md)** — Desplegar contenedores como servicios nativos de `systemd`, con autoarranque, reinicio automático y logs en el journal.

### 5. Práctica

8. **[Práctica guiada](./practice.md)** — Un proyecto completo de principio a fin, paso a paso, y una batería de retos para que lo hagas tú solo.

## Convenciones de estos apuntes

**Los bloques que verás**

```console
$ podman ps
CONTAINER ID  IMAGE     CREATED         STATUS         PORTS     NAMES
9f3a1c2e4b5d  nginx     10 seconds ago  Up 10 seconds  8080->80  web
```

Los bloques marcados con `console` muestran **una sesión real de terminal**: lo que escribes (con `$` al principio) y lo que obtienes.

**Los comandos que debes ejecutar**

```sh
podman run --rm hello-world
```

Los bloques `sh` son órdenes que debes copiar y ejecutar en tu terminal.

!!! warning "Los avisos"
    Las cajas `!!! warning`, `!!! danger` y `!!! tip` señalan trampas habituales, errores que verás en la consola y consejos que te ahorrarán tiempo.

## Convenios de nombres

A lo largo de los apuntes usaremos siempre los mismos nombres para que no te pierdas:

* **Imagen**: `nginx`, `mariadb`, `wordpress`... (el nombre tal y como se escribe en el registro).
* **Contenedor**: `web`, `db`, `api`... (le pondrás nombre con `--name`).
* **Volumen**: `data-db` (los que crees con `podman volume create`).
* **Red**: `app-net`.

**Un consejo antes de empezar**

A lo largo de los ejercicios verás comandos con el prefijo `sudo`. Con Podman casi nunca lo necesitarás, y usarlo **rompe** cosas: `sudo podman ...` ejecuta Podman como root y crea contenedores propiedad de root, que después no podrás gestionar sin `sudo` otra vez. **Trabaja siempre con tu usuario normal.**
