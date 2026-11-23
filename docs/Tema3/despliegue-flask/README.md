# Despliegue automatizado de la práctica Flask

Este directorio contiene dos despliegues **totalmente independientes** para la práctica de Flask: uno correcto y otro con errores intencionados para que los alumnos los resuelvan por SSH.

## Estructura

```text
despliegue-flask/
├── Makefile                  # Orquesta ambos despliegues
├── despliegue_OK/            # Despliegue completamente funcional
│   ├── Makefile
│   ├── terraform/
│   └── ansible/
└── despliegue_debug/         # Despliegue con errores
    ├── Makefile
    ├── terraform/
    └── ansible/
```

Cada carpeta contiene su propio Terraform, Ansible y Makefile. No hay variables compartidas ni archivos comunes entre ambos despliegues.

## Errores intencionados en `despliegue_debug`

1. **Socket con propietario incorrecto**: las unidades `systemd` usan el grupo correcto (`Group=flask`), pero un `ExecStartPost` cambia el socket a `flask:www-data` y le quita el permiso de escritura al grupo (`chmod 0750`). Nginx (`www-data`) no puede escribir en el socket → **502 Bad Gateway**.
2. **`include proxy_params;` no suprimido**: los virtual hosts de Nginx incluyen `include proxy_params;` junto con `proxy_set_header Host $host;`, generando una cabecera `Host` duplicada. Gunicorn 27+ la rechaza → **400 Bad Request**.

No hay comentarios en la configuración de Nginx ni de systemd del despliegue debug que induzcan a sospechar de estos errores.

## Requisitos previos

- Cuenta de AWS y credenciales configuradas (`~/.aws/credentials` o variables de entorno).
- Terraform >= 1.5.0
- Ansible >= 2.14

> **Atención**: este despliegue crea dos instancias EC2, dos Elastic IPs y dos pares de claves SSH en AWS, lo que puede generar costes. Destruye la infraestructura cuando termines.

## Configuración previa

Copia y edita los ejemplos de variables de Terraform en ambas carpetas:

```bash
cp despliegue_OK/terraform/terraform.tfvars.example despliegue_OK/terraform/terraform.tfvars
cp despliegue_debug/terraform/terraform.tfvars.example despliegue_debug/terraform/terraform.tfvars
# Edita ambos archivos con tus valores (no se requiere clave SSH previa)
```

## Uso con Make (desde la raíz)

```bash
# Desplegar ambas instancias (sin solicitar aprobación)
make deploy

# Desplegar solo una de ellas
make deploy-ok
make deploy-debug

# Destruir ambas instancias
make destroy-all

# Validar sintaxis de Terraform y Ansible
make validate-all

# Limpiar archivos temporales
make clean-all
```

## Uso individual (dentro de cada carpeta)

```bash
cd despliegue_OK
make deploy

cd ../despliegue_debug
make deploy
```

## Conexión SSH para la corrección

Terraform genera automáticamente las claves `.pem` dentro de cada carpeta `terraform/`, con un sufijo aleatorio para evitar colisiones en AWS. Los nombres exactos se muestran en los outputs.

Obtén las IPs, rutas de las claves y comandos SSH con:

```bash
cd despliegue_OK/terraform
terraform output

cd ../../despliegue_debug/terraform
terraform output
```

Conéctate:

```bash
ssh -i despliegue_OK/terraform/flask-ok-key-<sufijo>.pem ubuntu@<IP>
ssh -i despliegue_debug/terraform/flask-debug-key-<sufijo>.pem ubuntu@<IP>
```

> **Nota sobre permisos**: si has ejecutado previamente el despliegue con `sudo`, la carpeta `terraform/` puede pertenecer a `root` y dar `permission denied` al escribir la clave. Corrígelo con:
> ```bash
> sudo chown -R $USER:$USER despliegue_OK/terraform despliegue_debug/terraform
> ```

## Comandos útiles de diagnóstico

```bash
# Estado de los servicios
sudo systemctl status flask-app flask-atletismo

# Logs de Gunicorn
sudo journalctl -u flask-app -n 50 --no-pager
sudo journalctl -u flask-atletismo -n 50 --no-pager

# Permisos del socket
sudo ls -la /run/flask-app/
sudo ls -la /run/flask-atletismo/

# Probar el socket como Nginx
sudo -u www-data test -w /run/flask-app/mi_app.sock
sudo -u www-data curl --unix-socket /run/flask-app/mi_app.sock http://localhost/

# Logs de Nginx
sudo tail -f /var/log/nginx/flask-app.error.log
sudo tail -f /var/log/nginx/flask-atletismo.error.log

# Test de configuración de Nginx
sudo nginx -t
```
