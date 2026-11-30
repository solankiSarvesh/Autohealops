# 🚀 AutoHealOps Permanent Cloud Deployment Guide (Render Free Tier)

This guide walks you through deploying the **AutoHealOps Backend** permanently to the cloud for free using **Render.com** (or **Koyeb.com**).

Once deployed:
- Your FastAPI backend runs 24/7 with a public HTTPS URL (`https://autohealops-backend.onrender.com/docs`).
- Your Slack 2-stage approval governance bot listens continuously via Socket Mode.
- Incident records and audit trails persist permanently in **MongoDB Atlas**.
- Your local machine does NOT need to stay on.

---

## 1. Quick Comparison: Free Cloud Hosting Options

| Platform | Free Tier Specs | Sleep Behavior | Best For |
| :--- | :--- | :--- | :--- |
| **Render.com** *(Recommended)* | 512 MB RAM, 0.1 CPU, Free HTTPS | Sleeps after 15 min idle *(Prevented via free 10-min keep-alive ping)* | 1-Click GitHub deployment with `render.yaml` |
| **Koyeb.com** | 512 MB RAM, 0.1 vCPU, Free HTTPS | **Never sleeps (Always on 24/7)** | Docker container deployment without keep-alive cron |
| **Railway.app** | $5 free credit | Active until credit expires | Fast prototyping |

---

## 2. Deploying to Render via GitHub (1-Click Blueprint)

Because our repository already contains [`render.yaml`](file:///home/vboxuser/student-support-assistant/autohealops/render.yaml), Render can configure the entire service automatically.

### Step-by-Step Instructions:

1. **Log in to Render**:
   - Go to [dashboard.render.com](https://dashboard.render.com) and log in with your GitHub account (`solankiSarvesh`).

2. **Create New Blueprint / Web Service**:
   - In the top right, click **New +** ➔ **Blueprint** (or **Web Service**).
   - Select your repository: **`solankiSarvesh/Autohealops`**.
   - If prompted for a branch, select **`main`**.

3. **Verify Settings Detected by `render.yaml`**:
   - **Name**: `autohealops-backend`
   - **Root Directory**: `backend`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.api.main:app --host 0.0.0.0 --port $PORT`

4. **Set Environment Variables in Render Dashboard**:
   In the **Environment** tab of your service, fill in your credentials:

   | Variable Name | Value | Description |
   | :--- | :--- | :--- |
   | `MONGO_URI` | `mongodb+srv://admin:autohealops123@cluster0.qjcsjtj.mongodb.net/autohealops?retryWrites=true&w=majority` | Cloud MongoDB Atlas database |
   | `MONGO_DB_NAME` | `autohealops` | Target DB name |
   | `SLACK_BOT_TOKEN` | `<YOUR_SLACK_BOT_TOKEN>` | Slack Bot OAuth token |
   | `SLACK_APP_TOKEN` | `<YOUR_SLACK_APP_TOKEN>` | Slack App-level token (Socket Mode) |
   | `SLACK_CHANNEL` | `#devops-alerts` | Alert notification channel |
   | `SIMULATION_MODE` | `false` | Real 2-Stage Role Enforcement |
   | `PYTHON_VERSION` | `3.12.0` | Python runtime version |

5. **Click "Apply" / "Create Web Service"**:
   - Render will pull your repo, run `pip install -r requirements.txt`, and start Uvicorn.
   - When finished, Render gives you a live public URL, for example:
     `https://autohealops-backend.onrender.com`

---

## 3. How to Keep Render Running 24/7 (Prevent Free Tier Sleep)

Render's free tier spins down after 15 minutes of inactivity. To keep your Slack bot and API alive 24/7 without paying:

1. Go to [cron-job.org](https://cron-job.org) (or [uptimerobot.com](https://uptimerobot.com)) and create a free account.
2. Click **Create Cronjob**:
   - **URL**: `https://<YOUR-RENDER-SERVICE-NAME>.onrender.com/api/slack/config`
   - **Schedule**: **Every 10 minutes** (`*/10 * * * *`)
   - **Request Method**: `GET`
3. Click **Save**.
   - This automated health ping keeps the Render container warm so it **never sleeps**, ensuring your Slack Socket Mode listener stays connected 24/7.

---

## 4. Alternative: Deploying on Koyeb (No Sleep Required)

If you prefer an instance that doesn't sleep at all without needing an external cronjob:

1. Sign up at [koyeb.com](https://koyeb.com) with GitHub.
2. Click **Create App** ➔ **GitHub**.
3. Select `solankiSarvesh/Autohealops`.
4. Choose **Dockerfile** builder:
   - **Dockerfile location**: `backend/Dockerfile`
   - **Instance type**: `Free Nano` (512MB RAM)
5. Add the same Environment Variables (`MONGO_URI`, `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN`).
6. Click **Deploy**. Koyeb will build the container and keep it active indefinitely.

---

## 5. Connecting Frontend to the Cloud Backend

Once your backend is live on Render:
1. In your local or deployed React frontend (`autohealops/frontend`), set the API URL in `.env`:
   ```bash
   VITE_API_BASE_URL=https://autohealops-backend.onrender.com
   ```
2. Now your frontend dashboard interacts with the permanent cloud backend from anywhere in the world!
