import asyncio
import aiohttp
import ssl
import certifi
import socket

async def test_conn(url):
    print(f"Testing {url}...")
    try:
        # Try with verify_ssl=False to see if it's a cert issue
        connector = aiohttp.TCPConnector(ssl=False)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.get(url, timeout=10) as resp:
                print(f"  Result: {resp.status} (verify_ssl=False)")
                
        # Try with default SSL
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as resp:
                print(f"  Result: {resp.status} (default ssl)")
                
    except Exception as e:
        print(f"  Error: {e}")

async def main():
    targets = [
        "https://www.instagram.com/nike/",
        "https://i.instagram.com/api/v1/users/web_profile_info/?username=nike",
        "https://graph.facebook.com/v19.0/",
        "https://www.google.com"
    ]
    for t in targets:
        await test_conn(t)

if __name__ == "__main__":
    asyncio.run(main())
