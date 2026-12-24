# El enunciado de los incidentes de Git

En este taller vas a trabajar con un repositorio que ya tiene historial, ramas
y etiquetas. No vas a crear nada desde cero: vas a **arreglar** lo que se ha
roto.

Cada Incidente empieza con un **sistema que falla**. Tu trabajo es hacer tres
cosas, en este orden:

1. **Diagnosticar.** Averiguar qué está mal y **demostrarlo** con una orden.
2. **Resolver.** Devolver el repositorio a un estado correcto.
3. **Justificar.** Explicar por qué la solución rápida que se te ocurre
   primero **no** es aceptable en este caso.

!!!warning "Antes de empezar"
    Necesitas tu propia cuenta de GitHub y un repositorio vacío llamado
    `mi-tienda`. El montaje está explicado en `https://raul-profesor.github.io/Despliegue/Tema5/DESPLIEGUE/`.

---

## Incidente 1 — El trabajo a medias desapareció

!!!note "Contexto"
    Martes por la tarde. Estás a mitad de un cambio en los estilos del sitio:
    has tocado `css/estilos.css` y `js/app.js` y todavía no lo has confirmado.
    Te llaman para comer y, al volver, el repositorio está limpio. Tus
    cambios no están en ningún sitio.

    Recuerdas que antes de irte hiciste una cosa para apartar el trabajo a
    medias, porque tenías que cambiar de rama. Pero ahora mismo estás en
    `feature-carrito` y no en `main`.

**Objetivo**: recuperar el trabajo que dejaste a medias.

**Qué debes entregar**

1. El diagnóstico: dónde está tu trabajo y con qué orden lo compruebas.
2. La resolución: las órdenes para recuperarlo.
3. La justificación: por qué no deberías volver a escribir el código a mano.

!!!question "Pista"
    El comando que hiciste al irte sigue ahí. Solo hay que encontrarlo.

---

## Incidente 2 — El servidor no me deja subir mi trabajo

!!!note "Contexto"
    Jueves, 18:40. El servidor de staging está esperando el despliegue de la
    tarde y tu `git push` lleva diez minutos rechazado. En el terminal:

    ```
    ! [rejected]        main -> main (fetch first)
    error: falló el empuje de algunas referencias a '...'
    ```

    Un compañero de clase subió sus cambios hace veinte minutos. Tú no has
    tocado nada del servidor.

**Objetivo**: que tu trabajo llegue al remoto **sin perder nada** — ni lo tuyo
ni lo del compañero.

**Qué debes entregar**

1. El diagnóstico: qué ha pasado exactamente, y con qué orden lo demuestras.
2. La resolución: las órdenes para salir de la situación.
3. La justificación: por qué `git push --force` **no** es aceptable aquí.

!!!question "Pista"
    Tu rama y la del remoto tienen caminos distintos. El grafo del historial
    te lo enseña.

---

## Incidente 3 — El compañero y yo tocamos lo mismo

!!!note "Contexto"
    Estás integrando el trabajo de tu compañero. El repositorio tiene dos
    ramas (`rama-izquierda` y `rama-derecha`) y tú estás en `main`. Al
    integrar, el repositorio se para y te deja el fichero `index.html` con
    marcas extrañas:

    ```
    <<<<<<< HEAD
    ...
    =======
    ...
    >>>>>>> rama-derecha
    ```

    El sitio tiene que seguir funcionando después de integrarlo.

**Objetivo**: integrar el trabajo del compañero y dejar `main` con el sitio
en pie.

**Qué debes entregar**

1. El diagnóstico: qué estado tiene el repositorio y cómo lo compruebas.
2. La resolución: las órdenes para resolverlo y confirmar la integración.
3. La justificación: por qué no basta con elegir una de las dos versiones y
   tirar.

!!!question "Pista"
    Las dos versiones no se contradicen: las dos tienen razón en parte.

---

## Incidente 4 — Volví a la versión vieja y no sé dónde estoy

!!!note "Contexto"
    Querías ver cómo era el sitio antes de la última versión. Hiciste un
    `git checkout` de la etiqueta `v0.9.0` y desde entonces todo va raro:
    los cambios que haces no aparecen en ninguna rama y el repositorio no
    parece saber en qué está.

**Objetivo**: volver a un estado en el que se pueda trabajar con normalidad,
**sin perder** el trabajo que tuvieras hecho.

**Qué debes entregar**

1. El diagnóstico: en qué estado está el repositorio y cómo lo compruebas.
2. La resolución: las órdenes para volver a trabajar sobre `main`.
3. La justificación: por qué `git switch -` es mejor que `git checkout -b
   otra-cosa` para salir de esta situación.

!!!question "Pista"
    Git guarda por dónde has pasado. Tú no tienes que acordarte.

---

## Incidente 5 — Deshice un commit que era importante

!!!note "Contexto"
    Estabas limpiando el historial de la rama `main` y te pasaste: un commit
    con la ventana modal que habías hecho hace media hora ha desaparecido del
    `git log`. El fichero `js/ventana-modal.js` ya no está en el repositorio.

    El commit **no** estaba subido al remoto, así que no hay forma de
    recuperarlo desde GitHub.

**Objetivo**: recuperar ese commit y devolverlo a `main`.

**Qué debes entregar**

1. El diagnóstico: por qué el commit no aparece en el log, y qué orden te
   dice dónde está.
2. La resolución: las órdenes para volver a ese commit.
3. La justificación: por qué esta vez `git reset` sí es la herramienta
   correcta, aunque en el Incidente 1 no lo fuera.

!!!question "Pista"
    `git log` te cuenta una historia. Hay otro comando que te cuenta **todas**,
    incluidas las que no te gustan.

---

## Incidente 6 — Mi rama no tiene a nadie detrás

!!!note "Contexto"
    Has creado la rama `feature-ofertas`, has trabajado en ella y has hecho un
    commit. Cuando intentas subirla:

    ```
    fatal: The current branch feature-ofertas has no upstream branch.
    ```

    Has subido ramas antes sin problema. ¿Qué ha cambiado?

**Objetivo**: subir tu rama y que a partir de ahora los `git push` normales
funcionen.

**Qué debes entregar**

1. El diagnóstico: qué significa "upstream" y cómo se comprueba qué rama
   remota tiene asignada la tuya.
2. La resolución: las órdenes para subir la rama y dejarla enlazada.
3. La justificación: por qué `git push origin feature-ofertas` a secas no
   basta para el objetivo que te has fijado.

---

## Incidente 7 — La contraseña de la base de datos está en el repo

!!!note "Contexto"
    Un compañero ha subido un fichero `.env` con las credenciales de la base
    de datos de prácticas y ha hecho commit. El fichero está en el
    repositorio y se ve en el historial.

    En el fichero aparecen `DB_PASSWORD` y `API_KEY`.

**Objetivo**: que las credenciales dejen de estar en el repositorio y que no
vuelvan a meterse.

**Qué debes entregar**

1. El diagnóstico: si el fichero está versionado o solo en tu disco, y cómo
   lo compruebas.
2. La resolución: las órdenes para sacarlo y para que no vuelva a pasar.
3. La justificación: **qué hay que hacer además**, y por qué quitar el
   fichero del repositorio **no** basta por sí solo.

!!!warning "Importante"
    Piensa en quién más puede ver ese repositorio y en qué pasa con la
    contraseña dentro de seis meses.

---

## Incidente 8 — La etiqueta nueva no aparece en GitHub

!!!note "Contexto"
    Has preparado la versión 1.1.0 del sitio: registras los cambios en un
    `CHANGELOG.md`, haces commit y creas la etiqueta `v1.1.0`. Todo bien en
    tu máquina.

    Vas a GitHub a crear la release y la etiqueta no aparece. La pestaña
    "Tags" del repositorio solo muestra `v0.9.0` y `v1.0.0`.

**Objetivo**: que la etiqueta llegue al remoto.

**Qué debes entregar**

1. El diagnóstico: dónde está la etiqueta y dónde no, con las órdenes que lo
   demuestran.
2. La resolución: las órdenes para publicarla.
3. La justificación: por qué `git push` no la lleva, aunque hayas subido
   commits sin problema.

---

## Incidente 9 — Git no sabe quién eres

!!!note "Contexto"
    Un martes sin más, `git commit` te responde:

    ```
    Identidad del autor desconocido

    *** Por favor cuéntame quién eres.
    ```

    El repositorio es nuevo, lo has clonado esta mañana y no has configurado
    nada.

**Objetivo**: poder hacer commits que aparezcan con tu nombre.

**Qué debes entregar**

1. El diagnóstico: qué le falta a git para poder firmar tus commits.
2. La resolución: las órdenes para configurarlo.
3. La justificación: qué diferencia hay entre configurar la identidad en el
repositorio y configurarla en tu máquina.

!!!question "Pista"
    La respuesta te la da el propio mensaje de error.




