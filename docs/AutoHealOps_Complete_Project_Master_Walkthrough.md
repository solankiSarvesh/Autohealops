# 🛡️ AutoHealOps: Complete End-to-End Master Project Walkthrough

**AutoHealOps** is an autonomous, explainable AI DevOps Copilot designed for Kubernetes cluster resilience, safe automated remediation, enterprise two-tier human governance, and lightweight telemetry.

---

## 1. Executive Summary & Problem Solved

### The Problem in Modern DevOps
In modern cloud-native architectures (Kubernetes, microservices), applications frequently fail due to:
- **Misconfigurations & Bad Deployments** (`CrashLoopBackOff`, `ErrImageNeverPull`, incorrect ports).
- **Silent Code Breakages** (e.g., deprecated method calls like `res.sendData` instead of `res.json`).
- **Heavy Monitoring Overhead**: Traditional telemetry stacks (Prometheus + Grafana) consume **1.5 GB to 4 GB RAM**, causing dashboard fatigue and passive alert dumping.
- **Unsafe "Blind" Automation**: Traditional auto-restarts repeatedly reboot broken containers without diagnosing *why* they failed.

### The AutoHealOps Solution
1. **Autonomous Observation**: Replaces multi-gigabyte monitoring with an **Edge Watchdog Daemon (41.8 MB RAM)** that scans Kubernetes pods every 10 seconds.
2. **AI-Powered Root-Cause Analysis**: Uses a local LLM (**Qwen 2.5 1.5B via Ollama**) paired with RAG to analyze crash logs, pod YAMLs, and repo code.
3. **Progressive 2-Stage Enterprise Governance (SOC 2 Compliant)**:
   - **Stage 1 (Developer Technical Verification)**: Developer inspects the patch on a preview branch and signs off.
   - **Stage 2 (Manager CAB Production Authorization)**: Engineering Manager authorizes production deployment. Enforces 4-Eyes Principle (the same user cannot approve both stages).
4. **Permanent Cloud Audit Trail**: All incident telemetry, cryptographic approval timestamps, and diagnosis reports are preserved in **MongoDB Atlas**.

---

## 2. Complete Technology Stack

| Layer | Technologies Used | Purpose / Function |
| :--- | :--- | :--- |
| **Frontend UI** | React 18, Vite, Axios, Lucide-React | Real-time DevOps dashboard (`http://localhost:5173`) |
| **Backend API** | FastAPI, Uvicorn, Pydantic, Python 3.12 | REST API & background WebSocket orchestration (`http://localhost:8001`) |
| **Artificial Intelligence** | Ollama (`qwen2.5:1.5b`), LangChain, Nomics Embeddings | Local generative diagnosis, code patch synthesis, interactive AI thread chat |
| **Databases** | MongoDB Atlas (Cloud Free M0) + In-cluster K8s MongoDB | Permanent storage of incident audits, users, and approval chains |
| **Orchestration & Containers** | Kubernetes, Minikube, Docker | Manages microservice containers, deployments, replica sets, and liveness probes |
| **Human-in-the-Loop Governance** | Slack Bolt SDK, Slack Socket Mode (WebSockets) | Interactive Slack cards with role-segregated buttons in `#devops-alerts` |
| **CI/CD Pipeline** | GitHub API, Jenkins Declarative Pipeline (`Jenkinsfile`) | Automated pull requests, preview branch verification, automated build validation |
| **Enterprise Telemetry** | Autonomous Watchdog Daemon + Nagios Plugin v4.x | Standard Nagios exit codes (0/1/2/3) and perfdata metrics replacing Grafana |
| **Cloud Deployment** | Render.com (Blueprint `render.yaml`), Dockerfile | Permanent 24/7 cloud hosting with automated keep-alive ping |

---

## 3. End-to-End Architecture & Incident Lifecycle Flow

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer (sarvesh)
    actor Mgr as Manager (chhavi)
    participant K8s as Minikube Cluster (demo-app)
    participant WD as Watchdog Edge Daemon
    participant AI as Local Qwen AI Engine
    participant DB as MongoDB Atlas
    participant Slack as Slack (#devops-alerts)

    K8s->>K8s: Container crashes (e.g., CrashLoopBackOff)
    WD->>K8s: Inspects namespace every 10s (pod container_statuses)
    WD->>WD: Detects failure reason and extracts error logs
    WD->>AI: Sends logs + deployment YAML to AI Diagnosis Engine
    AI-->>WD: Generates Root Cause + Exact Patch + 98% Confidence
    WD->>DB: Stores incident record with status "PENDING_DEVELOPER_REVIEW"
    WD->>Slack: Dispatches interactive Stage 1 Card via Socket Mode
    
    Note over Dev,Slack: STAGE 1: Developer Technical Review
    Dev->>Slack: Clicks "Developer: Verify Patch & Sign-Off"
    Slack->>DB: Updates status to "PENDING_MANAGER_AUTHORIZATION"
    Slack->>Slack: Re-renders message to Stage 2 (Manager CAB Sign-off)
    
    Note over Mgr,Slack: STAGE 2: Manager CAB Authorization
    Mgr->>Slack: Clicks "Manager: Authorize Production Rollout"
    Slack->>DB: Updates status to "RESOLVED" (Records 4-Eyes Signatures)
    Slack->>Slack: Re-renders message to RESOLVED (Buttons removed for idempotency)
    Slack->>K8s: Applies verified patch to Kubernetes Deployment
    K8s-->>WD: New healthy container rolls out (1/1 Running)
    WD->>WD: Next 10s sweep logs: "All pods healthy (Nagios Exit 0)"
```

---

## 4. Essential Docker & Kubernetes Commands Cheat Sheet

For your viva and understanding, here are the essential commands you should know and what each does:

### A. Docker Essentials

| Command | What It Does (Simple Terms) |
| :--- | :--- |
| `docker build -t <image-name>:<tag> .` | Reads the `Dockerfile` in the current folder and compiles it into an executable container image. |
| `docker images` | Lists all container images stored locally on your machine. |
| `docker run -d -p 8000:8000 <image>` | Runs the container in the background (`-d`), mapping host port 8000 to container port 8000. |
| `docker ps` | Shows all currently active running containers. |
| `docker ps -a` | Shows all containers, including stopped or crashed ones. |
| `docker logs -f <container-id>` | Streams live standard output and error logs from a running container. |
| `docker exec -it <container-id> sh` | Opens an interactive shell inside a running container for direct inspection. |
| `docker stop <container-id>` | Gracefully stops a running container. |
| `docker rm <container-id>` | Deletes a stopped container. |

### B. Minikube & Kubernetes Essentials

| Command | What It Does (Simple Terms) |
| :--- | :--- |
| `minikube start` | Starts a lightweight local single-node Kubernetes cluster inside a virtual machine/Docker driver. |
| `minikube status` | Verifies whether the local Kubernetes control plane and node are active. |
| `kubectl get pods -A` | Lists all pods running across all namespaces in your cluster. |
| `kubectl get pods -n default` | Lists pods in the `default` namespace (where `demo-app` and `mongodb` run). |
| `kubectl describe pod <pod-name>` | Shows detailed pod events (e.g., image pull failures, restart reasons, OOMKilled). |
| `kubectl logs <pod-name> --tail=50` | Prints the last 50 lines of logs output by the container inside that pod. |
| `kubectl apply -f <file.yaml>` | Declaratively creates or updates cluster resources defined in a YAML configuration file. |
| `kubectl delete pod <pod-name>` | Deletes a pod (Kubernetes ReplicaSet will automatically spin up a replacement). |
| `kubectl rollout restart deployment <name>` | Performs a zero-downtime rolling restart of all pods in a deployment. |
| `kubectl rollout status deployment <name>` | Monitors the progress of a rolling deployment update. |
| `kubectl get deployments` | Shows your deployments, replica counts, and availability status. |
| `kubectl get rs` | Shows ReplicaSets (which ensure the desired number of pod copies are always running). |
| `kubectl get services` | Displays networking endpoints that expose your pods internally or externally. |

---

## 5. Backend & MongoDB Deep-Dive

### A. What is Inside MongoDB Atlas?
The database is hosted on **MongoDB Atlas (Cloud M0 Free Cluster)**:
`cluster0.qjcsjtj.mongodb.net/autohealops`

It contains two primary collections:
1. **`users` Collection**:
   - Stores authentication records (`email`, `password`, `github_username`).
   - Preloaded login credentials: `test@test.com` / `123`.
2. **`incidents` Collection**:
   - Stores the permanent audit trail for every detected failure.
   - **Schema Example**:
     ```json
     {
       "id": "watchdog-demo-app-7c6644-1796063772",
       "pod_name": "demo-app-7f8f8d7d5-8bztw",
       "failure_reason": "CrashLoopBackOff",
       "status": "RESOLVED",
       "resolved": true,
       "timestamp": "2026-12-01T00:11:53Z",
       "diagnosis": {
         "failure_type": "CrashLoopBackOff",
         "root_cause": "Container exited with code 127 due to invalid command.",
         "proposed_fix": "Removed invalid fake-command override from deployment spec.",
         "confidence": 0.98
       },
       "approval_chain": {
         "developer": {
           "user": "solankiSarvesh",
           "user_id": "U0CC005MM98",
           "role": "L2 Developer / Service Owner",
           "status": "VERIFIED",
           "timestamp": "2026-11-30 23:25:00 UTC"
         },
         "manager": {
           "user": "chhavi",
           "user_id": "U0CMMQK1HJR",
           "role": "Engineering Manager / CAB",
           "status": "AUTHORIZED",
           "timestamp": "2026-11-30 23:26:30 UTC"
         }
       }
     }
     ```

### B. Local vs. Render Cloud Deployment

```mermaid
graph LR
    subgraph "Local Mode (VirtualBox VM)"
        L_API[Local FastAPI Backend :8001]
        L_UI[Local React Dashboard :5173]
        L_K8S[Minikube Cluster :192.168.49.1]
        L_AI[Local Ollama :11434]
    end

    subgraph "Permanent Cloud Mode (Render.com)"
        R_API[Render Free Web Service<br/>https://autohealops-backend.onrender.com]
        R_CRON[cron-job.org / UptimeRobot<br/>10-min keep-alive ping]
    end

    subgraph "Shared Cloud Infrastructure"
        Atlas[(MongoDB Atlas Free M0)]
        Slack[Slack Workspace #devops-alerts]
        GH[GitHub solankiSarvesh/Autohealops]
    end

    L_API --> Atlas
    L_API --> Slack
    R_API --> Atlas
    R_API --> Slack
    R_CRON -->|HTTP Ping| R_API
    GH -->|Git Push / Deploy| R_API
```

1. **Local Mode**:
   - Runs on `http://localhost:8001` via `start_all.sh`.
   - Interacts directly with local Minikube cluster and local Ollama (`qwen2.5:1.5b`).
2. **Render Cloud Mode**:
   - Uses [`render.yaml`](file:///home/vboxuser/student-support-assistant/autohealops/render.yaml) or [`backend/Dockerfile`](file:///home/vboxuser/student-support-assistant/autohealops/backend/Dockerfile).
   - Serves the public API and interactive Slack Socket Mode listener 24/7 without needing your laptop powered on.
   - Uses a free 10-minute automated ping ([cron-job.org](https://cron-job.org)) targeting `/api/slack/config` to prevent Render's free tier from sleeping.

---

## 6. Daily Project Control Commands

| Task | Command |
| :--- | :--- |
| **Start All AutoHealOps Services** | `cd /home/vboxuser/student-support-assistant/autohealops && ./start_all.sh` |
| **Check Live Telemetry (Watchdog & Nagios)** | `cd /home/vboxuser/student-support-assistant/autohealops && ./status.sh` |
| **Test Jenkins CI/CD Pipeline** | `cd /home/vboxuser/student-support-assistant/autohealops && ./jenkins.sh` |
| **Run Manual Nagios Health Check** | `backend/venv/bin/python3 backend/app/monitoring/nagios_check_autohealops.py -n default` |
| **Check Minikube Pods** | `kubectl get pods -n default` |
| **Simulate Cluster Failure** | `backend/venv/bin/python3 backend/force_error.py` |

---

## 7. Web Dashboard & Access URLs

- **React Dashboard**: [`http://localhost:5173`](http://localhost:5173) (Login: `test@test.com` / `123`)
- **Backend API & Swagger Docs**: [`http://localhost:8001/docs`](http://localhost:8001/docs)
- **Prometheus Telemetry**: [`http://localhost:9090`](http://localhost:9090)
- **Grafana Dashboard**: [`http://localhost:3000`](http://localhost:3000) (Admin: `admin` / `prom-operator`)
- **Slack Alert Channel**: `#devops-alerts`
- **GitHub Repository**: [`https://github.com/solankiSarvesh/Autohealops`](https://github.com/solankiSarvesh/Autohealops)
