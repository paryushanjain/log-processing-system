"""
Cloud-Native Log Processing & Monitoring System
================================================
Architecture:
  - Log Generator  → simulates app logs
  - Log Processor  → parses & extracts metrics
  - DynamoDB Store → stores structured data
  - Metrics API    → REST API to query metrics
  - Jenkins CI/CD  → automated deploy (jenkinsfile included)
"""

# processor/log_processor.py
import json
import re
import uuid
from datetime import datetime
import boto3
from boto3.dynamodb.conditions import Key

# ── DynamoDB client ──────────────────────────────────────────────────────────
dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
table    = dynamodb.Table("log_metrics")

# ── Log pattern ──────────────────────────────────────────────────────────────
LOG_PATTERN = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})"
    r"\s+(?P<level>INFO|WARN|ERROR|DEBUG)"
    r"\s+(?P<service>\S+)"
    r"\s+(?P<message>.+)"
)

def parse_log(raw: str) -> dict | None:
    """Parse a raw log line into a structured dict."""
    m = LOG_PATTERN.match(raw.strip())
    if not m:
        return None
    return {
        "log_id":    str(uuid.uuid4()),
        "timestamp": m.group("timestamp"),
        "level":     m.group("level"),
        "service":   m.group("service"),
        "message":   m.group("message"),
        "ingested_at": datetime.utcnow().isoformat(),
    }

def extract_metrics(parsed: dict) -> dict:
    """Extract numeric metrics from message if present."""
    metrics = {}
    # look for latency pattern e.g. "latency=142ms"
    lat = re.search(r"latency=(\d+)ms", parsed["message"])
    if lat:
        metrics["latency_ms"] = int(lat.group(1))
    # look for status codes e.g. "status=500"
    status = re.search(r"status=(\d{3})", parsed["message"])
    if status:
        metrics["http_status"] = int(status.group(1))
    return metrics

def store_log(parsed: dict, metrics: dict) -> None:
    """Persist structured log + metrics to DynamoDB."""
    item = {**parsed, **metrics}
    table.put_item(Item=item)
    print(f"[STORED] {parsed['level']} | {parsed['service']} | {parsed['timestamp']}")

def process_log_line(raw: str) -> bool:
    """Full pipeline: parse → extract → store."""
    parsed = parse_log(raw)
    if not parsed:
        print(f"[SKIP] Could not parse: {raw[:60]}")
        return False
    metrics = extract_metrics(parsed)
    store_log(parsed, metrics)
    return True

# Lambda handler (entry point when deployed to AWS Lambda)
def lambda_handler(event, context):
    """
    AWS Lambda entry point.
    Triggered by S3 or Kinesis with log records.
    """
    processed = 0
    failed    = 0
    for record in event.get("Records", []):
        # Kinesis base64 payload
        import base64
        raw = base64.b64decode(record["kinesis"]["data"]).decode("utf-8")
        if process_log_line(raw):
            processed += 1
        else:
            failed += 1
    return {
        "statusCode": 200,
        "body": json.dumps({"processed": processed, "failed": failed})
    }