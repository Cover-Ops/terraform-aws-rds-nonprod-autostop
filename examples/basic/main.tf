# Acme's development databases in Mumbai sleep 20:00-08:00 IST on weekdays and all weekend.
# Tag an RDS instance or Aurora cluster AutoStop=true to opt it in.
locals {
  project     = "acme"
  environment = "development"
  owner       = "platform@acme.example"
}

provider "aws" {
  region = "ap-south-1"

  default_tags {
    tags = {
      Project     = local.project
      Environment = local.environment
      Owner       = local.owner
      CostCentre  = "engineering"
      ManagedBy   = "terraform"
    }
  }
}

module "rds_autostop" {
  source = "../.."
  # After publishing: source = "github.com/Cover-Ops/terraform-aws-rds-nonprod-autostop?ref=v0.1.0"

  project     = local.project
  environment = local.environment
  owner       = local.owner
}
