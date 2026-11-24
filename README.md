# AutoHealOps 🚀
> **Autonomous AI-Powered DevOps Copilot & Closed-Loop Kubernetes Incident Remediation Platform**

[![Kubernetes](https://img.shields.io/badge/Kubernetes-v1.28-blue.svg?logo=kubernetes)](https://kubernetes.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19.0-61dafb.svg?logo=react)](https://react.dev/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas%20%2F%20K8s-47A248.svg?logo=mongodb)](https://www.mongodb.com/)
[![Slack](https://img.shields.io/badge/Slack-Socket%20Mode-4A154B.svg?logo=slack)](https://api.slack.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📌 Overview

**AutoHealOps** bridges the critical gap between passive cloud telemetry monitoring and autonomous, verified infrastructure remediation. While traditional tools (Datadog, Prometheus) only alert human operators during outages, and existing AI research tools (RCACopilot) remain strictly read-only, AutoHealOps:

1. **Detects** Kubernetes runtime container failures (`CrashLoopBackOff`, `ErrImageNeverPull`, `OOMKilled`, syntax errors) in real time.
2. **Diagnoses** the exact root cause using a **localized, 100% privacy-preserving Small Language Model** (Qwen-1.5B via Ollama) with zero external API fees or telemetry exfiltration.
3. **Enforces Governance** via an **interactive multi-tier Slack ChatOps approval chain** (ITIL/SOC 2 "Four-Eyes" principle: Developer Review ➔ Engineering Manager Sign-off).
4. **Applies GitOps Patches** automatically to the cluster and verifies health within a 60-second canary evaluation window.
5. **Rolls Back Instantly** to known-good baselines if the applied fix does not restore healthy container heartbeats.

---

## 🏗️ System Architecture

```
                      ┌─────────────────────────────────────────┐
                      │      Kubernetes Cluster (Minikube)      │
                      │  (Pods, Kubelet, Events, CoreV1 API)   │
                      └────────────────────┬────────────────────┘
                                           │ Telemetry & Failure Events
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │  Autonomous Watchdog & Pod Watcher     │
                      └────────────────────┬────────────────────┘
                                           │ Anomaly Payload
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │    Localized SLM Core (Qwen-1.5B)       │
                      │   (Root Cause Diagnosis & YAML Fix)     │
                      └────────────────────┬────────────────────┘
                                           │ Risk Evaluation
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │     Deterministic Policy Guardrails     │
                      └─────────────┬───────────────────────────┘
                                    │
           ┌────────────────────────┴────────────────────────┐
           │ Low Risk                                        │ High Risk
           ▼                                                 ▼
┌───────────────────────────┐             ┌───────────────────────────────────┐
│ Direct Auto-Fix Execution │             │ Multi-Tier Slack ChatOps Protocol │
│   (Canary Rollback Loop)  │             │   Stage 1: L2 Developer Review    │
└─────────────┬─────────────┘             │   Stage 2: Engineering Manager CAB│
              │                           └─────────────────┬─────────────────┘
              │                                             │ Authorized
              └─────────────────────┬───────────────────────┘
                                    │
                                    ▼
                      ┌─────────────────────────────────────────┐
                      │   GitOps Controller & Health Validator  │
                      │   - Applies YAML/Code Fix               │
                      │   - 60s Canary Verification             │
                      │   - Automated Rollback on Anomaly       │
                      └────────────────────┬────────────────────┘
                                           │
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │   State Store & Immutable Audit Trail   │
                      │      (MongoDB Atlas & In-Cluster)       │
                      └─────────────────────────────────────────┘
```

---

## 🌟 Key Features

* **Closed-Loop Auto-Remediation:** Does not stop at a natural language explanation; generates, verifies, and applies the exact Kubernetes YAML patch or source code fix.
* **100% Privacy-Preserving On-Premise SLM:** Runs on a quantized 4-bit local Small Language Model (Qwen-1.5B) via Ollama. No proprietary source code or infrastructure metadata ever leaves the corporate perimeter.
* **Enterprise Multi-Tier Slack ChatOps Hierarchy:**
  * **Stage 1 (Developer Review):** L2 developers verify the patch and check syntax.
  * **Stage 2 (Manager CAB Sign-off):** Engineering managers authorize production deployment.
  * **Separation of Duties (SOC 2):** Enforces that the same user cannot perform both verification and deployment authorization.
* **Autonomous Watchdog & Nagios Monitoring:** Replaces resource-heavy Prometheus and Grafana instances with a lightweight autonomous watchdog daemon that streams pod health directly into MongoDB and dispatches alerts to Slack.
* **Canary Verification & Instant Rollback:** Automatically backs up deployment manifests and executes immediate rollback if the container fails health heartbeats within 60 seconds.
* **Dual MongoDB Storage:** Synchronizes live pod telemetry and immutable audit trails across both MongoDB Atlas and an in-cluster Kubernetes MongoDB deployment.

---

## 📂 Repository Structure

```
AutoHealOps/
├── backend/                  # FastAPI backend server
│   ├── app/
│   │   ├── api/              # REST API endpoints & WebSocket handlers
│   │   ├── diagnosis/        # Local SLM inference engine (Qwen-1.5B)
│   │   ├── db/               # MongoDB Atlas & local database clients
│   │   ├── incidents/        # Incident data models & history store
│   │   ├── integrations/     # Slack Socket Mode bot & GitHub bots
│   │   ├── monitoring/       # Autonomous Watchdog & Nagios check plugins
│   │   ├── policies/         # Deterministic safety policy guardrails
│   │   ├── remediation/      # GitOps auto-fixer & rollback engine
│   │   └── validation/       # Syntax & canary health validators
│   ├── force_error.py        # Chaos fault injection script
│   └── requirements.txt      # Python dependencies
├── frontend/                 # React Dashboard (Vite + Monaco Editor + Tailwind)
├── k8s/                      # Kubernetes manifests
│   ├── mongodb.yaml          # In-cluster MongoDB PVC, Deployment & Service
│   └── nagios_autohealops.cfg# Nagios service check configuration
├── knowledge/                # Configuration templates & prompt rules
├── overleaf_paper/           # Publication-ready IEEE LaTeX research paper
│   ├── main.tex              # Complete research paper source
│   ├── references.bib        # 20 verified IEEE/ACM citations
│   └── autohealops_overleaf_project.zip # Ready-to-upload Overleaf project
├── docs/                     # Architectural documents & enterprise comparisons
├── scripts/                  # Helper utilities and deployment tools
├── start_all.sh              # Unified one-command system launcher
└── README.md                 # Project documentation
```

---

## ⚡ Quickstart Guide

### 1. Prerequisites
* **Operating System:** Linux (Ubuntu 20.04+ recommended) / macOS
* **Kubernetes:** Minikube v1.30+ installed
* **Python:** Python 3.10+
* **Node.js:** Node.js v18+ and npm

### 2. Configuration
Copy the sample configuration files:
```bash
cp backend/.env.example backend/.env
cp knowledge/mongo_config.example.json knowledge/mongo_config.json
cp knowledge/slack_config.example.json knowledge/slack_config.json
```
Edit `backend/.env` and `knowledge/slack_config.json` with your credentials:
* **MongoDB URI:** Your MongoDB Atlas connection string.
* **Slack Tokens:** Your Slack Bot Token (`xoxb-...`) and App-Level Token (`xapp-...`).

### 3. Launching the Entire System
AutoHealOps includes an all-in-one startup runner:

#### Terminal 1: Start Minikube Cluster
```bash
minikube start
```

#### Terminal 2: Start All AutoHealOps Services
```bash
./start_all.sh
```

`start_all.sh` will automatically launch:
1. **FastAPI Backend (Port 8001)** with Slack Socket Mode listener.
2. **Master Orchestrator Loop** for auto-healing.
3. **Autonomous Watchdog Daemon** for continuous cluster monitoring.
4. **React Web Dashboard (Port 5173)**.

Access the Web Dashboard at: **[http://localhost:5173](http://localhost:5173)**
* **Default Login:** `test@test.com` / `123`

---

## 🧪 Testing Self-Healing & Multi-Tier Approvals

To simulate a real-world Kubernetes incident:
```bash
cd backend
source venv/bin/activate
python force_error.py
```

1. **Web Dashboard:** Refresh `http://localhost:5173` to view the live incident, error logs, and the AI-generated YAML patch.
2. **Slack `#devops-alerts` Channel:**
   * **Stage 1 (Developer Review):** Click `[👨‍💻 Developer: Verify Patch & Sign-Off]`.
   * **Stage 2 (Manager Sign-Off):** Click `[👔 Manager: Authorize Production Rollout]`.
   * The status transitions to `RESOLVED`, the fix is applied, and an immutable cryptographic audit record is committed to MongoDB!

---

## 📄 Academic Research Paper

The complete academic paper formulated for this project is available in [`overleaf_paper/`](./overleaf_paper/):
* **Title:** *Autonomous Incident Remediation and Multi-Tier Governance for Microservices in Cloud-Native Kubernetes Clusters*
* Includes full LaTeX source (`main.tex`), 20 verified IEEE citations (`references.bib`), and the ready-to-upload zip archive.

---

## 👥 Authors & Team
* **Sarvesh Solanki** ([@solankiSarvesh](https://github.com/solankiSarvesh))
* School of Engineering & Technology, BML Munjal University
* Faculty Mentors: Prof. Naveen Singh / Prof. Kiran Khatter

---

## 📜 License
Distributed under the MIT License. See `LICENSE` for more information.
