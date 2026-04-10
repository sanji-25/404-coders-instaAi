import requests

def test_viewers():
    viewers = {
        "picuki": "https://www.picuki.com/profile/nike",
        "imginn": "https://imginn.com/nike/",
        "dumpor": "https://dumpoir.com/v/nike"
    }
    
    for name, v_url in viewers.items():
        try:
            r = requests.get(v_url, timeout=5, headers={'User-Agent': 'Mozilla/5.0'})
            print(f"{name}: {r.status_code} ({len(r.text)} bytes)")
        except Exception as e:
            print(f"{name} error: {e}")

if __name__ == "__main__":
    test_viewers()
