import pytest
from db import insert_pharmacist, fetch_all_pharmacists, fetch_pharmacist_by_id

class TestPharmacistDatabaseFunctions:
    """Test cases for pharmacist-related database functions"""

    def test_insert_pharmacist(self, db_connection):
        """Test pharmacist insertion"""
        import time
        unique_id = int(time.time()) % 1000000
        pharmacist_data = {
            'name': 'Test Pharmacist',
            'email': f'pharmacist{unique_id}@test.com',
            'phone': '0123456789'
        }

        pharmacist_id = insert_pharmacist(
            pharmacist_data['name'],
            pharmacist_data['email'],
            pharmacist_data['phone']
        )

        assert pharmacist_id is not None
        assert isinstance(pharmacist_id, int)

    def test_fetch_all_pharmacists(self, db_connection):
        """Test fetching all pharmacists"""
        pharmacists = fetch_all_pharmacists()

        # Should return a list
        assert isinstance(pharmacists, list)

        # Each pharmacist should have required fields
        for pharmacist in pharmacists:
            required_fields = ['pharmacistID', 'pharmacistCode', 'name', 'email', 'phoneNumber']
            for field in required_fields:
                assert field in pharmacist

    def test_fetch_pharmacist_by_id(self, db_connection):
        """Test fetching pharmacist by ID"""
        # Insert pharmacist
        import time
        unique_id = int(time.time()) % 1000000
        pharmacist_data = {
            'name': 'Test Pharmacist 2',
            'email': f'pharmacist2{unique_id}@test.com',
            'phone': '0123456789'
        }

        pharmacist_id = insert_pharmacist(
            pharmacist_data['name'],
            pharmacist_data['email'],
            pharmacist_data['phone']
        )

        # Fetch by ID
        pharmacist = fetch_pharmacist_by_id(pharmacist_id)

        assert pharmacist is not None
        assert pharmacist['pharmacistID'] == pharmacist_id
        assert pharmacist['name'] == pharmacist_data['name']
        assert pharmacist['email'] == pharmacist_data['email']

    def test_fetch_pharmacist_by_invalid_id(self, db_connection):
        """Test fetching pharmacist by invalid ID"""
        pharmacist = fetch_pharmacist_by_id(99999)

        assert pharmacist is None

    def test_pharmacist_code_format(self, db_connection):
        """Test pharmacist code format"""
        import time
        unique_id = int(time.time()) % 1000000
        pharmacist_data = {
            'name': 'Test Pharmacist 3',
            'email': f'pharmacist3{unique_id}@test.com',
            'phone': '0123456789'
        }

        insert_pharmacist(
            pharmacist_data['name'],
            pharmacist_data['email'],
            pharmacist_data['phone']
        )

        pharmacists = fetch_all_pharmacists()

        # Find the newly inserted pharmacist
        new_pharmacist = None
        for pharm in pharmacists:
            if pharm['name'] == pharmacist_data['name']:
                new_pharmacist = pharm
                break

        assert new_pharmacist is not None

        # Pharmacist code should be in format PHARMXXXX
        pharmacist_code = new_pharmacist['pharmacistCode']
        assert pharmacist_code.startswith('PHARM')
        assert len(pharmacist_code) == 10  # PHARM + '-' + 4 digits
        assert pharmacist_code[6:].isdigit()

    def test_pharmacist_user_creation(self, db_connection):
        """Test that pharmacist insertion creates associated user account"""
        from db import get_staff_code, verify_staff_login

        import time
        unique_id = int(time.time()) % 1000000
        pharmacist_data = {
            'name': 'Test Pharmacist 4',
            'email': f'pharmacist4{unique_id}@test.com',
            'phone': '0123456789'
        }

        # Insert pharmacist
        pharmacist_id = insert_pharmacist(
            pharmacist_data['name'],
            pharmacist_data['email'],
            pharmacist_data['phone']
        )

        # Get pharmacist code
        pharmacist_code = get_staff_code('pharmacists', 'pharmacistID', pharmacist_id, 'pharmacistCode')
        username = pharmacist_code.replace("-", "")  # Remove hyphens from username
        print(f"Pharmacist code: {pharmacist_code}")
        print(f"Username: {username}")
        print(f"Expected password: A{username}")

        # Check if user was created in database
        connection = db_connection
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        db_user = cursor.fetchone()
        print(f"User in database: {db_user}")
        cursor.close()

        # Try to login with default password
        user = verify_staff_login(username, f"A{username}")
        print(f"Login result: {user}")

        assert user is not None
        assert user['role'] == 'Pharmacist'
        assert bool(user['needsPasswordReset']) is True
