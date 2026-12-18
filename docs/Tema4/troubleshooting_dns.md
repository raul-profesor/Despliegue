# Laboratorio de Troubleshooting DNS

**Despliegue de aplicaciones web · UD4 · DNS**

## Índice

- [Qué hay montado](#que-hay-montado)
- [Cómo desplegar este escenario](#como-desplegar-este-escenario)
- [Primeros pasos: conectar y recoger los datos](#primeros-pasos-conectar-y-recoger-los-datos)
- [Objetivo del laboratorio: directa **e** inversa](#objetivo-del-laboratorio-directa-e-inversa)
- [Consultar con `dig` y con `nslookup`](#consultar-con-dig-y-con-nslookup)
- [Consultas sin recursión (`+norecurse`)](#consultas-sin-recursion-norecurse)
- [El nombre y el alias: ambos tienen que funcionar](#el-nombre-y-el-alias-ambos-tienen-que-funcionar)
- [Recargar las zonas con `rndc`](#recargar-las-zonas-con-rndc)
- [Comprobar la sintaxis y el estado de BIND](#comprobar-la-sintaxis-y-el-estado-de-bind)
- [`$ORIGIN`: qué pasa si el fichero de zona no lo lleva](#origin-que-pasa-si-el-fichero-de-zona-no-lo-lleva)
- [Configurar el DNS de un cliente en Linux](#configurar-el-dns-de-un-cliente-en-linux)
- [Reglas de la práctica](#reglas-de-la-practica)
- [Referencias](#referencias)

---

## 1. Qué hay montado {#que-hay-montado}

En una VPC de AWS hay **tres máquinas** y una aplicación web:

```mermaid
flowchart LR
    Browser["Navegador / nslookup"]
    SSH["Cliente SSH"]

    subgraph VPC["VPC (subred pública)"]
        DNS["DNS<br/>172.31.39.155<br/>Debian 12 + BIND9 :53"]
        Web["WEB<br/>172.31.42.21<br/>Amazon Linux 2023 + nginx :80"]
        Client["CLIENTE<br/>172.31.46.150<br/>Debian 12 + dig/nslookup"]
    end

    Browser -->|"HTTP (80)"| Web
    Browser -. "nslookup" .-> DNS
    SSH -->|"SSH (22)"| Client
```

| Máquina | SO | Rol | Puerto |
|---|---|---|---|
| **DNS** | Debian 12 | Servidor BIND9, autoritativo de la zona | 53 (UDP/TCP) |
| **WEB** | Amazon Linux 2023 | nginx sirviendo la web de Ironman | 80 (HTTP) |
| **CLIENTE** | Debian 12 | Máquina desde la que consultas | — |


!!!info "Información"
  Puedes consultar el nombre de dominio con el que estamos trabajando en los archivos de zona correspondiente.


## 2. Cómo desplegar este escenario {#como-desplegar-este-escenario}

El escenario lo desplegais **un solo comando**, tal y como hemos venido haciendo hasta ahora: `make deploy`.

Podéis encontrar los archivos necesarios en el siguiente repositorio que debéis clonar: [https://github.com/raul-profesor/troubleshooting_DNS](https://github.com/raul-profesor/troubleshooting_DNS)


### 2.1 Requisitos previos

| Herramienta | Versión | Para qué |
|---|---|---|
| [Terraform](https://developer.hashicorp.com/terraform/downloads) | ≥ 1.5 | Crear las EC2, los security groups y las claves SSH |
| [Ansible](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html) | ≥ 2.15 | Configurar BIND9, nginx y la web; inyectar los errores |
| AWS CLI | v2 | Inspeccionar y corregir los security groups (incidencia DNS-007) |
| Cuenta AWS | — | Con una **VPC por defecto** y una subred **pública** con salida a Internet |

Credenciales de AWS en `~/.aws/credentials` o por variables de entorno
(`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`).

> **Región:** el laboratorio se despliega en **`us-east-1` (Norte de Virginia)**.
> En las cuentas de AWS Academy el rol de `voclabs` **solo** autoriza esa
> región; en cualquier otra, las llamadas a `DescribeImages`, `DescribeVpcs` y
> `DescribeAvailabilityZones` fallan con `UnauthorizedOperation`. Para usar otra
> región hay que tener permisos y cambiar `aws_region` en
> `terraform/environments/dns-lab.tfvars`.

### 2.2 Despliegue

```bash

git clone https://github.com/raul-profesor/troubleshooting_DNS

cd troubleshooting_DNS

make deploy
```

`make deploy` hace tres cosas, en este orden:

1. **Sortea el escenario.** Elige una combinación válida de **2 o 3 errores**
   entre las que se pueden dar a la vez sin que uno tape el síntoma de otro.
   La combinación sorteada se guarda en `.dns_errors` (fichero local, no
   versionado) para que `apply` y `configure` apliquen **siempre la misma**.
2. **Terraform crea la infraestructura:** 3 EC2 `t3.small` (DNS en Debian 12,
   WEB en Amazon Linux 2023, CLIENTE en Debian 12), los security groups
   (`dns-sg`, `web-sg`, `client-sg`) y el par de claves SSH. Además genera
   `ansible/inventory/hosts.ini` con las IPs reales y el escenario sorteado:
   **no hay que mantener IPs a mano**.
3. **Ansible configura el software y lo rompe.** Primero instala y configura
   **correctamente** BIND9, nginx y la web; después el rol `inject_errors`
   aplica los errores sorteados y **verifica cada uno con un `assert`**. Si una
   verificación falla, el despliegue se detiene: es preferible un despliegue
   fallido a uno que "parece roto" pero no lo está.

### 2.3 Otros objetivos útiles

```bash
make check             # Valida Terraform y Ansible SIN tocar AWS
make destroy           # Destruye la infraestructura (y los costes)
make clean             # Borra solo los ficheros locales (no toca AWS)
```

> `make clean` **no borra nada en AWS**: si borras el estado de Terraform, las
> EC2 y los security groups quedan huérfanos y **siguen cobrando**. Ejecuta
> antes `make destroy`, o usa `make clean-force` si sabes lo que haces.


### 2.4 Problemas frecuentes del despliegue

| Síntoma | Causa | Solución |
|---|---|---|
| `ExpiredToken` en `terraform plan` | Credenciales AWS caducadas | `aws sso login` o renueva las claves |
| `Connection refused` en `ansible-playbook` | Las instancias aún no aceptan SSH | Ya se espera automáticamente; si persiste, revisa el SG de la instancia |
| `No such file or directory` al conectar por SSH | La clave no tiene permisos 600 | `chmod 600 terraform/.ssh/*.pem` |
| `Host key verification failed` | La instancia se recreó | `ssh-keygen -f ~/.ssh/known_hosts -R "<ip>"` |
| `apt` se queja de un lock | cloud-init todavía trabajando | Espera un minuto y reintenta |
| El inventario sale vacío | `terraform apply` no se ha ejecutado | `make apply` |
| `role 'bind9' was not found` | `ansible.cfg` no se encuentra | Usa `make`, o `cd ansible` antes de `ansible-playbook` |
| `named-checkzone` falla con la zona inversa | La zona no corresponde a la subred real | Ajusta `network_cidr` en `environments/dns-lab.tfvars` |
| `InsufficientInstanceCapacity` | Capacidad agotada en la región | Cambia `instance_type` o de región |

## 3. Primeros pasos: conectar y recoger los datos {#primeros-pasos-conectar-y-recoger-los-datos}

### 3.1 Conectar por SSH al cliente Linux

La clave SSH está en `terraform/.ssh/dns-lab-ud4.pem.

```bash
chmod 600 terraform/.ssh/dns-lab-ud4.pem
ssh -i terraform/.ssh/dns-lab-ud4.pem admin@IP_CLIENTE
```

### 3.2 Conectar por SSH a los servidores (para diagnosticar)

```bash
# Servidor DNS
ssh -i terraform/.ssh/dns-lab-ud4.pem admin@IP_DNS

# Servidor web
ssh -i terraform/.ssh/dns-lab-ud4.pem ec2-user@IP_SERV_WEB
```

### 3.3 El primer paso de siempre: comprobar que la web funciona por IP

La web es **estática** y no depende del DNS, así que si responde por IP el
problema **no es nginx**: es DNS (o la red).

```bash
# Desde tu propio PC, en el navegador:
#   http://54.145.216.7/        -> la web de los 10 mejores del Mundial de IRONMAN
```

Equivale, desde el cliente Linux:

```bash
curl -sS -m 5 -o /dev/null -w "%{http_code}\n" http://172.31.42.21/
# 200   -> el servicio web funciona
```

| Resultado | Conclusión |
|---|---|
| `200` por IP | El servidor web **funciona**. El problema es de **resolución DNS**. |
| Error de conexión por IP | El problema es del **servicio web** o de la **red**, no de DNS. |

---

## 4. Objetivo del laboratorio: directa **e** inversa {#objetivo-del-laboratorio-directa-e-inversa}

**El objetivo es que las dos resoluciones funcionen, no solo una.**

```mermaid
flowchart LR
    subgraph Direct["Resolución directa (nombre → IP)"]
        Name["dominio.daw"]
        DirectIP["IP_WEB"]
        Name -->|"dig A<br/>¿Qué IP tiene este nombre?"| DirectIP
    end

    subgraph Reverse["Resolución inversa (IP → nombre)"]
        IP["IP_WEB"]
        ReverseName["dominio.daw"]
        IP -->|"dig -x<br/>¿Qué nombre tiene esta IP?"| ReverseName
    end
```

Son **dos zonas independientes**: que una funcione **no dice nada** de la otra.
Una avería puede romper solo la inversa (la directa sigue perfect functioned) o
solo la directa. Por eso el enunciado de tu incidencia te dirá a cuál de las dos
se refiere.

### 4.1 Cómo se relacionan: la etiqueta invertida

En la zona inversa, la etiqueta de un PTR son los octetos de la IP **en orden
invertido**, quitando el prefijo de la zona. Con la subred del ejemplo
(`172.31.32.0/20` → zona `31.172.in-addr.arpa`):

| IP | Consulta inversa completa | Etiqueta en la zona `31.172.in-addr.arpa` |
|---|---|---|
| `172.31.39.155` (DNS) | `155.39.31.172.in-addr.arpa` | `155.39.31.172` |
| `172.31.42.21` (web) | `21.42.31.172.in-addr.arpa` | `21.42.31.172` |
| `172.31.46.150` (cliente) | `150.46.31.172.in-addr.arpa` | `150.46.31.172` |

Un error típico es **invertir mal** esos octetos: la zona sigue siendo
**válida** (`named-checkzone` dice OK) pero la dirección se queda **sin PTR**,
así que la consulta inversa no devuelve nada.

### 4.2 Las dos consultas que debes hacer siempre

```bash
# DIRECTA: nombre -> IP
dig @IP_DNS dominio.daw A
# dominio.daw.  3600  IN  A  172.31.42.21

# INVERSA: IP -> nombre
dig @IP_DNS -x 172.31.42.21
# 21.42.31.172.in-addr.arpa.  3600  IN  PTR  dominio.daw.
```

!!! Warning "Atención"
  Puedes obviar la IP del DNS si tu cliente ya lo tiene configurado como su servidor DNS principal.

Cuando corrijas una incidencia, **verifica las dos**. Si has tocado la zona
directa, comprueba que la inversa sigue funcionando; y al revés.


## 5. Consultar con `dig` y con `nslookup` {#consultar-con-dig-y-con-nslookup}

Son las dos herramientas que tienes en el cliente (las instala el rol
`client_linux`: `dnsutils` y `bind9-host`). **No son equivalentes**: `dig` es
mucho más potente y **no** usa la resolución del sistema; `nslookup` es la
opción de siempre (también existe en Windows) y **tampoco** lee el fichero
`hosts`.

### 5.1 `dig` — la herramienta completa

Formato general:

```bash
dig @SERVIDOR NOMBRE TIPO [OPCIONES]
```

| Parte | Qué hace |
|---|---|
| `@IP_DNS` | Envía la consulta **directamente** a ese servidor, saltándose el resolver del sistema y el fichero `hosts`. Es la forma correcta de diagnosticar. |
| `A` | Registro de direccIPv4 (nombre → IP) |
| `AAAA` | Registro de direccIPv6 |
| `PTR` | Registro de puntero (IP → nombre) |
| `CNAME` | Alias |
| `MX` | Servidor de correo |
| `NS` | Servidor de nombres autoritativo |
| `SOA` | Datos de la zona (seriale, contacto, TTLs) |
| `ANY` | Todos los registros |

Consultas que te van a hacer falta:

```bash
# Zona directa: el nombre -> la IP del servidor web
dig @IP_DNS dominio.daw A

# Zona inversa: la IP -> el nombre
dig @IP_DNS -x 172.31.42.21

# El alias (CNAME)
dig @IP_DNS VALOR_CNAME A

# La cabecera de la zona (seriale, TTL, servidor de correo)
dig @IP_DNS dominio.daw SOA

# Quién es el autoritativo
dig @IP_DNS dominio.daw NS

# Nombre externo (¿hay recursividad?)
dig @IP_DNS www.google.com A

# Solo la respuesta, sin el ruido de las cabeceras
dig +short @IP_DNS dominio.daw A

# Traza completa de la consulta (estado + respuesta + autoridad)
dig @IP_DNS dominio.daw A +noall +answer +authority +comments

# Un nombre que NO existe (para ver la diferencia con NXDOMAIN)
dig @IP_DNS noexiste.dominio.daw A
```

**Cómo leer el `status` de la respuesta** (es lo que te dice dónde está el
fallo):

| `status` | Significado | Dónde mirar |
|---|---|---|
| `NOERROR` | El servidor ha respondido. Puede que el registro no exista. | Los registros de la zona |
| `NXDOMAIN` | El servidor responde que **ese nombre no existe**. | La zona, el `$ORIGIN` |
| `SERVFAIL` | El servidor **no ha podido** resolver. | La zona no se carga, el fichero no existe |
| `REFUSED` | El servidor ha **rechazado** la consulta. | Las ACL, `allow-recursion`, `allow-query` |
| `NOERROR` + `ANSWER: 0` | Responde, pero sin registro. | La etiqueta invertida del PTR |

### 5.2 `nslookup` — la herramienta simple (también en Windows)

Formato general:

```bash
nslookup NOMBRE [SERVIDOR]
```

```bash
# Nombre -> IP, preguntando a nuestro servidor
nslookup dominio.daw 172.31.39.155
# Address: 172.31.42.21

# IP -> nombre (la consulta inversa)
nslookup 172.31.42.21 172.31.39.155
# 21.42.31.172.in-addr.arpa = dominio.daw

# Sin indicar servidor: usa el del resolv.conf
nslookup dominio.daw
```

Cuando no indicas servidor, `nslookup` **muestra un aviso**:

```
Server:		127.0.0.53
Address:	127.0.0.53#53

** server can't find dominio.daw: NXDOMAIN
```

En Debian 12, `127.0.0.53` es el **stub resolver** de `systemd-resolved`, que
reenvía la consulta al `nameserver` de `/etc/resolv.conf`. Si ese `nameserver`
es el del laboratorio, la consulta acaba llegando a BIND9 igualmente; pero
para diagnosticar, **indica siempre la IP del servidor DNS**.

### 5.3 `dig` frente a `nslookup`: qué conviene usar

| Necesitas… | Usa |
|---|---|
| Ver los **flags** (`aa`, `ra`, `rd`), el `status` exacto, el `serial` | `dig` |
| Consultar **sin recursión** (ver la sección 6) | `dig` (`nslookup` no tiene equivalente) |
| Un comando que funcione **igual en Windows** | `nslookup` |
| Ver la respuesta en un formato corto (`+short`) | `dig` |
| Un resumen rápido en la consola | `nslookup` |

### 5.4 El matiz importante: `dig` y `nslookup` NO reproducen el navegador

Ni `dig` ni `nslookup` consultan el fichero `hosts`: hablan **directamente** con
el servidor DNS. El navegador, en cambio, usa la resolución del sistema
(`getaddrinfo`), que consulta **`/etc/hosts` antes que el DNS**.

Para ver lo que resuelve **realmente** el sistema:

```bash
getent hosts dominio.daw
```

Compara siempre las tres fuentes:

```bash
echo "--- lo que dice el DNS ---"
dig +short @IP_DNS dominio.daw

echo "--- lo que usa el sistema ---"
getent hosts dominio.daw | awk '{print $1}'

echo "--- el fichero hosts ---"
grep champions-ironman /etc/hosts 2>/dev/null || cat /etc/hosts
```

Si las dos primeras líneas **no coinciden**, el problema **no está en BIND9**.

---

## 6. Consultas sin recursión (`+norecurse`) {#consultas-sin-recursion-norecurse}

Por defecto, `dig` **envía la consulta con el bit `rd` (recursion desired)**
activado: le pide al servidor que, si no tiene la respuesta en caché, la
busque por él. Para saber si un servidor es **autoritativo** de verdad (y no
solo si tiene algo en caché), hay que consultar **sin recursión**:

```bash
dig @IP_DNS dominio.daw A +norecurse
```

```
;; flags: qr aa rd; QUERY: 1, ANSWER: 1, AUTHORITY: 1, ADDITIONAL: 1
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 12345
```

- Con `+norecurse` **no** aparece el flag `ra` (*recursion available*).
- Si la respuesta trae `aa` (*authoritative answer*), el servidor es la
  fuente de verdad de esa zona.
- Si **no** trae `aa` y la respuesta viene de la sección `AUTHORITY`, el
  servidor no es autoritativo para ese nombre: te está remitiendo a otro.

### 6.1 Cuándo usar cada consulta

| Consulta | Qué te dice |
|---|---|
| `dig @IP_DNS dominio.daw A` | ¿El servidor sabe resolver este nombre? |
| `dig @IP_DNS dominio.daw A +norecurse` | ¿Es **autoritativo** para su zona? (flags `aa` sin `ra`) |
| `dig @IP_DNS www.google.com A` | ¿Tiene recursividad? (sin `+norecurse`, porque **exige** recursión) |
| `dig @IP_DNS www.google.com A +norecurse` | Con `+norecurse` un nombre externo **nunca** resuelve: solo se pueden pedir al autoritativo los nombres de su zona. |

### 6.2 `nslookup` no tiene equivalente

`nslookup` **no** permite desactivar la recursión. Si necesitas esa
comprobación, usa `dig`. Y `host`, que también viene instalado:

```bash
host -t A dominio.daw 172.31.39.155
host -t PTR 172.31.42.21 172.31.39.155
host -t CNAME web.dominio.daw 172.31.39.155
```

---

## 7. El nombre y el alias: ambos tienen que funcionar {#el-nombre-y-el-alias-ambos-tienen-que-funcionar}

La zona directa define **dos nombres** para el servidor web:

```mermaid
flowchart LR
    Alias["valor_cname.dominio.daw<br/>(alias)"]
    Canonical["dominio.daw<br/>(nombre canónico)"]
    IP["172.31.42.21<br/>(dirección)"]

    Alias -->|"CNAME"| Canonical
    Canonical -->|"A"| IP
```

**Los dos tienen que funcionar.** Si arreglas el registro `A` de `www` pero
rompes o dejas mal el `CNAME` de `web`, el alias deja de resolver aunque la
resolución directa del canónico sea correcta.

### 7.1 Comprobar los dos

Fíjate en que la respuesta del alias trae **dos** líneas: el `CNAME` y el `A`
del destino. Si el `CNAME` está mal escrito, verás:

- `NXDOMAIN` (el nombre del alias no existe), o
- un `CNAME` apuntando a un nombre que **no resuelve** (el `A` final no
  aparece), o
- un `CNAME` apuntando a un nombre **distinto** del que quieres.

### 7.2 Reglas de los CNAME (las que te pueden hacer fallar)

1. **Un `CNAME` no puede convivir con otros datos en el mismo nombre.** Si
   añades un `A` o un `MX` en `web`, la zona deja de ser válida:
   ```bash
   sudo named-checkzone STD_ZONA /etc/bind/db.dominio.daw
   # dns_master_load: ...:7: web.dominio.daw: CNAME and other data
   # zone STD_ZONA/IN: loading from master file ... failed: CNAME and other data
   # -> FAIL
   ```
2. **El `CNAME` necesita el punto final** en el destino
   (`dominio.daw.`). Si falta, BIND le añade el `$ORIGIN` de la
   zona y el resultado es
   `dominio.daw.dominio.daw.` — que no existe.
3. **Un `CNAME` no puede apuntar a sí mismo** (bucle). Ojo: este error **no lo
   detecta `named-checkzone`** (dice `OK`), pero el servidor **no resuelve** el
   nombre y la consulta devuelve `SERVFAIL`:
   ```bash
   dig @IP_DNS web.dominio.daw A
   # ;; ->>HEADER<<- opcode: QUERY, status: SERVFAIL, id: ...
   # ;; EDE: 0 (Other): (max. restarts reached)
   ```

## 8. Recargar las zonas con `rndc` {#recargar-las-zonas-con-rndc}

`rndc` (*remote name daemon control*) es la utilidad que permite **controlar
el servidor BIND9 en caliente**, sin reiniciar el servicio: recargar la
configuración, recargar una zona concreta, ver el estado, etc. Se comunica con
`named` por un **canal de control** en el puerto **TCP 953**, autenticado con
una clave compartida (TSIG).

Debes usarla **después de corregir un fichero de zona**: BIND9 no vuelve a leer
el fichero de disco por su cuenta; hay que decírselo.

### 8.1 Comandos principales

| Comando | Qué hace |
|---|---|
| `rndc status` | Estado del servidor: versión, número de zonas, listeners, etc. |
| `rndc reload` | Recarga **la configuración y todas las zonas**. |
| `rndc reload ZONA` | Recarga **solo esa zona** (más rápido y menos invasivo). |
| `rndc reconfig` | Recarga la configuración y carga las zonas **nuevas** (las declaradas en `named.conf.local`), **sin** recargar los ficheros de las zonas existentes. |
| `rndc zonestatus ZONA` | Estado de una zona: serial actual, último check, etc. |
| `rndc dumpdb -zones` | Vuelca las zonas que el servidor tiene **en memoria**, con los nombres **ya expandidos** (aplicado el `$ORIGIN`). |
| `rndc flush` | Vacía la caché. |
| `rndc invalidate` | Invalida la caché (no borra la zona). |

### 8.2 Uso en el laboratorio

```bash
# Conéctate al servidor DNS
ssh -i terraform/.ssh/dns-lab-ud4.pem admin@IP_PRIVADA_DNS

# 1. ¿Cómo está el servidor?
sudo rndc status

# 2. Recargar SOLO la zona directa, tras corregir su fichero
sudo rndc reload dominio.daw

# 3. Recargar SOLO la zona inversa
sudo rndc reload 31.172.in-addr.arpa

# 4. Recargar todo (configuración + zonas)
sudo rndc reload

# 5. Ver el serial que tiene cargada la zona en memoria
sudo rndc zonestatus dominio.daw
# zone champions-ironman.daw/IN: loaded serial 2026112801

# 6. Ver qué tiene cargado realmente el servidor en memoria
#    (los nombres salen YA EXPANDIDOS, con el $ORIGIN aplicado)
sudo rndc dumpdb -zones
sudo grep -A2 "PTR\|CNAME" /var/cache/bind/named_dump.db
```

> **Truco:** `rndc dumpdb -zones` te dice **lo que BIND9 tiene en memoria**, no
> lo que hay en el fichero de disco. Si los dos no coinciden, es que la zona
> **no se ha recargado**. Es también la mejor forma de ver qué ha pasado con
> el `$ORIGIN` (sección 10).
>
> `rndc showzone` **no sirve** aquí: vuelca la *configuración* de una zona
> dinámica, y las zonas de este laboratorio son estáticas (`type master`), así
> que devuelve `failure`. Para ver los registros usa `rndc dumpdb -zones`.


### 8.3 Alternativa: `systemctl`

`rndc reload` y `systemctl reload bind9` son equivalentes en la práctica: el
script de arranque de Debian ejecuta `rndc reload` por debajo. Y
`systemctl restart bind9` es un `stop` + `start` completos.

| Necesito… | Comando |
|---|---|
| Recargar la configuración y las zonas | `sudo rndc reload` |
| Recargar solo una zona | `sudo rndc reload ZONA` |
| Recargar solo la configuración (zonas nuevas) | `sudo rndc reconfig` |
| Reiniciar el servicio por completo | `sudo systemctl restart bind9` |

> **No reinicies a ciegas.** Antes de `restart`, lee el error: `named-checkconf`
> te dice **exactamente** dónde falla. Un `restart` sobre una configuración
> rota no arregla nada, y te hace perder el diagnóstico.

## 9. Comprobar la sintaxis y el estado de BIND {#comprobar-la-sintaxis-y-el-estado-de-bind}

Son las **cuatro** comprobaciones que tienes que hacer, y cada una dice algo
distinto. La más importante: **`named-checkconf` NO comprueba que el fichero de
zona exista**.

### 9.1 `named-checkconf` — sintaxis de la configuración general

```bash
sudo named-checkconf
```

- **Sin ninguna salida** = la configuración es **válida**.
- Con salida = hay un error, y `named-checkconf` te dice **fichero, línea y
  columna**:

```
/etc/bind/named.conf.options:12: error: missing ';' near '}'
```

Para validar **solo** un fichero concreto:

```bash
sudo named-checkconf /etc/bind/named.conf.options
sudo named-checkconf /etc/bind/named.conf.local
```

Y para validar la configuración **y** cargar las zonas de una vez (lo que
hace `named` al arrancar):

```bash
sudo named-checkconf -z
# zone champions-ironman.daw/IN: loaded serial 2026112801
# zone 31.172.in-addr.arpa/IN: loaded serial 2026112801
```

> **Limitación importante:** `named-checkconf` solo mira la **sintaxis**. No
> comprueba que el fichero de zona que declara `named.conf.local` exista en
> disco, ni que su contenido sea válido. Para eso están `named-checkzone` y
> `named-checkconf -z`.

### 9.2 `named-checkzone` — sintaxis del fichero de zona

```bash
sudo named-checkzone STD_ZONA /etc/bind/db.dominio.daw
```

```
zone STD_ZONA/IN: loaded serial 2026112801
OK
```

- **`OK`** = el fichero es válido.
- **`file not found`** = el fichero no existe (o el nombre no coincide con el
  declarado en `named.conf.local`).
- Con un error de sintaxis, te dice **línea y columna**.

```bash
# La zona inversa
sudo named-checkzone STD_ZONA_INVERSA /etc/bind/db.campeones-ironman-rev.daw
```

Un `named-checkzone` que dice `OK` **no** significa que el dato sea correcto:
una etiqueta de PTR invertida o un `A` que apunta a la máquina equivocada
**son ficheros válidos**. Valida la *forma*, no la *veracidad*.

### 9.3 Estado del servicio

```bash
sudo systemctl status bind9
```

```
● bind9.service - BIND Domain Name Server
     Loaded: loaded (/lib/systemd/system/bind9.service; enabled)
     Active: active (running) since Wed 2026-12-02 09:14:22 CET; 3s ago
   Main PID: 1234 (named)
```

- **`active (running)`** = el servicio está bien.
- **`failed`** = el servicio no arranca. Mira el `Main PID` y el error.

Para ver el estado sin salir de la consola:

```bash
systemctl is-active bind9
# active
```

### 9.4 El log del servicio

```bash
sudo journalctl -u bind9 -n 30          # las 30 líneas últimas
sudo journalctl -u bind9 --since "10 min ago"
sudo journalctl -u bind9 -f             # seguir en vivo
```

Aquí es donde BIND9 dice **qué le pasa** de verdad:

```
named[1234]: zone champions-ironman.daw/IN: loading from file '/etc/bind/db.dominio.daw': file not found
named[1234]: zone 31.172.in-addr.arpa/IN: loaded serial 2026112801
```

### 9.5 Qué está escuchando

```bash
sudo ss -lunpt | grep :53
```

```
udp   172.31.39.155:53   0.0.0.0:*   users:(("named",pid=1234,fd=20))
udp   127.0.0.1:53       0.0.0.0:*   users:(("named",pid=1234,fd=20))
tcp   172.31.39.155:53   0.0.0.0:*   users:(("named",pid=1234,fd=20))
tcp   127.0.0.1:53       0.0.0.0:*   users:(("named",pid=1234,fd=20))
```

Si **solo** aparece `127.0.0.1:53` y no la IP privada del servidor, BIND9
arranca pero **no acepta consultas remotas**: nadie de la red te va a
contestar, aunque el servicio esté "activo". Es uno de los puntos de la
incidencia DNS-007.

## 10. `$ORIGIN`: qué pasa si el fichero de zona no lo lleva {#origin-que-pasa-si-el-fichero-de-zona-no-lo-lleva}

### 10.1 Qué es `$ORIGIN`

En un fichero de zona, `$ORIGIN` es una **variable** que vale **el nombre de la
zona** en la que está el fichero. Es decir:

- En `/etc/bind/db.dominio.daw` → `$ORIGIN` = `dominio.daw.`
- En `/etc/bind/db.campeones-ironman-rev.daw` → `$ORIGIN` = `31.172.in-addr.arpa.`

### 10.2 Qué se usa como `$ORIGIN` cuando el fichero **no** lo declara

**Respuesta: el nombre de la zona**, es decir, el nombre declarado en el
`zone` de `named.conf.local` que apunta a ese fichero.

```bash
sudo grep -A4 'zone "dominio.daw"' /etc/bind/named.conf.local
```

```
zone "dominio.daw" {
    type master;
    file "/etc/bind/db.dominio.daw";
    allow-update { none; };
};
```

El nombre de la zona es `dominio.daw`, así que **ese** es el
`$ORIGIN` implícito, aunque el fichero **no** contenga ninguna línea
`$ORIGIN`.

> **En resumen:** si no hay un valor explícito para `$ORIGIN` en el fichero
> de zona, se toma **el nombre de la zona** (el declarado en `named.conf.local`)
> como valor de `$ORIGIN`.

### 10.3 Qué significa esto en la práctica

Los nombres **relativos** (sin punto final) del fichero se completan con
`$ORIGIN`. Ejemplos, en la zona directa:

```
@       IN      SOA     ns1.dominio.daw. admin.dominio.daw. (
```

- El `@` es una abreviatura de `$ORIGIN`: **`dominio.daw.`**
- `ns1.dominio.daw.` es un nombre **absoluto** (acaba en punto): no
  se le añade nada.
- `ns1` (en la línea `ns1 IN A 172.31.39.155`) es un nombre **relativo**:
  se convierte en `ns1.dominio.daw.`

En la zona inversa:

```
21.42.31.172     IN      PTR     dominio.daw.
```

- `21.42.31.172` es **relativo**: se convierte en
  `21.42.31.172.31.172.in-addr.arpa.` (que es justo el nombre completo de la
  consulta inversa).
- `dominio.daw.` es **absoluto** (punto final): se queda como
  está.

### 10.4 El error clásico: el punto final

Si a un nombre **absoluto** le falta el punto final, BIND lo trata como
relativo y **le añade el `$ORIGIN`**:

```
; en la zona inversa, SIN punto final:
21.42.31.172     IN      PTR     dominio.daw
; el servidor lo carga como:
21.42.31.172.31.172.in-addr.arpa. 3600 IN PTR dominio.daw.31.172.in-addr.arpa.
;                                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
;                                     el $ORIGIN de la zona inversa, añadido
```

La zona **sigue siendo válida** (`named-checkzone` dice `OK`), pero el PTR
apunta a un nombre que **no existe**. El síntoma es que la consulta inversa
**no devuelve nada**:

```
;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 56670
;; flags: qr aa rd; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1
```

Es decir, el servidor responde `NXDOMAIN` ("ese nombre no existe") en lugar de
devolver el `PTR`. Y lo mismo ocurre con un `CNAME` mal escrito:
`dominio.daw` sin punto → se convierte en
`dominio.daw.dominio.daw.`


**Regla:** todo nombre que quieras que sea **completo** lleva punto final; todo
nombre que quieras **relativo** a la zona, no.

### 10.5 Fijar el `$ORIGIN` de forma explícita (opcional)

Si quieres que el fichero no dependa del nombre de la zona, puedes declararlo
al principio, **justo después** del `$TTL`:

```
$TTL 3600;
$ORIGIN ojo.example.com.;
```

> **Aviso:** la sintaxis `$ORIGIN` **exige el punto y coma** (`$ORIGIN ...;`)
> y **el punto final** del nombre. Si te equivocas al escribirlo, el fichero
> **no carga** y BIND9 **no arranca**:
>
> ```
> /etc/bind/db.dominio.daw:3: SOA record not at top of zone
> (dominio.daw.dominio.daw)
> ```
>
> Ojo: si escribes `$ORIGIN` sin punto y coma, el valor se **concatena** con la
> línea siguiente y el resultado es un nombre absurdo. Comprueba siempre con
> `named-checkzone` antes de recargar.

---

## 11. Configurar el DNS de un cliente en Linux {#configurar-el-dns-de-un-cliente-en-linux}

### 11.1 Dónde se configura

En Linux, el resolver del sistema es **`systemd-resolved`** (presente en
Debian 12) y su configuración persistente está en:

```
/etc/systemd/resolved.conf
/etc/systemd/resolved.conf.d/*.conf
```

En este laboratorio el rol `client_linux` escribe **`/etc/resolv.conf`
directamente** (con una plantilla propia), de modo que `/etc/resolv.conf` es
la referencia real de qué DNS está usando el cliente:

```bash
cat /etc/resolv.conf
```

```
search dominio.daw
nameserver 172.31.39.155
nameserver 8.8.8.8
options timeout:2 attempts:2
```

- El **primer** `nameserver` es el servidor DNS del laboratorio: es el que
  debes estar comprobando.
- El segundo (`8.8.8.8`) es un respaldo para que `apt` siga funcionando
  aunque el laboratorio esté roto. **No lo uses para diagnosticar**: si
  consultas a `8.8.8.8` no estás probando nuestro servidor.

### 11.2 Cambiar el DNS **de forma permanente**

**Método A — con `resolvectl` (no persistente)**

```bash
sudo resolvectl dns eth0 172.31.39.155
resolvectl status eth0
```

> `resolvectl dns` **no es persistente**: al reiniciar la máquina se pierde.
> Y en este laboratorio `/etc/resolv.conf` se gestiona con una plantilla
> propia, así que el cambio puede no quedar reflejado en él.

**Método B — editando `/etc/resolv.conf` (el que funciona en este laboratorio)**

```bash
sudo cp /etc/resolv.conf /etc/resolv.conf.bak

sudo tee /etc/resolv.conf > /dev/null <<'EOF'
search dominio.daw
nameserver 172.31.39.155
options timeout:2 attempts:2
EOF

cat /etc/resolv.conf
```

**Método C — con `resolvectl` y un fichero en `resolved.conf.d/` (persistente)**

```bash
sudo tee /etc/systemd/resolved.conf.d/laboratorio.conf > /dev/null <<'EOF'
[Resolve]
DNS=172.31.39.155
Domains=dominio.daw
FallbackDNS=8.8.8.8
EOF

sudo systemctl restart systemd-resolved
resolvectl status
```


### 11.3 Probar otro DNS **sin tocar nada** (la forma correcta de diagnosticar)

Si solo quieres **probar** con otro servidor DNS, **no cambies la
**configuración**:

```bash
# Consultar contra un DNS concreto, sin cambiar nada
dig @8.8.8.8 www.google.com A
dig @172.31.39.155 dominio.daw A
```

El `@IP` **sustituye** al resolver del sistema: la consulta va directa al
servidor y no pasa por `/etc/hosts` ni por `/etc/resolv.conf`.


## 12. Reglas de la práctica {#reglas-de-la-practica}

- **No uses atajos.** Si el DNS no funciona, la solución **no** es añadir una
  entrada a `/etc/hosts` ni a la configuración del sistema. Eso falsea el
  diagnóstico y no vale.
- **No reinicies a ciegas.** Antes de `systemctl restart bind9` (o de
  `rndc reload`), lee el error. `named-checkconf` te dice exactamente dónde
  falla.
- **Una causa cada vez.** Si el laboratorio tiene varios errores, arréglalos
  uno a uno y verifica cada corrección antes de pasar al siguiente. Empieza
  siempre por los de infraestructura, porque enmascaran a los demás.
- **Verifica las dos resoluciones.** Directa **e** inversa, y el nombre
  **y** el alias.
- **Captura pantallas.** El informe se evalúa con evidencias.


## Referencias

- Práctica 4.1 — Configuración de un servidor DNS:
  <https://raul-profesor.github.io/Despliegue/Tema4/P4.1-DNS/>
- Apuntes del tema de DNS: <https://raul-profesor.github.io/Despliegue/Tema4/dns/>
- Documentación de BIND9: <https://bind9.readthedocs.io/>

