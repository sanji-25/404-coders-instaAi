"""
instagram_fetcher.py — 5-Strategy Instagram Data Extraction Waterfall

Priority order (fastest/most reliable first):
  1. Official Graph API + Business Discovery  (requires env config, no bans, real data)
  2. Private GraphQL with doc_id rotation     (fast, reverse-engineered, breaks occasionally)
  3. Playwright Stealth headless browser      (slow but hard to detect, full JS rendering)
  4. Private API / legacy endpoint            (often blocked, kept as quick fallback)
  5. HTML scrape → OG meta tag extraction     (always works, minimal data)
"""

import aiohttp
import re
import json
import os
import logging
import random
import asyncio
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse, parse_qs

# Global rate limiting to prevent IP bans
IG_SEMAPHORE = asyncio.Semaphore(int(os.environ.get('IG_MAX_CONCURRENT', 2)))

# ─── Constants ─────────────────────────────────────────────────────────────────

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0",
]

IG_APP_IDS = ["936619743392459", "1217981644879628"]
CACHE_TTL_HOURS = 6
GRAPH_API_VERSION = "v19.0"

# Known doc_ids for Instagram's internal GraphQL queries.
# These change every few weeks — update by inspecting Network tab in Chrome DevTools
# on www.instagram.com, filtering for "graphql/query", and noting the doc_id param.
# Set INSTAGRAM_GRAPHQL_DOC_IDS in .env to override (comma-separated list).
DEFAULT_DOC_IDS = [
    "17888483320059182",   # PolarisProfilePageContentQuery     (2024)
    "17863787143139730",   # PolarisQueryUsers                  (2024)
    "28479664088549426",   # ProfilePageQuery newer             (2025)
    "7085161894836989",    # IgWebDesktopFeedQuery              (2025)
]


# ─── System Configuration & Self-Repair ───────────────────────────────────────

async def _save_doc_id(db, doc_id: str):
    """Persist a newly discovered doc_id to the database."""
    if not db or not doc_id:
        return
    try:
        await db.system_config.update_one(
            {"key": "instagram_doc_ids"},
            {"$addToSet": {"values": doc_id}},
            upsert=True
        )
        logging.info(f"✨ [Self-Repair] Discovered and saved active doc_id: {doc_id}")
    except Exception as e:
        logging.error(f"Error saving doc_id: {e}")

async def _get_latest_doc_ids(db) -> list:
    """Retrieve all discovered doc_ids from the database."""
    if not db:
        return []
    try:
        config = await db.system_config.find_one({"key": "instagram_doc_ids"})
        return config.get('values', []) if config else []
    except Exception:
        return []

# ─── URL parsing ───────────────────────────────────────────────────────────────

def _extract_username(url: str) -> str:
    clean_url = url.split('?')[0].split('#')[0]
    match = re.search(r'instagram\.com/([^/?#\s]+)', clean_url)
    if not match:
        raise ValueError("Invalid Instagram URL")
    username = match.group(1).strip().rstrip('/')
    if username in ('p', 'reel', 'stories', 'explore', 'accounts', 'tv', 'ar'):
        raise ValueError("Not a profile URL")
    return username


def _extract_hashtags(text: str) -> list:
    return list(dict.fromkeys(re.findall(r'#(\w+)', text.lower())))


# ─── Shared data normalizer ────────────────────────────────────────────────────

def _build_result(
    bio='', full_name='', followers=0, following=0, post_count=0,
    website='', business_category='', video_ratio=0.0,
    profile_picture_url='', captions=None, hashtag_list=None,
    avg_likes=0, avg_comments=0, avg_video_views=0,
    total_likes=0, total_comments=0, engagement_rate=0, fetched_posts=0,
) -> dict:
    """Normalise all fields into the standard result envelope."""
    captions = captions or []
    hashtag_list = hashtag_list or []

    hashtag_freq: dict = {}
    for tag in hashtag_list:
        hashtag_freq[tag] = hashtag_freq.get(tag, 0) + 1
    top_hashtags = sorted(hashtag_freq, key=hashtag_freq.get, reverse=True)[:15]

    return {
        'bio': bio,
        'full_name': full_name,
        'followers': followers,
        'following': following,
        'post_count': post_count,
        'website': website,
        'business_category': business_category,
        'video_ratio': video_ratio,
        'profile_picture_url': profile_picture_url,
        'captions': '\n\n'.join(captions),
        'hashtags': ' '.join([f'#{t}' for t in top_hashtags]),
        'engagement_metrics': {
            'avg_likes': round(avg_likes, 2),
            'avg_comments': round(avg_comments, 2),
            'avg_video_views': round(avg_video_views, 2),
            'total_likes': total_likes,
            'total_comments': total_comments,
            'engagement_rate': round(engagement_rate, 2),
            'post_count': fetched_posts,
        },
        'success': True,
    }


def _parse_user_data(user_data: dict) -> dict:
    """Parse the standard Instagram GraphQL user object."""
    bio = user_data.get('biography', '')
    full_name = user_data.get('full_name', '')
    followers = user_data.get('edge_followed_by', {}).get('count', 0)
    following = user_data.get('edge_follow', {}).get('count', 0)
    profile_picture_url = user_data.get('profile_pic_url_hd', user_data.get('profile_pic_url', ''))
    total_post_count = user_data.get('edge_owner_to_timeline_media', {}).get('count', 0)

    website = ''
    for src in [user_data.get('bio_links', []), []]:
        if isinstance(src, list) and src:
            website = src[0].get('url', '')
            break
    if not website:
        website = user_data.get('external_url', '') or ''

    business_category = (
        user_data.get('category_name') or user_data.get('category') or
        user_data.get('business_category_name') or ''
    )

    edges = user_data.get('edge_owner_to_timeline_media', {}).get('edges', [])
    captions, all_hashtags = [], []
    total_likes = total_comments = total_video_views = video_posts = post_count = 0

    for edge in edges[:12]:
        node = edge.get('node', {})
        is_video = node.get('is_video', False)
        if is_video:
            video_posts += 1
        cap_edges = node.get('edge_media_to_caption', {}).get('edges', [])
        if cap_edges:
            text = cap_edges[0].get('node', {}).get('text', '')
            if text:
                if len(captions) < 8:
                    captions.append(text[:280])
                all_hashtags.extend(_extract_hashtags(text))
        total_likes += node.get('edge_liked_by', {}).get('count', 0)
        total_comments += node.get('edge_media_to_comment', {}).get('count', 0)
        total_video_views += node.get('video_view_count', 0) if is_video else 0
        post_count += 1

    avg_likes = total_likes / post_count if post_count else 0
    avg_comments = total_comments / post_count if post_count else 0
    avg_video_views = total_video_views / video_posts if video_posts else 0
    eng_rate = ((total_likes + total_comments) / (followers * post_count) * 100) if followers and post_count else 0

    return _build_result(
        bio=bio, full_name=full_name, followers=followers, following=following,
        post_count=total_post_count, website=website, business_category=business_category,
        video_ratio=round(video_posts / post_count, 2) if post_count else 0.0,
        profile_picture_url=profile_picture_url, captions=captions, hashtag_list=all_hashtags,
        avg_likes=avg_likes, avg_comments=avg_comments, avg_video_views=avg_video_views,
        total_likes=total_likes, total_comments=total_comments,
        engagement_rate=eng_rate, fetched_posts=post_count,
    )


# ─── Strategy 1: Official Graph API + Business Discovery ──────────────────────

async def _try_graph_api(session: aiohttp.ClientSession, username: str) -> dict | None:
    """
    Official Meta Business Discovery API. Zero ban risk.
    Requires: INSTAGRAM_ACCESS_TOKEN + INSTAGRAM_BUSINESS_ACCOUNT_ID in .env
    """
    access_token = os.environ.get('INSTAGRAM_ACCESS_TOKEN', '').strip()
    own_user_id = os.environ.get('INSTAGRAM_BUSINESS_ACCOUNT_ID', '').strip()
    if not access_token or not own_user_id:
        return None

    discovery_fields = 'id,name,biography,followers_count,follows_count,media_count,website,profile_picture_url,username,category'
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{own_user_id}"
    params = {
        "fields": f"business_discovery.fields({discovery_fields})",
        "access_token": access_token,
        "username": username,
    }

    try:
        async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            data = await resp.json()
            if resp.status != 200 or 'error' in data:
                err = data.get('error', {})
                logging.warning(f"[Graph API] @{username}: [{err.get('code')}] {err.get('message', resp.status)}")
                return None

            bd = data.get('business_discovery', {})
            if not bd:
                return None

            target_id = bd.get('id')
            followers = bd.get('followers_count', 0)
            captions, all_hashtags = [], []
            total_likes = total_comments = video_posts = fetched = 0

            if target_id:
                media_url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{target_id}/media"
                async with session.get(media_url, params={
                    "fields": "caption,media_type,timestamp,like_count,comments_count",
                    "access_token": access_token,
                    "limit": 12,
                }, timeout=aiohttp.ClientTimeout(total=10)) as mr:
                    if mr.status == 200:
                        for item in (await mr.json()).get('data', []):
                            fetched += 1
                            if item.get('media_type') in ('VIDEO', 'REELS'):
                                video_posts += 1
                            cap = item.get('caption', '')
                            if cap:
                                if len(captions) < 8:
                                    captions.append(cap[:280])
                                all_hashtags.extend(_extract_hashtags(cap))
                            total_likes += item.get('like_count', 0)
                            total_comments += item.get('comments_count', 0)

            avg_l = total_likes / fetched if fetched else 0
            avg_c = total_comments / fetched if fetched else 0
            eng = (total_likes + total_comments) / (followers * fetched) * 100 if followers and fetched else 0

            return _build_result(
                bio=bd.get('biography', ''), full_name=bd.get('name', ''),
                followers=followers, following=bd.get('follows_count', 0),
                post_count=bd.get('media_count', 0), website=bd.get('website', '') or '',
                business_category=bd.get('category', ''),
                video_ratio=round(video_posts / fetched, 2) if fetched else 0.0,
                profile_picture_url=bd.get('profile_picture_url', ''),
                captions=captions, hashtag_list=all_hashtags,
                avg_likes=avg_l, avg_comments=avg_c, avg_video_views=0,
                total_likes=total_likes, total_comments=total_comments,
                engagement_rate=eng, fetched_posts=fetched,
            )
    except Exception as e:
        logging.warning(f"[Graph API] exception for @{username}: {e}")
    return None


# ─── Strategy 2: Private GraphQL with doc_id rotation ─────────────────────────

async def _try_private_graphql(session: aiohttp.ClientSession, username: str, db=None) -> dict | None:
    """
    Strategy 2: Private GraphQL with dynamic doc_id rotation.
    Combines hardcoded defaults with IDs discovered and saved to DB.
    """
    # 1. Start with hardcoded defaults
    doc_ids = list(DEFAULT_DOC_IDS)
    
    # 2. Add env-overrides if present
    env_ids = os.environ.get('INSTAGRAM_GRAPHQL_DOC_IDS', '').split(',')
    doc_ids.extend([id.strip() for id in env_ids if id.strip()])
    
    # 3. Add dynamically discovered IDs from DB (Self-Repair)
    discovered_ids = await _get_latest_doc_ids(db)
    doc_ids = list(dict.fromkeys(discovered_ids + doc_ids)) # Combine and dedupe

    ua = random.choice(USER_AGENTS)

    # Step 1: resolve username → numeric user_id (needed for GraphQL variables)
    headers_json = {
        'User-Agent': ua,
        'x-ig-app-id': random.choice(IG_APP_IDS),
        'Accept': 'application/json',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://www.instagram.com/',
    }
    user_id = None
    try:
        profile_url = f"https://i.instagram.com/api/v1/users/web_profile_info/?username={username}"
        async with session.get(profile_url, headers=headers_json, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status == 200:
                data = await resp.json()
                user_id = data.get('data', {}).get('user', {}).get('id')
            else:
                logging.warning(f"[Private GraphQL] user_id lookup failed ({resp.status}) for @{username}")
    except Exception as e:
        logging.warning(f"[Private GraphQL] user_id lookup error: {e}")

    if not user_id:
        return None

    # Step 2: try each doc_id until one works
    headers_gql = {
        'User-Agent': ua,
        'x-ig-app-id': random.choice(IG_APP_IDS),
        'x-requested-with': 'XMLHttpRequest',
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Referer': f'https://www.instagram.com/{username}/',
        'Origin': 'https://www.instagram.com',
    }

    for doc_id in doc_ids:
        variables = json.dumps({"id": user_id, "first": 12, "render_surface": "PROFILE"})
        try:
            async with session.post(
                "https://www.instagram.com/graphql/query/",
                data={"doc_id": doc_id, "variables": variables},
                headers=headers_gql,
                timeout=aiohttp.ClientTimeout(total=12),
            ) as resp:
                if resp.status != 200:
                    continue
                # Instagram may return 200 but with HTML (challenge required)
                ct = resp.headers.get('content-type', '')
                if 'json' not in ct:
                    continue
                data = await resp.json()
                user_data = (
                    data.get('data', {}).get('user') or
                    data.get('data', {}).get('xdt_api__v1__users__web_profile_info__connection', {}).get('user')
                )
                if user_data:
                    logging.info(f"[Private GraphQL] @{username} — doc_id {doc_id} worked")
                    return _parse_user_data(user_data)
        except Exception as e:
            logging.warning(f"[Private GraphQL] doc_id {doc_id} error for @{username}: {e}")
            continue

    return None


# ─── Strategy 3: Playwright Stealth headless browser ──────────────────────────

# Stealth evasion init script — patches all common bot-detection signals
_STEALTH_INIT_SCRIPT = """
() => {
  // 1. Remove webdriver flag
  Object.defineProperty(navigator, 'webdriver', { get: () => false });

  // 2. Standard plugin list (bots usually have 0)
  Object.defineProperty(navigator, 'plugins', {
    get: () => [1, 2, 3, 4, 5],
  });

  // 3. Languages that look human
  Object.defineProperty(navigator, 'languages', {
    get: () => ['en-US', 'en'],
  });

  // 4. Chrome runtime object (headless Chrome lacks this)
  window.chrome = { runtime: {} };

  // 5. Correct permissions.query response
  const originalQuery = window.navigator.permissions.query;
  window.navigator.permissions.query = (parameters) =>
    parameters.name === 'notifications'
      ? Promise.resolve({ state: Notification.permission })
      : originalQuery(parameters);

  // 6. Spoof screen resolution
  Object.defineProperty(screen, 'width',  { get: () => 1920 });
  Object.defineProperty(screen, 'height', { get: () => 1080 });
}
"""


async def _try_playwright_stealth(username: str, db=None) -> dict | None:
    """
    Headless Chromium with stealth evasions. Intercepts Instagram's internal
    API response directly from the network rather than parsing HTML.

    Slowest strategy (~5-15s) but hardest to block — executes full JS/cookies
    exactly like a real browser session.

    Tip: Set PLAYWRIGHT_PROXY=http://user:pass@residential-proxy:port in .env
    to use a residential proxy and avoid server IP blocks.
    """
    try:
        from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
        try:
            from playwright_stealth import stealth_async
            _stealth_available = True
        except ImportError:
            _stealth_available = False
    except ImportError:
        logging.warning("[Playwright] playwright not installed — skipping strategy")
        return None

    proxy_url = os.environ.get('PLAYWRIGHT_PROXY', '').strip() or None
    proxy_config = {"server": proxy_url} if proxy_url else None

    captured: dict = {}

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox", "--disable-setuid-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
            ],
        )
        context = await browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            viewport={"width": 1280, "height": 800},
            locale="en-US",
            timezone_id="America/New_York",
            proxy=proxy_config,
        )

        # Inject stealth patches into every page before any scripts run
        await context.add_init_script(_STEALTH_INIT_SCRIPT)

        page = await context.new_page()

        if _stealth_available:
            await stealth_async(page)

        # Intercept the internal API response Instagram fires when loading a profile
        async def handle_response(response):
            try:
                url = response.url
                if 'api/v1/users/web_profile_info' in url and response.status == 200:
                    data = await response.json()
                    user_data = data.get('data', {}).get('user')
                    if user_data and not captured.get('data'):
                        captured['data'] = user_data
                        captured['source'] = 'web_profile_info'
                elif 'graphql/query' in url and response.status == 200:
                    # Sniff doc_id for self-repair
                    parsed = urlparse(url)
                    qs = parse_qs(parsed.query)
                    if 'doc_id' in qs:
                        new_id = qs['doc_id'][0]
                        asyncio.create_task(_save_doc_id(db, new_id))

                    ct = response.headers.get('content-type', '')
                    if 'json' in ct:
                        data = await response.json()
                        user_data = data.get('data', {}).get('user')
                        if user_data and not captured.get('data'):
                            captured['data'] = user_data
                            captured['source'] = 'graphql'
            except Exception:
                pass

        page.on("response", handle_response)

        try:
            await page.goto(
                f"https://www.instagram.com/{username}/",
                wait_until="domcontentloaded",
                timeout=20000,
            )

            # Human-like: random pause for JS to execute API calls
            await asyncio.sleep(2 + random.random() * 2)

            # Gentle scroll to trigger lazy-loaded content
            await page.evaluate("window.scrollBy(0, 400)")
            await asyncio.sleep(1)

        except PlaywrightTimeout:
            logging.warning(f"[Playwright] page load timeout for @{username}")
        except Exception as e:
            logging.warning(f"[Playwright] navigation error for @{username}: {e}")
        finally:
            await browser.close()

    if captured.get('data'):
        logging.info(f"[Playwright] @{username} — captured via {captured.get('source')}")
        return _parse_user_data(captured['data'])

    logging.warning(f"[Playwright] no data captured for @{username}")
    return None


# ─── Strategy 4: Legacy private API ───────────────────────────────────────────

async def _try_web_profile_info(session: aiohttp.ClientSession, username: str) -> dict | None:
    url = f"https://i.instagram.com/api/v1/users/web_profile_info/?username={username}"
    headers = {
        'User-Agent': random.choice(USER_AGENTS),
        'x-ig-app-id': random.choice(IG_APP_IDS),
        'Accept': 'application/json',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://www.instagram.com/',
        'Origin': 'https://www.instagram.com',
    }
    try:
        async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=12)) as resp:
            if resp.status == 200:
                data = await resp.json()
                user_data = data.get('data', {}).get('user')
                if user_data:
                    return _parse_user_data(user_data)
            logging.warning(f"[web_profile_info] {resp.status} for @{username}")
    except Exception as e:
        logging.warning(f"[web_profile_info] error for @{username}: {e}")
    return None


# ─── Strategy 5: HTML scrape + OG meta tags ───────────────────────────────────

async def _try_html_scrape(session: aiohttp.ClientSession, username: str) -> dict | None:
    url = f"https://www.instagram.com/{username}/"
    headers = {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://www.google.com/',
        'Upgrade-Insecure-Requests': '1',
        'Cache-Control': 'max-age=0',
    }
    try:
        async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=10), allow_redirects=True) as resp:
            # If 401 or 302/404, we might be blocked, but we'll try to parse whatever we got
            html = await resp.text()
            
            if resp.status != 200:
                logging.debug(f"[HTML scrape] Non-200 status ({resp.status}) for @{username}, attempting meta-tag recovery anyway.")

            for pattern in [
                r'window\.__additionalDataLoaded\s*\(\s*["\']profile["\'],\s*(\{.*?\})\s*\)',
                r'window\._sharedData\s*=\s*(\{.*?\})\s*;',
            ]:
                m = re.search(pattern, html, re.DOTALL)
                if m:
                    try:
                        data = json.loads(m.group(1))
                        u = (
                            data.get('graphql', {}).get('user') or
                            data.get('user') or
                            data.get('entry_data', {}).get('ProfilePage', [{}])[0].get('graphql', {}).get('user')
                        )
                        if u:
                            return _parse_user_data(u)
                    except Exception:
                        pass

            # Always-available fallback: meta tags
            return _parse_meta_tags(html, username)
    except Exception as e:
        logging.warning(f"[HTML scrape] error for @{username}: {e}")
    return None


def _parse_meta_tags(html: str, username: str) -> dict | None:
    desc_m = re.search(r'<meta\s+(?:name="description"|property="og:description")\s+content="([^"]+)"', html, re.IGNORECASE)
    title_m = re.search(r'<meta\s+property="og:title"\s+content="([^"]+)"', html, re.IGNORECASE)
    image_m = re.search(r'<meta\s+property="og:image"\s+content="([^"]+)"', html, re.IGNORECASE)

    full_name, followers, bio = '', 0, ''
    if title_m:
        nm = re.match(r'^([^(@]+)', title_m.group(1))
        if nm:
            full_name = nm.group(1).strip()
    if desc_m:
        desc = desc_m.group(1)
        # Optimized regex for English, Spanish, French, and common numeric formats
        follower_patterns = [
            r'([\d,.]+\s*[KkMmBbn]?(?:illion|illi)?)\s*Followers',
            r'([\d,.]+\s*[KkMmBbn]?(?:illion|illi)?)\s*Seguidores',
            r'([\d,.]+\s*[KkMmBbn]?(?:illion|illi)?)\s*Abonnés'
        ]
        
        for pattern in follower_patterns:
            fm = re.search(pattern, desc, re.IGNORECASE)
            if fm:
                raw = fm.group(1).replace(',', '').lower().strip()
                try:
                    if 'm' in raw: followers = int(float(raw.replace('m', '').replace('illion', '').strip()) * 1_000_000)
                    elif 'b' in raw or 'n' in raw: followers = int(float(raw.replace('b', '').replace('n', '').replace('illion', '').strip()) * 1_000_000_000)
                    elif 'k' in raw: followers = int(float(raw.replace('k', '').strip()) * 1_000)
                    else: followers = int(float(raw))
                    break # Found it!
                except (ValueError, TypeError):
                    pass
        bm = re.search(r'\d+ Posts?\s*-\s*(.+)', desc)
        if bm:
            bio = bm.group(1).strip()

    if full_name or followers or bio:
        logging.info(f"[Meta tags] @{username}: name='{full_name}', followers={followers:,}")
        return _build_result(
            bio=bio, full_name=full_name, followers=followers,
            profile_picture_url=image_m.group(1) if image_m else '',
        )
    return None


# ─── Main entry point ──────────────────────────────────────────────────────────

async def fetch_instagram_data(url: str, db=None) -> dict:
    """
    4-strategy waterfall with caching. Each request:
      1. Returns cached result if fresh
      2. Tries Graph API (if configured)
      3. Tries Private GraphQL (doc_id rotation)
      4. Tries Playwright stealth browser (if playwright installed)
      5. Tries legacy private API
      6. Falls back to HTML scrape + meta tags
    """
    try:
        username = _extract_username(url)
    except ValueError as e:
        return {"error": str(e), "success": False}

    # ── Cache ──────────────────────────────────────────────────────────────────
    if db is not None:
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=CACHE_TTL_HOURS)).isoformat()
        cached = await db.instagram_cache.find_one(
            {"username": username, "fetched_at": {"$gte": cutoff}},
            {"_id": 0},
        )
        if cached and cached.get("data"):
            logging.info(f"[Cache] @{username}")
            return cached["data"]

    # ── Strategy waterfall ─────────────────────────────────────────────────────
    # Graph API is always first (if configured). Others are shuffled to avoid rate-limit patterns.
    sync_strategies = [_try_web_profile_info, _try_html_scrape]
    random.shuffle(sync_strategies)

    ordered = [
        ("Graph API",        lambda s, u: _try_graph_api(s, u)),
        ("Private GraphQL",  lambda s, u: _try_private_graphql(s, u, db)),
        ("Playwright",       lambda s, u: _try_playwright_stealth(u, db)),
        *[(f.__name__, f) for f in sync_strategies],
    ]

    async with IG_SEMAPHORE:
        async with aiohttp.ClientSession() as session:
            for idx, (name, strategy) in enumerate(ordered):
                try:
                    result = await strategy(session, username)
                except Exception as e:
                    logging.warning(f"[{name}] unhandled error for @{username}: {e}")
                    result = None

                if result and result.get('success'):
                    # ── Cache successful result ────────────────────────────────────
                    if db is not None:
                        await db.instagram_cache.update_one(
                            {"username": username},
                            {"$set": {
                                "username": username,
                                "data": result,
                                "fetched_at": datetime.now(timezone.utc).isoformat(),
                                "strategy_used": name,
                            }},
                            upsert=True,
                        )
                    logging.info(
                        f"[{name}] @{username}: {result.get('followers', 0):,} followers, "
                        f"{result.get('post_count', 0)} posts"
                    )
                    return result

                # Progressive backoff — skip delay before Playwright (it has its own)
                if idx < len(ordered) - 1 and name != "Playwright":
                    await asyncio.sleep(0.4 + idx * 0.3 + random.random() * 0.4)

    logging.warning(f"All strategies failed for @{username}")
    return {"error": "All fetch strategies failed", "success": False}
