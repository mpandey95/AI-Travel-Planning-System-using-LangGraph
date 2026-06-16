output "frontend_url" {
  value       = google_cloud_run_v2_service.frontend.uri
  description = "The public URL of the travel planner Streamlit web application."
}

output "backend_url" {
  value       = google_cloud_run_v2_service.backend.uri
  description = "The internal URL of the LangGraph backend orchestrator service."
}

output "auth_url" {
  value       = google_cloud_run_v2_service.auth.uri
  description = "The internal URL of the authentication service."
}

output "database_private_ip" {
  value       = google_compute_instance.db_vm.network_interface[0].network_ip
  description = "The internal private IP of the database VM."
}
