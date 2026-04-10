import asyncio
import os
import json
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / '.env')
from ai_engine import analyze_profile_with_ai
from models import InstagramProfile

async def test_nike():
    p1 = InstagramProfile(url="https://instagram.com/nike")
    a1 = await analyze_profile_with_ai(p1)
    
    with open('nike_out.json', 'w') as f:
        json.dump(a1.model_dump(), f, indent=2)

if __name__ == "__main__":
    asyncio.run(test_nike())
