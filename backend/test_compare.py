import asyncio
import os
from dotenv import load_dotenv
from pathlib import Path

# Load from .env explicitly
load_dotenv(Path(__file__).parent / '.env')

from ai_engine import analyze_profile_with_ai, perform_market_gap_analysis
from models import InstagramProfile

async def test_compare():
    print(f"HF_TOKEN = {os.environ.get('HF_TOKEN')}")
    
    p1 = InstagramProfile(url="https://instagram.com/nike")
    p2 = InstagramProfile(url="https://instagram.com/adidas")
    
    print("\n[1] Analyzing Nike...")
    a1 = await analyze_profile_with_ai(p1)
    print(f"Nike Followers: {a1.followers_count}")
    
    print("\n[2] Analyzing Adidas...")
    a2 = await analyze_profile_with_ai(p2)
    print(f"Adidas Followers: {a2.followers_count}")
    
    print("\n[3] Performing Comparison...")
    gap = await perform_market_gap_analysis(a1, a2)
    print(f"Gap Analysis: {gap.unique_to_profile1}")

if __name__ == "__main__":
    asyncio.run(test_compare())
