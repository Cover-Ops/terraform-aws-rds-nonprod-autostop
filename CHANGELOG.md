# Changelog

Semantic versions. Every release lists its sandbox test result.

## 0.1.0 (2026-12-05)
- First release: EventBridge Scheduler (Asia/Kolkata by default) and a small function stop RDS instances and Aurora clusters tagged AutoStop=true at 20:00 and start them at 08:00 on weekdays. Never touches databases tagged Environment=production, read replicas or Aurora Serverless v1. dry_run mode.
- Sandbox test: **not run yet**.
