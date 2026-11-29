variable "tenancy_ocid" {
  description = "OCID of the tenancy (root compartment)."
  type        = string
}

variable "region" {
  description = "OCI region."
  type        = string
  default     = "sa-vinhedo-1"
}
variable "home_region" {
  description = "OCI home region for identity operations (policies)."
  type        = string
  default     = "sa-vinhedo-1"
}

variable "oci_profile" {
  description = "Profile name in ~/.oci/config."
  type        = string
  default     = "DEFAULT"
}

variable "cluster_name" {
  description = "OKE cluster name."
  type        = string
  default     = "oke-cluster"
}

variable "kubernetes_version" {
  description = "Kubernetes version or 'latest'."
  type        = string
  default     = "latest"
}

variable "vcn_cidr" {
  description = "VCN CIDR block."
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "Public subnet CIDR block."
  type        = string
  default     = "10.0.0.0/24"
}

variable "private_subnet_cidr" {
  description = "Private subnet CIDR block."
  type        = string
  default     = "10.0.1.0/24"
}

variable "ssh_allowed_cidrs" {
  description = "CIDR blocks allowed to SSH into nodes."
  type        = list(string)
  default     = []
}

variable "api_public_allowed_cidrs" {
  description = "CIDR blocks allowed to access the public Kubernetes API endpoint."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "ssh_public_key_path" {
  description = "Path to the SSH public key for node access."
  type        = string
}

variable "node_pool_size" {
  description = "Number of nodes in the pool."
  type        = number
  default     = 2
}

variable "node_boot_volume_size_gbs" {
  description = "Boot volume size in GB for each OKE node."
  type        = number
  default     = 75
}

variable "cost_budget_amount" {
  description = "Monthly cost budget amount (tripwire), in the tenancy's billing currency (BRL), not USD."
  type        = number
  default     = 1
}

variable "cost_alert_email" {
  description = "Email address to receive budget alerts."
  type        = string
}

variable "slack_webhook_url" {
  description = "Slack Incoming Webhook URL for cost alerts."
  type        = string
  sensitive   = true
}

variable "backup_bucket_name" {
  description = "Name of the Object Storage bucket for PostgreSQL backups."
  type        = string
  default     = "sitio-production-backups"
}

variable "backup_retention_days" {
  description = "Number of days to retain backup objects before automatic deletion."
  type        = number
  default     = 90
}

variable "app_backup_bucket_name" {
  description = "Name of the Standard-tier Object Storage bucket for nightly per-app backups."
  type        = string
  default     = "cluster-app-backups"
}

variable "app_backup_retention_days" {
  description = "Days to keep per-app backup objects before automatic deletion."
  type        = number
  default     = 14
}

variable "app_backup_writer_email" {
  description = "Primary email for the app-backup service user (required by OCI Identity Domains). Set it in terraform.tfvars; keep it out of git."
  type        = string
  default     = null
}

variable "state_bucket_name" {
  description = "Name of the Object Storage bucket for the Terraform state file (private, versioned)."
  type        = string
  default     = "oke-cluster-tfstate"
}


