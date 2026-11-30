variable "region" {
  description = "AWS region"
  type        = string
  default     = "ap-south-1"
}
variable "project_name" {
  description = "Name prefix for all resources"
  type        = string
  default     = "taskflow"
}
variable "environment" {
  type    = string
  default = "dev"
}
variable "instance_type" {
  type    = string
  default = "t3.medium"
}
variable "disk_size_gb" {
  type    = number
  default = 30
}
variable "ssh_public_key_path" {
  description = "Path to your SSH public key"
  type        = string
  default     = "~/.ssh/id_rsa.pub"
}
variable "ssh_private_key_path" {
  description = "Private key path written into the Ansible inventory"
  type        = string
  default     = "~/.ssh/id_rsa"
}
variable "ssh_allowed_cidr" {
  description = "CIDR allowed to SSH / reach the Kubernetes API (use YOUR_IP/32)"
  type        = string
  default     = "0.0.0.0/0"
}
