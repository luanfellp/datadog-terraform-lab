output "public_ip" {
  description = "IP público da instância EC2"
  value       = aws_instance.lab.public_ip
}

output "ssh_command" {
  description = "Comando SSH para acessar a instância"
  value       = "ssh -i ../.ssh/sre-lab ubuntu@${aws_instance.lab.public_ip}"
}

output "app_url" {
  description = "URL da aplicação demo"
  value       = "http://${aws_instance.lab.public_ip}:8000"
}
