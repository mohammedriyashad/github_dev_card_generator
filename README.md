# GitHub Dev Card Generator 🚀

## 🌐 Live Demo
- **Frontend**: [https://github-card-frontend-345594960897.us-central1.run.app](https://github-card-frontend-345594960897.us-central1.run.app)
- **API Backend**: [https://github-card-backend-345594960897.us-central1.run.app](https://github-card-backend-345594960897.us-central1.run.app)

A polished, AI-powered application that generates personalized developer "vibe" cards based on GitHub profiles. Built with the Google ADK architecture, Gemini 2.0 Flash, and Vertex AI Agent Engine.

## 🌟 Features
- **Profile Scraping**: Automatically fetches user data, star counts, and language statistics via GitHub REST API.
- **AI Analysis**: Uses **Gemini 2.0 Flash** to analyze developer personalities, skills, and fun facts.
- **Themed Cards**: Generates beautiful, responsive HTML cards with 5 distinct themes (`hacker`, `builder`, `researcher`, `designer`, `open-source-hero`).
- **Persistent Memory**: Remembers user styling preferences across sessions using **Vertex AI Agent Engine**.
- **Sleek UI**: A GitHub-inspired dark mode frontend with real-time loading states and card previews.

## 🛠 Tech Stack
- **LLM**: Gemini 2.0 Flash
- **Orchestration**: Google ADK (Agent Development Kit) style
- **Tools**: MCP (FastMCP)
- **Backend**: FastAPI (Python 3.12)
- **Frontend**: React (Single Page) + Tailwind CSS
- **Package Manager**: `uv`
- **Infrastructure**: Google Cloud Run + Vertex AI Agent Engine
- **Containerization**: Docker & Docker Compose

## 📂 Project Structure
```text
github-card-generator/
├── backend/
│   ├── main.py            # FastAPI Entry point & ADK Orchestration
│   ├── agent.py           # ADK Agent definition
│   ├── mcp_server.py      # MCP Tools (Scraping, Analysis, HTML Gen)
│   ├── deploy_memory.py   # Vertex AI Memory Bank setup script
│   ├── static/            # Generated card storage
│   └── Dockerfile
├── frontend/
│   ├── index.html         # Self-contained React UI
│   └── Dockerfile
└── docker-compose.yml     # Local orchestration
```

## 🚀 Quick Start (Local)

### 1. Prerequisites
- [uv](https://github.com/astral-sh/uv) installed.
- Google Cloud CLI configured.
- API Keys for GitHub and Gemini.

### 2. Setup Backend
```bash
cd backend
# Create .env file based on .env.example
uv pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8080
```

### 3. Setup Frontend
Simply open `frontend/index.html` in your browser, or use Docker.

### 4. Docker Compose
```bash
docker-compose up --build
```
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8080`

## ☁️ Cloud Deployment

### 1. Backend
```bash
gcloud run deploy github-card-backend --source ./backend --region us-central1 --allow-unauthenticated
```

### 2. Persistent Memory (Optional)
```bash
python backend/deploy_memory.py
# Add the AGENT_ENGINE_ID to your Cloud Run env vars
```

### 3. Frontend
```bash
gcloud run deploy github-card-frontend --source ./frontend --region us-central1 --set-env-vars "BACKEND_URL=<YOUR_BACKEND_URL>" --allow-unauthenticated
```

## 📝 License
MIT
