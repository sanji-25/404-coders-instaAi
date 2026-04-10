"""
accuracy_test.py — Live analysis quality test for InstaAI

Tests the full pipeline end-to-end: fetch → enrich → analyze
Tries multiple real public Instagram profiles and scores accuracy.
"""

import asyncio
import sys
import os
import json
import time
import argparse

# Must be set before importing fetcher
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/backend')

import aiohttp

parser = argparse.ArgumentParser()
parser.add_argument('--simulate', action='store_true', help='Use mock data to verify enrichment/AI logic')
args, unknown = parser.parse_known_args()
SIMULATE = args.simulate

BASE = "http://localhost:8000/api"

TEST_PROFILES = [
    {
        "url": "https://www.instagram.com/nike/",
        "expected_name_contains": "Nike",
        "expected_category": "B2C",
        "expected_followers_min_k": 300,   # Nike has 300M+  
        "known_tags": ["sport", "fashion", "fitness"],
    },
    {
        "url": "https://www.instagram.com/shopify/",
        "expected_name_contains": "Shopify",
        "expected_category": "B2B",
        "expected_followers_min_k": 500,
        "known_tags": ["ecommerce", "business", "entrepreneur"],
    },
    {
        "url": "https://www.instagram.com/natgeo/",
        "expected_name_contains": "National Geographic",
        "expected_category": "B2C",
        "expected_followers_min_k": 100000,
        "known_tags": ["photography", "nature", "science"],
    },
]

SEPARATOR = "-" * 65


def score(val, reason):
    return {"pass": val, "reason": reason}


def fmt_followers(v):
    if not v or v == "N/A":
        return "N/A"
    return str(v)


def evaluate_result(result: dict, expected: dict) -> dict:
    checks = {}

    # 1. Business name accuracy
    name = result.get("business_name", "")
    checks["business_name"] = score(
        expected["expected_name_contains"].lower() in name.lower(),
        f"Got '{name}', expected to contain '{expected['expected_name_contains']}'"
    )

    # 2. Category accuracy
    cat = result.get("category", "")
    checks["category"] = score(
        cat == expected["expected_category"],
        f"Got '{cat}', expected '{expected['expected_category']}'"
    )

    # 3. Follower count is not a seed/fake (~X,XXX pattern)
    fc = result.get("followers_count", "N/A")
    is_fake = str(fc).startswith("~")
    checks["followers_real"] = score(
        not is_fake,
        f"followers_count='{fc}' — {'⚠ seeded estimate' if is_fake else 'real fetched value'}"
    )

    # 4. Bio was actually fetched
    bio = result.get("business_description", "")
    has_bio = (
        "API limitations" not in bio and
        "unverified social profile" not in bio and
        len(bio) > 30
    )
    checks["description_quality"] = score(
        has_bio,
        f"Description: '{bio[:80]}...'"
    )

    # 5. Service tags are specific (not just "General Brand Presence")
    tags = result.get("service_tags", [])
    tag_names = [t.get("name", "") for t in tags]
    specific_tags = [t for t in tag_names if t != "General Brand Presence"]
    checks["service_tags"] = score(
        len(specific_tags) >= 1,
        f"Tags: {tag_names}"
    )

    # 6. Business score in reasonable range
    bs = result.get("business_score", 0)
    checks["business_score"] = score(
        5.0 <= bs <= 9.8,
        f"Score: {bs}/10"
    )

    # 7. Interest level not universally "Low" for big brands
    il = result.get("interest_level", "")
    checks["interest_level"] = score(
        il in ("High", "Medium"),
        f"Interest: '{il}'"
    )

    # 8. Has recommendations
    recs = result.get("recommendations", [])
    checks["recommendations"] = score(
        len(recs) >= 2,
        f"{len(recs)} recommendations"
    )

    passed = sum(1 for c in checks.values() if c["pass"])
    total = len(checks)

    return {"checks": checks, "score": f"{passed}/{total}", "passed": passed, "total": total}


async def run_analysis(session: aiohttp.ClientSession, profile: dict) -> tuple:
    url = profile["url"]
    print(f"\n{SEPARATOR}")
    print(f"  Testing: {url}")
    print(SEPARATOR)

    t0 = time.time()
    try:
        async with session.post(
            f"{BASE}/analyze",
            json={"profile": {"url": url, "auto_fetch": True}, "mock_data": SIMULATE},
            timeout=aiohttp.ClientTimeout(total=60),
        ) as resp:

            elapsed = round(time.time() - t0, 1)
            if resp.status != 200:
                print(f"  [FAIL] HTTP {resp.status} in {elapsed}s")
                return None, profile

            result = await resp.json()
            print(f"  [PASS] Response in {elapsed}s")
            return result, profile

    except asyncio.TimeoutError:
        print(f"  [FAIL] Timeout after 60s")
        return None, profile
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        return None, profile


def print_result(result: dict, profile: dict):
    print(f"\n  ANALYSIS OUTPUT:")
    print(f"  Business Name  : {result.get('business_name', 'N/A')}")
    print(f"  Category       : {result.get('category', 'N/A')}")
    print(f"  Followers      : {result.get('followers_count', 'N/A')}")
    print(f"  Interest Level : {result.get('interest_level', 'N/A')}")
    print(f"  Business Score : {result.get('business_score', 'N/A')}/10")
    print(f"  CRM Score      : {result.get('crm_lead_score', 'N/A')}/100")

    desc = result.get("business_description", "")
    print(f"  Description    : {desc[:100]}{'...' if len(desc) > 100 else ''}")

    tags = result.get("service_tags", [])
    tag_str = ", ".join([f"{t.get('name')} ({t.get('confidence')})" for t in tags[:4]])
    print(f"  Service Tags   : {tag_str or 'None'}")

    themes = result.get("content_themes", [])
    print(f"  Themes         : {', '.join(themes[:4]) or 'None'}")

    insight = result.get("ai_insight", "")
    print(f"\n  AI Insight     : {insight[:120]}{'...' if len(insight) > 120 else ''}")

    recs = result.get("recommendations", [])
    print(f"\n  Recommendations ({len(recs)}):")
    for i, r in enumerate(recs[:3], 1):
        print(f"    {i}. {r[:90]}")

    em = result.get("engagement_metrics", {})
    if em and em.get("post_count", 0) > 0:
        print(f"\n  Engagement     : {em.get('engagement_rate', 0):.2f}% rate, "
              f"{em.get('avg_likes', 0):,.0f} avg likes, "
              f"{em.get('post_count', 0)} posts sampled")


def print_evaluation(evaluation: dict, profile: dict):
    print(f"\n  ACCURACY EVALUATION:")
    for name, check in evaluation["checks"].items():
        icon = "  [PASS]" if check["pass"] else "  [FAIL]"
        print(f"{icon}  {name:<24} {check['reason']}")

    score = evaluation["score"]
    pct = round(evaluation["passed"] / evaluation["total"] * 100)
    bar = "#" * (pct // 10) + "-" * (10 - pct // 10)
    print(f"\n  Score: {score} ({pct}%) [{bar}]")


async def main():
    print("\n" + "=" * 65)
    print("  InstaAI - Live Analysis Accuracy Test")
    print("  Strategy: 5-strategy waterfall (Playwright -> GraphQL -> scrape)")
    print("=" * 65)

    summary = []

    connector = aiohttp.TCPConnector(limit=1)  # sequential to avoid rate limits
    async with aiohttp.ClientSession(connector=connector) as session:
        for profile in TEST_PROFILES:
            result, profile_data = await run_analysis(session, profile)

            if result is None:
                print("  Skipping evaluation — no response.")
                summary.append({"url": profile["url"], "passed": 0, "total": 8})
                continue

            print_result(result, profile_data)
            evaluation = evaluate_result(result, profile_data)
            print_evaluation(evaluation, profile_data)
            summary.append({
                "url": profile["url"],
                "passed": evaluation["passed"],
                "total": evaluation["total"],
            })

            # Avoid hammering the server between tests
            print(f"\n  Waiting 3s before next profile...")
            await asyncio.sleep(3)

    # ── Final summary ─────────────────────────────────────────────────────────
    print(f"\n{'=' * 65}")
    print("  OVERALL ACCURACY SUMMARY")
    print(f"{'=' * 65}")
    total_passed = total_checks = 0
    for s in summary:
        pct = round(s["passed"] / s["total"] * 100) if s["total"] else 0
        label = s["url"].split("instagram.com/")[1].rstrip("/")
        icon = "[PASS]" if pct >= 75 else "[WARN] " if pct >= 50 else "[FAIL]"
        print(f"  {icon}  @{label:<20} {s['passed']}/{s['total']} ({pct}%)")
        total_passed += s["passed"]
        total_checks += s["total"]

    overall = round(total_passed / total_checks * 100) if total_checks else 0
    print(f"\n  Overall: {total_passed}/{total_checks} checks passed ({overall}%)")

    if overall >= 80:
        print("  🏆 EXCELLENT — Analysis engine is production-ready")
    elif overall >= 60:
        print("  ✅ GOOD — Minor improvements possible (configure Graph API for real data)")
    elif overall >= 40:
        print("  ⚠️  FAIR — Instagram blocking most scraping; configure INSTAGRAM_ACCESS_TOKEN")
    else:
        print("  ❌ POOR — All scraping blocked; Graph API token required")

    print()


if __name__ == "__main__":
    asyncio.run(main())
