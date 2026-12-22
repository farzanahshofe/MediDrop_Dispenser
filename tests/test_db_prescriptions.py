import pytest
from unittest.mock import patch
from db import (
    insert_prescription, fetch_all_prescriptions, search_prescriptions_by_patient,
    fetch_prescriptions_by_doctor, fetch_active_prescriptions, fetch_history_prescriptions,
    count_active_prescriptions, verify_qr, dispense_item
)

class TestPrescriptionDatabaseFunctions:
    """Test cases for prescription-related database functions"""

    def test_insert_prescription(self, db_connection, sample_patient_data, sample_doctor_data, sample_medicine_data):
        """Test prescription insertion with items"""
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

        # Insert prescription
        items = [{
            'medicine_id': medicine_id,
            'quantity': 30,
            'supply_days': 30,
            'direction': 'Take 1 tablet daily',
            'indication': 'Pain relief',
            'refills': 0
        }]

        prescription_id = insert_prescription(patient_id, doctor_id, items, 'test_qr_string')

        assert prescription_id is not None
        assert isinstance(prescription_id, int)

    def test_fetch_all_prescriptions(self, db_connection):
        """Test fetching all prescriptions"""
        prescriptions = fetch_all_prescriptions()

        # Should return a list
        assert isinstance(prescriptions, list)

        # Each prescription should have required fields
        for presc in prescriptions:
            required_fields = ['prescriptionID', 'prescCode', 'status', 'createdAt', 'patientName', 'doctorName']
            for field in required_fields:
                assert field in presc

    def test_search_prescriptions_by_patient(self, db_connection, sample_patient_data):
        """Test searching prescriptions by patient ID"""
        from db import insert_patient, search_patient_by_ic

        # Insert patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        patient = search_patient_by_ic(sample_patient_data['ic'])
        patient_id = patient['patientID']

        # Search prescriptions
        prescriptions = search_prescriptions_by_patient(patient_id)

        # Should return a list (may be empty if no prescriptions)
        assert isinstance(prescriptions, list)

    def test_fetch_prescriptions_by_doctor(self, db_connection, sample_doctor_data):
        """Test fetching prescriptions by doctor ID"""
        from db import insert_doctor

        doctor_id = insert_doctor(
            sample_doctor_data['name'], sample_doctor_data['dept'],
            sample_doctor_data['email'], sample_doctor_data['phone']
        )

        prescriptions = fetch_prescriptions_by_doctor(doctor_id)

        # Should return a list (may be empty if no prescriptions)
        assert isinstance(prescriptions, list)

    def test_count_active_prescriptions(self, db_connection, sample_patient_data):
        """Test counting active prescriptions for a patient"""
        from db import insert_patient, search_patient_by_ic

        # Insert patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        patient = search_patient_by_ic(sample_patient_data['ic'])
        patient_id = patient['patientID']

        count = count_active_prescriptions(patient_id)

        assert isinstance(count, int)
        assert count >= 0

    def test_verify_qr_not_found(self, db_connection):
        """Test QR verification with non-existent prescription"""
        result = verify_qr(99999, 'nonexistent_qr')

        assert result['verified'] is False
        assert 'error' in result

    @patch('db.check_pickup_status')
    def test_dispense_item_not_found(self, mock_check, db_connection):
        """Test dispensing non-existent item"""
        mock_check.return_value = True  # Assume pickup is empty

        success = dispense_item(99999)

        assert success is False

    def test_fetch_active_prescriptions(self, db_connection, sample_patient_data):
        """Test fetching active prescriptions for a patient"""
        from db import insert_patient, search_patient_by_ic

        # Insert patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        patient = search_patient_by_ic(sample_patient_data['ic'])
        patient_id = patient['patientID']

        prescriptions = fetch_active_prescriptions(patient_id)

        # Should return a list
        assert isinstance(prescriptions, list)

        # Each prescription should have required fields
        for presc in prescriptions:
            required_fields = ['prescriptionID', 'prescCode', 'status', 'createdAt', 'doctorName']
            for field in required_fields:
                assert field in presc

    def test_fetch_history_prescriptions(self, db_connection, sample_patient_data):
        """Test fetching prescription history for a patient"""
        from db import insert_patient, search_patient_by_ic

        # Insert patient
        insert_patient(
            sample_patient_data['name'], sample_patient_data['ic'], sample_patient_data['birthdate'],
            sample_patient_data['email'], sample_patient_data['phone'], sample_patient_data['face_encoding'],
            sample_patient_data['password']
        )

        patient = search_patient_by_ic(sample_patient_data['ic'])
        patient_id = patient['patientID']

        prescriptions = fetch_history_prescriptions(patient_id)

        # Should return a list
        assert isinstance(prescriptions, list)

        # Each prescription should have required fields
        for presc in prescriptions:
            required_fields = ['prescriptionID', 'prescCode', 'status', 'createdAt', 'doctorName']
            for field in required_fields:
                assert field in presc
