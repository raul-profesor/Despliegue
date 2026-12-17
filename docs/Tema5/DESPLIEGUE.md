# Guia de despliegue del laboratorio de Git

Esta guia explica paso a paso como dejar listo el laboratorio en tu maquina y en GitHub. Al terminar, tu repositorio `mi-tienda` contendra el proyecto, las ramas y las etiquetas necesarias para ejecutar los incidentes.

## 1. Antes de empezar

Necesitas:

- Una cuenta de GitHub.
- Git instalado.
- Acceso a una terminal Bash.
- Un directorio de trabajo donde puedas crear repositorios.
- Un repositorio nuevo y vacio llamado exactamente `mi-tienda` en tu cuenta de GitHub.

El repositorio de GitHub debe estar vacio: no le anadas README, licencia ni `.gitignore` desde la web.

Comprueba que Git funciona:

```bash
git --version
```

Tambien puedes configurar tu identidad personal antes del montaje. En el resto del laboratorio se usara esta identidad para tus commits:

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu-correo@example.com"
```

Comprueba la configuracion:

```bash
git config --global --get user.name
git config --global --get user.email
```

Si Git pide autenticacion al hacer `git push`, usa tu usuario de GitHub y un Personal Access Token con permiso de escritura sobre repositorios. GitHub no acepta la contrasena normal de la cuenta en operaciones Git por HTTPS.

## 2. Crear el repositorio remoto `mi-tienda`

1. Inicia sesion en GitHub.
2. Selecciona **New repository**.
3. Escribe `mi-tienda` como nombre.
4. Deja el repositorio vacio y sin archivos iniciales.
5. Confirma la creacion.

No copies todavia el contenido que GitHub muestra como instrucciones para `git init`, porque el repositorio local ya existe y el montaje lo conectara al remoto.

## 3. Clonar el laboratorio

Abre una terminal y situate en el directorio donde quieras guardar el laboratorio. Por ejemplo:

```bash
cd ~
git clone https://github.com/raul-profesor/Ejercicios_troubleshooting_Git.git
cd Ejercicios_troubleshooting_Git
```

Comprueba que el directorio contiene el repositorio:

```bash
git status
```

La rama activa al clonar puede ser `main`. A partir de aqui, usa siempre esta carpeta para trabajar.

## 4. Leer el material desde `main`

Permaneces en `main`. La rama principal ya contiene el proyecto, las instrucciones y los ejecutables.

Comprueba que tienes estos archivos:

```bash
ls -l README.md ENUNCIADO.md DESPLIEGUE.md
```

Deja abierta la guia y consulta `ENUNCIADO.md` antes de ejecutar cada incidente. No ejecutes un binario sin haber leido primero el incidente correspondiente.

!!!warning "Aviso"
    Estas guías son los documentos de despliegue y el posterior enunciado que estás leyendo ahora mismo.

## 5. Publicar el proyecto principal en tu GitHub

Vuelve a la rama `main`:

```bash
git switch main
```

Cambia el remoto `origin` para que apunte a tu repositorio vacio. Sustituye `<tu-usuario>` por tu nombre de usuario real de GitHub:

```bash
git remote set-url origin https://github.com/<tu-usuario>/mi-tienda.git
```

Comprueba la URL sin modificar nada:

```bash
git remote -v
```

El resultado debe mostrar tu usuario en las conexiones `fetch` y `push`. Por ejemplo:

```text
origin  https://github.com/alumno/mi-tienda.git (fetch)
origin  https://github.com/alumno/mi-tienda.git (push)
```

Si aparece el repositorio oficial `raul-profesor`, vuelve a ejecutar `git remote set-url origin` antes de continuar.

Publica `main` y establece el seguimiento entre ambas ramas:

```bash
git push -u origin main
```

No uses `git push --force` en este paso. El repositorio remoto esta vacio y no necesita forzar nada.

## 6. Publicar las ramas adicionales

Publica la rama `feature-carrito`:

```bash
git switch feature-carrito
git push -u origin feature-carrito
```

Publica la rama `hotfix-logo`:

```bash
git switch hotfix-logo
git push -u origin hotfix-logo
```

Vuelve a `main`:

```bash
git switch main
```

## 7. Publicar las etiquetas

Las etiquetas no se envian necesariamente con un `git push` normal. Publicalas explicitamente:

```bash
git push origin --tags
```

## 8. Comprobar el despliegue

Ejecuta estas comprobaciones desde la raiz del repositorio:

```bash
git remote -v
git branch -a
git tag
git log --oneline --graph --all
```

Comprueba que:

- `origin` apunta a `https://github.com/<tu-usuario>/mi-tienda.git`.
- Aparecen las ramas locales `main`, `feature-carrito` y `hotfix-logo`.
- Aparecen las ramas remotas `origin/main`, `origin/feature-carrito` y `origin/hotfix-logo`.
- Aparecen las etiquetas locales y remotas `v0.9.0` y `v1.0.0`.
- El historial muestra el proyecto y las ramas correctamente.

Tambien puedes comprobarlo en GitHub:

1. Abre `https://github.com/<tu-usuario>/mi-tienda`.
2. En la lista desplegable de ramas deben aparecer `main`, `feature-carrito` y `hotfix-logo`.
3. Abre la pestaña **Tags** y confirma que existen `v0.9.0` y `v1.0.0`.

Si todas las comprobaciones son correctas, el montaje esta terminado.

## 9. Preparar un incidente

Mantente en la raiz del repositorio y vuelve a `main` antes de preparar cada incidente:

```bash
cd ~/Ejercicios_troubleshooting_Git
git switch main
git status
```

Si `git status` indica cambios sin confirmar, decide primero si debes conservarlos. Para descartar todos los cambios locales y empezar limpio:

```bash
git reset --hard HEAD
git clean -fd
```

No uses `git clean -fd` si hay archivos locales que quieras conservar fuera de Git.

Consulta el enunciado y ejecuta el binario correspondiente. Por ejemplo, para el Incidente 1:

```bash
./inc-01
```

Para los incidentes restantes, sustituye el numero:

```bash
./inc-02
./inc-03
./inc-04
./inc-05
./inc-06
./inc-07
./inc-08
./inc-09
```

El binario preparara el estado del incidente y mostrara un aviso al terminar. Ejecuta los binarios solamente cuando `git status` sea limpio o hayas decidido conservar tus cambios por otro medio.

## 10. Volver a un punto de partida local limpio

Para un incidente que solo modifica el repositorio local, usa:

```bash
git fetch origin
git switch main
git reset --hard origin/main
git clean -fd
```

Esta secuencia:

1. Descarga el estado registrado en GitHub.
2. Se situa en `main`.
3. Hace que `main` coincida exactamente con `origin/main`.
4. Elimina los archivos locales no versionados.

No ejecutes este reinicio si no quieres perder cambios locales sin confirmar.

Los incidentes 2 y 8, y los exámenes que cambian el remoto, tambien pueden haber modificado GitHub. En esos casos, un reinicio local no devuelve el servidor remoto al estado inicial. Repite el montaje completo desde el clon limpio:

```bash
cd ~
rm -rf Ejercicios_troubleshooting_Git
git clone https://github.com/raul-profesor/Ejercicios_troubleshooting_Git.git
cd Ejercicios_troubleshooting_Git
git switch main
git remote set-url origin https://github.com/<tu-usuario>/mi-tienda.git
git push -u origin main
git switch feature-carrito
git push -u origin feature-carrito
git switch hotfix-logo
git push -u origin hotfix-logo
git switch main
git push origin --tags
```

Antes de borrar una carpeta local, verifica que has guardado las respuestas o cambios que necesites fuera de ella.

## 11. Problemas frecuentes

### `origin` sigue apuntando al repositorio oficial

```bash
git remote set-url origin https://github.com/<tu-usuario>/mi-tienda.git
git remote -v
```

### Git pide credenciales repetidamente

En GitHub, crea un Personal Access Token y utilizalo como contrasena al ejecutar `git push`. Comprueba que el token tiene permiso de escritura. Como alternativa, configura un gestor de credenciales del sistema.

### `git push` dice que el remoto rechazó el push

No fuerces el push hasta haber revisado el mensaje. Cuando el rechazo aparece durante el Incidente 2, es parte del escenario y debes resolverlo usando fetch, revision del grafo y fusion o rebase segun el objetivo.

Para empezar de nuevo desde un estado remoto limpio, repite el montaje completo descrito en el apartado 10.

### La rama `feature-carrito` o `hotfix-logo` no existe

Clona de nuevo el laboratorio y vuelve a cambiar a `main`:

```bash
cd ~/Ejercicios_troubleshooting_Git
git fetch --all --prune
git switch feature-carrito
git switch hotfix-logo
git switch main
```

Si siguen sin aparecer, vuelve a crear el repositorio local desde el repositorio oficial.

### El binario no se puede ejecutar

Comprueba que tienes permiso de ejecucion:

```bash
chmod +x ./inc-01
./inc-01
```

Si falla cualquier binario, comprueba que estas dentro de la raiz del repositorio y que el fichero existe:

```bash
pwd
ls -l ./inc-* 2>/dev/null
```

### No aparecen las etiquetas en GitHub

Publica todas las etiquetas nuevamente:

```bash
git push origin --tags
git tag
git ls-remote --tags origin
```

## 12. Criterio final de despliegue

El laboratorio esta listo solo si se cumplen todas estas condiciones:

- Estas dentro de `Ejercicios_troubleshooting_Git`.
- `origin` apunta a tu repositorio `mi-tienda`.
- `main`, `feature-carrito` y `hotfix-logo` existen localmente y estan publicadas.
- `v0.9.0` y `v1.0.0` existen localmente y estan publicadas.
- Puedes ejecutar `./inc-01`, `./inc-02`, `./inc-03`, `./inc-04`, `./inc-05`, `./inc-06`, `./inc-07`, `./inc-08` y `./inc-09`.

