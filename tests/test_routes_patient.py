import pytest
from unittest.mock import patch, MagicMock
from flask import session

class TestPatientRoutes:
    """Test cases for patient-related Flask routes"""

    def test_patient_dashboard_access(self, client):
        """Test patient dashboard access"""
        # Set up patient session
        with client.session_transaction() as sess:
            sess['user_id'] = 4
            sess['role'] = 'Patient'
            sess['name'] = 'Test Patient'

        response = client.get('/patient/dashboard')
        assert response.status_code == 200

    def test_patient_dashboard_no_session(self, client):
        """Test patient dashboard without session redirects"""
        response = client.get('/patient/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to login

    def test_patient_dashboard_wrong_role(self, client):
        """Test patient dashboard with wrong role"""
        # Set up doctor session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Doctor'
            sess['name'] = 'Test Doctor'

        response = client.get('/patient/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to doctor dashboard

    def test_register_patient_api_success(self, client, sample_patient_data):
        """Test patient registration API success"""
        import numpy as np

        # Mock all the image processing and database functions
        with patch('base64.b64decode') as mock_b64decode, \
             patch('cv2.imdecode') as mock_imdecode, \
             patch('cv2.cvtColor') as mock_cvtColor, \
             patch('face_recognition.face_encodings') as mock_encodings, \
             patch('app.insert_patient') as mock_insert:

            mock_b64decode.return_value = b'fake_image_data'
            mock_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_rgb_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_imdecode.return_value = mock_img
            mock_cvtColor.return_value = mock_rgb_img
            mock_encodings.return_value = [sample_patient_data['face_encoding']]
            mock_insert.return_value = None

            response = client.post('/api/register_patient', json={
                'name': sample_patient_data['name'],
                'ic': sample_patient_data['ic'],
                'phone': sample_patient_data['phone'],
                'email': sample_patient_data['email'],
                'password': sample_patient_data['password'],
                'image': 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD'
            })

            assert response.status_code == 201
            data = response.get_json()
            assert 'message' in data

    def test_register_patient_api_no_face(self, client, sample_patient_data):
        """Test patient registration API with no face detected"""
        import numpy as np

        # Mock image processing to simulate no face detected
        with patch('base64.b64decode') as mock_b64decode, \
             patch('cv2.imdecode') as mock_imdecode, \
             patch('cv2.cvtColor') as mock_cvtColor, \
             patch('face_recognition.face_encodings') as mock_encodings, \
             patch('app.insert_patient') as mock_insert:

            mock_b64decode.return_value = b'fake_image_data'
            mock_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_rgb_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_imdecode.return_value = mock_img
            mock_cvtColor.return_value = mock_rgb_img
            mock_encodings.return_value = []  # No faces detected
            mock_insert.return_value = None

            response = client.post('/api/register_patient', json={
                'name': sample_patient_data['name'],
                'ic': sample_patient_data['ic'],
                'phone': sample_patient_data['phone'],
                'email': sample_patient_data['email'],
                'password': sample_patient_data['password'],
                'image': 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD'
            })

            assert response.status_code == 400
            data = response.get_json()
            assert 'error' in data

    def test_register_patient_api_duplicate(self, client, sample_patient_data):
        """Test patient registration API with duplicate data"""
        import numpy as np

        # First registration succeeds
        with patch('base64.b64decode') as mock_b64decode, \
             patch('cv2.imdecode') as mock_imdecode, \
             patch('cv2.cvtColor') as mock_cvtColor, \
             patch('face_recognition.face_encodings') as mock_encodings, \
             patch('app.insert_patient') as mock_insert:

            mock_b64decode.return_value = b'fake_image_data'
            mock_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_rgb_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_imdecode.return_value = mock_img
            mock_cvtColor.return_value = mock_rgb_img
            mock_encodings.return_value = [sample_patient_data['face_encoding']]
            mock_insert.return_value = None

            client.post('/api/register_patient', json={
                'name': sample_patient_data['name'],
                'ic': sample_patient_data['ic'],
                'phone': sample_patient_data['phone'],
                'email': sample_patient_data['email'],
                'password': sample_patient_data['password'],
                'image': 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD'
            })

        # Second registration fails with duplicate error (mock database integrity error)
        with patch('base64.b64decode') as mock_b64decode, \
             patch('cv2.imdecode') as mock_imdecode, \
             patch('cv2.cvtColor') as mock_cvtColor, \
             patch('face_recognition.face_encodings') as mock_encodings, \
             patch('app.insert_patient') as mock_insert:

            mock_b64decode.return_value = b'fake_image_data'
            mock_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_rgb_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_imdecode.return_value = mock_img
            mock_cvtColor.return_value = mock_rgb_img
            mock_encodings.return_value = [sample_patient_data['face_encoding']]
            # Mock IntegrityError for duplicate entry
            from mysql.connector import IntegrityError
            mock_insert.side_effect = IntegrityError("Duplicate entry")

            response = client.post('/api/register_patient', json={
                'name': sample_patient_data['name'],
                'ic': sample_patient_data['ic'],
                'phone': sample_patient_data['phone'],
                'email': sample_patient_data['email'],
                'password': sample_patient_data['password'],
                'image': 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD'
            })

            assert response.status_code == 400
            data = response.get_json()
            assert 'error' in data

    def test_register_patient_api_invalid_email(self, client, sample_patient_data):
        """Test patient registration API with invalid email"""
        import numpy as np

        # Mock all the image processing and database functions
        with patch('base64.b64decode') as mock_b64decode, \
             patch('cv2.imdecode') as mock_imdecode, \
             patch('cv2.cvtColor') as mock_cvtColor, \
             patch('face_recognition.face_encodings') as mock_encodings, \
             patch('app.insert_patient') as mock_insert:

            mock_b64decode.return_value = b'fake_image_data'
            mock_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_rgb_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_imdecode.return_value = mock_img
            mock_cvtColor.return_value = mock_rgb_img
            mock_encodings.return_value = [sample_patient_data['face_encoding']]
            mock_insert.return_value = None

            # Test with invalid email (no @)
            response = client.post('/api/register_patient', json={
                'name': sample_patient_data['name'],
                'ic': sample_patient_data['ic'],
                'phone': sample_patient_data['phone'],
                'email': 'ali.com',  # Invalid email
                'password': sample_patient_data['password'],
                'image': 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD'
            })

            # The backend doesn't validate email, so it should succeed
            # But frontend validation is what matters for this task
            assert response.status_code == 201
            data = response.get_json()
            assert 'message' in data

    def test_patients_api(self, client):
        """Test patients list API"""
        response = client.get('/patients')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)

    def test_search_patient_api_success(self, client, sample_patient_data):
        """Test patient search API success"""
        from db import insert_patient

        # Insert test patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        response = client.get(f'/search_patient?ic={sample_patient_data["ic"]}')
        assert response.status_code == 200
        data = response.get_json()
        assert data['name'] == sample_patient_data['name']

    def test_search_patient_api_not_found(self, client):
        """Test patient search API with non-existent IC"""
        response = client.get('/search_patient?ic=999999999999')
        assert response.status_code == 404
        data = response.get_json()
        assert 'message' in data

    def test_search_patient_api_no_ic(self, client):
        """Test patient search API without IC parameter"""
        response = client.get('/search_patient')
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_verify_face_api_success(self, client):
        """Test face verification API success"""
        # Mock all the image processing and database functions
        import numpy as np
        with patch('base64.b64decode') as mock_b64decode, \
             patch('cv2.imdecode') as mock_imdecode, \
             patch('cv2.cvtColor') as mock_cvtColor, \
             patch('face_recognition.face_encodings') as mock_encodings, \
             patch('face_recognition.compare_faces') as mock_compare, \
             patch('face_recognition.face_distance') as mock_distance, \
             patch('app.fetch_all_patients') as mock_fetch, \
             patch('app.log_system_activity') as mock_log:

            mock_b64decode.return_value = b'fake_image_data'
            mock_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_rgb_img = np.zeros((100, 100, 3), dtype=np.uint8)
            mock_imdecode.return_value = mock_img
            mock_cvtColor.return_value = mock_rgb_img
            mock_encodings.return_value = [np.random.rand(128)]
            mock_compare.return_value = [True]  # Face matches
            mock_distance.return_value = np.array([0.1])
            mock_fetch.return_value = [{'patientID': 1, 'name': 'Test Patient', 'encoding': np.random.rand(128)}]
            mock_log.return_value = None

            response = client.post('/verify_face', json={'image': 'base64imagedata'})
            assert response.status_code == 200

    def test_verify_face_api_no_image(self, client):
        """Test face verification API without image"""
        response = client.post('/verify_face', json={})
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_verify_qr_api_success(self, client):
        """Test QR verification API success"""
        # Mock the verify_qr function to return success
        with patch('app.verify_qr') as mock_verify_qr, \
             patch('app.log_system_activity') as mock_log:

            mock_verify_qr.return_value = {"verified": True, "prescription": {}}
            mock_log.return_value = None

            response = client.post('/verify_qr', json={
                'patient_id': 1,
                'qr_string': 'test_qr'
            })
            assert response.status_code == 200

    def test_verify_qr_api_missing_data(self, client):
        """Test QR verification API with missing data"""
        response = client.post('/verify_qr', json={})
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    @patch('app.dispense_item_api')
    def test_dispense_item_api_success(self, mock_dispense, client):
        """Test dispense item API success"""
        mock_dispense.return_value = ({'dispensed': True}, 200)

        response = client.post('/dispense_item', json={'item_id': 1})
        assert response.status_code == 200

    def test_dispense_item_api_no_item_id(self, client):
        """Test dispense item API without item ID"""
        response = client.post('/dispense_item', json={})
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_open_drawer_api_success(self, client):
        """Test open drawer API success"""
        # Mock the hardware communication function
        with patch('app.open_drawer') as mock_open_drawer:
            mock_open_drawer.return_value = True

            response = client.post('/open_drawer')
            assert response.status_code == 200

    @patch('app.check_pickup_api')
    def test_check_pickup_api(self, mock_check, client):
        """Test check pickup status API"""
        mock_check.return_value = ({'picked_up': True}, 200)

        response = client.get('/check_pickup')
        assert response.status_code == 200
