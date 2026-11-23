variable "aws_region" {
  description = "Región de AWS"
  type        = string
  default     = "us-east-1"
}

variable "instance_type" {
  description = "Tipo de instancia EC2"
  type        = string
  default     = "t3.micro"
}

variable "allowed_ssh_cidr" {
  description = "Rango CIDR permitido para SSH"
  type        = string
  default     = "0.0.0.0/0"
}

variable "allowed_http_cidr" {
  description = "Rango CIDR permitido para HTTP"
  type        = string
  default     = "0.0.0.0/0"
}

variable "ubuntu_version" {
  description = "Versión de Ubuntu a desplegar"
  type        = string
  default     = "24.04"
}

variable "common_tags" {
  description = "Etiquetas comunes para los recursos"
  type        = map(string)
  default = {
    Proyecto = "despliegue-flask"
    Curso    = "despliegue"
    Tipo     = "debug"
  }
}
