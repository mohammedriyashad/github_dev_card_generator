from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os

# Vertex AI Agent Engine Imports
from google.cloud.aiplatform import agent_engine
from .agent import github_card_agent

app = FastAPI(title="GitHub Dev Card API")

# Configuration from environment
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = "us-central1"
AGENT_ENGINE_ID = os.getenv("AGENT_ENGINE_ID")

# Persistent Session and Memory Services
session_service = agent_engine.VertexAiSessionService(
    project=PROJECT_ID,
    location=LOCATION,
    agent_engine_id=AGENT_ENGINE_ID
)

memory_service = agent_engine.VertexAiMemoryBankService(
    project=PROJECT_ID,
    location=LOCATION,
    agent_engine_id=AGENT_ENGINE_ID
)

# 7. CORS middleware allowing all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the static directory for serving generated cards
static_dir = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir, exist_ok=True)

# Ensure cards directory exists
cards_dir = os.path.join(static_dir, "cards")
if not os.path.exists(cards_dir):
    os.makedirs(cards_dir, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")

class GenerateRequest(BaseModel):
    username: str

# 6. Health check for Cloud Run
@app.get("/health")
def health_check():
    return {"status": "ok"}

# 4. Generate endpoint
@app.post("/generate")
async def generate_card(request: GenerateRequest):
    """
    Creates or reuses a session by username and runs the agent.
    Streams the agent events (simulated here) and returns final data.
    """
    username = request.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")

    print(f"Generating card for: {username}")
    
    # In a full ADK implementation, we would use Runner/SessionService here.
    # For this prototype, the agent handle the orchestration logic directly.
    try:
        result = await github_card_agent.run(username)
        
        if isinstance(result, str) and "Sorry" in result:
            raise HTTPException(status_code=404, detail=result)
            
        return {
            "status": "success",
            "username": username,
            "card_url": result["url"],
            "vibe": result["vibe"],
            "theme": result["theme"]
        }
    except Exception as e:
        print(f"Error generating card: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 5. Serve saved cards
@app.get("/card/{username}")
async def get_card(username: str):
    file_path = os.path.join(cards_dir, f"{username}.html")
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="Card not found")

if __name__ == "__main__":
    import uvicorn
    # 8. Run configuration
    uvicorn.run(app, host="0.0.0.0", port=8080)
