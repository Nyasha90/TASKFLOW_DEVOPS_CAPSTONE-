output "public_ip" {
  description = "Public IP of the TaskFlow server"
  value       = module.compute.public_ip
}
output "ssh_command" {
  value = "ssh -i ${var.ssh_private_key_path} ubuntu@${module.compute.public_ip}"
}
output "app_url" {
  value = "http://${module.compute.public_ip}"
}
