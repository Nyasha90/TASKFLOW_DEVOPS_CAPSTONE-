provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = var.project_name, Environment = var.environment, ManagedBy = "terraform" }
  }
}

module "network" {
  source           = "./modules/network"
  name             = "${var.project_name}-${var.environment}"
  ssh_allowed_cidr = var.ssh_allowed_cidr
}

module "compute" {
  source            = "./modules/compute"
  name              = "${var.project_name}-${var.environment}"
  instance_type     = var.instance_type
  disk_size_gb      = var.disk_size_gb
  ssh_public_key    = file(pathexpand(var.ssh_public_key_path))
  security_group_id = module.network.security_group_id
}

# Terraform -> Ansible hand-over: generate the inventory automatically
resource "local_file" "ansible_inventory" {
  filename        = "${path.root}/../ansible/inventory/hosts.ini"
  file_permission = "0644"
  content = templatefile("${path.module}/inventory.tftpl", {
    ip       = module.compute.public_ip
    key_path = var.ssh_private_key_path
  })
}
