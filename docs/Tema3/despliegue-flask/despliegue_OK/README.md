# Despliegue OK

Despliegue completamente funcional de las dos aplicaciones Flask (`mi_app` y `atletismo`) en una instancia EC2 de AWS.

## Uso

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
# Edita terraform.tfvars con tus valores
make deploy
```

Terraform genera automáticamente la clave SSH en `terraform/flask-ok-key-<sufijo>.pem`.

## Conexión SSH

```bash
ssh -i terraform/flask-ok-key-<sufijo>.pem ubuntu@<IP>
```

La IP y la ruta exacta de la clave se muestran con `terraform output` dentro de `terraform/`.
