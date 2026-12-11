# CloudGuard – AI-Powered Wellness and Productivity Management Platform

CloudGuard is an AI-powered, AWS-integrated platform designed to support wellness monitoring, productivity analysis, intelligent reminder optimization, and automated notifications.

Originally developed under the name **SmartNotify**, the project has been rebranded as CloudGuard. Some internal service names, environment variables, and AWS resource identifiers retain the original SmartNotify naming.

The platform combines a Python-based AI microservice with AWS-backed services to analyze productivity patterns, identify potential overload, generate insights, and support smarter task and reminder management.

## Key Features

- **Wellness Analysis:** Analyzes productivity and wellness-related metrics to identify potential overload and stress patterns.
- **Productivity Scoring:** Uses machine learning models to estimate productivity scores.
- **Overload Detection:** Applies machine learning classification to identify possible workload overload.
- **Reminder Optimization:** Helps optimize reminder schedules based on priorities and category-based timing patterns.
- **AI-Generated Insights:** Analyzes historical productivity and wellness information to provide insights.
- **AWS Integration:** Includes AWS-related infrastructure and CloudWatch metric retrieval capabilities.
- **Notification Management:** Supports notification workflows through backend services.
- **Authentication:** Includes backend authentication functionality using AWS Cognito.
- **Monitoring:** Includes CloudWatch monitoring and dashboard configuration.

## System Architecture

```mermaid
flowchart TD
    A[User Interface] --> B[Backend Services]
    B --> C[AWS Lambda Functions]
    B --> D[AI Microservice - FastAPI]

    C --> E[AWS Services]
    E --> F[Authentication]
    E --> G[Notifications]
    E --> H[Data Storage]

    D --> I[Data Processing]
    I --> J[Machine Learning Models]
    J --> K[Productivity Analysis]
    J --> L[Overload Detection]
    J --> M[Reminder Optimization]

    K --> N[Insights and Results]
    L --> N
    M --> N
```

*The diagram represents the major application components and their intended interactions.*

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| AI Microservice | FastAPI, Uvicorn |
| Machine Learning | Scikit-learn, NumPy, SciPy |
| Backend | AWS Lambda, Python |
| Cloud Platform | Amazon Web Services |
| Cloud Monitoring | Amazon CloudWatch |
| Authentication | Amazon Cognito |
| Notifications | Amazon SNS, Amazon SES |
| Containerization | Docker |
| Infrastructure | AWS infrastructure configuration |

## Machine Learning Components

The AI microservice includes machine learning functionality for productivity and wellness analysis.

### Models

- **Gradient Boosting Regressor:** Used for productivity and stress-related score prediction.
- **Random Forest Classifier:** Used for workload overload classification.

### Analysis Capabilities

- Productivity score estimation
- Stress-level analysis
- Workload overload detection
- Focus-hour and break-related metrics
- Productivity trend analysis

The current implementation includes model training using generated sample data. Model performance should be evaluated using representative real-world datasets before production use.

## Project Structure

```text
CloudGuard-AWS-Incident-Management/
│
├── ai-microservice/
│   ├── main.py
│   ├── routes/
│   │   ├── wellness.py
│   │   ├── optimize.py
│   │   ├── insights.py
│   │   ├── mock.py
│   │   └── health.py
│   └── utils/
│       ├── metrics_engine.py
│       ├── ml_models.py
│       └── notifier.py
│
├── backend/
│   └── lambda/
│       ├── analytics/
│       ├── auth/
│       ├── notifications/
│       ├── reminders/
│       └── wellness/
│
├── docker/
├── frontend/
├── infrastructure/
├── .env.example
├── .gitignore
├── deploy.sh
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/pavitraa0625/CloudGuard-AWS-Incident-Management.git
cd CloudGuard-AWS-Incident-Management
```

### 2. Configure Environment Variables

Create your local environment configuration using the provided example:

```bash
cp .env.example .env
```

Update the required configuration values according to your AWS account and local environment.

**Important:** Never commit your actual `.env` file, AWS credentials, access keys, or other secrets to GitHub.

### 3. Set Up the AI Microservice

```bash
cd ai-microservice
python -m venv venv
```

Activate the virtual environment.

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 4. Run the AI Microservice

```bash
uvicorn main:app --reload
```

The FastAPI service runs locally using Uvicorn. Check the health endpoint:

```text
http://127.0.0.1:8000/health
```

The service also exposes API functionality for wellness analysis, reminder optimization, and insights.

### 5. AWS Configuration

AWS-dependent functionality requires appropriate AWS credentials, permissions, and resource configuration.

Review the infrastructure configuration and `.env.example` before deploying backend services.

The `deploy.sh` script and infrastructure directory contain deployment-related resources. Review and configure them for your AWS environment before execution.

## API Functionality

The AI microservice provides the following main API routes:

| Endpoint | Purpose |
|---|---|
| `/health` | Health check |
| `/api/analyze-wellness` | Wellness and productivity analysis |
| `/api/optimize-time` | Reminder and schedule optimization |
| `/api/insights` | Productivity and wellness insights |

Refer to the route implementation for the supported request formats and response structures.

## Future Enhancements

- Improve model performance using real-world, representative datasets.
- Introduce more robust anomaly detection and evaluation.
- Expand cloud monitoring and incident classification capabilities.
- Improve notification reliability with retry and failure-handling mechanisms.
- Strengthen API security, authentication, and access control.
- Add comprehensive automated testing and monitoring.
- Improve dashboard visualizations and reporting.

## Security Considerations

- Store credentials in environment variables or a secure secrets manager.
- Apply least-privilege IAM permissions.
- Avoid exposing sensitive AWS configuration.
- Validate API inputs and handle errors safely.
- Use appropriate authentication and authorization for protected endpoints.

## Project Information

**Project Name:** CloudGuard – AI-Powered Wellness and Productivity Management Platform

**Original Project Name:** SmartNotify

**Repository:** [CloudGuard on GitHub](https://github.com/pavitraa0625/CloudGuard-AWS-Incident-Management)

---

*CloudGuard is an academic/software development project. Its machine learning predictions and monitoring capabilities should be validated in the intended deployment environment before production use.*
