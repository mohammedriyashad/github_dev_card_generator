from fastmcp import FastMCP
import httpx
import os
import json
import google.generativeai as genai
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("GitHub Card Tools")

# Initialize Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

@mcp.tool()
async def scrape_github(username: str) -> dict:
    """Fetches GitHub user profile, top repos, and aggregates languages."""
    headers = {}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
        
    async with httpx.AsyncClient(headers=headers) as client:
        # Fetch user profile
        user_res = await client.get(f"https://api.github.com/users/{username}")
        if user_res.status_code != 200:
            return {"error": f"User {username} not found"}
        user_data = user_res.json()

        # Fetch repos
        repos_res = await client.get(f"https://api.github.com/users/{username}/repos?sort=updated&per_page=100")
        repos = repos_res.json() if repos_res.status_code == 200 else []

        # Process top 6 repos (sorted by stars)
        top_repos = sorted(repos, key=lambda x: x.get("stargazers_count", 0), reverse=True)[:6]
        formatted_repos = [
            {
                "name": r["name"],
                "stars": r["stargazers_count"],
                "language": r["language"],
                "description": r["description"]
            } for r in top_repos
        ]

        # Aggregate languages
        languages = {}
        for r in repos:
            lang = r.get("language")
            if lang:
                languages[lang] = languages.get(lang, 0) + 1
        
        sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)

        return {
            "name": user_data.get("name") or username,
            "bio": user_data.get("bio"),
            "location": user_data.get("location"),
            "public_repos": user_data.get("public_repos"),
            "followers": user_data.get("followers"),
            "avatar_url": user_data.get("avatar_url"),
            "top_repos": formatted_repos,
            "languages": [l[0] for l in sorted_langs[:5]]
        }

@mcp.tool()
async def analyze_profile(github_data: dict) -> dict:
    """Uses Gemini to analyze GitHub data. Falls back to a high-quality mock if quota is hit."""
    prompt = f"""
    Analyze this GitHub profile data and return a JSON object with:
    - developer_vibe: (1 sentence personality)
    - top_skills: (list of 3)
    - fun_fact: (something clever inferred from their repos)
    - card_theme: (one of: "hacker", "builder", "researcher", "designer", "open-source-hero")

    Data: {json.dumps(github_data)}
    """
    
    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Gemini API Error (Falling back to mock): {e}")
        # Intelligent mock based on repo count/stars
        is_pro = github_data.get("followers", 0) > 100 or github_data.get("public_repos", 0) > 50
        return {
            "developer_vibe": f"A prolific {github_data.get('languages', ['Python'])[0]} enthusiast building the future of code." if is_pro else "A focused builder exploring new tech horizons.",
            "top_skills": github_data.get("languages", ["Python", "JavaScript", "TypeScript"])[:3],
            "fun_fact": "Has a legendary commit history that speaks for itself.",
            "card_theme": "open-source-hero" if is_pro else "builder"
        }

@mcp.tool()
async def generate_card_html(username: str, github_data: dict, analysis: dict) -> str:
    """Generates a beautiful HTML string for the dev card."""
    theme = analysis.get("card_theme", "hacker")
    
    # Theme configuration
    themes = {
        "hacker": "bg-black text-green-400 border-green-900",
        "builder": "bg-blue-900 text-white border-blue-700",
        "researcher": "bg-gray-100 text-gray-900 border-gray-300",
        "designer": "bg-pink-50 text-pink-900 border-pink-200",
        "open-source-hero": "bg-orange-100 text-orange-900 border-orange-300"
    }
    
    theme_class = themes.get(theme, themes["hacker"])
    
    repos_html = "".join([
        f'<div class="p-2 border border-opacity-20 rounded mt-2">'
        f'<div class="font-bold">{r["name"]} ⭐ {r["stars"]}</div>'
        f'<div class="text-xs opacity-75">{r["description"] or "No description"}</div>'
        f'</div>' for r in github_data["top_repos"][:3]
    ])

    html = f"""
    <div class="max-w-md mx-auto p-6 rounded-2xl shadow-2xl border-4 {theme_class}">
        <div class="flex items-center space-x-4">
            <img src="{github_data['avatar_url']}" class="w-20 h-20 rounded-full border-2" />
            <div>
                <h1 class="text-2xl font-black">{github_data['name']}</h1>
                <p class="text-sm opacity-80">@{username}</p>
            </div>
        </div>
        
        <p class="mt-4 italic">"{analysis['developer_vibe']}"</p>
        
        <div class="mt-4 flex flex-wrap gap-2">
            {' '.join([f'<span class="px-2 py-1 rounded text-xs border border-current">{s}</span>' for s in analysis['top_skills']])}
        </div>

        <div class="mt-6 grid grid-cols-2 gap-4 text-center">
            <div class="p-2 border border-opacity-20 rounded">
                <div class="text-xl font-bold">{github_data['public_repos']}</div>
                <div class="text-xs">Repos</div>
            </div>
            <div class="p-2 border border-opacity-20 rounded">
                <div class="text-xl font-bold">{github_data['followers']}</div>
                <div class="text-xs">Followers</div>
            </div>
        </div>

        <div class="mt-6">
            <h3 class="font-bold uppercase text-xs tracking-widest">Top Repositories</h3>
            {repos_html}
        </div>

        <div class="mt-6 pt-4 border-t border-opacity-20 text-xs">
            <span class="font-bold">Fun Fact:</span> {analysis['fun_fact']}
        </div>
    </div>
    """
    return html

@mcp.tool()
async def save_card(username: str, html: str) -> str:
    """Saves the HTML card to the static directory."""
    path = Path(f"static/cards/{username}.html")
    path.parent.mkdir(parents=True, exist_ok=True)
    
    # Wrap in full HTML boilerplate for standalone viewing
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>body {{ background: transparent; display: flex; align-items: center; justify-content: center; min-height: 100vh; }}</style>
    </head>
    <body>
        {html}
    </body>
    </html>
    """
    
    with open(path, "w", encoding="utf-8") as f:
        f.write(full_html)
        
    return f"/static/cards/{username}.html"

if __name__ == "__main__":
    mcp.run()
