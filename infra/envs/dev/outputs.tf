output "resource_group_name" {
  description = "Grupo de recursos del proyecto"
  value       = azurerm_resource_group.main.name
}

output "bastion_public_ip" {
  description = "Direccion IP publica del bastion"
  value       = module.compute.bastion_public_ip
}

output "load_balancer_url" {
  description = "URL del balanceador HAProxy"
  value       = module.compute.load_balancer_url
}

output "private_ips" {
  description = "Direcciones IP privadas"
  value       = module.compute.private_ips
}

output "vm_ids" {
  description = "Identificadores de las maquinas virtuales"
  value       = module.compute.vm_ids
}
