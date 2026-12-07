ui = true

disable_mlock = true

api_addr = "https://vault:8200"

cluster_addr = "https://vault:8201"

cluster_name = "logiandes-vault"

storage "raft" {
  path    = "/vault/data"
  node_id = "vault1"
}

listener "tcp" {
  address         = "0.0.0.0:8200"
  cluster_address = "0.0.0.0:8201"

  tls_disable   = false
  tls_cert_file = "/certs/public.crt"
  tls_key_file  = "/certs/private.key"

  tls_min_version = "tls12"
}
