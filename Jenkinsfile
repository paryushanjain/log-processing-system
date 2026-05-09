pipeline {
    agent any

    environment {
        AWS_REGION      = 'us-east-1'
        ECR_REPO        = 'log-processing-system'
        LAMBDA_FUNCTION = 'log-processor'
        IMAGE_TAG       = "${env.BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Run Tests') {
            steps {
                sh 'pytest tests/ -v --tb=short'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t $ECR_REPO:$IMAGE_TAG .'
            }
        }

        stage('Push to ECR') {
            steps {
                withAWS(region: "$AWS_REGION", credentials: 'aws-credentials') {
                    sh '''
                        aws ecr get-login-password | docker login --username AWS \
                            --password-stdin $(aws sts get-caller-identity --query Account --output text).dkr.ecr.$AWS_REGION.amazonaws.com
                        docker push $ECR_REPO:$IMAGE_TAG
                    '''
                }
            }
        }

        stage('Deploy Lambda') {
            steps {
                withAWS(region: "$AWS_REGION", credentials: 'aws-credentials') {
                    sh '''
                        zip -r lambda_package.zip processor/ -x "*.pyc"
                        aws lambda update-function-code \
                            --function-name $LAMBDA_FUNCTION \
                            --zip-file fileb://lambda_package.zip
                    '''
                }
            }
        }
    }

    post {
        success { echo 'Pipeline completed successfully.' }
        failure { echo 'Pipeline failed. Check logs above.' }
    }
}