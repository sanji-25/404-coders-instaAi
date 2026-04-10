import asyncio
from instagram_fetcher import fetch_instagram_data

async def test_creator_url():
    url = "https://www.instagram.com/heyy._shxge_?igsh=MWZsZWJwcWw3ZjZ0bQ=="
    
    print(f"Testing Scraper for: {url}")
    result = await fetch_instagram_data(url)
    
    print("\n--- RESULTS ---")
    print(f"Success: {result.get('success')}")
    print(f"Followers: {result.get('followers')}")
    print(f"Full Result: {result}")

if __name__ == "__main__":
    asyncio.run(test_creator_url())
