variable "subscription_id" {
  description = "Identificador de la suscripcion Azure"
  type        = string
}

variable "project_name" {
  description = "Nombre del proyecto"
  type        = string
  default     = "logiandes"
}

variable "location" {
  description = "Region de Azure"
  type        = string
  default     = "chilecentral"
}

variable "admin_cidr" {
  description = "IP publica autorizada para SSH"
  type        = string

  validation {
    condition = (
      can(cidrnetmask(var.admin_cidr)) &&
      endswith(var.admin_cidr, "/32")
    )
    error_message = "Debe ingresar una direccion IPv4 con mascara /32."
  }
}

variable "ssh_public_key_path" {
  description = "Ruta de la llave publica SSH"
  type        = string
  default     = "~/.ssh/logiandes_azure.pub"
}

variable "vm_size" {
  description = "Tamano de las maquinas virtuales"
  type        = string
  default     = "Standard_B2ts_v2"
}
