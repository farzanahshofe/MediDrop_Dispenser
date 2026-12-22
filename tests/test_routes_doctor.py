import pytest
from unittest.mock import patch, MagicMock
from flask import session

class TestDoctorRoutes:
    """Test cases for doctor-related Flask routes"""

    def test_doctor_dashboard_access(self, client):
        """Test doctor dashboard access"""
        # Set up doctor session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Doctor'
            sess['name'] = 'DR001'

        response = client.get('/doctor/dashboard')
        assert response.status_code == 200

    def test_doctor_dashboard_no_session(self, client):
        """Test doctor dashboard without session redirects"""
        response = client.get('/doctor/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to login

    def test_doctor_dashboard_wrong_role(self, client):
        """Test doctor dashboard with wrong role"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'PH001'

        response = client.get('/doctor/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to pharmacist dashboard

    def test_doctor_prescriptions_api(self, client):
        """Test doctor prescriptions API"""
        with client.session_transaction() as sess:
            sess['user_id'] = 14
            sess['role'] = 'Doctor'
            sess['name'] = 'DR0001'

        response = client.get('/doctor_prescriptions')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)

    def test_doctor_prescriptions_api_wrong_role(self, client):
        """Test doctor prescriptions API with wrong role"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Patient'
            sess['name'] = 'Test Patient'

        response = client.get('/doctor_prescriptions')
        assert response.status_code == 403
        data = response.get_json()
        assert 'error' in data

    def test_add_prescription_api_success(self, client, sample_patient_data, sample_doctor_data, sample_medicine_data):
        """Test add prescription API success"""
        from db import insert_patient, insert_doctor, insert_medicine

        # Insert dependencies
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )
        doctor_id = insert_doctor(
            sample_doctor_data['name'], sample_doctor_data['dept'],
            sample_doctor_data['email'], sample_doctor_data['phone']
        )
        medicine_id = insert_medicine(
            sample_medicine_data['name'], sample_medicine_data['generic_name'],
            sample_medicine_data['strength'], sample_medicine_data['form'],
            sample_medicine_data['pack_size'], sample_medicine_data['stock_level']
        )

        # Get patient ID
        from db import search_patient_by_ic
        patient = search_patient_by_ic(sample_patient_data['ic'])
        patient_id = patient['patientID']

        with client.session_transaction() as sess:
            sess['user_id'] = doctor_id
            sess['role'] = 'Doctor'
            sess['name'] = 'DR001'

        response = client.post('/add_prescription', json={
            'patient_id': patient_id,
            'doctor_id': doctor_id,
            'items': [{
                'medicine_id': medicine_id,
                'quantity': 30,
                'supply_days': 30,
                'direction': 'Take 1 tablet daily',
                'indication': 'Pain relief',
                'refills': 0
            }],
            'qr_string': 'test_qr_123'
        })

        assert response.status_code == 201
        data = response.get_json()
        assert 'message' in data

    def test_add_prescription_api_missing_data(self, client):
        """Test add prescription API with missing data"""
        with client.session_transaction() as sess:
            sess['user_id'] = 14
            sess['role'] = 'Doctor'
            sess['name'] = 'DR0001'

        response = client.post('/add_prescription', json={})

        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_add_prescription_api_wrong_role(self, client):
        """Test add prescription API with wrong role"""
        with client.session_transaction() as sess:
            sess['user_id'] = 4
            sess['role'] = 'Patient'
            sess['name'] = 'Test Patient'

        response = client.post('/add_prescription', json={
            'patient_id': 1,
            'doctor_id': 1,
            'items': [{'medicine_id': 1, 'quantity': 10}],
            'qr_string': 'test'
        })

        assert response.status_code == 403
        data = response.get_json()
        assert 'error' in data

    def test_doctor_dashboard_with_session(self, client):
        """Test doctor dashboard with proper session"""
        with client.session_transaction() as sess:
            sess['user_id'] = 14
            sess['role'] = 'Doctor'
            sess['name'] = 'DR0001'

        response = client.get('/doctor/dashboard')
        assert response.status_code == 200
        # Should render doctor dashboard template
