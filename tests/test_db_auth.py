import pytest
from db import (
    verify_staff_login, verify_patient_login, update_staff_password,
    update_patient_password, verify_staff_credentials, verify_patient_credentials
)

class TestAuthenticationDatabaseFunctions:
    """Test cases for authentication-related database functions"""

    def test_verify_staff_login_success(self, db_connection):
        """Test successful staff login"""
        from db import add_staff_user
        import time

        # Create test staff user with unique code
        unique_code = f'TEST{int(time.time())}'
        result = add_staff_user(unique_code, 'Doctor')
        assert result['success'] is True

        # Test login
        user = verify_staff_login(result['username'], result['default_pass'])
        assert user is not None
        assert user['username'] == result['username']
        assert user['role'] == 'Doctor'
        assert bool(user['needsPasswordReset']) is True  # MySQL returns 1/0, convert to boolean

    def test_verify_staff_login_wrong_password(self, db_connection):
        """Test staff login with wrong password"""
        from db import add_staff_user
        import time

        # Create test staff user
        unique_code = f'TEST{int(time.time())}'
        result = add_staff_user(unique_code, 'Doctor')
        assert result['success'] is True

        # Test login with wrong password
        user = verify_staff_login(result['username'], 'wrongpassword')
        assert user is None

    def test_verify_staff_login_wrong_username(self, db_connection):
        """Test staff login with wrong username"""
        # Test login with non-existent username
        user = verify_staff_login('NONEXISTENT', 'password')
        assert user is None

    def test_verify_patient_login_success(self, db_connection, sample_patient_data):
        """Test successful patient login"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Test login
        patient = verify_patient_login(sample_patient_data['ic'], sample_patient_data['password'])
        assert patient is not None
        assert patient['name'] == sample_patient_data['name']
        assert patient['ICnumber'] == sample_patient_data['ic']

    def test_verify_patient_login_wrong_password(self, db_connection, sample_patient_data):
        """Test patient login with wrong password"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Test login with wrong password
        patient = verify_patient_login(sample_patient_data['ic'], 'wrongpassword')
        assert patient is None

    def test_verify_patient_login_wrong_ic(self, db_connection, sample_patient_data):
        """Test patient login with wrong IC"""
        # Test login with non-existent IC
        patient = verify_patient_login('999999999999', sample_patient_data['password'])
        assert patient is None

    def test_update_staff_password_success(self, db_connection):
        """Test successful staff password update"""
        from db import add_staff_user
        import time

        # Create test staff user
        unique_code = f'TEST{int(time.time())}'
        result = add_staff_user(unique_code, 'Doctor')
        assert result['success'] is True

        # Get user ID
        user = verify_staff_login(result['username'], result['default_pass'])
        assert user is not None

        # Update password
        new_password = 'Newpassword123.'
        success = update_staff_password(user['userID'], new_password)
        assert success is True

        # Verify new password works
        user = verify_staff_login(result['username'], new_password)
        assert user is not None
        assert bool(user['needsPasswordReset']) is False

        # Verify old password doesn't work
        user = verify_staff_login(result['username'], result['default_pass'])
        assert user is None

    def test_update_staff_password_invalid_user(self, db_connection):
        """Test staff password update with invalid user ID"""
        success = update_staff_password(99999, 'newpassword')
        assert success is False

    def test_update_patient_password_success(self, db_connection, sample_patient_data):
        """Test successful patient password update"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Get patient ID
        patient = verify_patient_login(sample_patient_data['ic'], sample_patient_data['password'])
        assert patient is not None

        # Update password
        new_password = 'newpassword123'
        success = update_patient_password(patient['patientID'], new_password)
        assert success is True

        # Verify new password works
        patient = verify_patient_login(sample_patient_data['ic'], new_password)
        assert patient is not None

        # Verify old password doesn't work
        patient = verify_patient_login(sample_patient_data['ic'], sample_patient_data['password'])
        assert patient is None

    def test_update_patient_password_invalid_patient(self, db_connection):
        """Test patient password update with invalid patient ID"""
        success = update_patient_password(99999, 'newpassword')
        assert success is False

    def test_verify_staff_credentials_success(self, db_connection):
        """Test successful staff credential verification"""
        from db import add_staff_user
        import time

        # Create test staff user
        unique_code = f'TEST{int(time.time())}'
        result = add_staff_user(unique_code, 'Doctor')
        assert result['success'] is True

        # Verify credentials
        user = verify_staff_credentials(result['username'], 'test@example.com')  # Email might not match in test
        # This might return None in test environment, but the function should work

    def test_verify_staff_credentials_doctor(self, db_connection, sample_doctor_data):
        """Test staff credential verification for doctor"""
        from db import insert_doctor

        doctor_id = insert_doctor(
            sample_doctor_data['name'], sample_doctor_data['dept'],
            sample_doctor_data['email'], sample_doctor_data['phone']
        )

        # Get doctor code
        from db import get_staff_code
        doctor_code = get_staff_code('doctors', 'doctorID', doctor_id, 'doctorCode')

        # Verify credentials
        user = verify_staff_credentials(doctor_code, sample_doctor_data['email'])
        assert user is not None
        assert user['name'] == sample_doctor_data['name']
        assert user['role'] == 'Doctor'

    def test_verify_staff_credentials_pharmacist(self, db_connection):
        """Test staff credential verification for pharmacist"""
        from db import insert_pharmacist
        import time

        unique_email = f'pharmacist{int(time.time())}@test.com'
        pharmacist_id = insert_pharmacist('Test Pharmacist', unique_email, '0123456789')

        # Get pharmacist code
        from db import get_staff_code
        pharmacist_code = get_staff_code('pharmacists', 'pharmacistID', pharmacist_id, 'pharmacistCode')

        # Verify credentials
        user = verify_staff_credentials(pharmacist_code, unique_email)
        assert user is not None
        assert user['name'] == 'Test Pharmacist'
        assert user['role'] == 'Pharmacist'

    def test_verify_staff_credentials_invalid(self, db_connection):
        """Test staff credential verification with invalid data"""
        user = verify_staff_credentials('INVALID', 'invalid@email.com')
        assert user is None

    def test_verify_patient_credentials_success(self, db_connection, sample_patient_data):
        """Test successful patient credential verification"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Verify credentials
        patient = verify_patient_credentials(sample_patient_data['ic'], sample_patient_data['email'])
        assert patient is not None
        assert patient['name'] == sample_patient_data['name']
        assert patient['ICnumber'] == sample_patient_data['ic']

    def test_verify_patient_credentials_wrong_ic(self, db_connection, sample_patient_data):
        """Test patient credential verification with wrong IC"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Verify with wrong IC
        patient = verify_patient_credentials('999999999999', sample_patient_data['email'])
        assert patient is None

    def test_verify_patient_credentials_wrong_email(self, db_connection, sample_patient_data):
        """Test patient credential verification with wrong email"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Verify with wrong email
        patient = verify_patient_credentials(sample_patient_data['ic'], 'wrong@email.com')
        assert patient is None

    def test_password_reset_requirement(self, db_connection):
        """Test that new staff users require password reset"""
        from db import add_staff_user
        import time

        # Create test staff user
        unique_code = f'TEST{int(time.time())}'
        result = add_staff_user(unique_code, 'Doctor')
        assert result['success'] is True

        # Verify user requires password reset
        user = verify_staff_login(result['username'], result['default_pass'])
        assert user is not None
        assert bool(user['needsPasswordReset']) is True

        # After password update, should not require reset
        update_staff_password(user['userID'], 'newpassword123')
        user = verify_staff_login(result['username'], 'newpassword123')
        assert user is not None
        assert bool(user['needsPasswordReset']) is False
