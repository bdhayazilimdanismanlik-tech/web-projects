import requests
import sys
import json
from datetime import datetime

class BDHAAPITester:
    def __init__(self, base_url="https://webdev-portal-3.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, list):
                        print(f"   Response: List with {len(response_data)} items")
                    elif isinstance(response_data, dict):
                        print(f"   Response keys: {list(response_data.keys())}")
                except:
                    print(f"   Response: {response.text[:100]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.failed_tests.append({
                    'name': name,
                    'expected': expected_status,
                    'actual': response.status_code,
                    'response': response.text[:200]
                })

            return success, response.json() if success and response.text else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                'name': name,
                'error': str(e)
            })
            return False, {}

    def test_root_endpoint(self):
        """Test API root endpoint"""
        return self.run_test(
            "API Root",
            "GET",
            "",
            200
        )

    def test_seed_data(self):
        """Test seed data creation"""
        return self.run_test(
            "Seed Data Creation",
            "POST",
            "seed",
            200
        )

    def test_blog_endpoints(self):
        """Test blog-related endpoints"""
        # Get all blog posts
        success, posts = self.run_test(
            "Get Blog Posts",
            "GET",
            "blog",
            200
        )
        
        if success and posts:
            # Test specific blog post
            if len(posts) > 0:
                slug = posts[0].get('slug', '2024-is-gucu-trendleri')
                self.run_test(
                    f"Get Blog Post by Slug ({slug})",
                    "GET",
                    f"blog/{slug}",
                    200
                )
            
            # Test non-existent blog post
            self.run_test(
                "Get Non-existent Blog Post",
                "GET",
                "blog/non-existent-slug",
                404
            )

    def test_references_endpoint(self):
        """Test references endpoint"""
        return self.run_test(
            "Get References",
            "GET",
            "references",
            200
        )

    def test_contact_form(self):
        """Test contact form submission"""
        contact_data = {
            "name": "Test User",
            "email": "test@example.com",
            "phone": "05551234567",
            "company": "Test Company",
            "message": "This is a test message for contact form."
        }
        
        success, response = self.run_test(
            "Submit Contact Form",
            "POST",
            "contact",
            200,
            data=contact_data
        )
        
        if success:
            # Test getting contact forms
            self.run_test(
                "Get Contact Forms",
                "GET",
                "contact",
                200
            )
        
        return success, response

    def test_career_application(self):
        """Test career application submission"""
        career_data = {
            "name": "Test Applicant",
            "email": "applicant@example.com",
            "phone": "05551234567",
            "position": "İnsan Kaynakları Uzmanı",
            "experience": "3-5 Yıl",
            "education": "Lisans",
            "message": "I am interested in this position."
        }
        
        success, response = self.run_test(
            "Submit Career Application",
            "POST",
            "careers/apply",
            200,
            data=career_data
        )
        
        if success:
            # Test getting career applications
            self.run_test(
                "Get Career Applications",
                "GET",
                "careers/applications",
                200
            )
        
        return success, response

    def test_invalid_endpoints(self):
        """Test invalid endpoints return 404"""
        self.run_test(
            "Invalid Endpoint",
            "GET",
            "invalid-endpoint",
            404
        )

    def test_form_validation(self):
        """Test form validation with invalid data"""
        # Test contact form with missing required fields
        invalid_contact = {
            "name": "",  # Empty name
            "email": "invalid-email",  # Invalid email
            "message": ""  # Empty message
        }
        
        self.run_test(
            "Contact Form Validation (Invalid Data)",
            "POST",
            "contact",
            422,  # Validation error
            data=invalid_contact
        )
        
        # Test career form with missing required fields
        invalid_career = {
            "name": "",
            "email": "invalid-email",
            "phone": "",
            "position": "",
            "experience": "",
            "education": ""
        }
        
        self.run_test(
            "Career Form Validation (Invalid Data)",
            "POST",
            "careers/apply",
            422,  # Validation error
            data=invalid_career
        )

def main():
    print("🚀 Starting BDHA Danışmanlık API Tests")
    print("=" * 50)
    
    tester = BDHAAPITester()
    
    # Test sequence
    print("\n📋 Testing API Endpoints...")
    
    # Basic connectivity
    tester.test_root_endpoint()
    
    # Seed data (required for other tests)
    tester.test_seed_data()
    
    # Content endpoints
    tester.test_blog_endpoints()
    tester.test_references_endpoint()
    
    # Form submissions
    tester.test_contact_form()
    tester.test_career_application()
    
    # Error handling
    tester.test_invalid_endpoints()
    tester.test_form_validation()
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.failed_tests:
        print("\n❌ Failed Tests:")
        for test in tester.failed_tests:
            print(f"   - {test['name']}")
            if 'error' in test:
                print(f"     Error: {test['error']}")
            else:
                print(f"     Expected: {test['expected']}, Got: {test['actual']}")
    
    success_rate = (tester.tests_passed / tester.tests_run) * 100 if tester.tests_run > 0 else 0
    print(f"\n🎯 Success Rate: {success_rate:.1f}%")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())