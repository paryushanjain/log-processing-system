Cloud-Native Log Processing & Monitoring System
A production-grade log ingestion, processing, and monitoring system built with Python, AWS Lambda, DynamoDB, Docker, and Jenkins CI/CD.

Architecture
App Logs → Kinesis Stream → Lambda (Processor) → DynamoDB → REST API
Features
Real-time log ingestion via AWS Kinesis + Lambda
Structured storage in DynamoDB with metrics extraction
REST API to query logs and metrics by service/level
Dockerized for consistent environments
Full CI/CD pipeline via Jenkins (build → test → deploy)
Project Structure
log-processing-system/
├── processor/
│   └── log_processor.py
├── generator/
│   └── log_generator.py
├── api/
│   └── metrics_api.py
├── infra/
│   └── dynamodb_setup.py
├── tests/
│   └── test_processor.py
├── Dockerfile
├── Jenkinsfile
├── requirements.txt
└── README.md
Setup & Run Locally
bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/log-processing-system.git
cd log-processing-system

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure AWS credentials
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1

# 4. Create DynamoDB table
python infra/dynamodb_setup.py

# 5. Generate sample logs
python generator/log_generator.py

# 6. Run the API
python api/metrics_api.py
API Endpoints
Method	Endpoint	Description
GET	/health	Health check
GET	/metrics	Summary by log level
GET	/metrics/<service>	Logs for specific service
GET	/metrics/errors	All ERROR logs
Running Tests
bash
pytest tests/ -v
Tech Stack
Python 3.11 — core processing logic
AWS Lambda — serverless compute
AWS DynamoDB — NoSQL storage
AWS Kinesis — real-time log streaming
Docker — containerization
Jenkins — CI/CD pipeline
Flask — REST API
License
MIT

