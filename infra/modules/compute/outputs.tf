output "bastion_public_ip" {
  description = "IP publica del bastion y balanceador"
  value       = azurerm_public_ip.bastion.ip_address
}

output "private_ips" {
  description = "Direcciones privadas de los servidores"
  value = {
    for key, nic in azurerm_network_interface.nodes :
    key => nic.private_ip_address
  }
}

output "vm_ids" {
  description = "Identificadores de las maquinas virtuales"
  value = {
    for key, vm in azurerm_linux_virtual_machine.nodes :
    key => vm.id
  }
}

output "load_balancer_url" {
  description = "URL publica del balanceador"
  value       = "http://${azurerm_public_ip.bastion.ip_address}"
}
