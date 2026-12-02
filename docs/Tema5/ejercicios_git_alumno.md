# Ejercicios de Git – Despliegue de Aplicaciones Web
### Banco de ejercicios elaborado y progresivo (con solución paso a paso)

!!!note "Observación"

    +  **Cómo usar este documento:** Los ejercicios van de menor a mayor dificultad. Haz cada uno en tu máquina. 
    En cada uno encontrarás:
        +  **Contexto** (por qué sirve en la vida real)
        +  **Enunciado**
        +  **Paso a paso sugerido**
        +  **Solución completa** 
        +  **Comprobación**.
        + Al final: un **examen práctico integrador** y una **rúbrica**.

---

# NIVEL 1 — Fundamentos

## Ejercicio 1 — Crear un repositorio web desde cero
**Contexto:** Es la primera práctica en Git.

**Enunciado:** Crea la carpeta `sitio-web` con estructura `index.html`, `css/estilos.css` y `js/app.js`. Inicializa Git y haz un commit inicial con mensaje claro. Configura tu identidad.

**Paso a paso sugerido**

1. Crear carpetas y archivos.
2. `git init`.
3. `git config` (si no está hecho).
4. `git add` + `git commit`.

**Solución**
```bash
mkdir -p sitio-web/css sitio-web/js
cd sitio-web
git init
git config user.name "Ana López"
git config user.email "ana@alumno.edu.es"

printf '<!DOCTYPE html>\n<html>\n<head><link rel="stylesheet" href="css/estilos.css"></head>\n<body><h1>Inicio</h1><script src="js/app.js"></script></body>\n</html>\n' > index.html
echo "body { font-family: sans-serif; margin: 0; }" > css/estilos.css
echo "console.log('App cargada');" > js/app.js

git add .
git commit -m "Commit inicial: estructura base del sitio web"
```

**Comprobación**
```bash
git log --oneline        # 1 commit
git status               # "nothing to commit, working tree clean"
```

---

## Ejercicio 2 — Construir un historial lógico (varios commits)
**Contexto:** Un commit gigante es mala práctica. El historial debe contar la historia por fases.

**Enunciado:** Partiendo del ejercicio 1, añade en commits separados: (a) una página `about.html`, (b) una mejora de CSS (color de fondo), (c) un console.log extra en `app.js`.

**Solución**
```bash
# (a) Nueva página
echo "<h1>Sobre mí</h1>" > about.html
git add about.html
git commit -m "Añade página about.html"

# (b) Mejora de estilos
echo "body { background:#f0f0f0; font-family: sans-serif; margin:0; }" > css/estilos.css
git add css/estilos.css
git commit -m "Mejora estilos: color de fondo y tipografía"

# (c) JS extra
echo "console.log('Página about lista');" >> js/app.js
git add js/app.js
git commit -m "Añade log de carga en app.js"
```

**Comprobación**
```bash
git log --oneline        # 4 commits con mensajes distintos
```

---

## Ejercicio 3 — Inspeccionar y comparar cambios
**Contexto:** Antes de commitear, un profesional revisa qué va a guardar.

**Enunciado:** Modifica `index.html` (cambia el `<h1>` a "Bienvenido"). Usa `git diff` para ver el cambio, luego `git restore` para descartarlo y vuelve al estado original.

**Solución**
```bash
# Supongamos index.html empieza con <h1>Inicio</h1>
sed -i 's#<h1>Inicio</h1>#<h1>Bienvenido</h1>#' index.html
git diff                 # muestra el cambio en rojo/verde
git restore index.html   # lo descartamos
git diff                 # ya no muestra nada
```

**Comprobación**
```bash
git status               # "nothing to commit"
grep "Inicio" index.html # sigue siendo "Inicio"
```

---

# NIVEL 2 — Ignorar y secretos

## Ejercicio 4 — Excluir secretos y dependencias (`.gitignore`)
**Contexto:** Tu app usa variables de entorno y Node. Nada de eso debe subirse.

**Enunciado:** Crea `.env` (con `DB_PASSWORD=secreto`), `.env.example` (sin secreto, sí versionable), e `instalado/` (carpeta de prueba). Configura `.gitignore` para ignorar `.env` e `instalado/`, y haz commit solo de lo permitido.

**Solución**
```bash
echo "DB_PASSWORD=secreto123" > .env
echo "DB_PASSWORD=" > .env.example
mkdir instalado && echo "basura" > instalado/x.txt

printf '.env\ninstalado/\nnode_modules/\n*.log\n' > .gitignore

git add .gitignore .env.example
git commit -m "Añade .gitignore y plantilla .env.example sin secretos"
```

**Comprobación**
```bash
git status              # .env e instalado/ NO aparecen
git ls-files | grep -E '\.env$|instalado'   # sin resultados
```

> Si `.env` ya estuviera rastreado: `git rm --cached .env` y re-commit.

---

# NIVEL 3 — Ramas y fusión

## Ejercicio 5 — Desarrollar una funcionalidad en rama
**Contexto:** Añades un carrito sin tocar la web estable (`main`).

**Enunciado:** Crea rama `feature-carrito`, añade `carrito.html`, commit, vuelve a `main`, fusiona y borra la rama.

**Solución**
```bash
git checkout -b feature-carrito
echo "<h1>Carrito</h1><ul><li>Producto 1</li></ul>" > carrito.html
git add carrito.html
git commit -m "Añade página de carrito en rama feature"

git checkout main
git merge feature-carrito
git branch -d feature-carrito
```

**Comprobación**
```bash
git branch                 # feature-carrito no existe
ls carrito.html            # existe en main
git log --oneline --graph  # muestra la fusión
```

---

## Ejercicio 6 — Conflicto de fusión y su resolución
**Contexto:** Dos compañeros editan el mismo título. Debes resolverlo manualmente.

**Enunciado:**

1. Desde `main`, crea `rama-a` y cambia el `<h1>` a "Bienvenido a MiTienda".
2. Vuelve a `main`, crea `rama-b` y cambia el mismo `<h1>` a "MiTienda - Inicio".
3. Fusiona `rama-a` en main (sin conflicto). Luego fusiona `rama-b` (conflicto esperado).
4. Resuelve dejando "MiTienda - Inicio".

**Solución**
```bash
# 1. rama-a
git checkout -b rama-a
sed -i 's#<h1>Inicio</h1>#<h1>Bienvenido a MiTienda</h1>#' index.html
git add index.html
git commit -m "Título: Bienvenido a MiTienda"

# 2. rama-b desde main
git checkout main
git checkout -b rama-b
sed -i 's#<h1>Inicio</h1>#<h1>MiTienda - Inicio</h1>#' index.html
git add index.html
git commit -m "Título: MiTienda - Inicio"

# 3. fusionar a (ok) y b (conflicto)
git merge rama-a
git merge rama-b
# Git avisa: "CONFLICT (content): Merge conflict in index.html"
```

Ahora editas `index.html`. Verás:
```text
<<<<<<< HEAD
<h1>Bienvenido a MiTienda</h1>
=======
<h1>MiTienda - Inicio</h1>
>>>>>>> rama-b
```
Lo dejas así (resuelto):
```html
<h1>MiTienda - Inicio</h1>
```
Y continuas:
```bash
git add index.html
git commit -m "Resuelve conflicto de título a favor de MiTienda - Inicio"
git branch -d rama-a rama-b
```

**Comprobación**
```bash
grep "MiTienda - Inicio" index.html    # aparece
git status                             # sin conflictos
git log --oneline --graph              # ambas ramas fusionadas
```

---

# NIVEL 4 — Recuperación y remotos

## Ejercicio 7 — Deshacer un commit de forma segura (`revert`)
**Contexto:** Subiste un commit que rompe la página y ya está en el remoto compartido. No puedes borrar historia.

**Enunciado:** Con al menos 3 commits, usa `git revert` sobre el último para deshacerlo creando un nuevo commit.

**Solución**
```bash
git log --oneline          # identifica el último (HEAD)
git revert --no-edit HEAD
```

**Comprobación**
```bash
git log --oneline          # nuevo commit "Revert ..."
git show HEAD              # muestra que deshizo los cambios
```

---

## Ejercicio 8 — Publicar en GitHub y simular despliegue
**Contexto:** Entregar el proyecto y luego actualizar un servidor con `git pull`.

**Enunciado:**

1. Crea un repo vacío en GitHub (en el navegador).
2. Enlaza tu repo local y sube `main`.
3. Simula un servidor: clona el repo en `/tmp/servidor`, haz un nuevo commit local (añade un footer), súbelo, y en el "servidor" haz `pull` para ver la actualización.

**Solución**
```bash
# 2. Enlazar y subir
git remote add origin https://github.com/usuario/sitio-web.git
git branch -M main
git push -u origin main

# 3. Simular servidor
git clone https://github.com/usuario/sitio-web.git /tmp/servidor

# En local, más tarde:
echo "<footer>© 2026 MiTienda</footer>" >> index.html
git add index.html
git commit -m "Añade footer de copyright"
git push origin main

# En el servidor:
cd /tmp/servidor
git pull origin main
grep "footer" index.html    # el cambio llegó
```

**Comprobación**
```bash
# /tmp/servidor/index.html contiene el footer
```

---

# NIVEL 5 — Versionado y despliegue continuo

## Ejercicio 9 — Tags de versión (release)
**Contexto:** Tu sitio está listo para producción; hay que marcar v1.0.0.

**Enunciado:** Crea un tag anotado `v1.0.0` con mensaje "Primera versión estable", súbelo y listado.

**Solución**
```bash
git tag -a v1.0.0 -m "Primera versión estable del sitio web"
git push origin v1.0.0
git tag
```

**Comprobación**
```bash
git show v1.0.0                  # autor, fecha, mensaje
git ls-remote --tags origin      # confirmar en remoto
```

---

## Ejercicio 10 — Flujo completo tipo "Feature Branch + despliegue"
**Contexto:** Trabajo real de equipo: ramas, revisión, fusión, tag y despliegue.

**Enunciado (encadenado):**

1. `init` + commit inicial.
2. Rama `feature-login` → añade `login.html` → commit → fusión a `main`.
3. Rama `feature-registro` → añade `registro.html` → commit → fusión a `main`.
4. `.gitignore` con `node_modules/` y `.env`.
5. Subir a remoto.
6. Tag `v1.0.0`.
7. Mostrar `git log --graph --oneline --all`.

**Solución**
```bash
mkdir proyecto-final && cd proyecto-final && git init
echo "<h1>MiTienda</h1>" > index.html
git add . && git commit -m "Commit inicial"

git checkout -b feature-login
echo "<h1>Login</h1>" > login.html
git add login.html && git commit -m "Añade login.html"
git checkout main && git merge feature-login && git branch -d feature-login

git checkout -b feature-registro
echo "<h1>Registro</h1>" > registro.html
git add registro.html && git commit -m "Añade registro.html"
git checkout main && git merge feature-registro && git branch -d feature-registro

printf 'node_modules/\n.env\n' > .gitignore
git add .gitignore && git commit -m "Añade .gitignore"

git remote add origin https://github.com/usuario/proyecto-final.git
git push -u origin main

git tag -a v1.0.0 -m "Release 1.0.0"
git push origin v1.0.0

git log --graph --oneline --all
```

**Comprobación**
```bash
git log --graph --oneline --all   # muestra main + ambas features fusionadas + tag
git branch                        # solo main
```

---

# EXAMEN PRÁCTICO INTEGRADOR (sin solución: demuéstralo)

> Este es un formato de una hipotética prueba práctica para comprobar tus conocimientos. Hazlo sin consultar.

**Enunciado:** Desarrolla un mini sitio y gestiona su ciclo de vida con Git:

1. Crea repo `examen-git` con `index.html` y `style.css`.
2. Haz 2 commits distintos con mensajes correctos.
3. Crea rama `feature-galeria`, añade `galeria.html`, fusiónala a `main`.
4. Añade `.gitignore` ignorando `.env` y `tmp/`.
5. Crea un `.env` con `API_KEY=abc123` y demuestra que NO se rastrea.
6. Simula un error: haz un commit que borre el `<h1>` de `index.html` y luego **revértelo** con `git revert`.
7. Crea tag `v1.0.0` y súbelo.
8. Entrega captura de `git log --graph --oneline --all`.

**Criterios de evaluación:** historial limpio, ramas usadas, secretos excluidos, recuperación con revert, tag presente.

---

# RÚBRICA DE AUTOEVALUACIÓN

| Criterio | Dominado | Repasar |
|----------|-------------|------------|
| Crear repo y commits con mensajes claros | | |
| Usar `status`, `log`, `diff` para inspeccionar | | |
| Configurar `.gitignore` y excluir secretos | | |
| Crear, fusionar y borrar ramas | | |
| Resolver conflictos de merge manualmente | | |
| Deshacer con `restore`, `revert`, `reflog` | | |
| Trabajar con remoto (`clone`, `pull`, `push`, `fetch`) | | |
| Crear y publicar tags de versión | | |
| Simular un despliegue con `pull` en servidor | | |
| Explicar el flujo de despliegue con Git/CI-CD | | |

