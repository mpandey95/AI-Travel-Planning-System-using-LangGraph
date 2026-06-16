# Cloud Run service for Auth
resource "google_cloud_run_v2_service" "auth" {
  name     = "${var.prefix}-auth"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/travel-planner-auth:${var.image_tag}"
      ports {
        container_port = 8001
      }
      env {
        name  = "DATABASE_URL"
        value = "postgresql://${var.database_user}:${var.database_password}@10.0.1.10:5432/${var.database_db}"
      }
    }
    vpc_access {
      connector = google_vpc_access_connector.vpc_connector.id
      egress    = "ALL_TRAFFIC"
    }
  }
}

# Cloud Run service for Flight
resource "google_cloud_run_v2_service" "flight" {
  name     = "${var.prefix}-flight"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/travel-planner-flight:${var.image_tag}"
      ports {
        container_port = 8003
      }
      env {
        name  = "TAVILY_API_KEY"
        value = var.tavily_api_key
      }
      env {
        name  = "GROQ_API_KEY"
        value = var.groq_api_key
      }
      env {
        name  = "AVIATIONSTACK_API_KEY"
        value = var.aviationstack_api_key
      }
      env {
        name  = "OPENAI_API_KEY"
        value = var.openai_api_key
      }
    }
    vpc_access {
      connector = google_vpc_access_connector.vpc_connector.id
      egress    = "ALL_TRAFFIC"
    }
  }
}

# Cloud Run service for Hotel
resource "google_cloud_run_v2_service" "hotel" {
  name     = "${var.prefix}-hotel"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/travel-planner-hotel:${var.image_tag}"
      ports {
        container_port = 8004
      }
      env {
        name  = "TAVILY_API_KEY"
        value = var.tavily_api_key
      }
      env {
        name  = "GROQ_API_KEY"
        value = var.groq_api_key
      }
      env {
        name  = "AVIATIONSTACK_API_KEY"
        value = var.aviationstack_api_key
      }
      env {
        name  = "OPENAI_API_KEY"
        value = var.openai_api_key
      }
    }
    vpc_access {
      connector = google_vpc_access_connector.vpc_connector.id
      egress    = "ALL_TRAFFIC"
    }
  }
}

# Cloud Run service for Itinerary
resource "google_cloud_run_v2_service" "itinerary" {
  name     = "${var.prefix}-itinerary"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/travel-planner-itinerary:${var.image_tag}"
      ports {
        container_port = 8005
      }
      env {
        name  = "TAVILY_API_KEY"
        value = var.tavily_api_key
      }
      env {
        name  = "GROQ_API_KEY"
        value = var.groq_api_key
      }
      env {
        name  = "AVIATIONSTACK_API_KEY"
        value = var.aviationstack_api_key
      }
      env {
        name  = "OPENAI_API_KEY"
        value = var.openai_api_key
      }
    }
    vpc_access {
      connector = google_vpc_access_connector.vpc_connector.id
      egress    = "ALL_TRAFFIC"
    }
  }
}

# Cloud Run service for Final
resource "google_cloud_run_v2_service" "final" {
  name     = "${var.prefix}-final"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/travel-planner-final:${var.image_tag}"
      ports {
        container_port = 8006
      }
      env {
        name  = "TAVILY_API_KEY"
        value = var.tavily_api_key
      }
      env {
        name  = "GROQ_API_KEY"
        value = var.groq_api_key
      }
      env {
        name  = "AVIATIONSTACK_API_KEY"
        value = var.aviationstack_api_key
      }
      env {
        name  = "OPENAI_API_KEY"
        value = var.openai_api_key
      }
    }
    vpc_access {
      connector = google_vpc_access_connector.vpc_connector.id
      egress    = "ALL_TRAFFIC"
    }
  }
}

# Cloud Run service for Backend
resource "google_cloud_run_v2_service" "backend" {
  name     = "${var.prefix}-backend"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/travel-planner-backend:${var.image_tag}"
      ports {
        container_port = 8002
      }
      env {
        name  = "DATABASE_URL"
        value = "postgresql://${var.database_user}:${var.database_password}@10.0.1.10:5432/${var.database_db}"
      }
      env {
        name  = "FLIGHT_SERVICE_URL"
        value = google_cloud_run_v2_service.flight.uri
      }
      env {
        name  = "HOTEL_SERVICE_URL"
        value = google_cloud_run_v2_service.hotel.uri
      }
      env {
        name  = "ITINERARY_SERVICE_URL"
        value = google_cloud_run_v2_service.itinerary.uri
      }
      env {
        name  = "FINAL_SERVICE_URL"
        value = google_cloud_run_v2_service.final.uri
      }
      env {
        name  = "TAVILY_API_KEY"
        value = var.tavily_api_key
      }
      env {
        name  = "GROQ_API_KEY"
        value = var.groq_api_key
      }
      env {
        name  = "AVIATIONSTACK_API_KEY"
        value = var.aviationstack_api_key
      }
      env {
        name  = "OPENAI_API_KEY"
        value = var.openai_api_key
      }
    }
    vpc_access {
      connector = google_vpc_access_connector.vpc_connector.id
      egress    = "ALL_TRAFFIC"
    }
  }
}

# Cloud Run service for Frontend (Streamlit)
resource "google_cloud_run_v2_service" "frontend" {
  name     = "${var.prefix}-frontend"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${var.artifact_registry_repo}/travel-planner-web:${var.image_tag}"
      ports {
        container_port = 8501
      }
      env {
        name  = "AUTH_SERVICE_URL"
        value = google_cloud_run_v2_service.auth.uri
      }
      env {
        name  = "BACKEND_SERVICE_URL"
        value = google_cloud_run_v2_service.backend.uri
      }
    }
    vpc_access {
      connector = google_vpc_access_connector.vpc_connector.id
      egress    = "ALL_TRAFFIC"
    }
  }
}

# Enable public access invoker bindings for all 7 services
resource "google_cloud_run_v2_service_iam_member" "invokers" {
  for_each = toset([
    google_cloud_run_v2_service.auth.name,
    google_cloud_run_v2_service.flight.name,
    google_cloud_run_v2_service.hotel.name,
    google_cloud_run_v2_service.itinerary.name,
    google_cloud_run_v2_service.final.name,
    google_cloud_run_v2_service.backend.name,
    google_cloud_run_v2_service.frontend.name
  ])

  project  = var.project_id
  location = var.region
  name     = each.value
  role     = "roles/run.invoker"
  member   = "allUsers"
}
