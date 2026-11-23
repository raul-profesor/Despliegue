output "flask_debug_public_ip" {
  description = "IP pública de la instancia con errores"
  value       = aws_eip.flask_debug.public_ip
}

output "flask_debug_public_dns" {
  description = "DNS público de la instancia con errores"
  value       = aws_instance.flask_debug.public_dns
}

output "private_key_path" {
  description = "Ruta de la clave privada generada"
  value       = abspath(local_file.private_key.filename)
}

output "ssh_command" {
  description = "Comando SSH para la instancia"
  value       = "ssh -i ${abspath(local_file.private_key.filename)} ubuntu@${aws_eip.flask_debug.public_ip}"
}
