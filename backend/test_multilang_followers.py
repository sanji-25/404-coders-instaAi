import asyncio
from instagram_fetcher import _parse_meta_tags

def test_multilang_followers():
    print("Testing Multi-Language Follower Extraction...")
    
    scenarios = [
        {"desc": "Nike: 306M Followers, 1 Following...", "lang": "English", "expected": 306000000},
        {"desc": "Messi: 500M Seguidores, 2 Following...", "lang": "Spanish", "expected": 500000000},
        {"desc": "Zidane: 33M Abonnés, 0 Following...", "lang": "French", "expected": 330000000},
        {"desc": "Test: 1,500 Followers...", "lang": "Comma format", "expected": 1500}
    ]
    
    for s in scenarios:
        html = f'<meta property="og:description" content="{s["desc"]}">'
        res = _parse_meta_tags(html, "test")
        followers = res['followers'] if res else 0
        
        if followers == s['expected']:
            print(f"[OK] {s['lang']}: Found {followers}")
        else:
            print(f"[FAIL] {s['lang']}: Expected {s['expected']}, got {followers}")

if __name__ == "__main__":
    test_multilang_followers()
