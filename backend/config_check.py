import os
import aiohttp
import asyncio
import logging
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

async def check_graph_api():
    """Verify Instagram Graph API credentials and permissions."""
    token = os.environ.get('INSTAGRAM_ACCESS_TOKEN', '').strip()
    biz_id = os.environ.get('INSTAGRAM_BUSINESS_ACCOUNT_ID', '').strip()

    async with aiohttp.ClientSession() as session:
        # 1. Check Instagram Graph API
        if not token:
            logging.error("❌ INSTAGRAM_ACCESS_TOKEN missing in .env")
        elif not biz_id:
            logging.error("❌ INSTAGRAM_BUSINESS_ACCOUNT_ID missing in .env")
        else:
            logging.info(f"Checking credentials for Business ID: {biz_id}...")
            # Check Token Validity & Scopes
            debug_url = f"https://graph.facebook.com/debug_token?input_token={token}&access_token={token}"
            try:
                async with session.get(debug_url) as resp:
                    data = await resp.json()
                    if 'error' in data:
                        logging.error(f"❌ Invalid Token: {data['error'].get('message')}")
                    else:
                        scopes = data.get('data', {}).get('scopes', [])
                        logging.info(f"✅ Token is valid. Scopes: {', '.join(scopes)}")
            except Exception as e:
                logging.error(f"Backend error checking token: {e}")

            # Check Business Discovery capability
            discovery_url = f"https://graph.facebook.com/v19.0/{biz_id}"
            params = {"fields": "business_discovery.fields(id,username,followers_count)", "access_token": token, "username": "instagram"}
            try:
                async with session.get(discovery_url, params=params) as resp:
                    data = await resp.json()
                    if resp.status == 200 and 'business_discovery' in data:
                        logging.info("✅ Business Discovery check passed.")
                    else:
                        logging.error(f"❌ Business Discovery failed.")
            except Exception as e:
                logging.error(f"Discovery check error: {e}")

        # 2. Check Hugging Face Cloud (Intent Guard)
        hf_token = os.environ.get('HUGGINGFACE_API_KEY', '').strip()
        if not hf_token:
            logging.warning("⚠️ HUGGINGFACE_API_KEY missing. Intent Guard is DISABLED.")
        else:
            hf_url = "https://router.huggingface.co/v1/chat/completions"
            headers = {"Authorization": f"Bearer {hf_token}"}
            payload = {
                "model": "moonshotai/Kimi-K2-Instruct-0905:groq",
                "messages": [{"role": "user", "content": "Test analysis."}],
                "max_tokens": 10
            }
            try:
                async with session.post(hf_url, headers=headers, json=payload) as resp:
                    if resp.status == 200:
                        logging.info("✅ Hugging Face Inference API check passed.")
                    else:
                        err_msg = await resp.text()
                        logging.error(f"❌ Hugging Face API check failed: {resp.status} - {err_msg}")
            except Exception as e:
                logging.error(f"Hugging Face check error: {e}")

        # 3. Check Hugging Face Router (Real AI)
        hfr_token = os.environ.get('HF_TOKEN', '').strip()
        if not hfr_token:
            logging.warning("⚠️ HF_TOKEN missing. Real AI analysis will fail.")
        else:
            hfr_url = "https://router.huggingface.co/v1/chat/completions"
            headers = {"Authorization": f"Bearer {hfr_token}"}
            payload = {
                "model": "moonshotai/Kimi-K2-Instruct-0905:groq",
                "messages": [{"role": "user", "content": "Test analysis."}],
                "max_tokens": 10
            }
            try:
                async with session.post(hfr_url, headers=headers, json=payload) as resp:
                    if resp.status == 200:
                        logging.info("✅ Hugging Face Router API check passed.")
                    else:
                        err_msg = await resp.text()
                        logging.error(f"❌ Hugging Face Router API check failed: {resp.status} - {err_msg}")
            except Exception as e:
                logging.error(f"Hugging Face Router check error: {e}")

if __name__ == "__main__":
    asyncio.run(check_graph_api())
