import pytest
import json
import numpy as np
from unittest.mock import patch, MagicMock
from db import (
    insert_patient, fetch_all_patients, search_patient_by_ic, fetch_patient_by_id,
    verify_patient_login, update_patient_password, verify_patient_credentials
)

class TestPatientDatabaseFunctions:
    """Test cases for patient-related database functions"""

    def test_insert_patient(self, db_connection, sample_patient_data):
        """Test patient insertion with face encoding"""
        # Insert patient
        insert_patient(
            sample_patient_data['name'],
            sample_patient_data['ic'],
            sample_patient_data['birthdate'],
            sample_patient_data['email'],
            sample_patient_data['phone'],
            sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Verify insertion by fetching
        patients = fetch_all_patients()
        assert len(patients) > 0

        # Find our test patient
        test_patient = None
        for p in patients:
            if p['ICnumber'] == sample_patient_data['ic']:
                test_patient = p
                break

        assert test_patient is not None
        assert test_patient['name'] == sample_patient_data['name']
        assert test_patient['email'] == sample_patient_data['email']
        assert isinstance(test_patient['encoding'], np.ndarray)
        assert test_patient['encoding'].shape == (128,)

    def test_fetch_all_patients(self, db_connection):
        """Test fetching all patients with encodings"""
        patients = fetch_all_patients()

        # Should return a list
        assert isinstance(patients, list)

        # Each patient should have required fields
        for patient in patients:
            required_fields = ['patientID', 'patientCode', 'name', 'ICnumber', 'email', 'phoneNumber']
            for field in required_fields:
                assert field in patient

            # If encoding exists, it should be numpy array
            if 'encoding' in patient:
                assert isinstance(patient['encoding'], np.ndarray)
                assert patient['encoding'].shape == (128,)

    def test_search_patient_by_ic(self, db_connection, sample_patient_data):
        """Test searching patient by IC number"""
        # First insert a patient
        insert_patient(
            sample_patient_data['name'],
            sample_patient_data['ic'],
            sample_patient_data['birthdate'],
            sample_patient_data['email'],
            sample_patient_data['phone'],
            sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Search for the patient
        patient = search_patient_by_ic(sample_patient_data['ic'])

        assert patient is not None
        assert patient['name'] == sample_patient_data['name']
        assert patient['ICnumber'] == sample_patient_data['ic']

        # Test non-existent IC
        patient = search_patient_by_ic('999999999999')
        assert patient is None

    def test_verify_patient_login(self, db_connection, sample_patient_data):
        """Test patient login verification"""
        # Insert patient
        insert_patient(
            sample_patient_data['name'],
            sample_patient_data['ic'],
            sample_patient_data['birthdate'],
            sample_patient_data['email'],
            sample_patient_data['phone'],
            sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Test successful login
        patient = verify_patient_login(sample_patient_data['ic'], sample_patient_data['password'])
        assert patient is not None
        assert patient['name'] == sample_patient_data['name']
        assert patient['ICnumber'] == sample_patient_data['ic']

        # Test failed login - wrong password
        patient = verify_patient_login(sample_patient_data['ic'], 'wrongpassword')
        assert patient is None

        # Test failed login - wrong IC
        patient = verify_patient_login('999999999999', sample_patient_data['password'])
        assert patient is None

    def test_update_patient_password(self, db_connection, sample_patient_data):
        """Test patient password update"""
        # Insert patient
        insert_patient(
            sample_patient_data['name'],
            sample_patient_data['ic'],
            sample_patient_data['birthdate'],
            sample_patient_data['email'],
            sample_patient_data['phone'],
            sample_patient_data['face_encoding'],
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

    def test_verify_patient_credentials(self, db_connection, sample_patient_data):
        """Test patient credential verification for password reset"""
        # Insert patient
        insert_patient(
            sample_patient_data['name'],
            sample_patient_data['ic'],
            sample_patient_data['birthdate'],
            sample_patient_data['email'],
            sample_patient_data['phone'],
            sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        # Test successful credential verification
        patient = verify_patient_credentials(sample_patient_data['ic'], sample_patient_data['email'])
        assert patient is not None
        assert patient['name'] == sample_patient_data['name']
        assert patient['ICnumber'] == sample_patient_data['ic']
        assert patient['email'] == sample_patient_data['email']

        # Test failed verification - wrong email
        patient = verify_patient_credentials(sample_patient_data['ic'], 'wrong@email.com')
        assert patient is None

        # Test failed verification - wrong IC
        patient = verify_patient_credentials('999999999999', sample_patient_data['email'])
        assert patient is None
