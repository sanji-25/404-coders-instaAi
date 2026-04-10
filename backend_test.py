import requests
import sys
import json
from datetime import datetime

class InstagramIntelAPITester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, timeout=30):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if endpoint else self.api_url
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Non-dict response'}")
                    return True, response_data
                except:
                    return True, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                return False, {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timeout after {timeout}s")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test API root endpoint"""
        return self.run_test("API Root", "GET", "", 200)

    def test_analyze_profile(self):
        """Test single profile analysis"""
        test_profile = {
            "profile": {
                "url": "https://instagram.com/shopify",
                "bio": "Commerce platform for entrepreneurs. Build your business online and in-person. 📧 help@shopify.com",
                "captions": "New features for online stores. Helping entrepreneurs succeed. E-commerce solutions for everyone."
            }
        }
        
        success, response = self.run_test(
            "Single Profile Analysis", 
            "POST", 
            "analyze", 
            200, 
            data=test_profile,
            timeout=60  # AI analysis may take longer
        )
        
        if success and isinstance(response, dict):
            # Validate required fields
            required_fields = [
                'business_name', 'category', 'followers_count', 'interest_level',
                'service_tags', 'target_audience', 'content_themes', 'keywords',
                'business_score', 'ai_insight', 'recommendations'
            ]
            
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"⚠️  Missing required fields: {missing_fields}")
                return False, response
            
            print(f"   Business Name: {response.get('business_name')}")
            print(f"   Category: {response.get('category')}")
            print(f"   Business Score: {response.get('business_score')}/10")
            print(f"   Services: {len(response.get('service_tags', []))} identified")
            
        return success, response

    def test_compare_profiles(self):
        """Test profile comparison"""
        test_comparison = {
            "profile1": {
                "url": "https://instagram.com/shopify",
                "bio": "Commerce platform for entrepreneurs. Build your business online and in-person.",
                "captions": "New features for online stores. Helping entrepreneurs succeed."
            },
            "profile2": {
                "url": "https://instagram.com/airbnb",
                "bio": "Belong anywhere. Book unique homes and experiences all over the world.",
                "captions": "Travel experiences. Unique stays. Community of hosts and guests."
            }
        }
        
        success, response = self.run_test(
            "Profile Comparison", 
            "POST", 
            "compare", 
            200, 
            data=test_comparison,
            timeout=90  # Comparison may take longer
        )
        
        if success and isinstance(response, dict):
            # Validate comparison structure
            required_sections = ['profile1_analysis', 'profile2_analysis', 'market_gap_analysis']
            missing_sections = [section for section in required_sections if section not in response]
            
            if missing_sections:
                print(f"⚠️  Missing comparison sections: {missing_sections}")
                return False, response
                
            print(f"   Profile 1: {response['profile1_analysis'].get('business_name')}")
            print(f"   Profile 2: {response['profile2_analysis'].get('business_name')}")
            
            gap_analysis = response.get('market_gap_analysis', {})
            print(f"   Unique to P1: {len(gap_analysis.get('unique_to_profile1', []))}")
            print(f"   Unique to P2: {len(gap_analysis.get('unique_to_profile2', []))}")
            print(f"   Shared: {len(gap_analysis.get('shared_services', []))}")
            
        return success, response

    def test_history_endpoint(self):
        """Test analysis history"""
        return self.run_test("Analysis History", "GET", "history", 200)

    def test_invalid_endpoint(self):
        """Test invalid endpoint handling"""
        return self.run_test("Invalid Endpoint", "GET", "nonexistent", 404)

def main():
    print("🚀 Starting Instagram Intelligence API Tests")
    print("=" * 50)
    
    tester = InstagramIntelAPITester()
    
    # Test sequence
    tests = [
        ("API Root", tester.test_root_endpoint),
        ("Profile Analysis", tester.test_analyze_profile),
        ("Profile Comparison", tester.test_compare_profiles),
        ("Analysis History", tester.test_history_endpoint),
        ("Error Handling", tester.test_invalid_endpoint)
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            success, response = test_func()
            results[test_name] = {
                'success': success,
                'response_sample': str(response)[:100] if response else 'No response'
            }
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results[test_name] = {'success': False, 'error': str(e)}
    
    # Print summary
    print(f"\n📊 Test Summary")
    print("=" * 50)
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    
    for test_name, result in results.items():
        status = "✅ PASS" if result['success'] else "❌ FAIL"
        print(f"{status} {test_name}")
    
    # Detailed results for debugging
    print(f"\n📋 Detailed Results:")
    for test_name, result in results.items():
        print(f"\n{test_name}:")
        if 'error' in result:
            print(f"  Error: {result['error']}")
        else:
            print(f"  Success: {result['success']}")
            print(f"  Sample: {result['response_sample']}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())