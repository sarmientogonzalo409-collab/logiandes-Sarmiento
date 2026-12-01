resource "azurerm_network_security_group" "main" {
  for_each = var.subnets

  name                = "${var.project_name}-nsg-${each.key}"
  location            = var.location
  resource_group_name = var.resource_group_name
}

resource "azurerm_subnet_network_security_group_association" "main" {
  for_each = var.subnets

  subnet_id = azurerm_subnet.main[each.key].id

  network_security_group_id = azurerm_network_security_group.main[each.key].id
}

resource "azurerm_network_security_rule" "admin_ssh" {
  name                        = "Allow-Admin-SSH"
  priority                    = 100
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "22"
  source_address_prefix       = var.admin_cidr
  destination_address_prefix  = "10.0.1.4/32"
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main["public"].name
}

resource "azurerm_network_security_rule" "data_postgresql" {
  name                        = "Allow-App-PostgreSQL"
  priority                    = 100
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "5432"
  source_address_prefixes     = [var.subnets["app01"], var.subnets["app02"]]
  destination_address_prefix  = var.subnets["data"]
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main["data"].name
}

resource "azurerm_network_security_rule" "deny_inbound" {
  for_each = var.subnets

  name                        = "Deny-All-Inbound"
  priority                    = 4096
  direction                   = "Inbound"
  access                      = "Deny"
  protocol                    = "*"
  source_port_range           = "*"
  destination_port_range      = "*"
  source_address_prefix       = "*"
  destination_address_prefix  = "*"
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main[each.key].name
}

resource "azurerm_network_security_rule" "public_http" {
  name                        = "Allow-Public-Web"
  priority                    = 110
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_ranges     = ["80", "443"]
  source_address_prefix       = "Internet"
  destination_address_prefix  = "10.0.1.4/32"
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main["public"].name
}

resource "azurerm_network_security_rule" "app_ssh" {
  for_each = toset(["app01", "app02"])

  name                        = "Allow-Bastion-SSH"
  priority                    = 100
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "22"
  source_address_prefix       = "10.0.1.4/32"
  destination_address_prefix  = var.subnets[each.key]
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main[each.key].name
}

resource "azurerm_network_security_rule" "app_http" {
  for_each = toset(["app01", "app02"])

  name                        = "Allow-HAProxy-HTTP"
  priority                    = 110
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "8080"
  source_address_prefix       = "10.0.1.4/32"
  destination_address_prefix  = var.subnets[each.key]
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main[each.key].name
}

resource "azurerm_network_security_rule" "bastion_to_apps" {
  name                    = "Allow-Bastion-To-Apps"
  priority                = 100
  direction               = "Outbound"
  access                  = "Allow"
  protocol                = "Tcp"
  source_port_range       = "*"
  destination_port_ranges = ["22", "8080"]
  source_address_prefix   = "10.0.1.4/32"
  destination_address_prefixes = [
    "10.0.11.4/32",
    "10.0.12.4/32"
  ]
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main["public"].name
}

resource "azurerm_network_security_rule" "bastion_internet" {
  name                        = "Allow-Package-Installation"
  priority                    = 110
  direction                   = "Outbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_ranges     = ["80", "443"]
  source_address_prefix       = "10.0.1.4/32"
  destination_address_prefix  = "Internet"
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main["public"].name
}

resource "azurerm_network_security_rule" "app_to_data" {
  for_each = toset(["app01", "app02"])

  name                        = "Allow-PostgreSQL"
  priority                    = 100
  direction                   = "Outbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "5432"
  source_address_prefix       = var.subnets[each.key]
  destination_address_prefix  = var.subnets["data"]
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main[each.key].name
}

resource "azurerm_network_security_rule" "deny_outbound" {
  for_each = var.subnets

  name                        = "Deny-All-Outbound"
  priority                    = 4096
  direction                   = "Outbound"
  access                      = "Deny"
  protocol                    = "*"
  source_port_range           = "*"
  destination_port_range      = "*"
  source_address_prefix       = "*"
  destination_address_prefix  = "*"
  resource_group_name         = var.resource_group_name
  network_security_group_name = azurerm_network_security_group.main[each.key].name
}
