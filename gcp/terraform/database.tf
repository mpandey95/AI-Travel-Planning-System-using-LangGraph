resource "google_compute_address" "db_private_ip" {
  name         = "${var.prefix}-db-ip"
  subnetwork   = google_compute_subnetwork.db_subnet.id
  address_type = "INTERNAL"
  address      = "10.0.1.10"
  region       = var.region
}

resource "google_compute_instance" "db_vm" {
  name         = "${var.prefix}-db-vm"
  machine_type = "e2-medium"
  zone         = "${var.region}-a"

  boot_disk {
    initialize_params {
      image = "ubuntu-os-cloud/ubuntu-2204-lts"
      size  = 20
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.db_subnet.id
    network_ip = google_compute_address.db_private_ip.address
    # No access_config = {} block means this VM has NO public external IP address.
  }

  metadata_startup_script = <<-EOT
    #!/bin/bash
    sudo apt-get update
    sudo apt-get install -y postgresql postgresql-contrib
    
    # Locate configuration files
    PG_CONF=$(find /etc/postgresql/ -name "postgresql.conf" | head -n 1)
    PG_HBA=$(find /etc/postgresql/ -name "pg_hba.conf" | head -n 1)
    
    # Configure postgres to listen on all local interfaces
    echo "listen_addresses = '*'" | sudo tee -a "$PG_CONF"
    
    # Allow authentication from the Serverless VPC Connector and VPC subnet
    echo "host all all 10.8.0.0/28 md5" | sudo tee -a "$PG_HBA"
    echo "host all all 10.0.1.0/24 md5" | sudo tee -a "$PG_HBA"
    
    # Set passwords and initialize databases
    sudo -u postgres psql -c "ALTER USER postgres PASSWORD '${var.database_password}';"
    sudo -u postgres psql -c "CREATE DATABASE ${var.database_db};"
    
    # Seed tables
    sudo -u postgres psql -d ${var.database_db} -c "
      CREATE TABLE IF NOT EXISTS users (
        username VARCHAR(50) PRIMARY KEY,
        password VARCHAR(100) NOT NULL,
        role VARCHAR(20) NOT NULL
      );
    "
    sudo -u postgres psql -d ${var.database_db} -c "
      INSERT INTO users (username, password, role) 
      VALUES 
        ('admin', 'admin123', 'admin'),
        ('mpandey95', 'user123', 'user') 
      ON CONFLICT DO NOTHING;
    "
    
    # Restart postgres to apply changes
    sudo systemctl restart postgresql
  EOT

  tags = ["database-vm"]
}

# Firewall rule allowing connections to Postgres from Serverless VPC Access connector
resource "google_compute_firewall" "allow_postgres" {
  name    = "${var.prefix}-allow-postgres"
  network = google_compute_network.vpc_network.id

  allow {
    protocol = "tcp"
    ports    = ["5432"]
  }

  source_ranges = ["10.8.0.0/28", "10.0.1.0/24"]
  target_tags   = ["database-vm"]
}

# Firewall rule allowing secure admin SSH connections via Google Identity-Aware Proxy (IAP)
resource "google_compute_firewall" "allow_ssh_iap" {
  name    = "${var.prefix}-allow-ssh-iap"
  network = google_compute_network.vpc_network.id

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  source_ranges = ["35.235.240.0/20"]
  target_tags   = ["database-vm"]
}
