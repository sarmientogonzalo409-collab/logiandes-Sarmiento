variable "project_name" {
  description = "Nombre del proyecto"
  type        = string
}

variable "location" {
  description = "Region de Azure"
  type        = string
}

variable "resource_group_name" {
  description = "Grupo de recursos"
  type        = string
}

variable "subnet_ids" {
  description = "Identificadores de las subredes"
  type        = map(string)
}

variable "vm_size" {
  description = "Tamano de las maquinas virtuales"
  type        = string
  default     = "Standard_B2ts_v2"
}

variable "admin_username" {
  description = "Usuario administrador SSH"
  type        = string
  default     = "deploy"
}

variable "ssh_public_key" {
  description = "Llave publica SSH"
  type        = string
}

variable "cloud_init_bastion" {
  description = "Configuracion inicial del bastion"
  type        = string
}

variable "cloud_init_app" {
  description = "Configuracion inicial de los nodos"
  type        = string
}

variable "nodes" {
  description = "Distribucion de los servidores"
  type = map(object({
    subnet     = string
    private_ip = string
    zone       = string
  }))

  default = {
    bastion = {
      subnet     = "public"
      private_ip = "10.0.1.4"
      zone       = "1"
    }

    app01 = {
      subnet     = "app01"
      private_ip = "10.0.11.4"
      zone       = "1"
    }

    app02 = {
      subnet     = "app02"
      private_ip = "10.0.12.4"
      zone       = "2"
    }
  }
}
