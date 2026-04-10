import requests
import re
import urllib3
urllib3.disable_warnings()

def test_proxies():
    print("Fetching free proxy list...")
    try:
        r = requests.get('https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt', timeout=10)
        proxies_raw = r.text.strip().split('\n')
        proxies = [p.strip() for p in proxies_raw if p.strip()]
        print(f"Loaded {len(proxies)} proxies.")
    except Exception as e:
        print(f"Failed to fetch proxy list: {e}")
        return

    target = "https://www.instagram.com/nike/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5'
    }

    success = False
    for i, p in enumerate(proxies[:20]): # Test first 20
        proxy = {"http": f"http://{p}", "https": f"http://{p}"}
        print(f"Testing {p}...")
        try:
            res = requests.get(target, headers=headers, proxies=proxy, timeout=5, verify=False)
            if res.status_code == 200:
                print(f"SUCCESS with {p} | Size: {len(res.text)}")
                
                # Verify it actually loaded insta
                if 'followers' in res.text.lower() or 'nike' in res.text.lower():
                    print("Valid payload achieved!")
                    success = True
                    break
            else:
                print(f"Failed: {res.status_code}")
        except Exception as e:
            # print(f"Error: {str(e)[:50]}")
            pass

if __name__ == "__main__":
    test_proxies()
