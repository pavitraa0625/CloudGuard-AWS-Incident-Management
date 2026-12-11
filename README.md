# ☁️ CloudGuard – AWS Incident Management

### Real-Time AWS Infrastructure Monitoring, AI-Powered Anomaly Detection & Automated Incident Response

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![AWS](https://img.shields.io/badge/Cloud-AWS-orange?logo=amazonaws)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)
![React](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react)
![Machine Learning](https://img.shields.io/badge/AI%2FML-scikit--learn-F7931E?logo=scikitlearn)
![Docker](https://img.shields.io/badge/Containerization-Docker-2496ED?logo=docker)

## 📌 Project Overview

CloudGuard is a cloud observability and incident management platform designed to monitor AWS infrastructure, identify unusual system behavior, and automate incident notification and escalation.

The platform combines AWS CloudWatch monitoring, machine learning-based anomaly detection, and automated incident response workflows to provide centralized visibility into cloud infrastructure.

It uses a microservices architecture consisting of a React frontend, Python FastAPI AI microservice, AWS Lambda functions, and AWS-managed services.

The system monitors infrastructure metrics, evaluates service health, identifies potential anomalies, and sends notifications based on incident severity.

## 🎯 Project Objectives

- Monitor AWS infrastructure metrics in real time.
- Identify abnormal infrastructure behavior using machine learning.
- Calculate risk scores based on configurable metric baselines.
- Automate incident detection and notification workflows.
- Provide centralized cloud observability through a dashboard.
- Support incident tracking and operational analytics.
- Demonstrate cloud-native application architecture using AWS services.

## ✨ Key Features

### 1. Real-Time AWS Infrastructure Monitoring

- Collect CloudWatch metrics from ECS, Lambda and API Gateway.
- Monitor CPU utilization, memory usage, latency and error rates.
- Evaluate service health using configurable thresholds.
- Support NORMAL, WARNING, CRITICAL and DEGRADED simulation modes.

### 2. AI-Powered Anomaly Detection

- Uses the scikit-learn IsolationForest model for unsupervised anomaly detection.
- Analyzes infrastructure metrics against configurable baselines.
- Calculates composite risk scores.
- Identifies trends across historical metric observations.

### 3. Automated Incident Management

- Classifies incidents according to severity.
- Implements an escalation workflow.
- Sends email notifications for high-severity incidents.
- Supports SMS notifications for critical incidents.
- Uses notification cooldown mechanisms to reduce alert duplication.
- Stores incident and notification history in DynamoDB.

### 4. Cloud Observability Dashboard

- React-based monitoring interface.
- Infrastructure metric visualization using Recharts.
- Analytics and trend monitoring.
- Notification history.
- Dashboard views for operational monitoring.

### 5. Authentication and Access Management

- AWS Cognito User Pools.
- Email verification.
- JWT-based authentication.
- Protected API routes.
- AWS Amplify integration.

### 6. Automated Cloud Infrastructure

- Containerized AI microservice using Docker.
- ECS Fargate deployment.
- AWS Lambda-based backend services.
- DynamoDB storage.
- Infrastructure monitoring using CloudWatch.
- EventBridge scheduling.
- Automated deployment through `deploy.sh`.

## 🏗️ System Architecture

CloudGuard follows a cloud-native microservices architecture.

```mermaid
flowchart TD
    A[React Frontend] --> B[Amazon API Gateway]
    B --> C[AWS Cognito Authentication]
    B --> D[AWS Lambda Functions]
    D --> E[Amazon DynamoDB]
    A --> F[FastAPI AI Microservice]
    F --> G[CloudMetricsEngine]
    G --> H[Amazon CloudWatch]
    H --> I[Anomaly Detection]
    I --> J[Incident Risk Assessment]
    J --> K[Incident Notification]
    K --> L[Email Alerts]
    K --> M[SMS Alerts]
    N[Amazon EventBridge] --> D
    O[Amazon ECS Fargate] --> F
```

## 🔄 Incident Detection and Response Workflow

1. **Metric Collection:** Collect infrastructure metrics from AWS CloudWatch.
2. **Metric Processing:** Process CPU utilization, memory usage, API latency and error rates.
3. **Risk Assessment:** Calculate composite risk scores using configurable baselines.
4. **Anomaly Detection:** Apply machine learning techniques to identify unusual metric patterns.
5. **Incident Classification:** Assign severity levels based on the detected conditions.
6. **Incident Escalation:** Trigger the configured notification workflow.
7. **Alert Delivery:** Send email and SMS notifications according to incident severity.
8. **Incident Logging:** Store notification and incident records in DynamoDB.
9. **Visualization:** Present infrastructure health and operational analytics through the dashboard.

## 🛠️ Technology Stack

### Backend and AI/ML

| Technology | Purpose |
|---|---|
| Python 3.11 | Backend development |
| FastAPI | AI microservice |
| Uvicorn | ASGI server |
| scikit-learn | Anomaly detection |
| IsolationForest | Unsupervised anomaly detection |
| NumPy | Numerical computation |
| SciPy | Scientific computing |
| boto3 | AWS service integration |
| Pydantic | Data validation |

### AWS Services

| AWS Service | Purpose |
|---|---|
| Amazon CloudWatch | Infrastructure monitoring and alarms |
| AWS Lambda | Serverless backend functions |
| Amazon ECS Fargate | Containerized AI microservice |
| Amazon DynamoDB | Incident and application data storage |
| Amazon API Gateway | REST API management |
| Amazon Cognito | Authentication and authorization |
| Amazon SNS | Notification delivery |
| Amazon SES | Email delivery |
| Amazon EventBridge | Event scheduling |
| Amazon ECR | Docker image registry |
| Amazon S3 | Frontend hosting |

### Frontend and DevOps

| Technology | Purpose |
|---|---|
| React 18 | Frontend development |
| JavaScript | Application functionality |
| Tailwind CSS | UI styling |
| Recharts | Data visualization |
| Zustand | State management |
| AWS Amplify | Authentication integration |
| Docker | Containerization |
| Docker Compose | Local development |
| AWS CLI | AWS deployment |

## 📁 Project Structure

```text
CloudGuard-AWS-Incident-Management/
│
├── ai-microservice/
│   ├── main.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── routes/
│   └── utils/
│
├── backend/
│   ├── lambda/
│   │   ├── auth/
│   │   ├── reminders/
│   │   ├── notifications/
│   │   ├── wellness/
│   │   └── analytics/
│   └── layers/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── store/
│   └── package.json
│
├── infrastructure/
│   ├── cloudwatch/
│   ├── dynamodb/
│   ├── ecs/
│   ├── eventbridge/
│   └── iam/
│
├── docker/
│   └── docker-compose.yml
│
├── .env.example
├── .gitignore
├── deploy.sh
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer
- Docker 24 or newer
- Docker Compose
- Git
- AWS CLI v2 (for AWS deployment)

### 1. Clone the Repository

```bash
git clone https://github.com/pavitraa0625/CloudGuard-AWS-Incident-Management.git
```

### 2. Navigate to the Project

```bash
cd CloudGuard-AWS-Incident-Management
```

### 3. Configure Environment Variables

Create a local environment file:

```bash
cp .env.example .env
```

Update the required configuration values in `.env`.

Never commit private credentials, access keys, authentication tokens or other secrets.

### 4. Run Using Docker Compose

```bash
cd docker
docker compose up --build
```

The documented local environment includes:

| Service | Port |
|---|---|
| AI Microservice | 8000 |
| React Frontend | 3000 |
| DynamoDB Local | 8001 |
| DynamoDB Admin | 8002 |

### 5. Verify the AI Microservice

```bash
curl http://localhost:8000/health
```

To access simulated infrastructure metrics:

```bash
curl http://localhost:8000/api/mock/metrics
```

Open the frontend at:

`http://localhost:3000`

## ☁️ AWS Deployment

The project includes an automated deployment script.

Before deployment:

1. Configure AWS CLI credentials.
2. Select the required AWS region.
3. Review the environment configuration.
4. Verify IAM permissions and estimated AWS costs.

Configure AWS CLI:

```bash
aws configure
```

Return to the project root and execute:

```bash
bash deploy.sh
```

The documented deployment workflow includes:

1. DynamoDB table creation.
2. Cognito User Pool configuration.
3. SNS and SES setup.
4. IAM role creation.
5. Docker image build and ECR upload.
6. ECS Fargate deployment.
7. Lambda function deployment.
8. React frontend build and S3 hosting.
9. CloudWatch dashboard and alarm configuration.

Some API Gateway and authentication integration steps require additional post-deployment configuration, as documented in the original project.

## 🤖 Machine Learning Component

CloudGuard uses scikit-learn's IsolationForest algorithm for unsupervised anomaly detection.

The CloudMetricsEngine processes infrastructure metrics and evaluates deviations from configured baselines.

### Supported Simulation Modes

| Mode | Description |
|---|---|
| NORMAL | Normal infrastructure behavior |
| WARNING | Elevated metric conditions |
| CRITICAL | Critical incident simulation |
| DEGRADED | Partial infrastructure degradation |

Simulation modes allow incident workflows to be explored without relying entirely on live AWS infrastructure metrics.

## 🚨 Incident Escalation

The project documents a severity-based notification workflow:

| Severity | Response |
|---|---|
| LOW / MEDIUM | Incident logging |
| HIGH | Email notification |
| CRITICAL | Email and SMS notification |

A per-incident cooldown mechanism helps reduce duplicate alerts.

## 📡 API Reference

### AI Microservice

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service information |
| GET | `/health` | Health check |
| POST | `/api/analyze-wellness` | Wellness and stress analysis |
| POST | `/api/optimize-time` | Reminder scheduling optimization |
| POST | `/api/insights` | Machine learning trend analysis |
| GET | `/api/mock/metrics` | Simulated infrastructure metrics |
| GET | `/api/mock/incidents` | Simulated incident history |

## 🔐 Security Considerations

- Store sensitive credentials in environment variables or an appropriate secrets manager.
- Never publish AWS access keys or private tokens.
- Follow least-privilege IAM practices.
- Protect API endpoints using authentication and authorization.
- Review infrastructure permissions before deployment.
- Use simulation mode for local demonstrations.

## 🔮 Future Enhancements

- Terraform-based Infrastructure as Code.
- Slack and PagerDuty integrations.
- Advanced time-series anomaly detection.
- Multi-region monitoring.
- GitHub Actions CI/CD.
- OpenTelemetry distributed tracing.
- AWS cost anomaly detection.
- Automated incident remediation.

## 👩‍💻 Project Attribution

This repository is a fork of the collaborative CloudGuard project originally published by:

**Original repository:** [manognabulle/CloudGuard-AWS-Incident-Management](https://github.com/manognabulle/CloudGuard-AWS-Incident-Management)

**Original repository author:** Manogna Bulle.

**Fork maintained by:** Pavitra Kumari.

This is a collaborative project. The original repository and its contributors should receive appropriate attribution. The fork preserves the original project history.

---

**CloudGuard – Bringing Intelligence and Automation to AWS Infrastructure Monitoring and Incident Management.**
