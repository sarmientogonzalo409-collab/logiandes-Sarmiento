variable "state_passphrase" {
  description = "Frase secreta para cifrar el estado"
  type        = string
  sensitive   = true
}

terraform {
  encryption {
    key_provider "pbkdf2" "logiandes" {
      passphrase = var.state_passphrase
    }

    method "aes_gcm" "logiandes" {
      keys = key_provider.pbkdf2.logiandes
    }

    state {
      method   = method.aes_gcm.logiandes
      enforced = true
    }

    plan {
      method   = method.aes_gcm.logiandes
      enforced = true
    }
  }
}
