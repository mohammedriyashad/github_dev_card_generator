import asyncio
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

async def test_flow():
    username = "torvalds"
    print(f"--- Testing for user: {username} ---")
    
    # 1. Scrape
    print("Step 1: Scraping GitHub...")
    github_data = await scrape_github(username)
    if "error" in github_data:
        print(f"Error in scrape_github: {github_data['error']}")
        return

    # 2. Analyze
    print("Step 2: Analyzing Profile...")
    analysis = await analyze_profile(github_data)
    
    # 3. Generate HTML
    print("Step 3: Generating HTML Card...")
    html = await generate_card_html(username, github_data, analysis)
    
    # 4. Save
    print("Step 4: Saving Card...")
    path = await save_card(username, html)
    print(f"Card saved to: {path}")

    # 5. Print Results
    print("\n--- Analysis Results ---")
    print(f"Card Theme: {analysis.get('card_theme')}")
    print(f"Developer Vibe: {analysis.get('developer_vibe')}")

if __name__ == "__main__":
    asyncio.run(test_flow())
