import requests
import urllib.request
import aiohttp
import asyncio

url = "https://www.instagram.com/nike/?__a=1&__d=dis"

def test_requests():
    print("Testing requests...")
    try:
        r = requests.get(url, timeout=5)
        print(f"requests: {r.status_code} ({len(r.text)} bytes)")
    except Exception as e:
        print(f"requests error: {e}")

def test_urllib():
    print("\nTesting urllib...")
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            print(f"urllib: {response.status} ({len(response.read())} bytes)")
    except Exception as e:
        print(f"urllib error: {e}")

async def test_aiohttp():
    print("\nTesting aiohttp...")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=5) as r:
                text = await r.text()
                print(f"aiohttp: {r.status} ({len(text)} bytes)")
    except Exception as e:
        print(f"aiohttp error: {e}")

def main():
    test_requests()
    test_urllib()
    asyncio.run(test_aiohttp())

if __name__ == "__main__":
    main()
