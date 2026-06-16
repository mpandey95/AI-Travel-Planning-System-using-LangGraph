variable "project_id" {
  type        = string
  description = "The GCP Project ID where resources will be deployed."
}

variable "region" {
  type        = string
  default     = "asia-south1"
  description = "The GCP region to deploy resources to."
}

variable "prefix" {
  type        = string
  default     = "travel-planner"
  description = "A naming prefix for resources to avoid conflicts."
}

variable "database_user" {
  type        = string
  default     = "postgres"
  description = "The administrator username for PostgreSQL database VM."
}

variable "database_password" {
  type        = string
  default     = "postgres123"
  sensitive   = true
  description = "The database password for PostgreSQL."
}

variable "database_db" {
  type        = string
  default     = "langgraph_memory_demo"
  description = "The database name to create in PostgreSQL."
}

variable "tavily_api_key" {
  type        = string
  sensitive   = true
  description = "Tavily Search API Key."
}

variable "groq_api_key" {
  type        = string
  sensitive   = true
  description = "Groq Console API Key."
}

variable "aviationstack_api_key" {
  type        = string
  sensitive   = true
  description = "AviationStack API Key."
}

variable "openai_api_key" {
  type        = string
  default     = ""
  sensitive   = true
  description = "OpenAI API Key (Optional)."
}

variable "image_tag" {
  type        = string
  default     = "latest"
  description = "Tag to use for container images deployed to Cloud Run."
}

variable "artifact_registry_repo" {
  type        = string
  default     = "travel-planner-repo"
  description = "The name of the GCP Artifact Registry repository."
}
