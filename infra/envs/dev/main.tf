resource "azurerm_resource_group" "main" {
  name     = "rg-${var.project_name}-dev"
  location = var.location

  tags = {
    Project     = var.project_name
    Environment = "dev"
  }
}

module "network" {
  source = "../../modules/network"

  project_name        = var.project_name
  location            = var.location
  resource_group_name = azurerm_resource_group.main.name
  admin_cidr          = var.admin_cidr
}

module "compute" {
  source = "../../modules/compute"

  project_name        = var.project_name
  location            = var.location
  resource_group_name = azurerm_resource_group.main.name
  subnet_ids          = module.network.subnet_ids

  vm_size        = var.vm_size
  admin_username = "deploy"

  ssh_public_key = file(
    pathexpand(var.ssh_public_key_path)
  )

  cloud_init_bastion = file(
    "${path.module}/cloud-init-bastion.yaml"
  )

  cloud_init_app = file(
    "${path.module}/cloud-init.yaml"
  )

  depends_on = [module.network]
}
