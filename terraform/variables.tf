variable "aws_region" {
  description = "Região AWS"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "SRE Lab"
  type        = string
  default     = "sre-lab"
}

variable "my_ip_cidr" {
  description = "187.49.89.66/32"
  type        = string
}

variable "public_key_path" {
  description = "Caminho da chave pública SSH"
  type        = string
  default     = "../.ssh/sre-lab.pub"
}

variable "instance_type" {
  description = "Tipo da EC2"
  type        = string
  default     = "t3.micro"
}
