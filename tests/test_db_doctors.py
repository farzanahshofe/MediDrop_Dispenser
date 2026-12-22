import pytest
from db import insert_doctor, fetch_all_doctors, fetch_doctor_by_code

class TestDoctorDatabaseFunctions:
    """Test cases for doctor-related database functions"""

    def test_insert_doctor(self, db_connection, sample_doctor_data):
        """Test doctor insertion"""
        doctor_id = insert_doctor(
            sample_doctor_data['name'],
            sample_doctor_data['dept'],
            sample_doctor_data['email'],
            sample_doctor_data['phone']
        )

        assert doctor_id is not None
        assert isinstance(doctor_id, int)

    def test_fetch_all_doctors(self, db_connection):
        """Test fetching all doctors"""
        doctors = fetch_all_doctors()

        # Should return a list
        assert isinstance(doctors, list)

        # Each doctor should have required fields
        for doctor in doctors:
            required_fields = ['doctorID', 'doctorCode', 'name', 'department', 'email', 'phoneNumber']
            for field in required_fields:
                assert field in doctor

    def test_fetch_doctor_by_code(self, db_connection, sample_doctor_data):
        """Test fetching doctor by code"""
        # Insert doctor first
        doctor_id = insert_doctor(
            sample_doctor_data['name'],
            sample_doctor_data['dept'],
            sample_doctor_data['email'],
            sample_doctor_data['phone']
        )

        # Get the generated doctor code
        doctors = fetch_all_doctors()
        doctor_code = None
        for doc in doctors:
            if doc['doctorID'] == doctor_id:
                doctor_code = doc['doctorCode']
                break

        assert doctor_code is not None

        # Fetch by code
        doctor = fetch_doctor_by_code(doctor_code)

        assert doctor is not None
        assert doctor['doctorID'] == doctor_id
        assert doctor['name'] == sample_doctor_data['name']
        assert doctor['department'] == sample_doctor_data['dept']

    def test_fetch_doctor_by_invalid_code(self, db_connection):
        """Test fetching doctor by invalid code"""
        doctor = fetch_doctor_by_code('INVALID')

        assert doctor is None

    def test_doctor_code_format(self, db_connection, sample_doctor_data):
        """Test doctor code format"""
        insert_doctor(
            sample_doctor_data['name'],
            sample_doctor_data['dept'],
            sample_doctor_data['email'],
            sample_doctor_data['phone']
        )

        doctors = fetch_all_doctors()

        # Find the newly inserted doctor
        new_doctor = None
        for doc in doctors:
            if doc['name'] == sample_doctor_data['name']:
                new_doctor = doc
                break

        assert new_doctor is not None

        # Doctor code should be in format DR-XXXX
        doctor_code = new_doctor['doctorCode']
        assert doctor_code.startswith('DR')
        assert len(doctor_code) == 7  # DR + 4 digits
        assert doctor_code[3:].isdigit()

    def test_doctor_user_creation(self, db_connection, sample_doctor_data):
        """Test that doctor insertion creates associated user account"""
        from db import verify_staff_login, get_staff_code

        # Insert doctor
        doctor_id = insert_doctor(
            sample_doctor_data['name'],
            sample_doctor_data['dept'],
            sample_doctor_data['email'],
            sample_doctor_data['phone']
        )

        # Get doctor code
        doctor_code = get_staff_code('doctors', 'doctorID', doctor_id, 'doctorCode')
        username = doctor_code.replace("-", "")  # Remove hyphens from username
        print(f"Doctor code: {doctor_code}")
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
        assert user['role'] == 'Doctor'
        assert bool(user['needsPasswordReset']) is True
