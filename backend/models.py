from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone


class InstagramProfile(BaseModel):
    url: str
    bio: Optional[str] = ""
    captions: Optional[str] = ""
    auto_fetch: Optional[bool] = True
    # Enriched fields populated by auto-fetch
    full_name: Optional[str] = ""
    followers: Optional[int] = 0
    following: Optional[int] = 0
    post_count: Optional[int] = 0
    hashtags: Optional[str] = ""      # top hashtags from posts
    website: Optional[str] = ""       # external link in bio
    website_description: Optional[str] = "" # Scraped content from the website
    business_category: Optional[str] = ""   # Instagram's own category label
    video_ratio: Optional[float] = 0.0      # ratio of video posts to total


class AnalyzeRequest(BaseModel):
    profile: InstagramProfile
    mock_data: Optional[bool] = False



class CompareRequest(BaseModel):
    profile1: InstagramProfile
    profile2: InstagramProfile


class BatchAnalyzeRequest(BaseModel):
    urls: List[str]
    auto_fetch: Optional[bool] = True


class EmailReportRequest(BaseModel):
    recipient_email: EmailStr
    analysis_id: str
    business_name: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ScheduledJobRequest(BaseModel):
    name: str
    urls: List[str]
    schedule: str
    time: str


class ServiceTag(BaseModel):
    name: str
    confidence: str


class EngagementMetrics(BaseModel):
    avg_likes: float = 0
    avg_comments: float = 0
    avg_video_views: float = 0
    total_likes: int = 0
    total_comments: int = 0
    engagement_rate: float = 0
    post_count: int = 0


class ProfileAnalysis(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    url: str
    business_name: str
    business_description: str = "A newly processed Instagram profile awaiting deeper contextualization."
    lead_source: str = "Web Form"
    category: str
    followers_count: str
    profile_picture_url: Optional[str] = ""
    interest_level: str
    service_tags: List[ServiceTag]
    target_audience: str
    content_themes: List[str]
    keywords: List[str]
    business_score: float
    crm_lead_score: int = 0
    market_opportunity: str = "Awaiting depth analysis."
    strategic_next_steps: List[str] = []
    ai_insight: str
    website_verification: Optional[str] = "Unverified"
    recommendations: List[str]
    engagement_metrics: Optional[EngagementMetrics] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MarketGapAnalysis(BaseModel):
    unique_to_profile1: List[str]
    unique_to_profile2: List[str]
    shared_services: List[str]
    competitive_advantage_1: str
    competitive_advantage_2: str


class ComparisonAnalysis(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    profile1_analysis: ProfileAnalysis
    profile2_analysis: ProfileAnalysis
    market_gap_analysis: MarketGapAnalysis
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class PipelineLeadCreate(BaseModel):
    analysis_id: str


class PipelineLeadUpdate(BaseModel):
    stage: Optional[str] = None
    notes: Optional[str] = None
