---
title: 'Tema 4 - Síntesis: DNS para el despliegue de aplicaciones web'
---

# Síntesis del servicio DNS

## 1. ¿Qué es DNS y por qué importa?

El sistema de nombres de dominio, conocido como DNS, es el servicio encargado de traducir los nombres de dominio que utilizan las personas, como `www.deaw.es`, en las direcciones IP que utilizan las máquinas, como `192.168.1.21`. 

Esta traducción es necesaria porque, aunque a los seres humanos nos resulta mucho más sencillo recordar un nombre textual, la comunicación en redes TCP/IP se realiza mediante direcciones numéricas. Sin DNS, cada vez que un usuario quisiera acceder a un servicio web tendría que conocer y escribir su dirección IP, lo cual sería poco práctico y muy propenso a errores.

Además de la resolución directa, que convierte nombres en direcciones IP, DNS también permite realizar la resolución inversa, que es el proceso contrario: a partir de una dirección IP se obtiene el nombre de dominio asociado.

Otra de las ventajas fundamentales de DNS es que proporciona independencia entre el nombre de un dominio y su dirección IP. Esto significa que la IP de un servidor puede cambiar sin que los usuarios tengan que modificar el nombre que utilizan para acceder a él. 

Asimismo, DNS permite asociar un mismo dominio a varias direcciones IP, lo que facilita la redundancia y el balanceo de carga. El sistema también es capaz de identificar servidores de correo mediante registros MX, crear alias mediante registros CNAME y almacenar información adicional mediante registros TXT, entre otras muchas funciones.

## 2. De los nombres planos a la jerarquía DNS

En los inicios de las redes de ordenadores, la identificación de equipos se realizaba mediante ficheros de nombres planos, como el conocido `/etc/hosts` en sistemas Linux. Este fichero contenía una relación directa entre nombres de máquina y direcciones IP, lo cual era suficiente para redes muy pequeñas pero completamente inviable para una red del tamaño de Internet. Cada cambio en cualquier máquina obligaba a actualizar el fichero en todos los equipos, lo que convertía este sistema en poco escalable y muy difícil de mantener.

Para resolver este problema, DNS organiza los nombres mediante una estructura jerárquica con forma de árbol invertido. En la parte superior del árbol se encuentra el dominio raíz, representado por un punto, y a partir de él se ramifican los dominios de nivel superior o TLD, como `.es`, `.com` o `.org`. A continuación aparecen los dominios de segundo nivel, como `deaw.es`, y debajo de estos los subdominios, como `www.deaw.es` o `ftp.deaw.es`. Cada nivel se separa del siguiente mediante un punto, y la lectura teórica del nombre se realiza de derecha a izquierda, comenzando por la raíz, aunque en la práctica la mayoría de usuarios lo hacemos de izquierda a derecha. Cuando un nombre de dominio se escribe completo incluyendo el punto final, se denomina FQDN, es decir, Fully Qualified Domain Name. Por ejemplo, `www.deaw.es.` es un FQDN, mientras que `www.deaw.es` es un nombre relativo que el sistema completa automáticamente.

```mermaid
graph TD
    A[.] --> B[es.]
    A --> C[com.]
    A --> D[org.]
    B --> E[deaw.es.]
    E --> F[www.deaw.es.]
    E --> G[ftp.deaw.es.]
    E --> H[ns1.deaw.es.]
```

## 3. Zonas y dominios

Un dominio es un subárbol completo dentro del espacio de nombres DNS. Por ejemplo, `deaw.es.` es un dominio que incluye todos los nombres que cuelgan de él. Sin embargo, un dominio no debe confundirse con una zona. Una zona es una porción del espacio de nombres cuya administración recae sobre un responsable concreto y que se almacena en un archivo de zona o en una base de datos en un servidor DNS. En otras palabras, una zona es la parte de un dominio que gestiona un administrador o un servidor determinado.

Un servidor DNS es autorizado para una zona cuando dispone de la información completa de esa zona y puede responder de forma fiable sobre los nombres que contiene. Además, una organización puede delegar la gestión de un subdominio a otro servidor, de modo que el dominio `deaw.es.` puede estar gestionado por un servidor, mientras que `practicas.deaw.es.` puede estar gestionado por otro.

Un mismo servidor DNS puede ser autorizado para varias zonas simultáneamente, como por ejemplo `deaw.es.` y `seguridadinformatica.es.`. Esta separación entre dominio y zona es clave para entender cómo se distribuye la administración de DNS en Internet.

## 4. Registros de recurso

Los archivos de zona están formados por registros de recurso, conocidos como RR. Cada línea de un archivo de zona representa un registro que almacena información sobre un nombre, una dirección IP o algún otro dato relacionado con el dominio. El formato general de un registro de recurso incluye el nombre de dominio, un valor opcional de TTL que indica el tiempo de vida del registro, la clase, el tipo de registro y el dato asociado. La clase más habitual es IN, que corresponde a Internet.

Antes de los registros propiamente dichos, en el archivo de zona suelen aparecer dos directivas importantes. La directiva `$TTL` establece el tiempo durante el cual los registros son válidos, y se expresa normalmente en segundos, aunque también puede indicarse en semanas, días, horas o minutos. La directiva `$ORIGIN` define el dominio base que se añade automáticamente a los nombres que no terminen en punto. Este detalle es fundamental, ya que si un nombre no lleva el punto final se considera relativo y se le añade el origen, lo que puede provocar errores muy comunes si se olvida.

Entre los tipos de registros más utilizados se encuentra el registro SOA, que contiene la información autoritaria de la zona, incluyendo el servidor primario, el correo del administrador, el número de serial y varios temporizadores. El registro NS indica los servidores de nombres autorizados para la zona. El registro A asocia un nombre de dominio con una dirección IPv4. El registro CNAME permite crear un alias de otro nombre. El registro MX define los servidores de correo del dominio junto con su prioridad. El registro PTR se utiliza en la resolución inversa para asociar una IP con un nombre. Finalmente, el registro TXT permite añadir información textual adicional.

```mermaid
flowchart LR
    subgraph Zona["Archivo de zona deaw.es"]
        SOA["SOA: información de la zona"]
        NS["NS: ns1.deaw.es"]
        A["A: www.deaw.es → 192.168.1.21"]
        CNAME["CNAME: www.deaw.es → natos.deaw.es"]
        MX["MX: mail.deaw.es prioridad 10"]
    end
```

## 5. Tipos de servidores DNS

Los servidores DNS pueden desempeñar distintos roles dentro de la infraestructura de red.

+ Un *servidor maestro o primario* es aquel que define una o varias zonas de las que es autorizado y cuyos archivos de zona son editables directamente por el administrador. Cuando un cliente u otro servidor le pregunta por un nombre de una zona de la que es autorizado, responde consultando sus propios archivos. Si la pregunta es sobre una zona ajena, puede reenviarla o resolverla mediante otros servidores según su configuración.

+ Un *servidor esclavo o secundario* también es autorizado para una o varias zonas, pero en lugar de crear los archivos de zona directamente, los obtiene de un servidor maestro mediante un proceso denominado transferencia de zona. Los archivos de zona de un esclavo son de solo lectura, por lo que el administrador no debe modificarlos a mano. Disponer de varios servidores esclavos para una misma zona es una práctica habitual que mejora la tolerancia a fallos, reparte la carga de consultas y reduce la latencia para los usuarios situados en diferentes ubicaciones geográficas.

+ Un *servidor caché* es aquel que no es autorizado de ninguna zona, pero que resuelve consultas en nombre de los clientes y guarda las respuestas durante el tiempo indicado por el TTL. Esto mejora el rendimiento y reduce el tráfico de red.

+ Un *servidor forwarder o reenviador* recibe consultas de otros servidores DNS y se encarga de resolverlas, generalmente para centralizar el acceso a Internet. Un servidor solo autorizado responde únicamente por las zonas de las que es responsable y no realiza consultas recursivas ni actúa como caché. Por último, los servidores raíz son los autorizados para el dominio raíz y constituyen el punto de entrada de la resolución en Internet. Existen trece servidores raíz lógicos, identificados de la A a la M, aunque físicamente cuentan con numerosas réplicas distribuidas por todo el mundo.

```mermaid
graph TD
    Cliente[Cliente DNS] --> Local[Servidor DNS local]
    Local -->|Consulta recursiva| Forwarder[Forwarder]
    Forwarder -->|Consulta iterativa| Raiz[Servidor raíz]
    Raiz --> TLD[Servidor TLD]
    TLD --> Autoritativo[Servidor autoritativo]
    Autoritativo -->|Respuesta| Forwarder
    Forwarder -->|Respuesta| Local
    Local -->|Respuesta| Cliente
    Maestro[Servidor maestro] -->|Transferencia de zona| Esclavo[Servidor esclavo]
```

## 6. Tipos de consultas: recursivas e iterativas

Cuando un cliente realiza una consulta DNS, el servidor puede responder de dos maneras principales. En una consulta recursiva, el servidor se compromete a devolver una respuesta completa, ya sea positiva, negativa o de error. Esto significa que, si no conoce la respuesta, se encarga de buscarla preguntando a otros servidores hasta obtenerla. Es el comportamiento que normalmente espera un cliente de un servidor DNS configurado como caché o forwarder.

En una consulta iterativa, el servidor no se compromete a obtener la respuesta final. En su lugar, devuelve la mejor información que tiene, que muchas veces consiste en una referencia a otro servidor al que se puede preguntar. El proceso de resolución en Internet se basa en consultas iterativas entre servidores: el servidor local pregunta a un raíz, este le indica el TLD, el TLD le indica el servidor autoritativo del dominio, y así sucesivamente hasta obtener la respuesta definitiva. Una consulta iterativa de referencia es precisamente aquella en la que el servidor responde indicando otro punto de consulta.

```mermaid
sequenceDiagram
    participant C as Cliente
    participant L as Servidor local
    participant R as Raíz
    participant T as TLD
    participant A as Autoritativo

    C->>L: Consulta recursiva www.deaw.es
    L->>R: Consulta iterativa
    R-->>L: Referencia: pregunta a .es
    L->>T: Consulta iterativa
    T-->>L: Referencia: pregunta a deaw.es
    L->>A: Consulta iterativa
    A-->>L: Respuesta: 192.168.1.21
    L-->>C: Respuesta final
```

## 7. Resolución inversa

La resolución inversa permite obtener un nombre de dominio a partir de una dirección IP. Para ello, las direcciones IP se representan como si fueran nombres de dominio dentro del espacio `in-addr.arpa` para IPv4, o `ip6.arpa` para IPv6. El dominio `.arpa` está reservado para la infraestructura de Internet y no debe utilizarse para nombres públicos de servicios.

Cuando se realiza una consulta inversa de una dirección IPv4, los octetos de la IP se escriben en orden inverso y se añade el sufijo `in-addr.arpa`. Por ejemplo, la dirección `192.168.1.21` se convierte en el nombre `21.1.168.192.in-addr.arpa`. Para definir una zona inversa de una red `/24`, como `192.168.1.0/24`, el nombre de la zona será `1.168.192.in-addr.arpa`, y dentro de ella se crearán registros PTR que asocien cada último octeto con el nombre correspondiente. Es importante recordar que las zonas de resolución directa e inversa son independientes, y que la responsabilidad de mantenerlas coherentes recae en los administradores.

```mermaid
graph LR
    IP["192.168.1.21"] --> Inverso["21.1.168.192.in-addr.arpa"]
    Inverso --> Consulta[Consulta DNS inversa]
    Consulta --> PTR["PTR → natos.deaw.es"]
```

## 8. Herramientas de diagnóstico

Para comprobar el funcionamiento de DNS se disponen de varias herramientas de línea de comandos. 

**Nslookup** es una de las más conocidas y permite realizar consultas directas e inversas, así como cambiar de servidor DNS de referencia. Puede utilizarse en modo interactivo o no interactivo. servidor forwarder o reenviador

**Dig** es una herramienta más moderna y versátil, especialmente útil para depurar porque muestra con gran detalle las respuestas de los servidores DNS, incluyendo las flags, autoridades y registros adicionales.

**Host** es una utilidad sencilla que traduce nombres a direcciones IP y viceversa. 

**Whois** no es propiamente una herramienta de diagnóstico DNS, pero proporciona información sobre el registro de un dominio o una dirección IP, como el propietario o los servidores de nombres delegados.

