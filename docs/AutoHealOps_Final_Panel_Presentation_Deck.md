# AutoHealOps: Complete Project Defense Presentation Document

This document provides the **complete slide-by-slide presentation content** for your project defense in front of the evaluation panel. It contains all **16 slides**, including a dedicated slide with the **Complete End-to-End System Workflow Diagram** (featuring ASCII block-flow, Mermaid flowchart code, and visual layout guides), accompanied by slide bullets and verbatim speaker notes.

---

## 📋 Slide Deck Table of Contents

* **Slide 1:** Title, Team & Project Identity
* **Slide 2:** The Problem Statement: The 3 AM On-Call Crisis in Cloud Computing
* **Slide 3:** Literature Grounding & Academic Gaps (EuroSys '24, ISSTA '24, ICSE '24)
* **Slide 4:** Enterprise Gap Analysis: AutoHealOps vs. TCS ignio™ & Wipro HOLMES™
* **Slide 5:** Core Research Questions (RQ1 & RQ2)
* **Slide 6:** Proposed Solution: Closed-Loop Autonomous Self-Healing
* **Slide 7:** **⭐ Complete End-to-End Workflow Diagram & Execution Pipeline**
* **Slide 8:** System Architecture & Infrastructure Topology
* **Slide 9:** Safety Guardrails: Deterministic Risk Scoring & Local SLM (Qwen-1.5B)
* **Slide 10:** Real-Life Enterprise Governance: Multi-Tier Slack ChatOps Hierarchy (SOC 2 / ITIL)
* **Slide 11:** Lightweight Monitoring: Autonomous Watchdog & Enterprise Nagios Plugin
* **Slide 12:** Experimental Setup: Chaos Fault Injection Testbed (120 Trials across 6 Classes)
* **Slide 13:** Empirical Results: 88.4% MTTR Reduction & 96.7% Remediation Accuracy
* **Slide 14:** Ablation Study: Proving the Necessity of Every Architectural Tier
* **Slide 15:** Engineering Boundaries, Limitations & Future Roadmap (eBPF, Federation)
* **Slide 16:** Conclusion, Academic Deliverables & Open Source Repository
* **Bonus Section:** Panel Defense Viva Cheat-Sheet (Top 5 Tough Questions & Model Answers)

---

## 📽️ SLIDE 1: Title & Project Identity

### Slide Header
* **Title:** AutoHealOps: Autonomous Incident Remediation and Multi-Tier Governance for Microservices in Cloud-Native Kubernetes Clusters
* **Subtitle:** Final B.Tech Capstone Project Defense

### Visual Layout
* Dark-mode technical theme.
* Left side: Project Title, Badges (`Kubernetes v1.28`, `FastAPI`, `React 19`, `MongoDB Atlas`, `Slack Socket Mode`, `Ollama Qwen-1.5B`).
* Right side: High-level icon flow (`Telemetry` ➔ `Local SLM Triage` ➔ `Slack 4-Eyes Approval` ➔ `GitOps Rollback Engine`).
* Bottom bar: Student Name(s), Roll Numbers, Faculty Mentors (Prof. Naveen Singh / Prof. Kiran Khatter), Department of Computer Science & Engineering, School of Engineering & Technology, BML Munjal University.

### Slide Bullet Points
* **Project Name:** AutoHealOps
* **Domain:** Cloud-Native Computing, Site Reliability Engineering (SRE), Autonomous AIOps
* **Core Contribution:** Closed-loop self-healing combining localized on-premise generative AI with ITIL/SOC 2-compliant multi-tier ChatOps governance.
* **Public Git Repository:** [github.com/solankiSarvesh/Autohealops](https://github.com/solankiSarvesh/Autohealops)

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Respected panel members, good morning. Today, I am proud to present **AutoHealOps**—an autonomous incident remediation and multi-tier governance platform for cloud-native Kubernetes clusters. In this project, we address the critical transition in DevOps from passive monitoring dashboards to active, closed-loop autonomous self-healing, while strictly preserving enterprise safety and data privacy."*

---

## 📽️ SLIDE 2: The Problem — The 3 AM On-Call Crisis in Cloud Computing

### Slide Header
* **Title:** The Problem Statement
* **Subtitle:** Why Modern Observability Fails to Prevent Extended Outages

### Visual Layout (3 Horizontal Problem Cards)
* **Card 1: Telemetry Overload** (Icons of Grafana alerts, log files, metrics).
* **Card 2: The Human Latency Bottleneck** (Clock ticking, SRE woken up at 3 AM).
* **Card 3: Cost of Downtime** (Financial loss callout: Gartner \$5,600/minute).

### Slide Bullet Points
* **The Reality of Microservices:** Ephemeral pods, distributed service meshes, and dynamic scaling generate gigabytes of telemetry noise per hour.
* **Passive Observability Trap:** Modern APM tools (Prometheus, Datadog) **only alert**; they cannot reason about semantics or repair infrastructure code.
* **The High MTTR Cost:**
  * **Mean Time to Recovery (MTTR)** is dominated (>75%) by human triage, root-cause deduction, and manual patch authoring.
  * Human engineers under duress make syntactic and configuration mistakes, risking secondary cascade outages.
* **The Core Need:** An intelligent system that diagnoses container faults, authors exact GitOps patches, and executes safe canary rollouts autonomously.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Panel members, if we examine today's enterprise IT infrastructure, companies spend millions on Prometheus and Datadog. Yet when a container crashes at 3 AM due to an image pull error or a memory limit breach, what happens? A pager buzzes, an engineer wakes up groggy, spends 30 minutes reading logs, writes a patch, and waits for approvals. Gartner estimates enterprise downtime costs over \$5,600 per minute. The industry does not need another passive dashboard—it needs an autonomous self-healing engine."*

---

## 📽️ SLIDE 3: Literature Grounding & Academic Gaps

### Slide Header
* **Title:** Academic Literature Review
* **Subtitle:** Grounding AutoHealOps in Top-Tier IEEE/ACM 2024 Research

### Visual Layout (3-Column Comparative Cards)
* Column 1: EuroSys '24 (*RCACopilot* - Microsoft Research / UIUC).
* Column 2: ISSTA '24 (*ChatRepair* - UIUC).
* Column 3: ICSE '24 / IEEE TSC '24 (*Xpert* & *OpsEval*).

### Slide Bullet Points
* **1. RCACopilot (EuroSys 2024 - Microsoft Azure):**
  * *Achievement:* Used LLMs for telemetry root cause analysis with 76.6% accuracy.
  * *Unsolved Gap:* **Strictly read-only.** The authors explicitly left automated patch generation and cluster remediation as future work.
* **2. ChatRepair (ISSTA 2024 - UIUC):**
  * *Achievement:* Proved conversational LLMs drastically improve automated program repair.
  * *Unsolved Gap:* Tested **only on static Java benchmarks** (Defects4J); completely disconnected from live cloud runtimes or Kubernetes reconciliation loops.
* **3. OpsEval (2024 - Fudan Univ) & Data Privacy:**
  * Proved unconstrained cloud LLMs suffer from destructive hallucinations in DevOps.
  * Commercial cloud LLMs (OpenAI API) risk exposing proprietary enterprise code and telemetry outside the company perimeter.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Sir, we did not create this problem in a vacuum; our research directly addresses the stated future work of premier 2024 publications from Microsoft Research and UIUC. Microsoft's EuroSys 2024 paper showed that AI is great at root-cause analysis, but admitted their system is completely read-only. Meanwhile, ISSTA 2024's ChatRepair proved conversational bug fixing works, but only on static offline files. AutoHealOps bridges this exact academic gap by bringing generative AI directly into live Kubernetes runtime orchestration."*

---

## 📽️ SLIDE 4: Enterprise Gap Analysis: AutoHealOps vs. TCS ignio™ & Wipro HOLMES™

### Slide Header
* **Title:** Industry Benchmark & Market Differentiation
* **Subtitle:** How AutoHealOps Surpasses Mid-to-Large Tier IT Managed Services

### Visual Layout: Feature Comparison Matrix Table

| Feature Dimension | Traditional Managed IT (TCS ignio / Wipro HOLMES) | Cloud Monitoring (Datadog / Dynatrace) | **AutoHealOps (Our System)** |
| :--- | :---: | :---: | :---: |
| **Remediation Method** | Rigid, static bash/ansible runbooks | Alert triggers only | **Autonomous AST & YAML patch synthesis** |
| **Model Hosting** | Cloud or rules-only | Proprietary SaaS | **100% On-Premise SLM (Qwen-1.5B)** |
| **Data Sovereignty** | Data sent to vendor clouds | External telemetry egress | **Zero Egress (Zero API fees)** |
| **Approval Protocol** | ServiceNow tickets (hours delay) | Email / Slack webhooks (1-way) | **Real-Time 2-Stage Slack 4-Eyes ChatOps** |
| **Safety Validation** | Manual verification | None | **Automated 60s canary health rollback** |

### Slide Bullet Points
* **Legacy IT Limitation:** Platforms like TCS ignio™ or Wipro HOLMES™ rely on canned scripts (reboot VM, clear `/tmp`). When an unprecedented runtime fault occurs, they fail.
* **AutoHealOps Innovation:** Generative AI diagnoses novel code/YAML regressions dynamically.
* **Governance Agility:** Eliminates bureaucratic 3-hour ServiceNow ticketing delays by implementing interactive mobile-friendly Slack Socket Mode cards.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"When we compare our work to enterprise platforms like TCS ignio or Wipro HOLMES, those tools are built on static, predefined runbooks. If an error deviates from their regex scripts, they simply open a ServiceNow ticket, which sits in queues for hours. AutoHealOps generates novel, zero-shot code and YAML repairs, preserves total data privacy using on-premise SLMs, and cuts approval time to under 40 seconds via mobile Slack cards."*

---

## 📽️ SLIDE 5: Core Research Questions

### Slide Header
* **Title:** Research Questions & Objectives
* **Subtitle:** Guiding the Empirical Investigation

### Visual Layout: Two Prominent High-Contrast Callout Cards
* Left Card: **RQ1 (Technical Remediation & Recovery Velocity)**
* Right Card: **RQ2 (Enterprise Governance & Compliance)**

### Slide Bullet Points
* **Research Question 1 (RQ1 - Technical Remediation):**
  > *"Can a localized, privacy-preserving Small Language Model (SLM), grounded in deterministic Kubernetes telemetry, autonomously synthesize verified infrastructure and source code patches to reduce Mean Time to Recovery (MTTR) compared to manual SRE and rule-based baselines?"*
* **Research Question 2 (RQ2 - Operational Governance):**
  > *"Can a multi-tier, role-based ChatOps approval hierarchy enforce strict SOC 2 and ITIL separation-of-duties governance without introducing operational latency bottlenecks into the autonomous remediation pipeline?"*
* **Core Objective:** Prove that autonomous recovery and stringent enterprise compliance can coexist without compromising safety or developer control.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Our research was driven by these two specific questions: First, can an on-premise Small Language Model actually generate syntactically correct Kubernetes patches faster than human engineers without hallucinating? And second, can we introduce enterprise-grade change-management governance—specifically SOC 2 separation of duties—without re-introducing the hours of delay typical of corporate approval boards?"*

---

## 📽️ SLIDE 6: Proposed Solution: Closed-Loop Autonomous Self-Healing

### Slide Header
* **Title:** The AutoHealOps Solution
* **Subtitle:** An End-to-End Cybernetic Self-Healing Architecture

### Visual Layout: 5-Stage Horizontal Process Bar
1. `Telemetry Ingest` ➔ 2. `SLM Diagnosis` ➔ 3. `Policy Guardrail` ➔ 4. `Multi-Tier Slack Approval` ➔ 5. `GitOps Canary Rollback`

### Slide Bullet Points
* **Continuous Ingestion:** Inspects live container statuses (`CrashLoopBackOff`, `ErrImageNeverPull`, `OOMKilled`) via Kubernetes CoreV1 API.
* **Privacy-Preserving Diagnosis:** Local Qwen-1.5B (4-bit quantized GGUF) infers root cause in sub-second inference time.
* **Dual-Tier Policy Engine:** Classifies risk mathematically:
  * **Low-Risk (`AUTO_FIX`):** Automated idempotent rollback and safe memory bumps.
  * **High-Risk (`HUMAN_APPROVAL`):** Mandates dual-signature human sign-off.
* **Canary Verification:** Injects patch, evaluates container health for 60 seconds, and executes immediate rollback if errors persist.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Here is the complete AutoHealOps workflow. When a pod fails, our autonomous watchdog captures logs and exit codes. Our localized SLM diagnoses the root cause and generates a candidate YAML diff. Our policy engine evaluates the risk: if it's high risk, it routes it to our Slack multi-tier approval chain. Once approved, GitOps applies the patch, tests it for 60 seconds, and if anything goes wrong, it automatically rolls back. It is a completely closed loop."*

---

## 📽️ SLIDE 7: ⭐ Complete End-to-End Workflow Diagram

### Slide Header
* **Title:** Complete End-to-End System Workflow
* **Subtitle:** The Lifecycle of an Incident from Detection to Verified Recovery

### Visual Layout: Full-Slide System Flowchart
*(Display the complete flowchart diagram below or embed `AutoHealOps_Workflow.png`)*

```
┌────────────────────────────────────────────────────────────────────────┐
│                      1. KUBERNETES RUNTIME CLUSTER                     │
│   Microservice Pod Crashes (CrashLoopBackOff / ErrImage / OOMKilled)  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Live Telemetry Polling (10s)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                   2. TELEMETRY INGESTION & WATCHDOG                    │
│   Autonomous Watchdog extracts logs (150 lines) & Exit Codes           │
│   Syncs real-time state to MongoDB (k8s_cluster_state)                 │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Anomaly Payload
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│               3. ON-PREMISE AI CORE (Qwen-1.5B via Ollama)             │
│   Zero Egress Sub-Second Inference -> Root Cause & Candidate Patch     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│            4. DETERMINISTIC POLICY GUARDRAILS (Risk Score Rs)          │
│   AST Syntax Inspection + Forbidden Action Blacklist (rm -rf, DROP)    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                  ┌─────────────────┴─────────────────┐
     [Low Risk: Rs < 0.35]              [High Risk: Rs >= 0.35]
                  │                                   │
                  ▼                                   ▼
┌───────────────────────────────────┐ ┌──────────────────────────────────┐
│      5a. DIRECT AUTO-FIX          │ │   5b. MULTI-TIER SLACK CHATOPS   │
│   Idempotent rollbacks &          │ │   Stage 1: Developer Review      │
│   safe memory limit adjustments   │ │   Stage 2: Manager Sign-off      │
│                                   │ │   Anti-Self-Approval Enforcement │
└─────────────────┬─────────────────┘ └─────────────────┬────────────────┘
                  │                                     │ Authorized
                  └─────────────────┬───────────────────┘
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│              6. GITOPS EXECUTION & CANARY ROLLBACK ENGINE              │
│   - Creates backup manifest & applies patch via kubectl apply          │
│   - 60-Second Canary Health Check: Phase=Running, Restarts=0, HTTP=200 │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
                  ┌─────────────────┴─────────────────┐
       [Health Check Passes: V=1]            [Health Check Fails: V=0]
                  │                                   │
                  ▼                                   ▼
┌───────────────────────────────────┐ ┌──────────────────────────────────┐
│         REMEDIATION SUCCESS       │ │         INSTANT ROLLBACK         │
│ - Mark Resolved in MongoDB Atlas  │ │ - Restore pre-incident backup    │
│ - Strip action buttons in Slack   │ │ - Revert cluster state           │
│ - Store cryptographic audit trail │ │ - Page on-call engineering team  │
└───────────────────────────────────┘ └──────────────────────────────────┘
```

#### Slide Bullet Points:
* **Step 1-2 (Detection):** Watchdog detects pod failure and extracts exit codes (`OOM 137`) and logs in under 12 seconds.
* **Step 3-4 (Diagnosis & Guardrails):** Localized SLM infers root cause; deterministic policy engine computes Risk Score $\mathcal{R}_s$.
* **Step 5 (Branching):** Low-risk fixes proceed automatically; high-risk changes mandate 2-stage Slack approval.
* **Step 6-7 (Verification):** Patch applied via GitOps; 60s canary health evaluation triggers either verified resolution or instant rollback.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Panel members, this slide illustrates the complete, self-healing cybernetic loop of AutoHealOps. When an incident occurs in Kubernetes, our autonomous watchdog catches it in under 12 seconds and captures the last 150 lines of logs. The telemetry is fed to our local Qwen-1.5B model, which diagnoses the root cause and generates the exact YAML patch. Our policy engine computes the risk: low-risk actions like simple rollbacks are executed automatically, while high-risk changes trigger our two-stage Slack approval chain. Once approved, the patch is applied, evaluated for 60 seconds against live HTTP health checks, and if healthy, logged to MongoDB. If the fix fails, the system executes an automated rollback within seconds."*

---

## 📽️ SLIDE 8: System Architecture & Infrastructure Topology

### Slide Header
* **Title:** System Architecture
* **Subtitle:** Component Integration & Infrastructure Topology

### Visual Layout: Full-Screen Architectural Box Diagram
* Top: Minikube Kubernetes cluster running application microservices.
* Middle: FastAPI Backend orchestrator, Local Ollama SLM engine, Deterministic Safety Policy Engine.
* Bottom: Slack Socket Mode bidirectional listener, MongoDB Atlas & in-cluster cluster state sync.

#### Slide Bullet Points:
* **Modular Decoupled Design:**
  * **Kubernetes Control Plane:** Minikube v1.32, CoreV1 API, Docker runtime.
  * **Backend API & Orchestrator:** FastAPI asynchronous microservice, handling live triage.
  * **AI Diagnostic Core:** Ollama running Qwen-1.5B locally on CPU/RAM with zero egress.
  * **Communication Layer:** Slack Bolt Socket Mode (WebSocket—no public ingress IP needed).
  * **Persistence Layer:** Dual MongoDB (Atlas cloud + in-cluster NodePort `30017`) storing cluster states and immutable audit trails.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"This diagram shows our complete technical architecture. Notice three key engineering decisions: First, our AI engine runs on-premise using Ollama, meaning zero proprietary company data leaves the cluster. Second, our Slack integration uses Socket Mode WebSockets, which eliminates the need to expose vulnerable public HTTP webhooks through enterprise firewalls. Third, all cluster events and approval decisions are synchronized directly into MongoDB for audit compliance."*

---

## 📽️ SLIDE 9: Deterministic Guardrails & On-Premise SLM

### Slide Header
* **Title:** Safety Guardrails & Local SLM Diagnostic Core
* **Subtitle:** Preventing Hallucinations & Protecting Production Environments

### Visual Layout: Mathematical Formulation & Logic Split
* Left side: Equations for Confidence Scoring & Risk Formulation.
* Right side: AST Parser & Forbidden Operation Blacklist.

#### Slide Bullet Points:
* **Local SLM Optimization:**
  * Qwen-1.5B quantized to 4-bit (2.5 GB RAM footprint).
  * Enforced temperature $T = 0.1$ and schema-constrained prompt formatting to guarantee valid YAML and code syntax.
* **Mathematical Risk Score Formulation ($\mathcal{R}_s$):**
  $$\mathcal{R}_s = w_1 \cdot \text{Crit}(\text{svc}) + w_2 \cdot (1 - \mathcal{C}_{\text{diag}}) + w_3 \cdot \Omega(\Delta_{\text{patch}})$$
  * $w_1 = 0.40$ (Service criticality), $w_2 = 0.35$ (Model uncertainty), $w_3 = 0.25$ (Blast radius).
* **AST Validation & Action Blacklist ($\mathcal{B}_{\text{forbidden}}$):**
  * Automatically blocks destructive commands: `rm -rf`, `DROP TABLE`, `privileged: true`, and persistent volume terminations.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"A major concern with AI in DevOps is: 'What if the LLM hallucinates and deletes the database?' AutoHealOps solves this mathematically. Every generated patch passes through an Abstract Syntax Tree validator and our deterministic risk formula. If the risk score exceeds 0.35, or if it touches critical production configurations, autonomous execution is blocked, and it is escalated to our human approval chain."*

---

## 📽️ SLIDE 10: Real-Life Enterprise Governance: Multi-Tier Slack ChatOps

### Slide Header
* **Title:** Real-Life Multi-Tier Slack Approval Chain
* **Subtitle:** Implementing ITIL & SOC 2 Four-Eyes Governance in ChatOps

### Visual Layout: 2-Stage Interactive Card Progression
* Stage 1: Developer Review Card (`[👨‍💻 Developer: Verify Patch & Sign-Off]`).
* Stage 2: Manager Authorization Card (`[👔 Manager: Authorize Production Rollout]`).
* Final: Green `[RESOLVED]` Card showing user audit stamps and immutable history.

#### Slide Bullet Points:
* **Industry Compliance:** Implements the **SOC 2 / ITIL Four-Eyes Principle** (No single individual can verify and deploy code to production alone).
* **Stage 1 (L2 Developer Technical Verification):**
  * Developer inspects the root-cause diagnosis and unified YAML diff preview in `#devops-alerts`.
  * Clicks verify ➔ Slack card updates in-place; notification escalates to management.
* **Stage 2 (Engineering Manager CAB Authorization):**
  * Manager evaluates business risk and authorizes rollout.
  * **Anti-Self-Approval Guardrail:** Prevents the same developer from signing off as manager.
* **Tamper-Proof Audit Trail:** Action buttons are dynamically stripped to prevent replay clicks; complete user IDs, timestamps, and commit hashes are written to MongoDB.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Here is one of our most significant enterprise features. In real companies like TCS or Wipro, change management requires separation of duties. We simulated and built this directly into Slack. When an error occurs, an L2 Developer reviews the code patch. Once the developer approves, the message dynamically updates in-place, notifying the Engineering Manager. The same person cannot approve both stages. Once the manager signs off, the buttons disappear to prevent replay attacks, and an immutable audit log is committed to MongoDB."*

---

## 📽️ SLIDE 11: Lightweight Monitoring: Autonomous Watchdog & Nagios

### Slide Header
* **Title:** Lightweight Autonomous Monitoring
* **Subtitle:** Replacing Resource-Heavy Prometheus/Grafana with Watchdog & Nagios

### Visual Layout: Side-by-Side Comparison
* Left: Prometheus + Grafana stack (~1.8 GB RAM overhead).
* Right: AutoHealOps Watchdog (< 45 MB RAM) + Native Nagios Plugin.

#### Slide Bullet Points:
* **Why Replace Prometheus/Grafana?**
  * Prometheus requires external time-series query engines, scraping configs, and high memory.
  * In edge and small microservice clusters, monitoring overhead should be minimal.
* **Autonomous Watchdog Daemon (`watchdog_monitor.py`):**
  * Directly polls Kubernetes CoreV1 API every 10 seconds.
  * Instantly triggers AI remediation upon detecting container failures with zero TSDB delay.
* **Enterprise Nagios Plugin (`nagios_check_autohealops.py`):**
  * Fully compliant with Nagios standards, returning standard exit codes:
    * `0 = OK`, `1 = WARNING`, `2 = CRITICAL`, `3 = UNKNOWN`.
  * Emits performance metrics (`perfdata`) compatible with Nagios Core and Nagios XI.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"To make AutoHealOps truly portable across edge and cloud environments, we built an autonomous Python watchdog daemon. Instead of running heavy Prometheus databases that consume gigabytes of memory, our watchdog interfaces directly with the Kubernetes API, catching anomalies in under 12 seconds. Furthermore, for legacy enterprise IT departments, we authored a standard Nagios monitoring plugin with official exit codes and performance data."*

---

## 📽️ SLIDE 12: Experimental Setup & Chaos Fault Injection

### Slide Header
* **Title:** Experimental Setup & Chaos Testbed
* **Subtitle:** 120 Fault Injection Trials Across 6 Cloud Failure Classes

### Visual Layout: 6 Fault Category Grid & Testbed Specifications
* Grid of 6 Failure Classes.
* Specifications box: Minikube v1.32, Ubuntu 22.04 LTS, 8-Core Intel Xeon, 32 GB RAM.

#### Slide Bullet Points:
* **Dataset & Chaos Fault Injection (120 Total Trials - 20 per class):**
  1. **`ErrImageNeverPull`**: Corrupted registry paths and non-existent image tags.
  2. **`OOMKilled` (Exit Code 137)**: Artificial memory leaks exceeding cgroup limits.
  3. **`CrashLoopBackOff`**: Application initialization crashes & missing libraries.
  4. **`Deprecated API Method`**: Source code regressions (e.g. Express `res.sendData`).
  5. **`Configuration Key Mismatches`**: Fatal missing environment variables.
  6. **`Liveness Probe Deadlocks`**: Thread pool starvation leading to HTTP 504 timeouts.
* **Evaluated Baselines:**
  * Baseline 1: Manual SRE On-Call Workflow
  * Baseline 2: Rule-Based Regex Runbook Scripts
  * Baseline 3: Read-Only Cloud LLM (RCACopilot Paradigm)
  * Baseline 4: Enterprise AIOps Heuristics (TCS ignio / Wipro HOLMES baseline)

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"To prove that AutoHealOps works reliably, we did not test it on trivial hello-world apps. We built an automated chaos engineering testbed that injected 120 randomized failures across 6 real-world cloud failure classes, including OOMKilled memory leaks, image pull failures, and code deprecation regressions. We benchmarked our platform against four baselines: manual SRE on-call, rule-based scripts, cloud LLMs, and legacy enterprise ITSM workflows."*

---

## 📽️ SLIDE 13: Empirical Results — 88.4% MTTR Reduction

### Slide Header
* **Title:** Empirical Performance Results
* **Subtitle:** Quantitative Validation Across Industry Recovery Metrics

### Quantitative Comparison Table

| Metric | Manual SRE | Rule-Based Scripts | Cloud LLM (RCACopilot) | Enterprise AIOps | **AutoHealOps (Ours)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Detection Time (MTTD)** | 84.2 s | **10.2 s** | 32.4 s | 45.6 s | **11.8 s** |
| **Recovery Time (MTTR)** | 1,248.5 s | 485.0 s | 812.0 s | 980.4 s | **144.2 s (88.4% drop)** |
| **Remediation Accuracy** | 82.5% | 38.3% | 74.2% | 55.0% | **96.7%** |
| **Rollback Success Rate** | 71.0% | 45.0% | 68.5% | 62.0% | **98.5%** |
| **Human Approval Latency**| 412.0 s | N/A | 340.5 s | 520.0 s | **38.4 s** |

#### Slide Bullet Points:
* **88.4% MTTR Reduction:** Recovery latency plummeted from **1,248.5 seconds** (over 20 minutes) down to **144.2 seconds** (< 2.5 minutes).
* **High Diagnostic Accuracy (96.7%):** Outperformed rule-based automation (38.3%), which broke whenever log formatting shifted.
* **Rapid Human Approval (38.4s):** One-tap mobile Slack approvals eliminated the 520-second portal latency of legacy ServiceNow workflows.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"Here are the core experimental results. As shown in the table, AutoHealOps dropped total Mean Time to Recovery from 1,248 seconds under manual SRE workflows to just 144 seconds—an **88.4% reduction in downtime**. While rule-based scripts were fast at detection, their success rate was only 38% because static regex cannot adapt to novel error messages. AutoHealOps achieved 96.7% remediation accuracy and compressed human approval latency from nearly 9 minutes down to 38 seconds."*

---

## 📽️ SLIDE 14: Ablation Study — Proving Component Necessity

### Slide Header
* **Title:** Ablation Study & Component Isolation
* **Subtitle:** Demonstrating the Critical Necessity of Every Architectural Tier

### 4-Variant Ablation Table

| System Variant | MTTR (s) | Success Rate (%) | Rollback Success (%) | Fatal Configuration Drift (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Variant A (Full AutoHealOps)** | **144.2 s** | **97.5%** | **100.0%** | **0.0%** |
| Variant B (w/o Local SLM) | 465.0 s | 42.5% | 50.0% | 12.5% |
| Variant C (w/o Human Governance) | 82.0 s | 70.0% | 35.0% | **27.5% (Severe Risk)** |
| Variant D (w/o Canary Rollback) | 115.0 s | 77.5% | 0.0% | 22.5% |

#### Slide Bullet Points:
* **Why the Local SLM is Essential:** Without the generative model (Variant B), accuracy dropped from 97.5% to 42.5%.
* **Why Human Governance is Crucial:** Blindly executing AI patches without Slack sign-off (Variant C) was fast (82s), but introduced a **27.5% fatal configuration drift rate**, proving unconstrained AI is dangerous in production.
* **Why Canary Rollback is Mandatory:** Without automated health verification (Variant D), 22.5% of failed candidate patches resulted in unrecovered cluster downtime.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"To prove to the panel that none of our components are redundant, we conducted a 40-trial ablation study. Look at Variant C: if you remove our Slack governance and let the AI patch the cluster blindly, MTTR is very fast (82 seconds), but you get a 27.5% fatal configuration drift rate! The AI occasionally makes mistakes, and without human oversight, it breaks production. This ablation proves that our multi-tier governance and rollback engine are mandatory for enterprise safety."*

---

## 📽️ SLIDE 15: Limitations, Threats to Validity & Future Scope

### Slide Header
* **Title:** Engineering Limitations & Future Roadmap
* **Subtitle:** Critical Analysis & Ongoing Research Directions

### Visual Layout: 2-Column Split (Current Boundaries vs. Future Roadmap)

#### Slide Bullet Points:
* **Current Engineering Boundaries:**
  * **Cascading Storms:** Multiple simultaneous upstream/downstream failures can create log noise exceeding local SLM context windows.
  * **Edge Compute Constraints:** Running local 4-bit SLMs requires ~2.5 GB RAM, which limits ultra-low-power IoT nodes.
  * **Semantic Business Logic:** Excels at infrastructure, crash loops, and syntax errors, but cannot deduce abstract business logic bugs without error traces.
* **Future Research Directions:**
  1. **eBPF Kernel Probes:** Integrating extended Berkeley Packet Filters into the Linux kernel for zero-overhead, sub-millisecond trace capture.
  2. **Multi-Cluster Federation:** Extending autonomous healing across hybrid multi-cloud (AWS EKS, GCP GKE, Azure AKS) topologies.
  3. **RLHF on Developer Telemetry:** Fine-tuning the SLM using Reinforcement Learning based on historical Slack approval/rejection patterns.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"As responsible engineers, we critically evaluate our system's boundaries. Currently, AutoHealOps is optimized for infrastructure, deployment, and syntax failures; it cannot fix abstract business logic errors that do not throw exceptions. For our future roadmap, we are working on three directions: integrating Linux kernel eBPF probes for microsecond tracing, multi-cloud federation across AWS and Azure, and using Reinforcement Learning from Human Feedback to train the SLM directly on developer approval patterns."*

---

## 📽️ SLIDE 16: Conclusion & Deliverables Summary

### Slide Header
* **Title:** Conclusion & Project Deliverables
* **Subtitle:** Summary of Academic Contributions and Working Artifacts

### Visual Layout: 4 Summary Impact Boxes
* Box 1: Problem Solved (Closed-Loop Healing).
* Box 2: Key Metric (88.4% MTTR Drop).
* Box 3: Enterprise Safety (SOC 2 Multi-Tier Slack Governance).
* Box 4: Verified Deliverables (GitHub, npm, Overleaf Paper).

#### Slide Bullet Points:
* **Core Research Contributions:**
  * Successfully demonstrated that localized, privacy-preserving SLMs (Qwen-1.5B) can autonomously remediate Kubernetes microservice failures with **96.7% accuracy**.
  * Reduced MTTR by **88.4%** (from 1,248.5s to 144.2s), saving critical enterprise downtime.
  * Pioneered a two-phase ChatOps governance model enforcing SOC 2 separation of duties under 40 seconds.
* **Tangible Project Deliverables:**
  * ✅ **Full Open-Source Codebase:** [github.com/solankiSarvesh/Autohealops](https://github.com/solankiSarvesh/Autohealops)
  * ✅ **Autonomous Monitoring Suite:** Watchdog daemon + Enterprise Nagios plugin (`.cfg`).
  * ✅ **Published npm Package:** `autohealops` React UI library.
  * ✅ **Complete IEEE LaTeX Research Paper:** 4,699 words, 20 verified citations, formatted for BML Munjal University evaluation.

> 🎙️ **Speaker Notes (Verbatim Script):**  
> *"To conclude: AutoHealOps bridges the gap between passive cloud monitoring and autonomous self-healing. We have proven that on-premise AI can reduce recovery time by 88.4% while maintaining strict enterprise compliance. All deliverables—our GitHub repository, our autonomous watchdog, our published npm package, and our 4,700-word IEEE research paper—are complete, verified, and operational. Thank you, and we now welcome questions from the panel."*

---

## 💡 BONUS: Panel Defense Viva Cheat-Sheet (Top 5 Hardest Questions)

Keep these answers ready in case the panel asks tough questions:

1. **"Why did you use a small local model like Qwen-1.5B instead of GPT-4 or Claude?"**  
   > *"Sir, using cloud LLMs like GPT-4 in production introduces three fatal flaws: First, **Data Sovereignty**—enterprises cannot transmit proprietary code and internal server logs to public third-party APIs due to GDPR/HIPAA compliance. Second, **API Latency and Cost**—cloud API round-trips fluctuate between 4 to 28 seconds, whereas our local model provides deterministic sub-second responses (~840 ms) with zero recurring token fees. Third, as shown in our results, a focused SLM with structured telemetry prompts achieves 96.7% accuracy without needing a 200-billion parameter model."*

2. **"What happens if the AI generates a hallucinated, broken patch? Will it crash production?"**  
   > *"No, Sir, because AutoHealOps is built with defense-in-depth safety: First, our **Deterministic Policy Engine** checks an action blacklist and AST structure before anything runs. Second, high-risk changes require **human verification from both a Developer and a Manager** in Slack. Third, even after approval, our **60-Second Canary Rollback Engine** monitors pod health; if the container fails health probes or restarts within 60 seconds, the cluster immediately reverts to the pre-incident backup manifest."*

3. **"How is this different from existing tools like Datadog, Dynatrace, or TCS ignio?"**  
   > *"Datadog and Dynatrace are strictly passive observability tools—they display pretty graphs and send alerts, but human engineers still have to wake up and write code. Enterprise suites like TCS ignio rely on hardcoded static runbooks (e.g. restart VM); they cannot synthesize novel code fixes or understand unexpected stack traces. AutoHealOps is a closed-loop platform that diagnoses novel faults, writes the patch, validates it, and provides mobile 1-tap governance."*

4. **"Why did you replace Prometheus and Grafana with Watchdog and Nagios?"**  
   > *"Prometheus and Grafana are excellent for large clusters, but they consume substantial memory (~1.8 GB) and introduce query scraping latency. To make AutoHealOps lightweight and deployable on edge nodes, our Python watchdog directly queries the Kubernetes CoreV1 API in under 45 MB of RAM, detecting failures in 11.8 seconds. We also included standard Nagios plugins with exit codes 0, 1, 2, 3 to ensure full backward compatibility with legacy enterprise monitoring systems."*

5. **"Can the same person approve both Stage 1 and Stage 2 in Slack?"**  
   > *"No, Sir. Our Slack Socket Mode listener enforces SOC 2 Common Criteria CC6.3 (Separation of Duties). The user ID who clicks 'Developer Verify' is checked against the user ID clicking 'Manager Authorize'. If the same user attempts both, the bot intercepts the request and logs a security violation in MongoDB. We have also included a simulation mode for demonstration purposes."*
