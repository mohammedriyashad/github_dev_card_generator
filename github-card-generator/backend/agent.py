import os
import sys
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# ADK Agent definition
# We use the Gemini 2.0 Flash model via the genai SDK
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

system_instruction = """
You are a GitHub profile analyst and dev card generator. 
When a user gives you a GitHub username, you ALWAYS follow this exact sequence:
1. Call scrape_github(username)
2. Call analyze_profile(github_data) with the result from step 1
3. Call generate_card_html(username, github_data, analysis) with all previous results
4. Call save_card(username, html) with the result from step 3

Never skip steps. Be enthusiastic about developers' work. 
If the profile is private or doesn't exist, say so clearly.
Return only the final URL to the user.
"""

# Tool definition using the local MCP server via stdio
# Note: In a real ADK environment, we would use the McpToolset. 
# Here we define the tool functions directly for the agent to orchestrate.
# Since we are using standard Python logic for orchestration in this prototype:

class GitHubCardAgent:
    def __init__(self):
        self.model_id = "gemini-2.0-flash"

    async def run(self, username: str):
        from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card
        
        # Step-by-step orchestration as per system instructions
        github_data = await scrape_github(username)
        if "error" in github_data:
            return f"Sorry, I couldn't find the profile for '{username}'."
            
        analysis = await analyze_profile(github_data)
        html = await generate_card_html(username, github_data, analysis)
        url = await save_card(username, html)
        
        return {
            "url": url,
            "vibe": analysis["developer_vibe"],
            "theme": analysis["card_theme"]
        }

github_card_agent = GitHubCardAgent()
