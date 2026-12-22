import requests
import json

# Test the pharmacist search functionality
BASE_URL = "http://127.0.0.1:5000"

def test_dashboard_search():
    """Test searching through the pharmacist dashboard route"""

    # Test data - these should match what's in your database
    test_cases = [
        {"search": "RX-000001", "description": "Search by prescription code"},
        {"search": "John", "description": "Search by patient name"},
        {"search": "900110", "description": "Search by IC number partial"},
        {"search": "900110141234", "description": "Search by full IC number"},
        {"search": "nonexistent", "description": "Search with no results"}
    ]

    print("Testing Pharmacist Dashboard Search Functionality")
    print("=" * 50)
    print("Note: This test simulates the dashboard search functionality.")
    print("In practice, you would need to be logged in as a pharmacist.\n")

    for test_case in test_cases:
        search_term = test_case["search"]
        description = test_case["description"]

        print(f"{description}: '{search_term}'")

        try:
            # Test the dashboard route with search parameter (simulates pending tab search)
            response = requests.get(f"{BASE_URL}/pharmacist/dashboard",
                                  params={"tab": "pending", "search": search_term},
                                  allow_redirects=False)  # Don't follow redirects

            print(f"  Status: {response.status_code}")

            if response.status_code == 302:  # Redirect to login
                print("  Redirected to login (not authenticated)")
            elif response.status_code == 200:
                # Check if search results are in the HTML
                content = response.text.lower()
                if search_term.lower() in content:
                    print("  ✓ Search term found in response")
                else:
                    print("  ✗ Search term not found in response")

                # Count prescription cards in response
                presc_count = content.count('presc-card')
                print(f"  Prescriptions displayed: {presc_count}")
            else:
                print(f"  Unexpected status: {response.status_code}")

        except requests.exceptions.RequestException as e:
            print(f"  Request failed: {e}")

def test_all_prescriptions_endpoint():
    """Test the all prescriptions endpoint"""

    print("\n\nTesting All Prescriptions API Endpoint")
    print("=" * 50)

    try:
        response = requests.get(f"{BASE_URL}/api/pharmacist/all_prescriptions")

        print(f"Status: {response.status_code}")

        if response.status_code == 403:
            print("Access denied (not authenticated as pharmacist)")
        elif response.status_code == 200:
            results = response.json()
            print(f"Total prescriptions: {len(results)}")

            if results:
                print("Sample prescriptions:")
                for i, result in enumerate(results[:3]):
                    print(f"  {i+1}. Code: {result.get('prescCode', 'N/A')}, Patient: {result.get('patientName', 'N/A')}, Status: {result.get('status', 'N/A')}")
                if len(results) > 3:
                    print(f"  ... and {len(results) - 3} more prescriptions")
            else:
                print("No prescriptions found")
        else:
            print(f"Error: {response.status_code} - {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")

def test_database_function():
    """Test the database search function directly"""

    print("\n\nTesting Database Search Function")
    print("=" * 50)

    # Import the database function
    import sys
    sys.path.append('.')
    from db import search_prescription_by_code

    test_terms = ["RX-000001", "John", "900110", "nonexistent"]

    for term in test_terms:
        print(f"\nSearching for: '{term}'")
        try:
            results = search_prescription_by_code(term)
            print(f"  Results found: {len(results)}")
            if results:
                for i, result in enumerate(results[:2]):
                    print(f"    {i+1}. {result['prescCode']} - {result['patientName']} ({result['ICnumber']})")
        except Exception as e:
            print(f"  Error: {e}")

if __name__ == "__main__":
    print("Testing Pharmacist Dashboard Search Functionality\n")

    test_dashboard_search()
    test_all_prescriptions_endpoint()
    test_database_function()

    print("\n" + "=" * 50)
    print("Test Summary:")
    print("- Dashboard search: Tests the web interface search")
    print("- API endpoint: Tests the data loading for 'All' tab")
    print("- Database function: Tests the core search logic")
    print("\nTo fully test, you need to:")
    print("1. Login as a pharmacist in the web interface")
    print("2. Try searching in both 'Pending' and 'All' tabs")
    print("3. Verify results appear for name and IC searches")
