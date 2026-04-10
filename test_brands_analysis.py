
import asyncio
import aiohttp
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/backend')

async def test_brand(brand_name, instagram_url):
    api_url = "http://localhost:8000/api/analyze"
    payload = {
        "profile": {
            "url": instagram_url,
            "auto_fetch": True
        },
        "mock_data": True
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(api_url, json=payload) as resp:
            if resp.status == 200:
                result = await resp.json()
                print(f"\nAnalysis for {brand_name}:")
                print(f"Name: {result.get('business_name')}")
                print(f"Category: {result.get('category')}")
                print(f"Followers: {result.get('followers_count')}")
                print(f"Interest Level: {result.get('interest_level')}")
                print(f"Description: {result.get('business_description')}")
                print(f"Themes: {result.get('content_themes')}")
                print(f"Tags: {[t.get('name') for t in result.get('service_tags', [])]}")
            else:
                print(f"Error {resp.status} for {brand_name}: {await resp.text()}")

async def main():
    await test_brand("Netflix", "https://www.instagram.com/netflix")
    await test_brand("Adidas", "https://www.instagram.com/adidas")

if __name__ == "__main__":
    asyncio.run(main())
