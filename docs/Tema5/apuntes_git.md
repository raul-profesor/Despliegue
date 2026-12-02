# GIT - Control de versiones distribuido

!!!note "Observación"
    + **Objetivo:** Que el alumno comprenda Git a fondo y sepa usarlo para desarrollar y desplegar aplicaciones web reales.

    +  **Cómo estudiar esto:** Léelo sección por sección, ejecuta los comandos en tu propia máquina y no avances hasta entender el anterior.

---

# ÍNDICE GENERAL
1. [Introducción: ¿por qué necesitamos control de versiones?](#seccion-1)
2. [Historia y filosofía de Git](#seccion-2)
3. [Tipos de sistemas de control de versiones](#seccion-3)
4. [Instalación según tu sistema operativo](#seccion-4)
5. [Configuración de Git (identidad y ajustes)](#seccion-5)
6. [El modelo mental: las tres áreas de Git (fundamental)](#seccion-6)
7. [Anatomía de un repositorio (la carpeta `.git`)](#seccion-7)
8. [Tu primer repositorio, explicado comando a comando](#seccion-8)
9. [El `commit`: qué es realmente y cómo escribir buenos mensajes](#seccion-9)
10. [Inspeccionar el historial y los cambios](#seccion-10)
11. [Diferencias (`diff`) entre estados](#seccion-11)
12. [Trabajar con remotos: GitHub, GitLab y otros](#seccion-12)
13. [Clonar, pull, fetch y push en profundidad](#seccion-13)
14. [Ramas (`branch`): teoría y práctica](#seccion-14)
15. [Fusión (`merge`) y reescritura de historia](#seccion-15)
16. [Conflictos de fusión: causa y resolución paso a paso](#seccion-16)
17. [Deshacer cambios: `restore`, `reset`, `revert`, `reflog`](#seccion-17)
18. [`.gitignore` y gestión segura de secretos](#seccion-18)
19. [Tags y versionado semántico](#seccion-19)
20. [`stash`: guardar el trabajo a medias](#seccion-20)
21. [Flujos de trabajo (workflows) reales](#seccion-21)
22. [Git y despliegue web (CI/CD, servidores, plataformas)](#seccion-22)
23. [Casos prácticos resueltos](#seccion-23)
24. [Errores frecuentes y cómo salir de ellos](#seccion-24)
25. [Glosario ampliado](#seccion-25)
26. [Hoja de referencia (cheat sheet)](#seccion-26)

---

<a id="seccion-1"></a>
## 1. Introducción: ¿por qué necesitamos control de versiones?

Cuando programas, **tu código cambia constantemente**. Añades funciones, corriges errores, pruebas cosas que no funcionan… Sin una herramienta, el resultado suele ser este desastre:

```
proyecto/
 ├── index.html
 ├── index_v2.html
 ├── index_v2_nuevo.html
 ├── index_v2_nuevo_SEGURO.html
 ├── index_FINAL.html
 └── index_FINAL_DE_VERDAD.html
```

Problemas de este enfoque "artesanal":
- **No sabes cuál es la versión buena.**
- **No sabes qué cambió** entre una y otra (¿qué arreglé en la v3?).
- **No sabes quién lo cambió** ni cuándo.
- **Es imposible colaborar**: si dos tocan el mismo archivo, alguien pisa el trabajo del otro.

El **control de versiones** es la solución: un sistema que guarda un *registro* de todos los cambios, permitiéndote:
1. Volver atrás en el tiempo ("quiero como estaba el martes").
2. Comparar versiones ("¿qué rompí ayer?").
3. Trabajar en paralelo sin destrozar el trabajo ajeno.
4. Saber **quién, cuándo y por qué** se hizo cada cambio.

> **En Despliegue de Aplicaciones Web**, Git es el puente entre el código del desarrollador y el servidor. Plataformas como Netlify, Vercel, Heroku, o un servidor Linux propio, casi siempre **leen un repositorio Git** para saber qué código poner en producción. Si no sabes Git, no despliegas.

---

<a id="seccion-2"></a>
## 2. Historia y filosofía de Git

Git fue creado en 2005 por **Linus Torvalds** (el creador de Linux) para gestionar el desarrollo del kernel de Linux, que involucra a miles de programadores. Necesitaban algo:
- **Rápido** (el kernel tiene millones de archivos).
- **Distribuido** (cada desarrollador tiene una copia completa).
- **Seguro** (los datos no se corrompen; usa hashes).

La filosofía de Git:
- *Todo el historial vive en tu máquina.* No dependes de un servidor para ver el pasado.
- *Los commits son inmutables.* No se borran "por arte de magia"; se añaden correcciones encima.
- *Es una herramienta de línea de comandos potente.* Aunque hay interfaces gráficas, entender la terminal es clave.

---

<a id="seccion-3"></a>
## 3. Tipos de sistemas de control de versiones

Para entender por qué Git es especial, compara los tres modelos:

### A) Local (sin herramienta)
Copias carpetas a mano. Solo tú, solo tu máquina. Cero colaboración.

### B) Centralizado (SVN, CVS)
Hay **un servidor central** con toda la historia. Los clientes solo tienen la última versión.
- Punto único de verdad.
- Si el servidor cae, nadie puede trabajar ni ver historial.
- Necesitas conexión para casi todo.

### C) Distribuido (Git, Mercurial)
**Cada cliente tiene el repositorio completo** (historia incluida). El servidor (GitHub) es solo una copia más donde todos sincronizan.
- Trabajas sin internet (commit, branch, log, todo local).
- Si GitHub cae, no pierdes nada: cualquiera puede reconstruir el servidor desde su copia.
- La colaboración es mucho más flexible.

```mermaid
flowchart LR
    subgraph Centralizado["Sistema centralizado"]
        Servidor["Servidor"]
        C1["PC1"]
        C2["PC2"]
        C3["PC3"]
        Servidor --> C1
        Servidor --> C2
        Servidor --> C3
    end

    subgraph Distribuido["Sistema distribuido con Git"]
        GitHub["GitHub"]
        D1["PC1<br/>Repositorio completo"]
        D2["PC2<br/>Repositorio completo"]
        D3["PC3<br/>Repositorio completo"]
        GitHub <-->|"Sincronización"| D1
        GitHub <-->|"Sincronización"| D2
        GitHub <-->|"Sincronización"| D3
    end
```

---

<a id="seccion-4"></a>
## 4. Instalación según tu sistema operativo

### Windows
1. Descarga "Git for Windows" en https://git-scm.com
2. En el instalador, acepta las opciones por defecto.
3. Al terminar, tendrás **Git Bash** (una terminal tipo Linux) y también funciona en PowerShell/CMD.
4. Comprueba: abre Git Bash y escribe `git --version`.

### Linux (Debian/Ubuntu/Mint)
```bash
sudo apt update
sudo apt install git -y
git --version
```

### Linux (Fedora)
```bash
sudo dnf install git -y
```

### macOS
```bash
# Si tienes Homebrew:
brew install git
# O bien instala "Xcode Command Line Tools":
xcode-select --install
```

---

<a id="seccion-5"></a>
## 5. Configuración de Git (identidad y ajustes)

Git **firma cada commit** con un nombre y un email. Sin esto, al hacer commit te dará error. Configúralo una vez al principio.

```bash
# Identidad global (para todos tus repos)
git config --global user.name "Ana López García"
git config --global user.email "ana.lopez@alumno.edu.es"

# Poner la rama por defecto como "main" (hoy es el estándar)
git config --global init.defaultBranch main

# Colorear la salida para leer mejor
git config --global color.ui auto

# Editor por defecto para mensajes largos (opcional pero recomendado)
git config --global core.editor "code --wait"    # usa VS Code
# o en Linux:
git config --global core.editor nano
```

Ver todo lo configurado:
```bash
git config --list
```

> **¿`--global` o sin `--global`?** `--global` afecta a todos tus repositorios. Si lo omites, la configuración se aplica solo al repo donde estás (útil si en un proyecto quieres otro email).

> **Importante para GitHub:** el email que pongas debe coincidir (o ser el email "noreply" de tu cuenta) para que tus commits aparezcan como tuyos en tu perfil.

---

<a id="seccion-6"></a>
## 6. El modelo mental: las tres áreas de Git (fundamental)

Esta es **la** idea que debes interiorizar. Git no guarda tus archivos directamente; los mueve por **tres zonas**:

```mermaid
flowchart TD
    Working["Working directory<br/>Archivos que ves y editas"]
    Staging["Staging area<br/>Archivos preparados para el próximo commit"]
    Repository["Repositorio local<br/>Historial guardado en .git"]

    Working -->|"git add"| Staging
    Staging -->|"git commit"| Repository
    Repository -->|"git restore / git reset"| Working
    Staging -->|"git restore --staged"| Working
```

### ¿Qué hace cada comando de transición?

| Acción | Comando | De → A |
|--------|---------|--------|
| Preparar cambios | `git add <archivo>` | Working → Staging |
| Guardar en historia | `git commit` | Staging → Repository |
| Descartar cambios (volver al último commit) | `git restore <archivo>` | Staging/Repo → Working |
| Quitar del staging | `git restore --staged <archivo>` | Staging → Working (sin borrar) |
| Reset duro (peligroso) | `git reset --hard` | Repository → Working (borra) |

### Analogía para entenderlo
Imagina que estás escribiendo un libro:
- **Working directory** = tu mesa con los folios que estás escribiendo ahora.
- **Staging area** = la bandeja donde dejas los folios que ya quieres incluir en el capítulo.
- **Repository** = la imprenta que encuaderna el capítulo completo y lo archiva para siempre.

Puedes mover folios de la mesa a la bandeja (`add`), y de la bandeja a la imprenta (`commit`). Si cambias de idea antes de encuadernar, sacas el folio de la bandeja (`restore --staged`).

> **¿Por qué existe el staging si es un paso extra?** Porque te permite agrupar cambios por *lógica*. Supón que tocaste 10 archivos: 4 arreglan un bug y 6 añaden una función. Con staging puedes hacer **dos commits separados** (bug primero, función después), dejando la historia limpia y comprensible.

---

<a id="seccion-7"></a>
## 7. Anatomía de un repositorio (la carpeta `.git`)

Al ejecutar `git init`, Git crea una carpeta oculta llamada `.git` dentro de tu proyecto. Ahí vive **toda** la información:

```mermaid
flowchart TD
    Proyecto["mi-proyecto/"]
    Index["index.html<br/>Working directory"]
    CSS["css/"]
    Git[".git/<br/>Base de datos de Git"]
    Objects["objects/<br/>Datos de las versiones"]
    Refs["refs/<br/>Ramas y tags"]
    Head["HEAD<br/>Rama o commit actual"]
    Config["config<br/>Configuración del repositorio"]

    Proyecto --> Index
    Proyecto --> CSS
    Proyecto --> Git
    Git --> Objects
    Git --> Refs
    Git --> Head
    Git --> Config
```

**Regla de oro:** nunca edites a mano la carpeta `.git`. Si la borras, pierdes el historial (pero tus archivos en el working directory siguen ahí).

Para ver tu repo "desde fuera":
```bash
ls -la        # verás .git (oculto porque empieza por punto)
```

---

<a id="seccion-8"></a>
## 8. Tu primer repositorio, explicado comando a comando

Vamos a crear un proyecto web mínimo y versionarlo. Sigue los comentarios:

```bash
# 1. Crear y entrar en la carpeta del proyecto
mkdir mi-web
cd mi-web

# 2. Inicializar Git → crea la carpeta .git
git init
#   Salida: "Initialized empty Git repository in .../mi-web/.git/"

# 3. Crear un archivo HTML básico
echo "<!DOCTYPE html><html><body><h1>Hola Git</h1></body></html>" > index.html

# 4. ¿Qué ve Git? (estado)
git status
#   Salida:
#   On branch main
#   No commits yet
#   Untracked files:
#     (use "git add <file>..." to include in what will be committed)
#           index.html        ← Git lo ve pero NO lo controla aún

# 5. Preparar el archivo (lo pasamos al staging)
git add index.html

# 6. Comprobar de nuevo
git status
#   Salida: "Changes to be committed: new file: index.html"

# 7. Guardar el commit (snapshot permanente)
git commit -m "Commit inicial: estructura HTML base"
#   Salida: "[main (root-commit) a1b2c3d] Commit inicial..."

# 8. Verificar
git status
#   "nothing to commit, working tree clean"  ← todo guardado
```

¡Listo! Acabas de crear tu primer commit. `a1b2c3d` es la parte corta del hash (identificador único) de ese commit.

---

<a id="seccion-9"></a>
## 9. El `commit`: qué es realmente y cómo escribir buenos mensajes

### ¿Qué es un commit?
Un commit es una **instantánea (foto)** del estado de tu proyecto en un momento dado, junto con metadatos:
- Un hash SHA-1 único (ej. `a1b2c3d4e5f6...`).
- Autor y fecha.
- Un mensaje.
- Una referencia al commit anterior (su "padre"). Por eso forman una cadena (historia).

### Escribir buenos mensajes (habilidad profesional)
Un mensaje claro ahorra horas a tu yo del futuro y a tus compañeros.

**Reglas:**
1. **Primera línea en imperativo y resumida** (≤ 50 caracteres): "Arregla", "Añade", "Elimina".
   - Malo: `"arreglado el bug del login"` (pasado, vago)
   - Bueno: `"Arregla validación del formulario de login"`
2. **Cuerpo opcional** explicando el *porqué*, separado por una línea en blanco.
3. **No escribas lo obvio**: el diff ya muestra el qué; explica el porqué.

```bash
# Mensaje de una línea
git commit -m "Añade página de contacto"

# Mensaje con cuerpo (abre editor si no pones -m)
git commit -m "Mejora rendimiento de la consulta de productos

La consulta anterior hacía N+1 queries. Se cambia a una
sola JOIN. Reduce el tiempo de carga de 800ms a 90ms."
```

> Cada commit debería dejar el proyecto en un **estado funcional**. Evita commits a mitad de una idea que deja el código roto, salvo que trabajes en una rama privada.

---

<a id="seccion-10"></a>
## 10. Inspeccionar el historial y los cambios

Una vez tienes commits, necesitas mirarlos:

```bash
git log                  # historial completo (más reciente arriba)
git log --oneline        # resumen: hash corto + mensaje
git log --oneline -5     # solo los 5 últimos
git log --author="Ana"   # filtra por autor
git log --since="2026-01-01"
git log --graph --all    # dibuja ramas y fusiones
git show <hash>          # detalle de un commit concreto (incluye diff)
git show HEAD            # el commit más reciente
```

**Ejemplo de salida de `git log --oneline`:**
```
a1b2c3d Arregla validación del login
e4f5g6h Añade página de contacto
i7j8k9l Commit inicial: estructura HTML base
```

`HEAD` es un puntero que indica "el commit en el que estás ahora". Normalmente apunta al último commit de tu rama actual.

---

<a id="seccion-11"></a>
## 11. Diferencias (`diff`) entre estados

El comando `git diff` compara versiones. Según con qué lo compares, te muestra distintas cosas:

```bash
git diff                 # Working vs Staging/Repo: lo que cambiaste y aún no está en staging
git diff --staged        # Staging vs Repo: lo que está preparado para commit
git diff HEAD            # Working vs último commit (todo junto)
git diff <hash1> <hash2> # compara dos commits cualesquiera
```

**Ejemplo.** Si cambias `index.html` y haces `git diff`, verás:
```diff
-<h1>Hola Git</h1>
+<h1>Hola Mundo Git</h1>
```
Las líneas con `-` se borraron y con `+` se añadieron.

> `git diff` es tu mejor amigo antes de hacer `commit`: revisa qué vas a guardar para no incluir basura (console.log, contraseñas, etc.).

---

<a id="seccion-12"></a>
## 12. Trabajar con remotos: GitHub, GitLab y otros

Hasta ahora todo ha sido **local**. Para colaborar o desplegar necesitas un **remoto**: otra copia del repo, normalmente en la nube. El más conocido es **GitHub**, pero también existen GitLab, Bitbucket o tu propio servidor.

### Conceptos
- **Remoto:** repositorio en otro sitio. Por convención el principal se llama `origin`.
- **URL:** puede ser HTTPS (`https://...`) o SSH (`git@...`). SSH es más cómodo tras configurar claves.

### Conectar tu repo local con un remoto
Primero crea un repositorio vacío en GitHub (botón "New repository", sin README). Luego:

```bash
git remote add origin https://github.com/usuario/mi-web.git
git remote -v            # verifica: muestra fetch y push
```

### Subir (push)
```bash
git push -u origin main
```
- `-u` (upstream) enlaza tu rama local `main` con la remota. Las siguientes veces basta con `git push`.
- La primera vez puede pedirte usuario/contraseña (o token). En GitHub ya no se usan contraseñas: usa un **Personal Access Token** o claves SSH.

---

<a id="seccion-13"></a>
## 13. Clonar, pull, fetch y push en profundidad

### `git clone` — copiar un repo ajeno
```bash
git clone https://github.com/usuario/mi-web.git
cd mi-web
```
`clone` descarga el repo **completo** (historia incluida) y ya configura `origin` automáticamente. No necesitas `git init`.

### `git fetch` — traer referencias sin fusionar
```bash
git fetch origin
```
Descarga los commits remotos a tu repo local pero **no** toca tu working directory. Útil para ver qué hay nuevo antes de integrarlo.

### `git pull` — traer y fusionar
```bash
git pull origin main
```
Es equivalente a `git fetch` + `git merge`. Si tienes cambios locales sin subir, puede generar un merge (o conflicto).

### `git push` — enviar tus commits
```bash
git push origin main
```
Sube tus commits locales al remoto. **Fallará** si el remoto tiene commits que tú no tienes: primero haz `git pull`.

> **Flujo de colaboración básico:**
> 1. `git pull` (bajo los cambios de los demás)
> 2. trabajas y haces `commit`
> 3. `git push` (subes los tuyos)
> Repite. Así evitas conflictos y el remoto siempre está al día.

---

<a id="seccion-14"></a>
## 14. Ramas (`branch`): teoría y práctica

Una **rama** es una línea de desarrollo independiente. Al crear un repo, estás en `main` (antes `master`).

### ¿Para qué sirven las ramas?
Imagina que tu web funciona perfecta. Quieres añadir un carrito de la compra, pero tardarás días y la web quedará rota hasta entonces. **No quieres tocar `main`** (lo que está en producción). Creas una rama `feature-carrito`, trabajas ahí sin miedo, y cuando esté listo, lo fusionas a `main`.

```mermaid
gitGraph
    commit id: "A"
    commit id: "B"
    commit id: "C"
    branch feature-carrito
    commit id: "D"
    commit id: "E"
    commit id: "F"
```

### Comandos
```bash
git branch                  # lista ramas; * = actual
git branch feature-carrito  # crea la rama (pero no cambias a ella)
git checkout feature-carrito# cambia a la rama
git checkout -b feature-x   # crea Y cambia (atajo)
git switch -c feature-x     # versión moderna equivalente a lo anterior
git branch -d feature-x     # borra rama ya fusionada
git branch -D feature-x     # borra rama aunque NO esté fusionada (cuidado)
```

> **Advertencia:** Al cambiar de rama (`checkout`/`switch`), Git mueve tus archivos del working directory para que coincidan con esa rama. Guarda tus commits antes o usa `stash` (sección 20).

---

<a id="seccion-15"></a>
## 15. Fusión (`merge`) y reescritura de historia

### `git merge` — unir ramas
```bash
git checkout main
git merge feature-carrito
```
Git intenta combinar los cambios automáticamente:
- Si las ramas tocaron **archivos distintos** o **líneas distintas** → fusión automática (auto-merge).
- Si tocaron **las mismas líneas** → **conflicto** (sección 16).

Tras un merge exitoso, se crea un *commit de fusión* (merge commit) que tiene dos padres.

### Merge fast-forward vs. no-fast-forward
- Si `main` no avanzó desde que sacaste la rama, Git hace "fast-forward" (solo mueve el puntero, no crea commit de fusión).
- Para forzar un commit de fusión aunque pueda fast-forward: `git merge --no-ff feature`.

### Reescritura de historia (avanzado, con cuidado)
- `git rebase main` "recoloca" tus commits encima de main (historia lineal, más limpia) pero **reescribe hashes** → nunca lo uses en ramas compartidas.
- Nosotros nos centraremos en `merge`, más seguro para principiantes.

---

<a id="seccion-16"></a>
## 16. Conflictos de fusión: causa y resolución paso a paso

### ¿Por qué ocurren?
Dos ramas modifican **la misma línea del mismo archivo** y Git no sabe cuál conservar.

### Ejemplo y resolución
Supón que en `main` el título es `<h1>Inicio</h1>` y en tu rama lo cambiaste a `<h1>Tienda</h1>`, mientras otro lo cambió en main a `<h1>Bienvenido</h1>`.

Al hacer `git merge`, Git escribe en el archivo:
```text
<<<<<<< HEAD
<h1>Bienvenido</h1>
=======
<h1>Tienda</h1>
>>>>>>> feature-carrito
```
- `<<<<<<< HEAD` ... `=======` → lo que hay en tu rama actual (main).
- `=======` ... `>>>>>>> feature-carrito` → lo que viene de la rama que fusionas.

### Pasos para resolver
1. Abre el archivo con conflictos (busca `<<<<<<<`).
2. Decide qué versión conservar (o combina ambas). Borra las marcas `<<<<<<<`, `=======`, `>>>>>>>`.
3. Guarda el archivo.
4. `git add archivo` (marca como resuelto).
5. `git commit` (Git crea el merge commit; no pongas `-m` para que abra el mensaje por defecto, o pon uno claro).

```bash
# Ver qué archivos siguen en conflicto
git status

# (editas el archivo y dejas, p.ej.: <h1>Tienda - Bienvenido</h1>)

git add index.html
git commit -m "Resuelve conflicto de título fusionando ambas versiones"
```

> **VS Code** muestra un editor visual de conflictos con botones "Accept Current / Incoming / Both". Muy recomendable para empezar.

> Para evitar conflictos: coordínate con el equipo, haz `pull` frecuente y divide el trabajo en archivos/distintas partes.

---

<a id="seccion-17"></a>
## 17. Deshacer cambios: `restore`, `reset`, `revert`, `reflog`

Esta es la sección donde más se equivocan los principiantes. Tabla comparativa clara:

| Quieres… | Comando | ¿Borra historia? | ¿Seguro en remoto? |
|----------|---------|------------------|--------------------|
| Descartar cambios no guardados de un archivo | `git restore archivo` | No | Sí (solo local) |
| Sacar un archivo del staging | `git restore --staged archivo` | No | Sí |
| Deshacer un commit creando uno nuevo | `git revert <hash>` | No (añade) | Sí |
| Borrar commits y cambios (local) | `git reset --hard <hash>` | **Sí** | No |
| Recuperar algo tras un reset | `git reflog` | — | — |

### `git restore` (moderno, recomendado)
```bash
git restore index.html        # descarta cambios: deja el archivo como el último commit
git restore --staged index.html  # lo quita del staging pero mantiene tus ediciones
```

### `git revert` (seguro para compartir)
Crea un **nuevo commit** que deshace los cambios de otro. La historia queda intacta y rastreable.
```bash
git revert HEAD            # deshace el último commit
git revert a1b2c3d         # deshace el commit concreto
```

### `git reset --hard` (¡peligroso!)
Mueve el puntero de la rama atrás y **borra** los cambios de esos commits del working directory.
```bash
git reset --hard a1b2c3d   # vuelve a ese commit y borra lo posterior
```
Solo en local y cuando estés **seguro**. El trabajo borrado no aparece en `git log`, pero a veces se puede rescatar con `reflog`.

### `git reflog` (la red de seguridad)
Registra cada movimiento de `HEAD`. Si hiciste un `reset` mal, aquí encontrarás el hash anterior y podrás volver.
```bash
git reflog
#  a1b2c3d HEAD@{0}: reset: moving to a1b2c3d
#  e4f5g6h HEAD@{1}: commit: Mi trabajo importante  ← ¡recuperable!
git reset --hard e4f5g6h   # lo recuperas
```

---

<a id="seccion-18"></a>
## 18. `.gitignore` y gestión segura de secretos

No todo debe guardarse en Git. Cosas que **siempre** ignoramos:
- Dependencias instaladas: `node_modules/`, `vendor/`
- Archivos de compilación: `dist/`, `build/`
- Variables de entorno con secretos: `.env`
- Logs, cachés, archivos de sistema (`.DS_Store`, `Thumbs.db`)

### Crear `.gitignore`
```bash
# En la raíz del proyecto:
cat > .gitignore << 'EOF'
node_modules/
dist/
.env
*.log
.DS_Store
EOF
```

Sintaxis útil:
- `carpeta/` ignora la carpeta entera.
- `*.log` ignora cualquier archivo .log.
- `!importante.log` incluye uno que el patrón anterior ignoraría (negación).
- `# comentario` para documentar.

### Si ya subiste algo que no debías (ej. `.env`)
```bash
git rm --cached .env       # lo quita del repo pero lo deja en tu disco
echo ".env" >> .gitignore
git add .gitignore
git commit -m "Excluye .env del repositorio"
```

> **SEGURIDAD CRÍTICA:** Si subes una contraseña o token a Git/GitHub, **queda en el historial aunque lo borres después**. Acción inmediata:
> 1. Cambia la contraseña/token en el servicio real (revócalo).
> 2. Usa herramientas como `git filter-repo` o BFG para limpiar el historial.
> 3. Considera el secreto como comprometido para siempre.

---

<a id="seccion-19"></a>
## 19. Tags y versionado semántico

Los **tags** marcan puntos concretos, normalmente **versiones de release** (v1.0.0).

```bash
git tag v1.0.0                       # tag ligero
git tag -a v1.0.0 -m "Release estable 1.0"   # tag anotado (recomendado)
git tag                               # lista tags
git push origin v1.0.0                # los tags NO se suben con push normal
git push origin --tags                # sube todos los tags
git checkout v1.0.0                   # ver esa versión (modo "detached HEAD")
```

### Versionado Semántico (SemVer)
Formato `MAYOR.MINOR.PATCH` (ej. `2.3.1`):
- **MAYOR:** cambios incompatibles (rompe lo anterior).
- **MINOR:** nuevas funciones compatibles.
- **PATCH:** correcciones de bugs.

---

<a id="seccion-20"></a>
## 20. `stash`: guardar el trabajo a medias

A veces estás a mitad de algo y necesitas cambiar de rama sin hacer commit de código a medio hacer. `stash` "guarda en un cajón" tus cambios sin commit.

```bash
git stash               # guarda los cambios sin commitear
git stash list          # ver stashes guardados
git checkout main       # ahora puedes cambiar de rama limpiamente
git checkout feature
git stash pop           # recupera y elimina el stash
# o git stash apply     # recupera pero lo deja en la lista
```

---

<a id="seccion-21"></a>
## 21. Flujos de trabajo (workflows) reales

### A) Flujo sencillo (individual / pequeño equipo)
```mermaid
flowchart LR
    Work["Trabajar en main"] --> Commit["Crear commits"] --> Push["git push"]
```
Suficiente para proyectos personales o prácticas.

### B) Feature Branch (el estándar en empresas pequeñas)
```mermaid
gitGraph
    commit id: "main inicial"
    branch feature-login
    commit id: "Login"
    checkout main
    merge feature-login
    branch feature-carrito
    commit id: "Carrito"
    checkout main
    merge feature-carrito
```
Cada funcionalidad en su rama, se fusiona tras revisión.

### C) GitFlow (más formal)
Ramas: `main` (producción), `develop` (integración), `feature/*`, `release/*`, `hotfix/*`. Útil en equipos grandes con releases programados.

Para DAW basta dominar **Feature Branch** + `main`.

---

<a id="seccion-22"></a>
## 22. Git y despliegue web (CI/CD, servidores, plataformas)

Aquí conectamos con nuestro módulo. El despliegue consiste en llevar tu código a un servidor para que los usuarios lo usen. Git es el mecanismo de transporte.

### A) Despliegue manual en servidor Linux
Tienes tu web en GitHub y un servidor con Linux. En el servidor:
```bash
cd /var/www/mi-web
git pull origin main      # baja la última versión
npm install               # instala dependencias (si es Node)
sudo systemctl restart mi-web   # reinicia la app
```
Cada actualización = un `git pull`. Simple y efectivo.

### B) Plataformas con despliegue automático (Netlify, Vercel, Render)
Conectas tu cuenta a GitHub. Cada `git push` a `main` dispara automáticamente:
1. Clonar repo.
2. Instalar dependencias.
3. Build (compilar).
4. Publicar.
Esto es **CI/CD** (Integración y Despliegue Continuo). No tocas el servidor: solo haces push.

### C) Despliegue con contenedores (Docker)
El `Dockerfile` parte del repo Git; al actualizar, reconstruyes la imagen desde el nuevo commit.

> **Resumen para el examen:** Git es el origen de casi todo despliegue moderno. Saber `clone`, `pull`, `push` y ramas es imprescindible para desplegar.

---

<a id="seccion-23"></a>
## 23. Casos prácticos resueltos

### Caso 1: "Rompí main, quiero volver a ayer"
```bash
git log --oneline          # localiza el commit bueno, p.ej. a1b2c3d
git revert --no-edit b2c3d4e   # revierte el commit problemático (seguro)
git push origin main
```

### Caso 2: "Trabajo en equipo y me sale conflicto al pull"
```bash
git pull origin main        # conflicto en index.html
# edito index.html, dejo lo correcto, borro marcas
git add index.html
git commit -m "Resuelve conflicto de pull en index.html"
git push origin main
```

### Caso 3: "Quiero probar una idea sin manchar main"
```bash
git checkout -b experimento
# ... pruebas ...
git checkout main
git branch -D experimento   # si no sirvió, borro sin miedo
```

---

<a id="seccion-24"></a>
## 24. Errores frecuentes y cómo salir de ellos

| Error / Síntoma | Causa | Solución |
|-----------------|-------|----------|
| `fatal: not a git repository` | Estás fuera de un repo | `cd` a la carpeta correcta o `git init` |
| `Please tell me who you are` | Falta `user.name`/`user.email` | Configúralos (sección 5) |
| `failed to push` / `non-fast-forward` | El remoto tiene commits que no tienes | `git pull` primero, luego `git push` |
| `merge conflict` | Misma línea editada en ambas ramas | Resuelve manualmente (sección 16) |
| `Untracked files` molestos | Archivos que no quieres (logs, etc.) | Añádelos a `.gitignore` |
| Borré con `reset --hard` y quiero recuperar | Moví el puntero | `git reflog` y `git reset --hard <hash>` |
| `detached HEAD` | Hice `checkout` a un commit/tag, no rama | `git switch -` o `git checkout main` para volver |
| Subí un `.env` con contraseña | Secreto en historial | Rueda el secreto + limpia historial |

---

<a id="seccion-25"></a>
## 25. Glosario ampliado

- **Repository / repo:** proyecto bajo control de versiones.
- **Commit:** instantánea de cambios con mensaje y metadatos.
- **Hash / SHA:** identificador único de cada commit (ej. `a1b2c3d`).
- **Branch (rama):** línea de desarrollo independiente.
- **HEAD:** puntero al commit actual.
- **Merge:** unir dos ramas.
- **Conflict (conflicto):** discrepancia que requiere decisión manual.
- **Remote:** copia del repo en otro lugar (GitHub).
- **Origin:** nombre por defecto del remoto principal.
- **Clone:** copia completa de un remoto (historia incluida).
- **Fetch:** traer commits remotos sin fusionar.
- **Pull:** fetch + merge.
- **Push:** enviar commits al remoto.
- **Staging area / index:** zona de preparación para el commit.
- **Working directory:** tus archivos tal cual los editas.
- **Tag:** etiqueta de versión.
- **Stash:** guardar cambios sin commit temporalmente.
- **Fork:** copia de un repo ajeno en tu cuenta (en plataformas).
- **Pull Request / Merge Request:** petición para integrar una rama.
- **CI/CD:** integración y despliegue continuo automatizado.
- **Detached HEAD:** estás en un commit suelto, no en una rama.

---

<a id="seccion-26"></a>
## 26. Hoja de referencia (cheat sheet)

```bash
# --- CONFIGURACIÓN ---
git config --global user.name "Nombre"
git config --global user.email "email"
git config --global init.defaultBranch main

# --- CREAR / CLONAR ---
git init
git clone <url>

# --- ESTADO E HISTORIAL ---
git status
git log --oneline --graph --all
git diff
git diff --staged
git show <hash>

# --- PREPARAR Y GUARDAR ---
git add <archivo>          # o git add .  para todo
git commit -m "mensaje"

# --- RAMAS ---
git branch                 # lista
git branch <nombre>        # crea
git checkout <rama>        # cambia (clásico)
git switch <rama>          # cambia (moderno)
git checkout -b <rama>     # crea y cambia
git merge <rama>           # fusiona en la actual
git branch -d <rama>       # borra (fusionada)
git branch -D <rama>       # borra (forzado)

# --- REMOTO ---
git remote add origin <url>
git remote -v
git fetch origin
git pull origin main
git push -u origin main
git push origin main

# --- DESHACER ---
git restore <archivo>            # descarta cambios
git restore --staged <archivo>   # saca del staging
git revert <hash>                # deshace con nuevo commit
git reset --hard <hash>          # BORRA (solo local)
git reflog                       # red de seguridad

# --- IGNORAR / STASH / TAGS ---
echo "node_modules/" > .gitignore
git stash / git stash pop
git tag -a v1.0.0 -m "mensaje"
git push origin --tags
```

---

!!!warning "**Consejo final del profesor**"
     Git se aprende usándolo. Crea un repo de prueba, rompe cosas a propósito y practica `reflog` y `revert`. La confianza con Git viene de haberse recuperado de errores, no de no cometerlos.
