terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws   = { source = "hashicorp/aws", version = "~> 5.0" }
    local = { source = "hashicorp/local", version = "~> 2.5" }
  }
  # Remote state (recommended for teams):
  # backend "s3" { bucket = "YOUR-STATE-BUCKET" key = "taskflow/terraform.tfstate" region = "ap-south-1" }
}
