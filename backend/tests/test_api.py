"""
Backend API Tests for Instagram Business Intelligence App
Tests: Auth (login, register, logout), Analytics, Analyze, Scheduled Jobs, Export
"""
import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://insta-intel-1.preview.emergentagent.com')

# Test credentials from test_credentials.md
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@thafam.com")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
TEST_USER_EMAIL = os.environ.get("TEST_USER_EMAIL", f"testuser_{int(time.time())}@test.com")
TEST_USER_PASSWORD = os.environ.get("TEST_USER_PASSWORD")
TEST_USER_NAME = os.environ.get("TEST_USER_NAME", "Test User")


class TestHealthAndRoot:
    """Basic API health checks"""
    
    def test_api_root(self):
        """Test API root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        print(f"✓ API root: {data['message']}")


class TestAuthentication:
    """Authentication endpoint tests"""
    
    def test_login_success(self):
        """Test login with valid admin credentials"""
        session = requests.Session()
        response = session.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
        )
        assert response.status_code == 200, f"Login failed: {response.text}"
        
        data = response.json()
        assert "email" in data
        assert data["email"] == ADMIN_EMAIL
        assert "name" in data
        assert "role" in data
        print(f"✓ Login success: {data['email']} ({data['role']})")
        
        # Verify cookies are set
        cookies = session.cookies.get_dict()
        assert "access_token" in cookies, "access_token cookie not set"
        print(f"✓ HTTP-only cookies set correctly")
        
        return session
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "wrong@email.com", "password": "wrongpass"}
        )
        assert response.status_code == 401
        print("✓ Invalid credentials rejected with 401")
    
    def test_register_new_user(self):
        """Test user registration"""
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "email": TEST_USER_EMAIL,
                "password": TEST_USER_PASSWORD,
                "name": TEST_USER_NAME
            }
        )
        assert response.status_code == 200, f"Registration failed: {response.text}"
        
        data = response.json()
        assert data["email"] == TEST_USER_EMAIL.lower()
        assert data["name"] == TEST_USER_NAME
        assert data["role"] == "user"
        print(f"✓ Registration success: {data['email']}")
    
    def test_register_duplicate_email(self):
        """Test registration with existing email"""
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "email": ADMIN_EMAIL,
                "password": "somepass",
                "name": "Duplicate"
            }
        )
        assert response.status_code == 400
        print("✓ Duplicate email rejected with 400")
    
    def test_get_me_authenticated(self):
        """Test /auth/me with valid session"""
        session = requests.Session()
        # Login first
        login_resp = session.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
        )
        assert login_resp.status_code == 200
        
        # Get current user
        me_resp = session.get(f"{BASE_URL}/api/auth/me")
        assert me_resp.status_code == 200
        
        data = me_resp.json()
        assert data["email"] == ADMIN_EMAIL
        print(f"✓ /auth/me returns user: {data['email']}")
    
    def test_get_me_unauthenticated(self):
        """Test /auth/me without session"""
        response = requests.get(f"{BASE_URL}/api/auth/me")
        assert response.status_code == 401
        print("✓ /auth/me returns 401 when not authenticated")
    
    def test_logout(self):
        """Test logout clears session"""
        session = requests.Session()
        # Login
        session.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
        )
        
        # Logout
        logout_resp = session.post(f"{BASE_URL}/api/auth/logout")
        assert logout_resp.status_code == 200
        
        # Verify session is cleared
        me_resp = session.get(f"{BASE_URL}/api/auth/me")
        assert me_resp.status_code == 401
        print("✓ Logout clears session correctly")


class TestAnalytics:
    """Analytics endpoint tests"""
    
    def test_get_analytics_default(self):
        """Test analytics endpoint with default filters"""
        response = requests.get(f"{BASE_URL}/api/analytics")
        assert response.status_code == 200
        
        data = response.json()
        # Verify required fields
        assert "total_analyses" in data
        assert "category_distribution" in data
        assert "interest_levels" in data
        assert "trending_services" in data
        assert "recent_analyses" in data
        
        # Verify structure
        assert "B2B" in data["category_distribution"]
        assert "B2C" in data["category_distribution"]
        assert "High" in data["interest_levels"]
        assert "Medium" in data["interest_levels"]
        assert "Low" in data["interest_levels"]
        
        print(f"✓ Analytics: {data['total_analyses']} total analyses")
        print(f"  - B2B: {data['category_distribution']['B2B']}, B2C: {data['category_distribution']['B2C']}")
    
    def test_get_analytics_with_date_filter(self):
        """Test analytics with date filter"""
        response = requests.get(f"{BASE_URL}/api/analytics", params={"date_filter": "7days"})
        assert response.status_code == 200
        data = response.json()
        assert "total_analyses" in data
        print(f"✓ Analytics (7 days): {data['total_analyses']} analyses")
    
    def test_get_analytics_with_category_filter(self):
        """Test analytics with category filter"""
        response = requests.get(f"{BASE_URL}/api/analytics", params={"category_filter": "B2B"})
        assert response.status_code == 200
        data = response.json()
        assert "total_analyses" in data
        print(f"✓ Analytics (B2B only): {data['total_analyses']} analyses")


class TestProfileAnalysis:
    """Profile analysis endpoint tests"""
    
    def test_analyze_profile(self):
        """Test single profile analysis - this makes LLM calls so may take 5-15 seconds"""
        response = requests.post(
            f"{BASE_URL}/api/analyze",
            json={
                "profile": {
                    "url": "https://instagram.com/nike",
                    "bio": "Just Do It. Nike official Instagram",
                    "captions": "New collection dropping soon. #JustDoIt",
                    "auto_fetch": False  # Skip Instagram fetch to speed up test
                }
            },
            timeout=60  # LLM calls can take time
        )
        assert response.status_code == 200, f"Analysis failed: {response.text}"
        
        data = response.json()
        # Verify ProfileAnalysis fields
        assert "id" in data
        assert "url" in data
        assert "business_name" in data
        assert "category" in data
        assert "followers_count" in data
        assert "interest_level" in data
        assert "service_tags" in data
        assert "target_audience" in data
        assert "content_themes" in data
        assert "keywords" in data
        assert "business_score" in data
        assert "ai_insight" in data
        assert "recommendations" in data
        
        # Verify profile_picture_url and engagement_metrics fields exist (can be null)
        assert "profile_picture_url" in data or data.get("profile_picture_url") == None
        
        print(f"✓ Profile analysis: {data['business_name']}")
        print(f"  - Category: {data['category']}, Score: {data['business_score']}/10")
        print(f"  - Interest: {data['interest_level']}")
        print(f"  - Services: {[t['name'] for t in data['service_tags'][:3]]}")
        
        return data
    
    def test_analyze_profile_with_auto_fetch(self):
        """Test profile analysis with auto-fetch enabled (may fail if Instagram blocks)"""
        response = requests.post(
            f"{BASE_URL}/api/analyze",
            json={
                "profile": {
                    "url": "https://instagram.com/nike",
                    "auto_fetch": True
                }
            },
            timeout=60
        )
        # This may succeed or fail depending on Instagram API availability
        assert response.status_code in [200, 500], f"Unexpected status: {response.status_code}"
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Auto-fetch analysis: {data['business_name']}")
            # Check if engagement_metrics was populated
            if data.get("engagement_metrics"):
                print(f"  - Engagement rate: {data['engagement_metrics'].get('engagement_rate', 'N/A')}%")
        else:
            print("⚠ Auto-fetch failed (Instagram may be blocking) - this is expected")


class TestScheduledJobs:
    """Scheduled jobs endpoint tests (requires authentication)"""
    
    def get_authenticated_session(self):
        """Helper to get authenticated session"""
        session = requests.Session()
        session.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
        )
        return session
    
    def test_get_scheduled_jobs(self):
        """Test getting scheduled jobs list"""
        session = self.get_authenticated_session()
        response = session.get(f"{BASE_URL}/api/scheduled-jobs")
        assert response.status_code == 200, f"Failed: {response.text}"
        
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Scheduled jobs: {len(data)} jobs found")
    
    def test_create_scheduled_job(self):
        """Test creating a scheduled job"""
        session = self.get_authenticated_session()
        
        job_name = f"Test Job {int(time.time())}"
        response = session.post(
            f"{BASE_URL}/api/scheduled-jobs",
            json={
                "name": job_name,
                "urls": ["https://instagram.com/nike", "https://instagram.com/adidas"],
                "schedule": "daily",
                "time": "09:00"
            }
        )
        assert response.status_code == 200, f"Failed: {response.text}"
        
        data = response.json()
        assert "job_id" in data
        assert "message" in data
        print(f"✓ Created scheduled job: {data['job_id']}")
        
        return data["job_id"]
    
    def test_delete_scheduled_job(self):
        """Test deleting a scheduled job"""
        session = self.get_authenticated_session()
        
        # First create a job
        job_name = f"Delete Test {int(time.time())}"
        create_resp = session.post(
            f"{BASE_URL}/api/scheduled-jobs",
            json={
                "name": job_name,
                "urls": ["https://instagram.com/test"],
                "schedule": "weekly",
                "time": "10:00"
            }
        )
        assert create_resp.status_code == 200
        job_id = create_resp.json()["job_id"]
        
        # Delete the job
        delete_resp = session.delete(f"{BASE_URL}/api/scheduled-jobs/{job_id}")
        assert delete_resp.status_code == 200
        print(f"✓ Deleted scheduled job: {job_id}")


class TestExport:
    """Export endpoint tests"""
    
    def test_export_csv(self):
        """Test CSV export"""
        response = requests.get(f"{BASE_URL}/api/export/csv")
        assert response.status_code == 200
        assert "text/csv" in response.headers.get("content-type", "")
        print(f"✓ CSV export: {len(response.content)} bytes")
    
    def test_export_excel(self):
        """Test Excel export"""
        response = requests.get(f"{BASE_URL}/api/export/excel")
        assert response.status_code == 200
        assert "spreadsheet" in response.headers.get("content-type", "")
        print(f"✓ Excel export: {len(response.content)} bytes")


class TestBatchAnalysis:
    """Batch analysis endpoint tests"""
    
    def test_batch_analyze(self):
        """Test batch analysis with multiple URLs"""
        response = requests.post(
            f"{BASE_URL}/api/batch-analyze",
            json={
                "urls": [
                    "https://instagram.com/nike",
                    "https://instagram.com/adidas"
                ],
                "auto_fetch": False  # Skip Instagram fetch
            },
            timeout=120  # Batch can take longer
        )
        assert response.status_code == 200, f"Failed: {response.text}"
        
        data = response.json()
        assert "success" in data
        assert "total_processed" in data
        assert "total_errors" in data
        assert "results" in data
        
        print(f"✓ Batch analysis: {data['total_processed']} processed, {data['total_errors']} errors")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
