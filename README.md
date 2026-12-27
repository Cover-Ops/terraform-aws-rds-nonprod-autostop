# RDS non-production auto-stop

A CoverOps Marketplace kit. A development or staging database runs 168 hours a week and is used for about 60. This kit **stops the RDS instances and Aurora clusters you tag `AutoStop=true` at 20:00 IST and starts them at 08:00 IST, Monday to Friday**, with EventBridge Scheduler and a small function. It only touches tagged databases and never one tagged `Environment=production`. Terraform ≥ 1.6 or OpenTofu ≥ 1.6, AWS provider 6.x. Apache 2.0.

> Status: **v0.1.0, tested on 2026-12-05**: applied, re-planned with no changes and destroyed on a sandbox AWS account (ap-south-1), nothing left behind. Run `terraform plan` before you apply it to your account.

## What it creates

| Resource | Why | Cost |
|---|---|---|
| Lambda function (Python, arm64, 128 MB) | Finds tagged databases and stops or starts them | Free tier (about 44 runs a month) |
| IAM role for the function, allowed to stop and start only databases carrying the tag | Least privilege: untagged databases are out of reach | Free |
| EventBridge Scheduler group + stop and start schedules, in `timezone` | Runs it at office hours | Free tier |
| IAM role for the scheduler, allowed only to invoke the function | Least privilege | Free |
| CloudWatch log group, 30 days | What was stopped, started and skipped, and why | Free tier |

**Estimated monthly cost: ₹0** (estimate, at AWS list prices: everything is inside the free tiers). It saves money: a `db.t3.medium` PostgreSQL in Mumbai stopped 108 hours a week saves about ₹3,000 a month (estimate; storage still bills).

## Mandatory tags
Everything the kit creates carries `Project`, `Environment`, `Owner`, `CostCentre`, `ManagedBy` and `Kit`.

## Before you apply
- Tag what should sleep: `AutoStop = "true"` on the **RDS instance**, or on the **Aurora cluster** (tags on Aurora member instances are ignored).
- Try `dry_run = true` first and run the function once with `{"action": "stop"}`: the log lists what it would stop.
- Already using `aws-nonprod-autostop`? It also stops RDS tagged `AutoStop=true`; use one kit or give this one another `tag_key`.

## Use

```hcl
module "rds_autostop" {
  source = "github.com/Cover-Ops/terraform-aws-rds-nonprod-autostop?ref=v0.1.0"

  project     = "acme"
  environment = "development"
  owner       = "platform@acme.example"
}
```

Full example: [`examples/basic`](examples/basic).

## Inputs

| Name | Description | Default |
|---|---|---|
| `project` | Short name of the product or company, used in names and the Project tag (lowercase, digits, hyphens). | required |
| `environment` | staging or development. Not for production, on purpose. | required |
| `owner` | Who answers for spend on what this kit manages: a team or a person's email. Goes in the Owner tag. | required |
| `cost_centre` | Cost centre or budget line for the CostCentre tag, e.g. engineering. | `engineering` |
| `tag_key` | Tag key that opts a database in. Tag the Aurora cluster, not its instances. | `AutoStop` |
| `tag_value` | Tag value that opts a database in. | `true` |
| `stop_schedule` | When to stop (EventBridge Scheduler cron, in timezone). | `cron(0 20 ? * MON-FRI *)` |
| `start_schedule` | When to start (EventBridge Scheduler cron, in timezone). | `cron(0 8 ? * MON-FRI *)` |
| `timezone` | IANA time zone of the schedules. | `Asia/Kolkata` |
| `dry_run` | Only log which databases would be stopped or started, change nothing. Try it first. | `false` |
| `extra_tags` | More tags to add to everything this kit creates. | `{}` |

## Outputs
`tags`, `function_name`, `schedule_group`.

## Before you destroy
Destroy removes the schedules: databases that are stopped at that moment **stay stopped** (until AWS starts them by itself after 7 days). Start them by hand first if you need them.

## Good to know
- **AWS starts a stopped database by itself after 7 days.** The weekday schedule never reaches 7 days.
- Skipped, with the reason in the log: read replicas and their sources, Aurora Serverless v1, databases tagged `Environment=production`, databases not in the right state.
- It works in the region you apply it in. Apply it once per region.
- `python test_rdsautostop.py` checks the selection logic offline.

## Support
Open an issue on GitHub. Want Coverops engineers to apply it for you? See the setup service on marketplace.coverops.dev.

## Trademarks
Not affiliated with, endorsed by or sponsored by the owners of AWS, Terraform, OpenTofu, GitHub and PostgreSQL. These names are used only to describe what the kit works with; any trademarks belong to their owners.
