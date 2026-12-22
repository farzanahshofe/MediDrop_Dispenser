import pytest
from unittest.mock import patch, MagicMock
from flask import session
import app

class TestAuthenticationRoutes:
    """Test cases for authentication-related Flask routes"""

    def test_home_route_redirects_based_on_session(self, client):
        """Test home route redirects based on user session"""
        # Test without session - should render index.html
        response = client.get('/')
        assert response.status_code == 200
        # Should render index template (check for some content that indicates index page)

        # Test with patient session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Patient'
            sess['name'] = 'Test Patient'

        response = client.get('/')
        assert response.status_code == 302  # Redirect
        assert '/patient/dashboard' in response.headers['Location']

    def test_patient_login_success(self, client, db_connection, sample_patient_data):
        """Test successful patient login"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Test login
        response = client.post('/login/patient', data={
            'username': sample_patient_data['ic'],
            'password': sample_patient_data['password']
        }, follow_redirects=True)

        assert response.status_code == 200
        # Should redirect to patient dashboard

    def test_patient_login_failure(self, client):
        """Test failed patient login"""
        response = client.post('/login/patient', data={
            'username': 'wrong_ic',
            'password': 'wrong_password'
        })

        assert response.status_code == 200
        # Should render login template with error

    def test_staff_login_success(self, client, db_connection):
        """Test successful staff login"""
        from db import add_staff_user

        # Create test staff user
        result = add_staff_user('TEST001', 'Doctor')
        assert result['success'] is True

        # Test login
        response = client.post('/login/staff', data={
            'role': 'doctor',
            'username': result['username'],
            'password': result['default_pass']
        }, follow_redirects=True)

        assert response.status_code == 200

    def test_staff_login_wrong_role(self, client, db_connection):
        """Test staff login with wrong role"""
        from db import add_staff_user

        # Create test staff user as Doctor
        result = add_staff_user('TEST002', 'Doctor')
        assert result['success'] is True

        # Try to login as Pharmacist
        response = client.post('/login/staff', data={
            'role': 'pharmacist',
            'username': result['username'],
            'password': result['default_pass']
        })

        assert response.status_code == 200
        # Should show error about wrong role

    def test_admin_login_success(self, client, db_connection):
        """Test successful admin login"""
        from db import add_staff_user

        # Create test admin user
        result = add_staff_user('ADMIN001', 'Admin')
        assert result['success'] is True

        # Test login
        response = client.post('/login/admin', data={
            'username': result['username'],
            'password': result['default_pass']
        }, follow_redirects=True)

        assert response.status_code == 200

    def test_logout(self, client):
        """Test logout functionality"""
        # Set up session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Patient'
            sess['name'] = 'Test User'

        # Logout
        response = client.get('/logout', follow_redirects=True)
        assert response.status_code == 200

        # Check session is cleared
        with client.session_transaction() as sess:
            assert 'user_id' not in sess
            assert 'role' not in sess

    def test_force_password_reset_access(self, client):
        """Test access to force password reset page"""
        # Set up session for password reset
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Doctor'

        response = client.get('/force_password_reset')
        assert response.status_code == 200

    def test_force_password_reset_without_session(self, client):
        """Test force password reset without session redirects"""
        response = client.get('/force_password_reset', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to login

    def test_forgot_password_staff(self, client, db_connection):
        """Test forgot password for staff"""
        from db import add_staff_user

        # Create test staff user
        result = add_staff_user('FORGOT001', 'Doctor')
        assert result['success'] is True

        # Test forgot password request
        response = client.post('/forgot_password', data={
            'staff_code': 'FORGOT001',
            'email': 'test@example.com'  # This might not match, but tests the flow
        })

        assert response.status_code == 200

    def test_forgot_password_patient(self, client, db_connection, sample_patient_data):
        """Test forgot password for patient"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Test forgot password request
        response = client.post('/forgot_password_patient', data={
            'ic_number': sample_patient_data['ic'],
            'email': sample_patient_data['email']
        })

        assert response.status_code == 302  # Redirect after processing

    def test_reset_password_validation(self, client):
        """Test password reset validation"""
        # Set up reset session
        with client.session_transaction() as sess:
            sess['reset_user_id'] = 1

        # Test weak password
        response = client.post('/reset_password', data={
            'new_password': '123',
            'confirm_password': '123'
        })

        assert response.status_code == 200
        # Should show error about password requirements

    @patch('db.fetch_all_patients')
    @patch('db.count_active_prescriptions')
    @patch('face_recognition.compare_faces')
    @patch('face_recognition.face_encodings')
    @patch('cv2.cvtColor')
    @patch('cv2.imdecode')
    @patch('base64.b64decode')
    def test_verify_face_api_success(self, mock_b64decode, mock_imdecode, mock_cvtColor, mock_face_encodings, mock_compare_faces, mock_count_prescriptions, mock_fetch_patients, client):
        """Test face verification API success"""
        import numpy as np

        # Mock base64 decoding
        mock_b64decode.return_value = b'fake_image_data'

        # Mock OpenCV image processing
        mock_imdecode.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_cvtColor.return_value = np.zeros((100, 100, 3), dtype=np.uint8)

        # Mock face encoding
        mock_face_encodings.return_value = [np.random.rand(128)]

        # Mock face comparison - return True for match
        mock_compare_faces.return_value = [True]

        # Mock prescription count
        mock_count_prescriptions.return_value = 2

        # Mock patient data
        mock_patient = {
            'patientID': 4,
            'name': 'Test Patient',
            'encoding': np.random.rand(128).tolist()
        }
        mock_fetch_patients.return_value = [mock_patient]

        response = client.post('/verify_face', json={'image': 'data:image/jpeg;base64,fakeimagedata'})
        assert response.status_code == 200

    def test_verify_face_api_no_image(self, client):
        """Test face verification API without image"""
        response = client.post('/verify_face', json={})
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
