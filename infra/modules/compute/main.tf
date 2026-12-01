resource "azurerm_public_ip" "bastion" {
  name                = "${var.project_name}-pip"
  location            = var.location
  resource_group_name = var.resource_group_name
  allocation_method   = "Static"
  sku                 = "Standard"
  zones               = ["1"]
}

resource "azurerm_network_interface" "nodes" {
  for_each = var.nodes

  name                = "${var.project_name}-${each.key}-nic"
  location            = var.location
  resource_group_name = var.resource_group_name

  ip_configuration {
    name                          = "internal"
    subnet_id                     = var.subnet_ids[each.value.subnet]
    private_ip_address_allocation = "Static"
    private_ip_address            = each.value.private_ip

    public_ip_address_id = each.key == "bastion" ? azurerm_public_ip.bastion.id : null
  }
}

resource "azurerm_linux_virtual_machine" "nodes" {
  for_each = var.nodes

  name                = "${var.project_name}-${each.key}"
  resource_group_name = var.resource_group_name
  location            = var.location
  size                = var.vm_size
  zone                = each.value.zone

  admin_username                  = var.admin_username
  disable_password_authentication = true
  identity {
    type = "SystemAssigned"
  }
  network_interface_ids = [
    azurerm_network_interface.nodes[each.key].id
  ]

  admin_ssh_key {
    username   = var.admin_username
    public_key = var.ssh_public_key
  }

  os_disk {
    caching              = "ReadWrite"
    storage_account_type = "Standard_LRS"
  }

  source_image_reference {
    publisher = "Canonical"
    offer     = "ubuntu-24_04-lts"
    sku       = "server"
    version   = "24.04.202611170"
  }

  custom_data = base64encode(
    each.key == "bastion" ? var.cloud_init_bastion : var.cloud_init_app
  )

  tags = {
    Project     = var.project_name
    Environment = "dev"
    Role        = each.key
  }
}
