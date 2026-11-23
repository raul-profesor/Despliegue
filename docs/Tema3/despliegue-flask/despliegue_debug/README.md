# Despliegue debug

Despliegue de las dos aplicaciones Flask (`mi_app` y `atletismo`) con dos errores intencionados para que los alumnos los diagnostiquen y corrijan por SSH.

## Uso

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
# Edita terraform.tfvars con tus valores
make deploy
```

Terraform genera automáticamente la clave SSH en `terraform/flask-debug-key-<sufijo>.pem`.

## Conexión SSH

```bash
ssh -i terraform/flask-debug-key-<sufijo>.pem ubuntu@<IP>
```

La IP y la ruta exacta de la clave se muestran con `terraform output` dentro de `terraform/`.
