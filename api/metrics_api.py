"""
Metrics REST API — Flask app to query stored logs from DynamoDB.
Endpoints:
  GET /metrics              → summary counts by level
  GET /metrics/<service>    → logs for a specific service
  GET /health               → health check
"""
from flask import Flask, jsonify, request
import boto3
from boto3.dynamodb.conditions import Attr
from datetime import datetime, timedelta

app      = Flask(__name__)
dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
table    = dynamodb.Table("log_metrics")

def scan_logs(filter_expr=None) -> list:
    kwargs = {}
    if filter_expr is not None:
        kwargs["FilterExpression"] = filter_expr
    resp = table.scan(**kwargs)
    return resp.get("Items", [])

@app.route("/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})

@app.route("/metrics")
def metrics_summary():
    """Return count of logs grouped by level."""
    items   = scan_logs()
    summary = {"INFO": 0, "WARN": 0, "ERROR": 0, "DEBUG": 0, "total": len(items)}
    for item in items:
        lvl = item.get("level", "UNKNOWN")
        if lvl in summary:
            summary[lvl] += 1
    # avg latency
    latencies = [int(i["latency_ms"]) for i in items if "latency_ms" in i]
    summary["avg_latency_ms"] = (
        round(sum(latencies) / len(latencies), 2) if latencies else 0
    )
    return jsonify(summary)

@app.route("/metrics/<service>")
def metrics_by_service(service: str):
    """Return recent logs for a given service."""
    items = scan_logs(filter_expr=Attr("service").eq(service))
    # sort by timestamp descending, return latest 50
    items.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return jsonify({"service": service, "count": len(items), "logs": items[:50]})

@app.route("/metrics/errors")
def error_logs():
    """Return all ERROR level logs."""
    items = scan_logs(filter_expr=Attr("level").eq("ERROR"))
    items.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return jsonify({"error_count": len(items), "logs": items[:100]})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)