# FogRail 🚆
### Probabilistic Railway Connection Intelligence — Powered by AWS

FogRail is an event-driven, serverless railway connection intelligence system that estimates whether passengers can make their connecting train, evaluates disruption scenarios, recommends feasible backup trains, and sends alerts when connection risk becomes critical.

## 🎥 Demo Video

**[Watch the FogRail Demo — YouTube](https://youtu.be/X290ShpMiAs)**


## 🌐 Live Application

**[Open FogRail Dashboard](https://fograil.amplify.app/)**

## 1. Problem Statement

Railway passengers often have to change trains at intermediate stations. Delays, weather conditions, transfer requirements, and passenger mobility constraints can make these connections uncertain.

A passenger may have a confirmed onward train but still be at risk of missing it because the incoming train is delayed.

Traditional journey information does not necessarily explain the probability of successfully making a connection or provide an immediate alternative when the connection becomes risky.

FogRail addresses this problem by estimating connection reliability, simulating possible disruption outcomes, and identifying alternative train options.

## 2. Our Solution

FogRail uses Monte Carlo simulation to estimate the probability of successfully making a railway connection.

The system:

- Evaluates the probability of making a connecting train.
- Simulates possible delay and weather-related disruption scenarios.
- Classifies connections as SAFE, AT_RISK, or CRITICAL.
- Recommends feasible backup trains when a connection is disrupted.
- Monitors stored journey risk states through scheduled serverless execution.
- Sends email alerts through Amazon SNS when a monitored connection becomes AT_RISK or CRITICAL.

The application uses a synthetic railway dataset for its demonstration. It is not connected to live Indian Railways operational data.

## 3. Live Demonstration Scenario

FogRail demonstrates a connecting journey through Kanpur Central (CNB).

### Baseline journey

| Parameter | Value |
|---|---|
| Incoming train | FR101 |
| Scheduled arrival | 10:00 AM |
| Connecting train | FR202 |
| Scheduled departure | 10:45 AM |
| Transfer station | CNB |
| Initial delay | 5 minutes |
| Delay uncertainty | 10 minutes |
| Fog index | 0.7 |
| Simulation count | 2,000 |

**Observed result:**

- Connection probability: 78.5%
- Risk classification: SAFE

### Disruption scenario

The simulator introduces a more severe disruption:

| Parameter | Value |
|---|---:|
| Train delay | 70 minutes |
| Fog index | 0.7 |
| Simulation count | 2,000 |
| Successful simulations | 0 |

**Observed result:**

- Connection probability: 0%
- Risk classification: CRITICAL

FogRail then evaluates the available backup train options and identifies FR203 as a feasible alternative, with a 30-minute calculated buffer under the backup recommendation logic.

## 4. Application Screenshots

The following screenshots demonstrate the deployed application's main functionality.

### 4.1 Baseline connection assessment

![FogRail dashboard showing a SAFE connection](docs/images/01-dashboard-safe.png)

### 4.2 Disruption simulation and critical risk detection

![FogRail disruption simulator showing CRITICAL risk](docs/images/02-disruption-critical.png)

### 4.3 Backup train recommendation

![FogRail backup train recommendation](docs/images/03-backup-recommendation.png)

### 4.4 AWS deployment

![FogRail AWS CloudFormation deployment](docs/images/04-aws-deployment.png)

### 4.5 Email notification

![FogRail critical risk email notification](docs/images/05-sns-notification.png)

## 5. System Architecture

```mermaid
flowchart TD
    U[Passenger] --> F[Next.js Dashboard]
    F --> A[Amazon API Gateway]
    A --> L[AWS Lambda - API Handler]

    L --> R[Monte Carlo Risk Engine]
    L --> B[Backup Train Recommender]
    L <--> D[(Amazon DynamoDB)]

    E[Amazon EventBridge<br/>5-minute schedule] --> M[Monitoring Lambda]
    M --> D
    M --> S[Amazon SNS]
    S --> N[Email Notification]
```

### Architecture overview

1. The passenger interacts with the Next.js frontend hosted through AWS Amplify.
2. API Gateway exposes the backend HTTP endpoints.
3. The API Lambda processes journey requests and invokes the risk engine and backup recommender.
4. Journey and monitoring information is stored in DynamoDB.
5. EventBridge periodically triggers the monitoring Lambda.
6. The monitoring Lambda checks stored journey risk states.
7. Amazon SNS delivers email notifications for monitored AT_RISK and CRITICAL states.

## 6. Monte Carlo Risk Engine

The central component of FogRail is its probabilistic connection risk engine.

Instead of relying only on a single predicted delay, the engine simulates multiple possible delay outcomes to estimate connection reliability.

### 6.1 Delay modelling

The expected delay is calculated as:

\[
\mu = d + 15f
\]

Where:

- \(d\) = current train delay in minutes
- \(f\) = fog index
- \(\mu\) = mean simulated delay

Effective uncertainty is calculated as:

\[
\sigma_{\text{eff}} =
\sigma \left(1+\frac{s}{60}\right)
\]

Where:

- \(\sigma\) = delay uncertainty
- \(s\) = telemetry staleness in minutes

Each simulation samples a possible delay from a Gaussian distribution, with negative sampled delays clipped to zero.

### 6.2 Transfer time

Passenger mobility affects the required transfer time.

\[
T_{\text{transfer}} =
T_{\text{base}}\times M + T_{\text{platform}}
\]

Where:

- \(T_{\text{base}}\) = base transfer time
- \(M\) = passenger mobility factor
- \(T_{\text{platform}}\) = platform change penalty

The implemented mobility factors are:

| Passenger category | Mobility factor |
|---|---:|
| Standard | 1.0 |
| Heavy luggage | 1.4 |
| Assisted mobility | 1.8 |

The platform change penalty is currently fixed at 5 minutes.

### 6.3 Connection probability

For each simulation, the engine checks whether the passenger can complete the transfer before the onward train departs.

\[
P(\text{success}) =
\frac{\text{Successful simulations}}
{\text{Total simulations}}
\]

The risk classification is based on the resulting probability:

| Probability | Risk status |
|---|---|
| ≥ 0.70 | SAFE |
| ≥ 0.35 and < 0.70 | AT_RISK |
| < 0.35 | CRITICAL |

The default configuration runs 2,000 simulations with a deterministic random seed for reproducible demonstrations.

## 7. Backup Train Recommendation

When a connection becomes disrupted, FogRail evaluates alternative train options from its synthetic railway dataset.

The recommender checks whether an alternative train provides sufficient time after the estimated incoming delay and transfer requirements.

The demonstration identifies FR203 as a feasible backup option with a 30-minute calculated buffer in the critical scenario.

The backup recommendation currently uses deterministic delay and transfer calculations. It is separate from the Monte Carlo probability calculation.

## 8. Event-Driven Monitoring and Notifications

FogRail uses AWS serverless services to monitor stored journey risk states.

- Amazon EventBridge triggers the monitoring Lambda every five minutes.
- The monitoring Lambda reads the latest stored journey telemetry and risk state from DynamoDB.
- SAFE states are recorded without an alert.
- AT_RISK and CRITICAL states are eligible for notification.
- Amazon SNS sends email alerts to the configured subscriber.

The deployed demonstration successfully generated a CRITICAL notification email.

The monitoring implementation uses conditional state tracking to reduce duplicate notifications. Notification delivery is at-least-once rather than guaranteed exactly-once.

### SNS Email Subscription Requirement

FogRail uses Amazon SNS email subscriptions to deliver connection-risk notifications.

Email delivery requires the recipient to confirm their SNS subscription using the confirmation link sent by AWS.

- Only confirmed email subscriptions receive SNS notifications.
- Unconfirmed or pending subscriptions cannot receive the alerts.
- The notification recipient must be subscribed to the configured FogRail SNS topic.

This confirmation mechanism ensures that email recipients explicitly opt in to receiving notifications.

## 9. AWS Services Used

| AWS service | Purpose |
|---|---|
| AWS Lambda | Serverless API and monitoring execution |
| Amazon API Gateway | HTTP API exposure |
| Amazon DynamoDB | Journey and telemetry persistence |
| Amazon EventBridge | Scheduled monitoring trigger |
| Amazon SNS | Email notifications |
| AWS CloudFormation / SAM | Infrastructure deployment |
| AWS Amplify | Frontend hosting |

### Why serverless?

The serverless architecture allows FogRail to run without maintaining dedicated application servers.

It also supports independently triggered API operations and scheduled monitoring, while DynamoDB provides persistent state for journey information.

## 10. Technology Stack

**Backend**
- Python 3.12
- AWS Lambda
- Python standard library (`math`, `random`)

**Frontend**
- Next.js
- React
- TypeScript
- Tailwind CSS

**Cloud and deployment**
- Amazon API Gateway
- AWS Lambda
- Amazon DynamoDB
- Amazon EventBridge
- Amazon SNS
- AWS SAM
- AWS Amplify

The backend risk simulation uses Python's standard library and does not depend on NumPy or Docker.

## 11. Repository Structure

```text
fograil/
│
├── backend/
│   ├── src/
│   │   ├── app.py
│   │   ├── risk_engine.py
│   │   ├── agent_recommender.py
│   │   └── stations_seed.json
│   │
│   └── tests/
│
├── frontend/
│   └── src/
│       └── components/
│
├── docs/
│   └── images/
│       ├── 01-dashboard-safe.png
│       ├── 02-disruption-critical.png
│       ├── 03-backup-recommendation.png
│       ├── 04-aws-deployment.png
│       └── 05-sns-notification.png
│
├── template.yaml
└── README.md
```

## 12. Running Locally

### Prerequisites

- Python 3.12
- Node.js 20 or later
- npm
- AWS SAM CLI for deployment

### Backend

From the project root:

```powershell
cd backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements-dev.txt

python -m pytest -q
```

### Frontend

Open another terminal:

```powershell
cd frontend

npm install
```

Configure the backend API URL in `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=YOUR_API_GATEWAY_ENDPOINT
```

Then run:

```powershell
npm run dev
```

Open the local application at:

```text
http://localhost:3000
```

## 13. AWS Deployment

The infrastructure is defined using AWS SAM.

From the backend project root, build and deploy using:

```powershell
sam build

sam deploy --resolve-s3 `
  --stack-name fograil `
  --region ap-southeast-2 `
  --capabilities CAPABILITY_IAM `
  --parameter-overrides AlertEmail=YOUR_CONFIRMED_EMAIL
```

The deployed API endpoint and frontend environment configuration should be set to the corresponding values from your AWS deployment.

## 14. Testing and Verification

The project includes backend tests for the risk engine, recommender, and application functionality.

The final backend test run completed successfully with **51 passing tests**.

Deployment and demonstration checks included:

- Creating a journey through the deployed dashboard.
- Calculating a baseline connection probability.
- Simulating a severe disruption.
- Generating a CRITICAL risk classification.
- Identifying a feasible backup train.
- Verifying an actual SNS email notification.

## 15. Current Limitations and Future Improvements

FogRail is a working prototype built around synthetic railway data. The following improvements would be required for production use:

- Integration with live railway schedules and train running status.
- More advanced weather and disruption data.
- Improved modelling of overnight journeys and complex transfers.
- Expiration and lifecycle management for telemetry records.
- API authentication, access controls, and request throttling.
- Stronger notification delivery and retry handling.
- More comprehensive modelling of platform changes and passenger-specific transfer requirements.

These improvements would help move FogRail from a demonstration prototype toward a production-ready railway connection intelligence platform.

## 16. Project Information

**Project:** FogRail  
**Hackathon:** AWS Winter Hacks 2026  
**Architecture:** Event-driven serverless application  
**Cloud provider:** Amazon Web Services  
**AWS Region:** Asia Pacific (Sydney) — `ap-southeast-2`  
**Development:** Solo project

---

*FogRail — Making railway connections more predictable through probabilistic intelligence.*
