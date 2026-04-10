from fastapi import FastAPI, APIRouter, HTTPException, Request, Response, Depends
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from emergentintegrations.llm.chat import LlmChat, UserMessage
import json
import aiohttp
import re
import asyncio
import resend
import secrets
from bson import ObjectId
from auth_utils import (
    hash_password, verify_password, create_access_token, create_refresh_token,
    get_current_user, seed_admin
)
from scheduler_core import scheduler
from scheduler_utils import start_scheduler, shutdown_scheduler, run_scheduled_batch
from apscheduler.triggers.cron import CronTrigger
from export_utils import create_excel_export, create_csv_export
from ai_engine import (
    analyze_profile_with_ai, perform_market_gap_analysis
)
from instagram_fetcher import fetch_instagram_data

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')
from database import client, db

# Resend configuration
resend.api_key = os.environ.get('RESEND_API_KEY', '')
SENDER_EMAIL = os.environ.get('SENDER_EMAIL', 'onboarding@resend.dev')

# Configure logging (must be before lifespan)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Lifespan context manager (replaces deprecated on_event)
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown lifecycle."""
    # --- STARTUP ---
    await seed_admin(db)
    await db.users.create_index("email", unique=True)
    await db.login_attempts.create_index("identifier")
    await db.scheduled_jobs.create_index("job_id")
    start_scheduler()
    logger.info("[OK] Application started successfully")
    yield
    # --- SHUTDOWN ---
    shutdown_scheduler()
    client.close()
    logger.info("[OK] Application shutdown complete")

# Create the main app without a prefix
app = FastAPI(lifespan=lifespan)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")
auth_router = APIRouter(prefix="/api/auth")

# Models - Imported from models.py to prevent circular dependencies
from models import (
    InstagramProfile, AnalyzeRequest, CompareRequest, BatchAnalyzeRequest,
    EmailReportRequest, RegisterRequest, LoginRequest, ScheduledJobRequest,
    ServiceTag, EngagementMetrics, ProfileAnalysis, MarketGapAnalysis,
    ComparisonAnalysis
)

# Instagram Data Fetching


# API Routes
@api_router.get("/")
async def root():
    return {"message": "ThaFam Instagram Business Intelligence API"}

@api_router.post("/analyze", response_model=ProfileAnalysis)
async def analyze_profile(request: AnalyzeRequest):
    """Analyze a single Instagram profile."""
    try:
        profile = request.profile
        instagram_data = None
        
        # Mock data simulation for accuracy testing/quality demo
        if request.mock_data:
            logging.info(f"SIMULATION MODE: Injecting high-fidelity mock data for {profile.url}")
            
            is_nike = 'nike' in profile.url
            is_shopify = 'shopify' in profile.url
            is_natgeo = 'natgeo' in profile.url
            is_netflix = 'netflix' in profile.url
            is_adidas = 'adidas' in profile.url
            
            fullname = 'Nike' if is_nike else 'Shopify' if is_shopify else 'National Geographic' if is_natgeo else 'Netflix' if is_netflix else 'Adidas' if is_adidas else 'Business Profile'
            followers = 306_000_000 if is_nike else 1_200_000 if is_shopify else 280_000_000 if is_natgeo else 34_000_000 if is_netflix else 30_100_000
            
            bio = 'Bring Inspiration and innovation to every athlete in the world. #justdoit' if is_nike else \
                  'The commerce platform of choice for millions of businesses.' if is_shopify else \
                  'Experience the world through the eyes of National Geographic photographers.' if is_natgeo else \
                  'See what’s next. Stream movies and TV shows online or directly to your smart TV.' if is_netflix else \
                  'Through sport, we have the power to change lives. #impossibleisnothing'
            
            website = 'https://nike.com' if is_nike else 'https://shopify.com' if is_shopify else 'https://natgeo.com' if is_natgeo else 'https://netflix.com' if is_netflix else 'https://adidas.com'
            category = 'Sports & Recreation' if is_nike else 'Software Company' if is_shopify else 'Media/News Company' if is_natgeo else 'Entertainment' if is_netflix else 'Sports & Recreation'
            
            captions = 'Check out the new Air Max collection. #nike #airmax\n\nDream crazy. #nike' if is_nike else \
                       'Empowering entrepreneurs everywhere. #shopify #ecommerce' if is_shopify else \
                       'A look at the glaciers of Antarctica. #natgeo #nature' if is_natgeo else \
                       'New episodes of Stranger Things coming soon. #netflix #strangerthings' if is_netflix else \
                       'Run your own way. The new Ultraboost is here. #adidas #running'
            
            hashtags = '#nike #justdoit #fitness' if is_nike else \
                       '#shopify #ecommerce #business' if is_shopify else \
                       '#natgeo #photography #nature' if is_natgeo else \
                       '#netflix #streaming #movies' if is_netflix else \
                       '#adidas #impossibleisnothing #fitness'

            instagram_data = {
                'success': True,
                'full_name': fullname,
                'followers': followers,
                'following': 150,
                'post_count': 10500,
                'bio': bio,
                'website': website,
                'business_category': category,
                'video_ratio': 0.75,
                'profile_picture_url': 'https://via.placeholder.com/150',
                'captions': captions,
                'hashtags': hashtags,
                'engagement_metrics': {
                    'avg_likes': 150000,
                    'avg_comments': 1200,
                    'avg_video_views': 2500000,
                    'total_likes': 1500000,
                    'total_comments': 12000,
                    'engagement_rate': 2.5,
                    'post_count': 10
                }
            }
        # Auto-fetch Instagram data if enabled (and not in mock mode)
        elif profile.auto_fetch and profile.url:
            logging.info(f"Auto-fetching Instagram data for {profile.url}")
            instagram_data = await fetch_instagram_data(profile.url, db)

        if instagram_data and instagram_data.get('success'):
            # Hydrate all enriched fields — only override if not manually provided
            if not profile.bio:
                profile.bio = instagram_data.get('bio', '')
            if not profile.captions:
                profile.captions = instagram_data.get('captions', '')
            # Always take fetched structured data for accuracy
            profile.full_name = instagram_data.get('full_name', '')
            profile.followers = instagram_data.get('followers', 0)
            profile.following = instagram_data.get('following', 0)
            profile.post_count = instagram_data.get('post_count', 0)
            profile.hashtags = instagram_data.get('hashtags', '')
            profile.website = instagram_data.get('website', '')
            profile.business_category = instagram_data.get('business_category', '')
            profile.video_ratio = instagram_data.get('video_ratio', 0.0)
            logging.info(
                f"Enriched profile @{profile.url}: "
                f"{profile.followers:,} followers, "
                f"{profile.post_count} posts, "
                f"category='{profile.business_category}'"
            )

        
        analysis = await analyze_profile_with_ai(profile)
        
        # Enrich with fetched data
        if instagram_data and instagram_data.get('success'):
            analysis.profile_picture_url = instagram_data.get('profile_picture_url', '')
            fetched_followers = instagram_data.get('followers', 0)
            if fetched_followers:
                # Format with K/M suffix for clean display
                if fetched_followers >= 1_000_000:
                    analysis.followers_count = f"{fetched_followers / 1_000_000:.1f}M"
                elif fetched_followers >= 1_000:
                    analysis.followers_count = f"{fetched_followers / 1_000:.1f}K"
                else:
                    analysis.followers_count = str(fetched_followers)
            metrics = instagram_data.get('engagement_metrics')
            if metrics:
                analysis.engagement_metrics = EngagementMetrics(**metrics)
        
        # Store in database
        doc = analysis.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        await db.profile_analyses.insert_one(doc)
        
        return analysis
    except Exception as e:
        logging.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/compare", response_model=ComparisonAnalysis)
async def compare_profiles(request: CompareRequest):
    """Compare two Instagram profiles for competitive analysis."""
    try:
        # Auto-fetch for both profiles if enabled
        async def enrich_profile(profile):
            if profile.auto_fetch and profile.url:
                data = await fetch_instagram_data(profile.url, db)
                if data.get('success'):
                    if not profile.bio: profile.bio = data.get('bio', '')
                    if not profile.captions: profile.captions = data.get('captions', '')
                    profile.full_name = data.get('full_name', '')
                    profile.followers = data.get('followers', 0)
                    profile.following = data.get('following', 0)
                    profile.post_count = data.get('post_count', 0)
                    profile.hashtags = data.get('hashtags', '')
                    profile.website = data.get('website', '')
                    profile.business_category = data.get('business_category', '')
                    profile.video_ratio = data.get('video_ratio', 0.0)
                    # Cache the raw data on the profile for UI enrichment later
                    setattr(profile, '_raw_instagram_data', data)
            return profile

        p1, p2 = await asyncio.gather(
            enrich_profile(request.profile1),
            enrich_profile(request.profile2)
        )

        # Analyze both profiles in parallel
        profile1_analysis, profile2_analysis = await asyncio.gather(
            analyze_profile_with_ai(p1),
            analyze_profile_with_ai(p2)
        )
        
        # Explicitly enforce correct UI display properties (Followers & Pictures)
        for p, analysis in [(p1, profile1_analysis), (p2, profile2_analysis)]:
            if getattr(p, '_raw_instagram_data', None):
                analysis.profile_picture_url = p._raw_instagram_data.get('profile_picture_url', '')
            
            if p.followers and p.followers > 0:
                if p.followers >= 1_000_000:
                    analysis.followers_count = f"{p.followers / 1_000_000:.1f}M"
                elif p.followers >= 1_000:
                    analysis.followers_count = f"{p.followers / 1_000:.1f}K"
                else:
                    analysis.followers_count = str(p.followers)
        
        # Perform market gap analysis
        gap_analysis = await perform_market_gap_analysis(profile1_analysis, profile2_analysis)
        
        comparison = ComparisonAnalysis(
            profile1_analysis=profile1_analysis,
            profile2_analysis=profile2_analysis,
            market_gap_analysis=gap_analysis
        )
        
        # Store in database
        doc = comparison.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        doc['profile1_analysis']['timestamp'] = doc['profile1_analysis']['timestamp'].isoformat()
        doc['profile2_analysis']['timestamp'] = doc['profile2_analysis']['timestamp'].isoformat()
        await db.comparison_analyses.insert_one(doc)
        
        return comparison
    except Exception as e:
        logging.error(f"Comparison error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/history", response_model=List[ProfileAnalysis])
async def get_analysis_history():
    """Get recent analysis history."""
    try:
        analyses = await db.profile_analyses.find({}, {"_id": 0}).sort([("timestamp", -1)]).limit(20).to_list(20)
        
        for analysis in analyses:
            if isinstance(analysis.get('timestamp'), str):
                analysis['timestamp'] = datetime.fromisoformat(analysis['timestamp'])
        
        return analyses
    except Exception as e:
        logging.error(f"History fetch error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def _build_analytics_query(date_filter: str, category_filter: str) -> dict:
    query = {}
    if date_filter != "all":
        days_map = {"7days": 7, "30days": 30, "90days": 90}
        days = days_map.get(date_filter, 0)
        if days > 0:
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
            query["timestamp"] = {"$gte": cutoff_date.isoformat()}
    
    if category_filter and category_filter != "all":
        query["category"] = category_filter
    return query

def _calculate_analytics_summary(all_analyses: list) -> dict:
    if not all_analyses:
        return {
            "total_analyses": 0,
            "category_distribution": {"B2B": 0, "B2C": 0},
            "average_score": 0,
            "interest_levels": {"High": 0, "Medium": 0, "Low": 0},
            "trending_services": [],
            "recent_analyses": []
        }
    
    total = len(all_analyses)
    b2b_count = sum(1 for a in all_analyses if a.get('category') == 'B2B')
    b2c_count = total - b2b_count
    
    avg_score = sum(a.get('business_score', 0) for a in all_analyses) / total if total > 0 else 0
    
    interest_counts = {"High": 0, "Medium": 0, "Low": 0}
    for a in all_analyses:
        level = a.get('interest_level', 'Low')
        interest_counts[level] = interest_counts.get(level, 0) + 1
    
    service_counts = {}
    for a in all_analyses:
        for tag in a.get('service_tags', []):
            service_name = tag.get('name')
            if service_name:
                service_counts[service_name] = service_counts.get(service_name, 0) + 1
    
    trending = sorted(service_counts.items(), key=lambda x: x[1], reverse=True)[:8]
    trending_services = [{"name": name, "count": count} for name, count in trending]
    
    recent = sorted(all_analyses, key=lambda x: x.get('timestamp', ''), reverse=True)[:10]
    
    return {
        "total_analyses": total,
        "category_distribution": {"B2B": b2b_count, "B2C": b2c_count},
        "average_score": round(avg_score, 1),
        "interest_levels": interest_counts,
        "trending_services": trending_services,
        "recent_analyses": recent
    }

@api_router.get("/analytics")
async def get_analytics(
    date_filter: Optional[str] = "all",  # "7days", "30days", "90days", "all"
    category_filter: Optional[str] = "all"  # "all", "B2B", "B2C"
):
    """Get analytics data for dashboard with filters."""
    try:
        query = _build_analytics_query(date_filter, category_filter)
        all_analyses = await db.profile_analyses.find(query, {"_id": 0}).to_list(1000)
        return _calculate_analytics_summary(all_analyses)
    except Exception as e:
        logging.error(f"Analytics error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/batch-analyze")
async def batch_analyze_profiles(request: BatchAnalyzeRequest):
    """Analyze multiple Instagram profiles in batch."""
    try:
        results = []
        errors = []
        
        for url in request.urls[:10]:  # Limit to 10 URLs
            try:
                profile = InstagramProfile(url=url.strip(), auto_fetch=request.auto_fetch)
                
                # Auto-fetch if enabled
                if profile.auto_fetch:
                    instagram_data = await fetch_instagram_data(profile.url, db)
                    if instagram_data.get('success'):
                        profile.bio = instagram_data.get('bio', '')
                        profile.captions = instagram_data.get('captions', '')
                        profile.full_name = instagram_data.get('full_name', '')
                        profile.followers = instagram_data.get('followers', 0)
                        profile.following = instagram_data.get('following', 0)
                        profile.post_count = instagram_data.get('post_count', 0)
                        profile.hashtags = instagram_data.get('hashtags', '')
                        profile.website = instagram_data.get('website', '')
                        profile.business_category = instagram_data.get('business_category', '')
                        profile.video_ratio = instagram_data.get('video_ratio', 0.0)
                
                # Analyze
                analysis = await analyze_profile_with_ai(profile)
                
                # Store in database
                doc = analysis.model_dump()
                doc['timestamp'] = doc['timestamp'].isoformat()
                await db.profile_analyses.insert_one(doc)
                
                results.append(analysis)
                
            except Exception as e:
                logging.error(f"Batch analysis error for {url}: {str(e)}")
                errors.append({"url": url, "error": str(e)})
        
        return {
            "success": True,
            "total_processed": len(results),
            "total_errors": len(errors),
            "results": results,
            "errors": errors
        }
    except Exception as e:
        logging.error(f"Batch analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/email-report")
async def email_report(request: EmailReportRequest):
    """Send business intelligence report via email."""
    try:
        # Get analysis from database
        analysis = await db.profile_analyses.find_one(
            {"id": request.analysis_id},
            {"_id": 0}
        )
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        # Create HTML email
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #002FA7; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background-color: #f9f9f9; }}
                .metric {{ margin: 15px 0; padding: 15px; background-color: white; border-left: 4px solid #002FA7; }}
                .metric-label {{ font-size: 12px; color: #666; text-transform: uppercase; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #002FA7; }}
                .section {{ margin: 20px 0; }}
                .section-title {{ font-size: 14px; font-weight: bold; color: #002FA7; text-transform: uppercase; margin-bottom: 10px; }}
                .tag {{ display: inline-block; padding: 5px 10px; margin: 5px; background-color: #002FA7; color: white; border-radius: 3px; font-size: 12px; }}
                .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Business Intelligence Report</h1>
                    <p>{analysis.get('business_name', 'N/A')}</p>
                </div>
                
                <div class="content">
                    <div class="metric">
                        <div class="metric-label">Business Score</div>
                        <div class="metric-value">{analysis.get('business_score', 0)}/10</div>
                    </div>
                    
                    <div class="metric">
                        <div class="metric-label">Category</div>
                        <div class="metric-value">{analysis.get('category', 'N/A')}</div>
                    </div>
                    
                    <div class="metric">
                        <div class="metric-label">Interest Level</div>
                        <div class="metric-value">{analysis.get('interest_level', 'N/A')}</div>
                    </div>
                    
                    <div class="section">
                        <div class="section-title">Target Audience</div>
                        <p>{analysis.get('target_audience', 'N/A')}</p>
                    </div>
                    
                    <div class="section">
                        <div class="section-title">Identified Services</div>
                        {''.join([f'<span class="tag">{tag.get("name", "")}</span>' for tag in analysis.get('service_tags', [])])}
                    </div>
                    
                    <div class="section">
                        <div class="section-title">AI-Generated Insight</div>
                        <p>{analysis.get('ai_insight', 'N/A')}</p>
                    </div>
                    
                    <div class="section">
                        <div class="section-title">Recommendations</div>
                        <ol>
                            {''.join([f'<li>{rec}</li>' for rec in analysis.get('recommendations', [])])}
                        </ol>
                    </div>
                </div>
                
                <div class="footer">
                    <p>Generated by ThaFam Intelligence API</p>
                    <p>{analysis.get('url', '')}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Send email using Resend
        params = {
            "from": SENDER_EMAIL,
            "to": [request.recipient_email],
            "subject": f"Business Intelligence Report: {request.business_name}",
            "html": html_content
        }
        
        email_response = await asyncio.to_thread(resend.Emails.send, params)
        
        return {
            "success": True,
            "message": f"Report sent to {request.recipient_email}",
            "email_id": email_response.get("id")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Email send error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

# Authentication Endpoints
@auth_router.post("/register")
async def register(request: RegisterRequest, response: Response):
    """Register a new user"""
    try:
        email = request.email.lower()
        
        # Check if user exists
        existing = await db.users.find_one({"email": email})
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create user
        hashed_pwd = hash_password(request.password)
        user_doc = {
            "email": email,
            "name": request.name,
            "password_hash": hashed_pwd,
            "role": "user",
            "created_at": datetime.now(timezone.utc)
        }
        
        result = await db.users.insert_one(user_doc)
        user_id = str(result.inserted_id)
        
        # Create tokens
        access_token = create_access_token(user_id, email)
        refresh_token = create_refresh_token(user_id)
        
        # Set cookies
        response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=900, path="/")
        response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
        
        return {"email": email, "name": request.name, "role": "user"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@auth_router.post("/login")
async def login(request: LoginRequest, response: Response, req: Request):
    """Login user"""
    try:
        email = request.email.lower()
        
        # Check brute force
        identifier = f"{req.client.host}:{email}"
        attempts_doc = await db.login_attempts.find_one({"identifier": identifier})
        
        if attempts_doc:
            if attempts_doc.get("locked_until") and datetime.fromisoformat(attempts_doc["locked_until"]) > datetime.now(timezone.utc):
                raise HTTPException(status_code=429, detail="Too many failed attempts. Try again later.")
        
        # Find user
        user = await db.users.find_one({"email": email})
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Verify password
        if not verify_password(request.password, user["password_hash"]):
            # Increment failed attempts
            if attempts_doc:
                new_count = attempts_doc.get("count", 0) + 1
                update_doc = {"count": new_count}
                if new_count >= 5:
                    update_doc["locked_until"] = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()
                await db.login_attempts.update_one({"identifier": identifier}, {"$set": update_doc})
            else:
                await db.login_attempts.insert_one({"identifier": identifier, "count": 1})
            
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Clear failed attempts
        await db.login_attempts.delete_one({"identifier": identifier})
        
        # Create tokens
        user_id = str(user["_id"])
        access_token = create_access_token(user_id, email)
        refresh_token = create_refresh_token(user_id)
        
        # Set cookies
        response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=900, path="/")
        response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
        
        return {"email": email, "name": user.get("name"), "role": user.get("role", "user")}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@auth_router.post("/logout")
async def logout(response: Response):
    """Logout user"""
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}

@auth_router.get("/me")
async def get_me(request: Request):
    """Get current user"""
    user = await get_current_user(request, db)
    return user

# Scheduled Jobs Endpoints
@api_router.post("/scheduled-jobs")
async def create_scheduled_job(request: ScheduledJobRequest, req: Request):
    """Create a scheduled batch analysis job"""
    try:
        user = await get_current_user(req, db)
        
        job_id = str(uuid.uuid4())
        
        # Determine cron trigger
        hour, minute = request.time.split(":")
        if request.schedule == "daily":
            trigger = CronTrigger(hour=int(hour), minute=int(minute))
        elif request.schedule == "weekly":
            trigger = CronTrigger(day_of_week=0, hour=int(hour), minute=int(minute))
        elif request.schedule == "monthly":
            trigger = CronTrigger(day=1, hour=int(hour), minute=int(minute))
        else:
            raise HTTPException(status_code=400, detail="Invalid schedule")
        
        # Add job to scheduler
        scheduler.add_job(
            run_scheduled_batch,
            trigger=trigger,
            id=job_id,
            args=[job_id, request.urls, db, analyze_profile_with_ai],
            replace_existing=True
        )
        
        # Store in database
        job_doc = {
            "job_id": job_id,
            "name": request.name,
            "urls": request.urls,
            "schedule": request.schedule,
            "time": request.time,
            "user_id": user["_id"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "active": True
        }
        await db.scheduled_jobs.insert_one(job_doc)
        
        return {"job_id": job_id, "message": "Scheduled job created successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Scheduled job creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/scheduled-jobs")
async def get_scheduled_jobs(request: Request):
    """Get all scheduled jobs for current user"""
    try:
        user = await get_current_user(request, db)
        jobs = await db.scheduled_jobs.find({"user_id": user["_id"]}, {"_id": 0}).to_list(100)
        return jobs
    except Exception as e:
        logging.error(f"Get scheduled jobs error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.delete("/scheduled-jobs/{job_id}")
async def delete_scheduled_job(job_id: str, request: Request):
    """Delete a scheduled job"""
    try:
        user = await get_current_user(request, db)
        
        # Remove from scheduler gracefully
        try:
            from apscheduler.jobstores.base import JobLookupError
            scheduler.remove_job(job_id)
        except JobLookupError:
            logging.warning(f"Job {job_id} not found in scheduler on delete, but proceeding to remove from DB.")
        
        # Remove from database
        await db.scheduled_jobs.delete_one({"job_id": job_id, "user_id": user["_id"]})
        
        return {"message": "Scheduled job deleted successfully"}
    except Exception as e:
        logging.error(f"Delete scheduled job error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# CSV/Excel Export Endpoints
@api_router.get("/export/csv")
async def export_csv(date_filter: str = "all", category_filter: str = "all"):
    """Export analysis results as CSV"""
    try:
        query = {}
        
        if date_filter != "all":
            days_map = {"7days": 7, "30days": 30, "90days": 90}
            days = days_map.get(date_filter, 0)
            if days > 0:
                cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
                query["timestamp"] = {"$gte": cutoff_date.isoformat()}
        
        if category_filter and category_filter != "all":
            query["category"] = category_filter
        
        analyses = await db.profile_analyses.find(query, {"_id": 0}).to_list(1000)
        
        csv_data = create_csv_export(analyses)
        
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=instagram_analysis_{datetime.now().strftime('%Y%m%d')}.csv"}
        )
    except Exception as e:
        logging.error(f"CSV export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/export/excel")
async def export_excel(date_filter: str = "all", category_filter: str = "all"):
    """Export analysis results as Excel"""
    try:
        query = {}
        
        if date_filter != "all":
            days_map = {"7days": 7, "30days": 30, "90days": 90}
            days = days_map.get(date_filter, 0)
            if days > 0:
                cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
                query["timestamp"] = {"$gte": cutoff_date.isoformat()}
        
        if category_filter and category_filter != "all":
            query["category"] = category_filter
        
        analyses = await db.profile_analyses.find(query, {"_id": 0}).to_list(1000)
        
        excel_file = create_excel_export(analyses)
        
        return Response(
            content=excel_file.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=instagram_analysis_{datetime.now().strftime('%Y%m%d')}.xlsx"}
        )
    except Exception as e:
        logging.error(f"Excel export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Include the routers in the main app
app.include_router(auth_router)
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=[
        os.environ.get("FRONTEND_URL", "http://localhost:3000"),
        "https://insta-intel-1.preview.emergentagent.com",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)