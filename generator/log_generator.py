"""
Log Generator — simulates real application log streams.
Run locally or deploy as a cron Lambda to feed the processor.
"""
import random
import time
from datetime import datetime

SERVICES  = ["auth-service", "payment-service", "order-service", "inventory-service"]
LEVELS    = ["INFO", "INFO", "INFO", "WARN", "ERROR", "DEBUG"]  # weighted toward INFO
MESSAGES  = [
    "Request handled successfully status=200 latency={lat}ms",
    "Database query completed latency={lat}ms",
    "Cache miss, falling back to DB latency={lat}ms",
    "Payment gateway timeout status=504 latency={lat}ms",
    "User authentication failed status=401 latency={lat}ms",
    "Internal server error status=500 latency={lat}ms",
    "Health check passed latency={lat}ms",
    "Rate limit exceeded status=429 latency={lat}ms",
]

def generate_log_line() -> str:
    ts      = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    level   = random.choice(LEVELS)
    service = random.choice(SERVICES)
    msg     = random.choice(MESSAGES).format(lat=random.randint(5, 2000))
    return f"{ts} {level} {service} {msg}"

def stream_logs(count: int = 100, delay: float = 0.1):
    """Generate `count` log lines with optional delay between each."""
    for i in range(count):
        line = generate_log_line()
        print(line)
        yield line
        time.sleep(delay)

if __name__ == "__main__":
    print("=== Log Generator Started ===")
    for line in stream_logs(count=50, delay=0.05):
        pass  # In real use, push to Kinesis or write to file
    print("=== Done ===")