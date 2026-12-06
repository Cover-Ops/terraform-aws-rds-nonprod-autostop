variable "project" {
  description = "Short name of the product or company, used in names and the Project tag (lowercase, digits, hyphens)."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}$", var.project))
    error_message = "Use 2-31 characters: lowercase letters, digits and hyphens, starting with a letter."
  }
}

variable "environment" {
  description = "staging or development. Not for production, on purpose."
  type        = string
  validation {
    condition     = contains(["staging", "development"], var.environment)
    error_message = "Use staging or development."
  }
}

variable "owner" {
  description = "Who answers for spend on what this kit manages: a team or a person's email. Goes in the Owner tag."
  type        = string
}

variable "cost_centre" {
  description = "Cost centre or budget line for the CostCentre tag, e.g. engineering."
  type        = string
  default     = "engineering"
}

variable "tag_key" {
  description = "Tag key that opts a database in. Tag the Aurora cluster, not its instances."
  type        = string
  default     = "AutoStop"
}

variable "tag_value" {
  description = "Tag value that opts a database in."
  type        = string
  default     = "true"
}

variable "stop_schedule" {
  description = "When to stop (EventBridge Scheduler cron, in timezone)."
  type        = string
  default     = "cron(0 20 ? * MON-FRI *)"
}

variable "start_schedule" {
  description = "When to start (EventBridge Scheduler cron, in timezone)."
  type        = string
  default     = "cron(0 8 ? * MON-FRI *)"
}

variable "timezone" {
  description = "IANA time zone of the schedules."
  type        = string
  default     = "Asia/Kolkata"
}

variable "dry_run" {
  description = "Only log which databases would be stopped or started, change nothing. Try it first."
  type        = bool
  default     = false
}

variable "extra_tags" {
  description = "More tags to add to everything this kit creates."
  type        = map(string)
  default     = {}
}
