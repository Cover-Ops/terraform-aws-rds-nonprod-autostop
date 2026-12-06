# Offline check of the selection logic: python test_rdsautostop.py (or pytest)
import sys
import types

sys.modules.setdefault("boto3", types.SimpleNamespace(client=None))
from rdsautostop import select  # noqa: E402

T = [{"Key": "AutoStop", "Value": "true"}]
INSTANCES = [
    {"DBInstanceIdentifier": "dev-db", "DBInstanceStatus": "available", "TagList": T},
    {"DBInstanceIdentifier": "untagged", "DBInstanceStatus": "available", "TagList": []},
    {"DBInstanceIdentifier": "prod-db", "DBInstanceStatus": "available", "TagList": T + [{"Key": "Environment", "Value": "production"}]},
    {"DBInstanceIdentifier": "aurora-1", "DBInstanceStatus": "available", "TagList": T, "DBClusterIdentifier": "c1"},
    {"DBInstanceIdentifier": "replica", "DBInstanceStatus": "available", "TagList": T, "ReadReplicaSourceDBInstanceIdentifier": "dev-db"},
    {"DBInstanceIdentifier": "asleep", "DBInstanceStatus": "stopped", "TagList": T},
]
CLUSTERS = [
    {"DBClusterIdentifier": "c1", "Status": "available", "TagList": T},
    {"DBClusterIdentifier": "v1", "Status": "available", "TagList": T, "EngineMode": "serverless"},
]


def test_stop():
    targets, skipped = select(INSTANCES, CLUSTERS, "AutoStop", "true", "stop")
    assert targets == [("instance", "dev-db"), ("cluster", "c1")]
    assert any(s.startswith("prod-db: tagged Environment=production") for s in skipped)
    assert any(s.startswith("aurora-1: Aurora member") for s in skipped)
    assert any(s.startswith("replica: read replica") for s in skipped)
    assert any(s.startswith("v1: Aurora Serverless") for s in skipped)
    assert not any(s.startswith("untagged") for s in skipped)


def test_start():
    targets, _ = select(INSTANCES, CLUSTERS, "AutoStop", "true", "start")
    assert targets == [("instance", "asleep")]


if __name__ == "__main__":
    test_stop(); test_start(); print("ok")
