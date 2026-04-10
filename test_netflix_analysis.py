
import asyncio
import aiohttp
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/backend')

async def test_netflix():
    url = "http://localhost:8000/api/analyze"
    payload = {
        "profile": {
            "url": "https://www.instagram.com/netflix",
            "auto_fetch": True
        },
        "mock_data": True
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload) as resp:
            if resp.status == 200:
                result = await resp.json()
                print("Analysis for Netflix:")
                print(f"Name: {result.get('business_name')}")
                print(f"Category: {result.get('category')}")
                print(f"Followers: {result.get('followers_count')}")
                print(f"Interest Level: {result.get('interest_level')}")
                print(f"Description: {result.get('business_description')}")
            else:
                print(f"Error {resp.status}: {await resp.text()}")

if __name__ == "__main__":
    asyncio.run(test_netflix())
