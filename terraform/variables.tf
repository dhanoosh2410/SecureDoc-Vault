variable "aws_region" {
  description = "AWS region for deployment. Singapore is ap-southeast-1."
  type        = string
  default     = "ap-southeast-1"
}

variable "project_name" {
  description = "Project name used for resource names."
  type        = string
  default     = "securedoc-vault"
}

variable "my_ip" {
  description = "Your public IP address in CIDR format for SSH access, e.g. 203.0.113.10/32."
  type        = string
}

variable "public_key_path" {
  description = "Path to your SSH public key."
  type        = string
  default     = "~/.ssh/securedoc-vault.pub"
}

variable "db_username" {
  description = "RDS PostgreSQL master username."
  type        = string
  sensitive   = true
}

variable "db_password" {
  description = "RDS PostgreSQL master password. Do not commit terraform.tfvars."
  type        = string
  sensitive   = true
}

variable "instance_type" {
  description = "EC2 instance type."
  type        = string
  default     = "t3.micro"
}

variable "db_instance_class" {
  description = "RDS database instance class."
  type        = string
  default     = "db.t3.micro"
}
