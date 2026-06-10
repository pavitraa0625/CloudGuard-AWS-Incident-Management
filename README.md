<div align="center">

<img src="https://img.shields.io/badge/AWS-232F3E?style=for-the-badge&logo=amazon-aws&logoColor=white" />
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" />
<img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
<img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
<img src="https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white" />

<br /><br />

# ☁️ CloudGuard
### Real-Time AWS Infrastructure Monitoring and Automated Incident Management

<p align="center">
  <strong>An enterprise-grade, AI-powered observability platform built on AWS — combining real-time CloudWatch telemetry, ML-driven anomaly detection, multi-channel incident escalation, and a production-ready microservices architecture.</strong>
</p>

<br />

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-teal.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg)](https://reactjs.org)
[![AWS Region](https://img.shields.io/badge/AWS-ap--south--1-orange.svg)](https://aws.amazon.com)
[![Deployment](https://img.shields.io/badge/Deployment-ECS%20Fargate-green.svg)](https://aws.amazon.com/fargate/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Live Demo](#-live-demo)
- [Architecture](#-architecture)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Local Development](#local-development-with-docker)
  - [AWS Deployment](#aws-deployment)
- [AWS Infrastructure](#-aws-infrastructure)
- [AI / ML Engine](#-ai--ml-engine)
- [Incident Management](#-incident-management)
- [API Reference](#-api-reference)
- [Monitoring & Observability](#-monitoring--observability)
- [Environment Variables](#-environment-variables)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [Author](#-author)

---

## 🔍 Overview

**CloudGuard** is a production-grade, full-stack AWS infrastructure monitoring platform that bridges the gap between raw CloudWatch telemetry and actionable incident response. It goes beyond simple dashboards — ingesting live metrics from ECS, API Gateway, and Lambda, running them through a scikit-learn anomaly detection engine, and automatically dispatching multi-channel alerts (email + SMS) when thresholds are breached.

Built entirely on AWS serverless and container primitives — Lambda, ECS Fargate, DynamoDB, SNS, SES, Cognito, EventBridge — the platform is designed to operate at scale with zero infrastructure babysitting.

### Why CloudGuard?

| Problem | CloudGuard Solution |
|---|---|
| CloudWatch alarms are reactive, not predictive | ML engine scores risk *before* thresholds breach |
| Alert fatigue from noisy monitoring tools | 30-second cooldown per incident type + severity tiers |
| Scattered infra observability across AWS services | Unified dashboard: ECS, Lambda, API Gateway, DynamoDB |
| Manual on-call escalation workflows | Automated EmailJS + Twilio SMS dispatch pipeline |
| No productivity or wellness context for on-call engineers | Integrated wellness & productivity scoring via AI microservice |

---

## 🚀 Live Demo

> _Deploy your own instance in under 10 minutes using the one-command deployment script below._

```bash
git clone https://github.com/manognabulle/CloudGuard-Real-Time-AWS-Infrastructure-Monitoring-and-Automated-Incident-Management
cd CloudGuard.../smartnotify
bash deploy.sh
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CloudGuard — System Architecture                      │
│                                                                               │
│  ┌──────────────┐   HTTPS    ┌──────────────────┐   REST    ┌─────────────┐ │
│  │   React SPA  │ ─────────▶ │  API Gateway     │ ────────▶ │  Lambda     │ │
│  │  (S3 + CDN)  │            │  (Cognito Auth)  │           │  Functions  │ │
│  └──────────────┘            └──────────────────┘           └──────┬──────┘ │
│                                                                     │        │
│  ┌──────────────┐   :8000    ┌──────────────────┐          ┌──────▼──────┐  │
│  │  React SPA   │ ─────────▶ │  AI Microservice │          │  DynamoDB   │  │
│  │  (AI calls)  │            │  ECS Fargate     │          │  (5 Tables) │  │
│  └──────────────┘            │  FastAPI + ML    │          └─────────────┘  │
│                              └────────┬─────────┘                           │
│                                       │ boto3                                │
│                              ┌────────▼─────────┐   Alarms  ┌────────────┐  │
│                              │  CloudWatch      │ ────────▶ │  SNS Topic │  │
│                              │  Metrics Engine  │           └─────┬──────┘  │
│                              └──────────────────┘                 │         │
│                                                            ┌───────▼──────┐  │
│                              ┌──────────────────┐          │  Incident    │  │
│                              │  EventBridge     │ ────────▶│  Notifier    │  │
│                              │  (Cron Rules)    │          │  Email + SMS │  │
│                              └──────────────────┘          └─────────────┘  │
│                                                                               │
│  Auth: AWS Cognito User Pools    Storage: DynamoDB (PAY_PER_REQUEST)         │
│  Registry: ECR (scan-on-push)    Secrets: Environment / AWS Secrets Manager  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Ingestion** — CloudWatch metrics are polled every 5 minutes (ECS CPU/Memory, API Gateway Latency/5XX, Lambda Invocations/Errors)
2. **Scoring** — The `CloudMetricsEngine` calculates a composite risk score using configurable baselines and simulation modes
3. **Anomaly Detection** — scikit-learn models flag deviations from rolling baselines
4. **Escalation** — `IncidentNotifier` dispatches EmailJS alerts (HIGH) and Twilio SMS (CRITICAL) with a 30-second per-incident cooldown
5. **Logging** — All incidents and notifications are persisted to DynamoDB with a 30-day TTL

---

## ✨ Key Features

### 🔴 Real-Time Infrastructure Monitoring
- Live CloudWatch metric ingestion: ECS CPU/Memory, API Gateway p99 Latency, Lambda error rates
- Configurable simulation modes: `NORMAL`, `WARNING`, `CRITICAL`, `DEGRADED` for testing without live AWS costs
- Per-service health scoring with risk level classification (Low / Medium / High / Critical)

### 🤖 AI-Powered Anomaly Detection
- scikit-learn `IsolationForest` model for unsupervised anomaly flagging
- `CloudMetricsEngine` with configurable baseline thresholds per metric
- ML-driven productivity scoring and wellness analysis via dedicated `/api/insights` endpoint
- Trend detection (improving / stable / declining) over rolling 3-session windows

### 🚨 Automated Incident Management
- `IncidentNotifier` class with full escalation ladder: INFO → HIGH → CRITICAL
- EmailJS REST API integration for HTML-templated email alerts with live telemetry variables
- Twilio SMS integration for CRITICAL-severity incidents
- Per-incident-type cooldown (30 seconds) to prevent alert storms
- Full notification history stored in DynamoDB with automatic 30-day TTL expiry

### 🔐 Enterprise Authentication
- AWS Cognito User Pools with email verification
- SRP and password-based auth flows
- JWT token validation on all protected API routes
- AWS Amplify frontend SDK integration

### 📊 Full-Stack Observability Dashboard
- React 18 SPA with Recharts for metric visualization
- Real-time analytics: productivity trends, stress levels, notification history
- Role-based page routing (Dashboard / Reminders / Analytics / Wellness / Profile)
- Dark-mode UI with Tailwind CSS

### ⚙️ Production-Grade Infrastructure
- ECS Fargate task definition with health checks and graceful shutdown (`stopTimeout: 30s`)
- ECR image scanning on every push
- CloudWatch Alarms: Lambda error rate, API p99 latency, ECS CPU
- One-script (`deploy.sh`) full infrastructure provisioning across 9 steps
- Docker Compose local dev environment with DynamoDB Local + Admin UI

---

## 🛠️ Technology Stack

### Backend & AI
| Layer | Technology |
|---|---|
| AI Microservice | Python 3.11, FastAPI 0.111, Uvicorn |
| ML / Analytics | scikit-learn 1.5, NumPy 1.26, SciPy 1.13 |
| AWS SDK | boto3 1.34 |
| Data Validation | Pydantic v2 |
| HTTP Client | httpx 0.27 |

### AWS Services
| Service | Purpose |
|---|---|
| **ECS Fargate** | Containerized AI microservice (512 CPU / 1024 MB) |
| **Lambda** (×5) | Auth, Reminders, Notifications, Wellness, Analytics |
| **API Gateway** | REST API with Cognito authorizer |
| **DynamoDB** | 5 tables, PAY_PER_REQUEST, GSI-optimized |
| **Cognito** | User pool, JWT auth, email verification |
| **CloudWatch** | Metrics, alarms, custom dashboard, log groups |
| **EventBridge** | Cron-based reminder scheduling rules |
| **SNS** | SMS dispatch (transactional tier) |
| **SES** | Templated HTML email delivery |
| **ECR** | Container registry with vulnerability scanning |
| **S3** | Static frontend hosting |

### Frontend
| Library | Version | Purpose |
|---|---|---|
| React | 18.3 | UI framework |
| React Router | 6.23 | Client-side routing |
| AWS Amplify | 6.3 | Cognito auth integration |
| Recharts | 2.12 | Metric visualization |
| Zustand | 4.5 | Global state management |
| Tailwind CSS | 3.4 | Utility-first styling |
| lucide-react | 0.383 | Icon system |

---

## 📁 Project Structure

```
cloudguard/
├── ai-microservice/                  # FastAPI AI service (ECS Fargate)
│   ├── main.py                       # App factory, CORS, router registration
│   ├── Dockerfile                    # Production container image
│   ├── requirements.txt              # Pinned Python dependencies
│   ├── routes/
│   │   ├── health.py                 # GET /health — liveness probe
│   │   ├── insights.py               # POST /api/insights — ML trend analysis
│   │   ├── wellness.py               # POST /api/analyze-wellness
│   │   ├── optimize.py               # POST /api/optimize-time
│   │   └── mock.py                   # GET /api/mock/* — demo data endpoints
│   └── utils/
│       ├── metrics_engine.py         # CloudMetricsEngine — CloudWatch + simulation
│       ├── notifier.py               # IncidentNotifier — email + SMS escalation
│       └── ml_models.py              # scikit-learn model wrappers
│
├── backend/
│   ├── lambda/
│   │   ├── auth/handler.py           # Cognito PostConfirmation trigger
│   │   ├── reminders/handler.py      # CRUD + EventBridge scheduling
│   │   ├── notifications/handler.py  # SES email + SNS SMS dispatch
│   │   ├── wellness/handler.py       # Daily wellness data ingestion
│   │   └── analytics/handler.py     # Weekly aggregation & scoring
│   └── layers/
│       └── common/python/utils.py    # Shared: DynamoDB helpers, CORS, metrics
│
├── frontend/                         # React 18 SPA
│   ├── src/
│   │   ├── App.jsx                   # Router + auth guard
│   │   ├── store/index.js            # Zustand global state
│   │   ├── services/
│   │   │   ├── api.js                # Amplify + Axios API client
│   │   │   └── emailService.js       # EmailJS direct integration
│   │   ├── pages/
│   │   │   ├── DashboardPage.jsx     # Live infrastructure metrics
│   │   │   ├── AnalyticsPage.jsx     # Productivity & trend charts
│   │   │   ├── WellnessPage.jsx      # Stress / wellness tracking
│   │   │   ├── RemindersPage.jsx     # Reminder management UI
│   │   │   └── ProfilePage.jsx       # User preferences
│   │   └── components/
│   │       └── dashboard/Layout.jsx  # Shell: sidebar + topbar
│   └── package.json
│
├── infrastructure/
│   ├── cloudwatch/monitoring.py      # Dashboard + alarm provisioning script
│   ├── dynamodb/schemas.txt          # All 5 table schemas with GSI definitions
│   ├── ecs/task-definition.json      # Fargate task (512 CPU / 1024 MB)
│   ├── eventbridge/rules.txt         # Cron rule definitions
│   └── iam/policies.json             # Least-privilege IAM policies
│
├── docker/
│   └── docker-compose.yml            # Local dev: AI service + Frontend + DynamoDB Local
│
├── deploy.sh                         # 9-step full AWS deployment script
├── .env.example                      # All required environment variables
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

| Tool | Version | Purpose |
|---|---|---|
| Node.js | ≥ 18.x | Frontend build |
| Python | ≥ 3.11 | AI microservice |
| Docker | ≥ 24.x | Local dev |
| AWS CLI | ≥ 2.x | Deployment |
| Git | any | Source control |

Ensure your AWS CLI is configured with appropriate credentials:
```bash
aws configure
# AWS Access Key ID: <your-key>
# AWS Secret Access Key: <your-secret>
# Default region: ap-south-1
```

---

### Local Development with Docker

The fastest path to a running local environment — no AWS credentials required for basic development.

**1. Clone the repository**
```bash
git clone https://github.com/manognabulle/CloudGuard-Real-Time-AWS-Infrastructure-Monitoring-and-Automated-Incident-Management.git
cd CloudGuard.../smartnotify
```

**2. Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your Cognito credentials for full auth support
# Leave AWS keys blank to run in mock/simulation mode
```

**3. Start all services**
```bash
cd docker
docker compose up --build
```

This starts four containers:

| Container | Port | Description |
|---|---|---|
| `smartnotify-ai-service` | `8000` | FastAPI AI microservice |
| `smartnotify-frontend` | `3000` | React development server |
| `smartnotify-dynamodb` | `8001` | DynamoDB Local (in-memory) |
| `smartnotify-db-admin` | `8002` | DynamoDB Admin UI |

**4. Verify services**
```bash
curl http://localhost:8000/health
# {"status": "healthy", "service": "SmartNotify AI Microservice"}

curl http://localhost:8000/api/mock/metrics
# Returns simulated CloudWatch telemetry
```

**5. Open the dashboard**

Navigate to [http://localhost:3000](http://localhost:3000) — the frontend will connect to the local AI service automatically.

---

### AWS Deployment

A fully automated 9-step deployment script provisions all infrastructure from scratch.

```bash
cd smartnotify
bash deploy.sh
```

The script executes the following steps in order:

| Step | Action |
|---|---|
| 1 | Create DynamoDB tables (5 tables with GSI) |
| 2 | Provision Cognito User Pool + App Client |
| 3 | Create SNS topic + verify SES sender identity |
| 4 | Create IAM roles (Lambda execution + ECS task) |
| 5 | Build Docker image → push to ECR (scan-on-push enabled) |
| 6 | Register ECS task definition → deploy Fargate service |
| 7 | Package + deploy 5 Lambda functions |
| 8 | Build React app → sync to S3 static hosting |
| 9 | Provision CloudWatch dashboard + 3 alarms |

**Post-deployment checklist:**
- [ ] Create API Gateway and route to Lambda functions
- [ ] Attach Cognito authorizer to API Gateway
- [ ] Set Cognito PostConfirmation trigger → `smartnotify-auth` Lambda
- [ ] Confirm SES email verification
- [ ] Update `REACT_APP_API_URL` in S3 frontend with final API Gateway URL

---

## ☁️ AWS Infrastructure

### DynamoDB Schema

| Table | Partition Key | Sort Key | GSI | TTL |
|---|---|---|---|---|
| `smartnotify-users` | `userId` | — | `email-index` | — |
| `smartnotify-reminders` | `userId` | `reminderId` | `userId-scheduledTime-index` | — |
| `smartnotify-wellness` | `userId` | `date` (YYYY-MM-DD) | — | — |
| `smartnotify-analytics` | `userId` | `weekStart` | — | — |
| `smartnotify-notifications` | `notificationId` | — | `userId-index` | 30 days |

All tables use **PAY_PER_REQUEST** billing — no capacity planning required.

### ECS Fargate Task

```json
{
  "cpu": "512",
  "memory": "1024",
  "networkMode": "awsvpc",
  "healthCheck": {
    "command": "HTTP GET /health",
    "interval": 30,
    "timeout": 10,
    "retries": 3
  }
}
```

### CloudWatch Alarms

| Alarm | Metric | Threshold |
|---|---|---|
| `SmartNotify-Lambda-HighErrors` | Lambda `Errors` (Sum, 5m) | > 5 |
| `SmartNotify-API-HighLatency` | API Gateway `Latency` (p99, 5m) | > 2000 ms |
| `SmartNotify-ECS-HighCPU` | ECS `CPUUtilization` (Avg, 5m) | > 80% |

---

## 🤖 AI / ML Engine

The `CloudMetricsEngine` (in `ai-microservice/utils/metrics_engine.py`) is the brain of the platform.

### Metric Baselines

| Metric | Baseline | Warning Threshold |
|---|---|---|
| API Latency | 210 ms | > 200 ms |
| Throughput | 4,500 req/s | — |
| CPU Utilization | 42% | > 30% |
| Memory Utilization | 62% | > 60% |
| Error Rate | 1.2% | > 1% |

### Simulation Modes

When CloudWatch credentials are unavailable (local dev, CI/CD), the engine generates statistically realistic metric traces:

```python
engine = CloudMetricsEngine()
engine.set_simulation_mode("CRITICAL")   # Triggers full incident pipeline
engine.set_simulation_mode("WARNING")    # Elevated metrics, no escalation
engine.set_simulation_mode("NORMAL")     # Baseline, no alerts
engine.set_simulation_mode("DEGRADED")  # Partial degradation scenario
```

### Insights Engine

The `/api/insights` endpoint performs:
- Rolling 3-session productivity trend classification (improving / stable / declining)
- Best and worst day identification from historical data
- Adaptive `nextBestTime` recommendation based on average productivity score
- Personalized action items with threshold-based triggers

---

## 🚨 Incident Management

### Escalation Ladder

```
Severity: LOW / MEDIUM  → Logged only (no external notification)
Severity: HIGH          → EmailJS alert dispatched (30s cooldown)
Severity: CRITICAL      → EmailJS + Twilio SMS (immediate, no cooldown bypass)
```

### Email Alert Template

HTML email alerts include live telemetry variables injected at dispatch time:

| Variable | Description |
|---|---|
| `severity` | Incident priority level |
| `incident` | Incident title / type |
| `cpu` | ECS CPU utilization at time of alert |
| `memory` | ECS memory utilization |
| `risk` | Composite risk score |
| `recommendation` | AI-generated remediation hint |
| `timestamp` | ISO 8601 UTC timestamp |

### Notification Architecture

```python
notifier = IncidentNotifier()
notifier.dispatch_incident(
    incident={"priority": "CRITICAL", "title": "ECS CPU > 80%", "reminderId": "cpu-spike"},
    telemetry={"cpu_utilization": "87%", "risk": "HIGH", "recommendation": "Scale ECS service"}
)
# → Sends EmailJS alert
# → Sends Twilio SMS (CRITICAL only)
# → Logs to DynamoDB notifications table
# → Updates in-memory notification history (last 5)
```

---

## 📡 API Reference

### AI Microservice (`:8000`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Service info + available endpoints |
| `GET` | `/health` | Liveness probe |
| `POST` | `/api/analyze-wellness` | Wellness score + stress analysis |
| `POST` | `/api/optimize-time` | AI-optimized reminder scheduling |
| `POST` | `/api/insights` | ML trend analysis + action items |
| `GET` | `/api/mock/metrics` | Simulated CloudWatch telemetry |
| `GET` | `/api/mock/incidents` | Simulated incident history |

### Lambda Functions (via API Gateway)

| Function | Trigger | Responsibilities |
|---|---|---|
| `smartnotify-auth` | Cognito PostConfirmation | Create user record in DynamoDB |
| `smartnotify-reminders` | API Gateway + EventBridge | CRUD reminders, schedule rules |
| `smartnotify-notifications` | EventBridge + API Gateway | SES email + SNS SMS dispatch |
| `smartnotify-wellness` | API Gateway | Daily wellness data ingestion |
| `smartnotify-analytics` | API Gateway + EventBridge | Weekly scoring aggregation |

---

## 📈 Monitoring & Observability

### CloudWatch Dashboard Panels

1. **Lambda Invocations** — All 4 functions, 5-minute Sum
2. **Lambda Errors** — Reminders + Notifications, alert-linked
3. **Custom: Notifications Sent** — Email / SMS / Total, hourly Sum
4. **Custom: Productivity & Stress** — Hourly average scores
5. **ECS CPU & Memory** — 1-minute Average
6. **API Gateway Latency** — p99, 5-minute window

### Custom CloudWatch Namespace

All business metrics are emitted to `SmartNotifyAI` namespace:

```python
# Emitted automatically by Lambda functions
put_metric("EmailsSent", 1)
put_metric("SMSSent", 1)
put_metric("NotificationsSent", 1)
put_metric("ProductivityScore", score)
put_metric("StressLevel", level)
```

---

## 🔧 Environment Variables

Copy `.env.example` to `.env` and populate:

```bash
# ── Frontend ─────────────────────────────────────────────────
REACT_APP_API_URL=https://<api-id>.execute-api.ap-south-1.amazonaws.com/prod
REACT_APP_USER_POOL_ID=ap-south-1_XXXXXXXXX
REACT_APP_USER_POOL_CLIENT_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxx
REACT_APP_AWS_REGION=ap-south-1
REACT_APP_AI_SERVICE_URL=http://<ecs-alb-dns>:8000

# ── Lambda Functions ──────────────────────────────────────────
AWS_REGION=ap-south-1
REMINDERS_TABLE=smartnotify-reminders
SNS_TOPIC_ARN=arn:aws:sns:ap-south-1:<account>:SmartNotifyNotifications
SES_FROM_EMAIL=noreply@smartnotify.ai
AI_SERVICE_URL=http://<ecs-alb-dns>:8000

# ── AI Microservice (ECS) ─────────────────────────────────────
ENVIRONMENT=production
DYNAMODB_TABLE_WELLNESS=smartnotify-wellness
LOG_LEVEL=INFO

# ── Incident Notifier (optional) ──────────────────────────────
TWILIO_ACCOUNT_SID=<sid>
TWILIO_AUTH_TOKEN=<token>
TWILIO_FROM_NUMBER=+1xxxxxxxxxx
ALERT_EMAIL=oncall@yourcompany.com
ALERT_PHONE=+91xxxxxxxxxx
```

---

## 🗺️ Roadmap

- [ ] **Terraform IaC** — Replace `deploy.sh` with fully declarative Terraform modules
- [ ] **Slack / PagerDuty integration** — Additional escalation channels
- [ ] **Anomaly detection v2** — Replace baseline thresholds with LSTM time-series model
- [ ] **Multi-region support** — Cross-region metric aggregation
- [ ] **GitHub Actions CI/CD** — Automated test → build → deploy pipeline
- [ ] **OpenTelemetry tracing** — End-to-end distributed tracing across Lambda + ECS
- [ ] **Cost anomaly detection** — AWS Cost Explorer API integration
- [ ] **Runbook automation** — Auto-remediation scripts triggered by CRITICAL alarms

---

## 🤝 Contributing

Contributions are welcome! Please read the guidelines below before opening a PR.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit with conventional commits: `git commit -m "feat: add Slack escalation channel"`
4. Push and open a Pull Request against `main`

For bug reports and feature requests, please open a [GitHub Issue](../../issues).

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

## 👩‍💻 Author

**Manogna Bulle**

[![GitHub](https://img.shields.io/badge/GitHub-manognabulle-181717?style=flat&logo=github)](https://github.com/manognabulle)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://linkedin.com/in/manognabulle)

---

<div align="center">

**⭐ If CloudGuard helped you, consider starring the repository!**

<sub>Built with ❤️ on AWS · FastAPI · React · scikit-learn</sub>

</div>

