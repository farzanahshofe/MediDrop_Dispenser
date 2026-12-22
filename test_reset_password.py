import requests
from bs4 import BeautifulSoup

def test_first_time_login_flow():
    base_url = "http://localhost:5000"

    print("=== Testing First-Time Login Flow ===")
    print("Using credentials: DR0003, ADR0003")

    with requests.Session() as session:
        # 1. Attempt login with default password
        print("\n1. Attempting login with default password...")
        login_data = {
            'username': 'DR0003',
            'password': 'ADR0003',
            'role': 'Doctor'
        }
        response = session.post(f"{base_url}/login/staff", data=login_data, allow_redirects=False)
        print(f"Status: {response.status_code}")
        if response.status_code == 302 and 'force_password_reset' in response.headers.get('Location', ''):
            print("✅ First-time login detected, redirected to force password reset")
        else:
            print("❌ Expected redirect to force password reset")
            return

        # 2. Access force password reset page
        print("\n2. Accessing force password reset page...")
        response = session.get(f"{base_url}/force_password_reset")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Force password reset page accessible")
        else:
            print("❌ Failed to access force password reset page")
            return

        # 3. Test error scenarios
        print("\n3. Testing error scenarios...")

        # Test empty fields
        print("   Testing empty fields...")
        reset_data = {
            'new_password': '',
        }
        response = session.post(f"{base_url}/force_password_reset", data=reset_data, allow_redirects=False)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            error_div = soup.find('div', class_='error-banner')
            if error_div and 'Please fill in all fields' in error_div.text:
                print("   ✅ Error message displayed: Please fill in all fields.")
            else:
                print("   ❌ Expected error message not found")
        else:
            print("   ❌ Unexpected status code")

        # Test weak password
        print("   Testing weak password...")
        reset_data = {
            'new_password': '123',
        }
        response = session.post(f"{base_url}/force_password_reset", data=reset_data, allow_redirects=False)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            error_div = soup.find('div', class_='error-banner')
            if error_div and 'Password does not meet requirements' in error_div.text:
                print("   ✅ Error message displayed: Password does not meet requirements.")
            else:
                print("   ❌ Expected error message not found")
        else:
            print("   ❌ Unexpected status code")

        # 4. Test successful password reset
        print("\n4. Testing successful password reset...")
        reset_data = {
            'new_password': 'NewPassword123!',
        }
        response = session.post(f"{base_url}/force_password_reset", data=reset_data, allow_redirects=False)
        print(f"   Status: {response.status_code}")
        if response.status_code == 302 and 'doctor_dashboard' in response.headers.get('Location', ''):
            print("   ✅ Password reset successful, redirected to dashboard")
        else:
            print("   ❌ Password reset failed")
            return

    print("\n=== Test Complete ===")

# Test script to verify reset password error handling with real credentials
def test_reset_password_flow():
    base_url = "http://localhost:5000"
    session = requests.Session()  # Use session to maintain cookies

    print("=== Testing Reset Password Flow ===")
    print("Using credentials: DR0003, doctor3@hospital.my")

    # Step 1: Go to forgot password page
    print("\n1. Accessing forgot password page...")
    try:
        response = session.get(f"{base_url}/forgot_password")
        print(f"Status: {response.status_code}")

        if response.status_code != 200:
            print("❌ Failed to access forgot password page")
            return

        print("✅ Forgot password page accessible")

    except Exception as e:
        print(f"❌ Error accessing forgot password: {e}")
        return

    # Step 2: Submit forgot password form with test credentials
    print("\n2. Submitting forgot password request...")
    forgot_data = {
        'staff_code': 'DR-0002',
        'email': 'raj.kumar@hospital.my'
    }

    try:
        response = session.post(f"{base_url}/forgot_password", data=forgot_data, allow_redirects=False)
        print(f"Status: {response.status_code}")

        if response.status_code == 302 and 'reset_password' in response.headers.get('Location', ''):
            print("✅ Forgot password successful, redirected to reset password")
        else:
            print("❌ Forgot password failed or unexpected redirect")
            soup = BeautifulSoup(response.text, 'html.parser')
            error_div = soup.find('div', class_='error-banner')
            if error_div:
                print(f"Error message: {error_div.get_text(strip=True)}")
            return

    except Exception as e:
        print(f"❌ Error during forgot password submission: {e}")
        return

    # Step 3: Access reset password page (should now have session)
    print("\n3. Accessing reset password page...")
    try:
        response = session.get(f"{base_url}/reset_password")
        print(f"Status: {response.status_code}")

        if response.status_code != 200:
            print("❌ Failed to access reset password page")
            return

        print("✅ Reset password page accessible")

    except Exception as e:
        print(f"❌ Error accessing reset password: {e}")
        return

    # Step 4: Test error scenarios on reset password
    print("\n4. Testing error scenarios...")

    # Test 4a: Empty fields
    print("   Testing empty fields...")
    reset_data = {
        'new_password': '',
        'confirm_password': ''
    }

    try:
        response = session.post(f"{base_url}/reset_password", data=reset_data, allow_redirects=False)
        print(f"   Status: {response.status_code}")

        soup = BeautifulSoup(response.text, 'html.parser')
        error_div = soup.find('div', class_='error-banner')

        if error_div:
            error_text = error_div.get_text(strip=True)
            print(f"   ✅ Error message displayed: {error_text}")
        else:
            print("   ❌ No error message displayed for empty fields")

    except Exception as e:
        print(f"   ❌ Error testing empty fields: {e}")

    # Test 4b: Mismatched passwords
    print("   Testing mismatched passwords...")
    reset_data = {
        'new_password': 'ValidPass123!',
        'confirm_password': 'DifferentPass123!'
    }

    try:
        response = session.post(f"{base_url}/reset_password", data=reset_data, allow_redirects=False)
        print(f"   Status: {response.status_code}")

        soup = BeautifulSoup(response.text, 'html.parser')
        error_div = soup.find('div', class_='error-banner')

        if error_div:
            error_text = error_div.get_text(strip=True)
            print(f"   ✅ Error message displayed: {error_text}")
        else:
            print("   ❌ No error message displayed for mismatched passwords")

    except Exception as e:
        print(f"   ❌ Error testing mismatched passwords: {e}")

    # Test 4c: Weak password
    print("   Testing weak password...")
    reset_data = {
        'new_password': 'weak',
        'confirm_password': 'weak'
    }

    try:
        response = session.post(f"{base_url}/reset_password", data=reset_data, allow_redirects=False)
        print(f"   Status: {response.status_code}")

        soup = BeautifulSoup(response.text, 'html.parser')
        error_div = soup.find('div', class_='error-banner')

        if error_div:
            error_text = error_div.get_text(strip=True)
            print(f"   ✅ Error message displayed: {error_text}")
        else:
            print("   ❌ No error message displayed for weak password")

    except Exception as e:
        print(f"   ❌ Error testing weak password: {e}")

    # Test 5: Successful password reset
    print("\n5. Testing successful password reset...")
    reset_data = {
        'new_password': 'NewValidPass123!',
        'confirm_password': 'NewValidPass123!'
    }

    try:
        response = session.post(f"{base_url}/reset_password", data=reset_data, allow_redirects=False)
        print(f"   Status: {response.status_code}")

        if response.status_code == 302:
            print("   ✅ Password reset successful, redirected to login")
        else:
            print("   ❌ Password reset failed")
            soup = BeautifulSoup(response.text, 'html.parser')
            error_div = soup.find('div', class_='error-banner')
            if error_div:
                print(f"   Error message: {error_div.get_text(strip=True)}")

    except Exception as e:
        print(f"   ❌ Error testing successful password reset: {e}")

    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_first_time_login_flow()
