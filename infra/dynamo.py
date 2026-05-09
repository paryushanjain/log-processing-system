
"""
infra/dynamodb_setup.py
=======================
Run once to create the DynamoDB table.
Usage: python infra/dynamodb_setup.py
"""
import boto3

def create_table():
    dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
    try:
        table = dynamodb.create_table(
            TableName="log_metrics",
            KeySchema=[
                {"AttributeName": "log_id",    "KeyType": "HASH"},   # partition key
                {"AttributeName": "timestamp", "KeyType": "RANGE"},  # sort key
            ],
            AttributeDefinitions=[
                {"AttributeName": "log_id",    "AttributeType": "S"},
                {"AttributeName": "timestamp", "AttributeType": "S"},
            ],
            BillingMode="PAY_PER_REQUEST",  # on-demand, no capacity planning needed
            Tags=[{"Key": "project", "Value": "log-processing-system"}],
        )
        table.wait_until_exists()
        print(f"✅ Table created: {table.table_name}")
    except dynamodb.meta.client.exceptions.ResourceInUseException:
        print("ℹ️  Table already exists — skipping creation.")

if __name__ == "__main__":
    create_table()