import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from processor.log_processor import parse_log, extract_metrics

def test_parse_valid_info_log():
    raw = "2024-01-15T10:30:00 INFO auth-service User login successful status=200 latency=45ms"
    result = parse_log(raw)
    assert result is not None
    assert result["level"]   == "INFO"
    assert result["service"] == "auth-service"

def test_parse_valid_error_log():
    raw = "2024-01-15T10:31:00 ERROR payment-service Payment failed status=500 latency=1200ms"
    result = parse_log(raw)
    assert result is not None
    assert result["level"] == "ERROR"

def test_parse_invalid_log_returns_none():
    assert parse_log("this is not a valid log line") is None
    assert parse_log("") is None

def test_parse_assigns_unique_log_id():
    raw = "2024-01-15T10:30:00 INFO svc-a Message one"
    r1  = parse_log(raw)
    r2  = parse_log(raw)
    assert r1["log_id"] != r2["log_id"]

def test_extract_latency():
    parsed = {"message": "Request done latency=142ms"}
    m = extract_metrics(parsed)
    assert m["latency_ms"] == 142

def test_extract_http_status():
    parsed = {"message": "Error occurred status=500"}
    m = extract_metrics(parsed)
    assert m["http_status"] == 500

def test_extract_both_metrics():
    parsed = {"message": "Gateway timeout status=504 latency=3000ms"}
    m = extract_metrics(parsed)
    assert m["latency_ms"]  == 3000
    assert m["http_status"] == 504

def test_extract_no_metrics():
    parsed = {"message": "Simple log with no metrics"}
    m = extract_metrics(parsed)
    assert m == {}