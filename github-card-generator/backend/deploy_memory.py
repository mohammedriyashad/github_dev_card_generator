import os
from google.cloud import aiplatform
from google.cloud.aiplatform import agent_engine
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = "us-central1"

def deploy_agent_engine():
    """
    Creates a Vertex AI Agent Engine with a 'card_preferences' memory topic.
    """
    aiplatform.init(project=PROJECT_ID, location=LOCATION)

    print(f"Creating Agent Engine in project {PROJECT_ID}...")

    # Define the memory topic
    # This instructs the memory bank on what specific facts to extract from user interactions
    memory_topic = agent_engine.MemoryTopic(
        name="card_preferences",
        description="Extracts the user's preferred card theme (hacker, builder, etc.), favorite coding languages, and color preference (dark or light mode)."
    )

    # Create the Agent Engine (Memory Bank)
    # Note: Using the underlying SDK to provision the engine
    try:
        engine = agent_engine.AgentEngine.create(
            display_name="github-card-memory-bank",
            memory_topics=[memory_topic]
        )
        
        print("\n--- Deployment Successful ---")
        print(f"AGENT_ENGINE_ID={engine.name}")
        print("Add this ID to your .env file and redeploy the backend.")
        
    except Exception as e:
        print(f"Error deploying Agent Engine: {e}")

if __name__ == "__main__":
    if not PROJECT_ID:
        print("Error: GOOGLE_CLOUD_PROJECT not found in .env")
    else:
        deploy_agent_engine()
