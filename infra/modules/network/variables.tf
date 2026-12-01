variable "project_name" {
  description = "Nombre del proyecto"
  type        = string
}

variable "location" {
  description = "Region de Azure"
  type        = string
}

variable "resource_group_name" {
  description = "Nombre del grupo de recursos"
  type        = string
}

variable "vnet_cidr" {
  description = "Direccionamiento de la red virtual"
  type        = string
  default     = "10.0.0.0/16"
}

variable "admin_cidr" {
  description = "IP publica autorizada para SSH"
  type        = string
}

variable "subnets" {
  description = "Direccionamiento de las subredes"
  type        = map(string)
  default = {
    public = "10.0.1.0/24"
    app01  = "10.0.11.0/24"
    app02  = "10.0.12.0/24"
    data   = "10.0.21.0/24"
  }
}
