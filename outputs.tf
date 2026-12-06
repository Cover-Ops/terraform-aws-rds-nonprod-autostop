output "tags" {
  description = "The mandatory tags. Pass them to your provider's default_tags so everything you build carries them."
  value       = local.tags
}

output "function_name" {
  description = "The stop/start function. Test it from the Lambda console with {\"action\": \"stop\"}."
  value       = aws_lambda_function.fn.function_name
}

output "schedule_group" {
  description = "The EventBridge Scheduler group holding the stop and start schedules."
  value       = aws_scheduler_schedule_group.this.name
}
