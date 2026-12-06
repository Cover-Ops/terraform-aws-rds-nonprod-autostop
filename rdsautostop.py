"""CoverOps kit aws-rds-nonprod-autostop: stop and start RDS instances and Aurora clusters by tag.

Event: {"action": "stop"} or {"action": "start"}.
Env: TAG_KEY, TAG_VALUE, DRY_RUN ("true" = only log what would happen).
Never touches anything tagged Environment=production, read replicas, or Aurora member instances
(the cluster is stopped as a whole).
"""
import json
import os

import boto3

WANT = {"stop": "available", "start": "stopped"}


def tags(item):
    return {t["Key"]: t["Value"] for t in item.get("TagList", [])}


def select(instances, clusters, key, value, action):
    """(targets, skipped): targets are ("instance"|"cluster", id) to act on, skipped are "id: reason"."""
    targets, skipped = [], []
    for kind, items, id_key, status_key in (("instance", instances, "DBInstanceIdentifier", "DBInstanceStatus"),
                                             ("cluster", clusters, "DBClusterIdentifier", "Status")):
        for it in items:
            t = tags(it)
            if t.get(key) != value:
                continue
            name = it[id_key]
            if t.get("Environment", "").lower() in ("production", "prod"):
                skipped.append(f"{name}: tagged Environment=production")
            elif kind == "instance" and it.get("DBClusterIdentifier"):
                skipped.append(f"{name}: Aurora member, tag the cluster instead")
            elif kind == "instance" and (it.get("ReadReplicaSourceDBInstanceIdentifier") or it.get("ReadReplicaDBInstanceIdentifiers")):
                skipped.append(f"{name}: read replica or has replicas, RDS cannot stop it")
            elif kind == "cluster" and it.get("EngineMode") == "serverless":
                skipped.append(f"{name}: Aurora Serverless v1 cannot be stopped")
            elif it.get(status_key) != WANT[action]:
                skipped.append(f"{name}: status {it.get(status_key)}")
            else:
                targets.append((kind, name))
    return targets, skipped


def handler(event, context):
    action = event.get("action")
    if action not in WANT:
        raise ValueError('event must be {"action": "stop"} or {"action": "start"}')
    dry = os.environ.get("DRY_RUN") == "true"
    rds = boto3.client("rds")
    instances = [i for p in rds.get_paginator("describe_db_instances").paginate() for i in p["DBInstances"]]
    clusters = [c for p in rds.get_paginator("describe_db_clusters").paginate() for c in p["DBClusters"]]
    targets, skipped = select(instances, clusters, os.environ["TAG_KEY"], os.environ["TAG_VALUE"], action)
    calls = {("instance", "stop"): (rds.stop_db_instance, "DBInstanceIdentifier"),
             ("instance", "start"): (rds.start_db_instance, "DBInstanceIdentifier"),
             ("cluster", "stop"): (rds.stop_db_cluster, "DBClusterIdentifier"),
             ("cluster", "start"): (rds.start_db_cluster, "DBClusterIdentifier")}
    done, failed = [], []
    for kind, name in targets:
        if dry:
            continue
        fn, arg = calls[(kind, action)]
        try:
            fn(**{arg: name})
            done.append(name)
        except Exception as e:  # keep going; report at the end
            failed.append(f"{name}: {e}")
    print(json.dumps({"action": action, "dry_run": dry, "would_act" if dry else "done": [n for _, n in targets] if dry else done,
                      "skipped": skipped, "failed": failed}))
    if failed:
        raise RuntimeError(f"{len(failed)} not {action}ped: " + "; ".join(failed))
    return {"done": done, "skipped": skipped}
