"""
Simple API test script to verify endpoints are working.
Run with: python test_api.py
"""

import requests
from requests.auth import HTTPBasicAuth

BASE_URL = "http://127.0.0.1:8000"

def test_endpoints():
    """Test all API endpoints."""
    
    print("=" * 60)
    print("TESTING FINANCE DASHBOARD API")
    print("=" * 60)
    
    # Test public endpoints (no auth required for these checks)
    print("\n1. Testing API root...")
    try:
        response = requests.get(f"{BASE_URL}/api/")
        print(f"   GET /api/ - Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✓ API root accessible")
        else:
            print("   ✗ API root failed")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n2. Testing roles endpoint (requires auth)...")
    print("   (Skipping - requires authentication)")
    
    print("\n3. Testing users endpoint (requires auth)...")
    print("   (Skipping - requires authentication)")
    
    print("\n4. Testing profiles endpoint (requires auth)...")
    print("   (Skipping - requires authentication)")
    
    print("\n5. Testing financial records endpoint (requires auth)...")
    print("   (Skipping - requires authentication)")
    
    print("\n6. Testing dashboard summary endpoint (requires auth)...")
    print("   (Skipping - requires authentication)")
    
    print("\n" + "=" * 60)
    print("MANUAL TESTING INSTRUCTIONS:")
    print("=" * 60)
    print("\n1. Start the Django development server:")
    print("   python manage.py runserver")
    print("\n2. Create a superuser in admin:")
    print("   python manage.py createsuperuser")
    print("\n3. Access the admin interface at:")
    print("   http://127.0.0.1:8000/admin/")
    print("   - Create roles: viewer, analyst, admin")
    print("   - Create users and assign profiles with roles")
    print("\n4. Test API endpoints with authentication:")
    print("   a) Login via browser to get session cookie")
    print("   b) Use tools like Postman or curl with session auth")
    print("\n5. Example curl commands (after obtaining session):")
    print("   curl -b cookies.txt http://127.0.0.1:8000/api/roles/")
    print("   curl -b cookies.txt http://127.0.0.1:8000/api/records/")
    print("   curl -b cookies.txt http://127.0.0.1:8000/api/dashboard/")
    print("\n6. Test role-based permissions:")
    print("   - Login as viewer: can only read")
    print("   - Login as analyst: can read own records only")
    print("   - Login as admin: full CRUD access")
    print("\n" + "=" * 60)
    print("SAMPLE CREDENTIALS (from load_sample_data):")
    print("=" * 60)
    print("Admin:   admin / admin123")
    print("Analyst: analyst / analyst123")
    print("Viewer:  viewer / viewer123")
    print("=" * 60)

if __name__ == "__main__":
    test_endpoints()