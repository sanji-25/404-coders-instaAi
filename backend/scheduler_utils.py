from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timezone
import logging
from scheduler_core import scheduler

async def run_scheduled_batch(job_id: str, urls: list, db, analyze_func):
    """Execute a scheduled batch analysis job"""
    try:
        logging.info(f"Running scheduled job {job_id} with {len(urls)} URLs")
        
        results = []
        errors = []
        
        for url in urls:
            try:
                from models import InstagramProfile
                from instagram_fetcher import fetch_instagram_data
                profile = InstagramProfile(url=url.strip(), auto_fetch=True)
                
                # Auto-fetch if enabled before passing to AI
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
                
                analysis = await analyze_func(profile)
                
                # Store in database
                doc = analysis.model_dump()
                doc['timestamp'] = doc['timestamp'].isoformat()
                doc['scheduled_job_id'] = job_id
                await db.profile_analyses.insert_one(doc)
                
                results.append(analysis)
            except Exception as e:
                logging.error(f"Error analyzing {url}: {str(e)}")
                errors.append({"url": url, "error": str(e)})
        
        # Update job status
        await db.scheduled_jobs.update_one(
            {"job_id": job_id},
            {
                "$set": {
                    "last_run": datetime.now(timezone.utc).isoformat(),
                    "last_run_success": len(results),
                    "last_run_errors": len(errors)
                }
            }
        )
        
        logging.info(f"Completed job {job_id}: {len(results)} success, {len(errors)} errors")
        
    except Exception as e:
        logging.error(f"Scheduled job {job_id} failed: {str(e)}")

def start_scheduler():
    """Start the scheduler"""
    if not scheduler.running:
        scheduler.start()
        logging.info("✓ Scheduler started")

def shutdown_scheduler():
    """Shutdown the scheduler"""
    if scheduler.running:
        scheduler.shutdown()
        logging.info("✓ Scheduler stopped")
