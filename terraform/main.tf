variable "project_id" {
  description = "GCP project ID where resources are created."
  type        = string
  default     = "covid-data-pipeline-490402"
}

variable "region" {
  description = "GCP region for regional resources."
  type        = string
  default     = "us-central1"
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_storage_bucket" "data_lake" {
  name                        = "${var.project_id}-data-lake-bucket"
  location                    = "US"
  uniform_bucket_level_access = true
}

resource "google_bigquery_dataset" "covid_dataset" {
  dataset_id                      = "covid_data"
  location                        = "US"
  default_table_expiration_ms     = 5184000000
  default_partition_expiration_ms = 5184000000
}