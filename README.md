# 🎬 Automated AI Reels DevOps Pipeline (Local & Containerized)

A fully local, containerized DevOps and AI automation pipeline that discovers trending entertainment videos, extracts high-retention clips using a local LLM (**Ollama + Qwen3**), formats them into 9:16 vertical reels, and schedules them automatically via **Postiz** and **n8n**—with **zero paid SaaS fees**.

---

## 🏗️ System Architecture

```text
[n8n Cron Trigger] 
       │
       ▼
[yt-dlp Video & Transcript Fetcher] ──► (./shared_media volume)
       │
       ▼
[Native Ollama (qwen3:4b) via host.docker.internal:11434]
  ├── Selects viral 15–30s timestamps
  └── Generates Hinglish/English captions & hashtags
       │
       ▼
[Python + FFmpeg Worker] ──► Crops 16:9 to 9:16 (1080x1920) & burns subtitles
       │
       ▼
[Postiz Container + PostgreSQL + Redis] ──► Auto-publishes to Instagram Reels
```

---

## 🛠️ Tech Stack
* **Containerization & Orchestration:** Docker, Docker Compose
* **Workflow Automation:** n8n (`n8nio/n8n`)
* **Local LLM Inference:** Ollama (`qwen3:4b` running natively on host for optimal RAM/GPU usage)
* **Social Media Scheduler:** Postiz (`ghcr.io/gitroomhq/postiz-app`) backed by PostgreSQL 16 & Redis 7
* **Media Processing:** Python 3, `yt-dlp`, FFmpeg

---

## 📋 Prerequisites
Before running this project locally, install:
1. **Docker Desktop** (running with WSL2 enabled on Windows)
2. **Ollama** installed natively on the host OS
3. **Python 3.10+** and **FFmpeg** installed on your system PATH

---

## 🚀 Step-by-Step Local Setup Guide

### 1. Clone the Repository
```bash
git clone https://github.com<your-username>/ai-reels-devops-pipeline.git
cd ai-reels-devops-pipeline
```

### 2. Pull the Local LLM & Expose Host Network
Pull the lightweight `qwen3:4b` model and configure Ollama to accept connections from Docker containers (`0.0.0.0`):

**On Windows (PowerShell):**
```powershell
ollama pull qwen3:4b
[Environment]::SetEnvironmentVariable("OLLAMA_HOST", "0.0.0.0", "User")
Stop-Process -Name "ollama*" -Force -ErrorAction SilentlyContinue
```
*(Restart the **Ollama** app from the Windows Start Menu after running this.)*

### 3. Configure Environment Variables
Copy the example environment file and add your secrets:
```bash
cp .env.example .env
```

### 4. Start the Docker Compose Stack
Launch `n8n`, `Postiz`, `PostgreSQL`, and `Redis` in detached mode:
```bash
docker compose up -d
```

Verify all 4 containers are running:
```bash
docker ps
```

### 5. Verify Container-to-Host Ollama Connection
Test that the `n8n` container can communicate with Ollama running on your host machine:
```bash
docker exec reels-n8n wget -qO- http://docker.internal
```
If the output returns JSON containing `qwen3:4b`, networking is configured properly.

### 6. Set Up Python Virtual Environment (For Local Scripts)
```bash
python -m venv .venv
# Windows Activation:
.venv\Scripts\activate
# Install dependencies:
pip install -r requirements.txt
```

---

## 🌐 Service Endpoints
* **n8n Workflow Dashboard:** `http://localhost:5678`
* **Postiz Social Scheduler:** `http://localhost:4200`
* **Ollama Local API:** `http://localhost:11434`

---

## 💡 DevOps & Resource Optimization Notes
* **Hybrid Host-Container Networking:** Running Ollama natively on the host avoids duplicating multi-gigabyte model weights inside Docker volumes and enables direct hardware acceleration while keeping container RAM usage low.
* **Persistent Volumes:** Named Docker volumes (`n8n_data`, `postiz_pgdata`, `postiz_redis`, `postiz_uploads`) ensure workflows, database records, and scheduled media survive container restarts.



# AI Reels DevOps Pipeline

Automated end-to-end Instagram/Social Media Reels generation and scheduling pipeline using **n8n**, **Ollama (Qwen)**, **FFmpeg**, and **Postiz**.

## Architecture
1. **n8n**: Triggers workflow on schedule.
2. **Python + Ollama**: Generates viral hook/fact script locally (`qwen3:4b`).
3. **FFmpeg**: Renders 1080x1920 vertical MP4 video into `./media`.
4. **Postiz**: Schedules and publishes the generated video.

## Quick Setup (Server Machine)
1. Copy `.env.example` to `.env` and update secrets.
2. Pull Ollama model: `ollama pull qwen3:4b`
3. Start services: `docker-compose up -d`
4. Access n8n at `http://localhost:5678` and Postiz at `http://localhost:4200`.
