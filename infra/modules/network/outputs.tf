output "vnet_id" {
  description = "Identificador de la red virtual"
  value       = azurerm_virtual_network.main.id
}

output "subnet_ids" {
  description = "Identificadores de las subredes"
  value = {
    for key, subnet in azurerm_subnet.main :
    key => subnet.id
  }
}
