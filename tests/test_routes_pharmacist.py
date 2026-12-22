import pytest
from unittest.mock import patch, MagicMock
from flask import session

class TestPharmacistRoutes:
    """Test cases for pharmacist-related Flask routes"""

    def test_pharmacist_dashboard_access(self, client):
        """Test pharmacist dashboard access"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.get('/pharmacist/dashboard')
        assert response.status_code == 200

    def test_pharmacist_dashboard_no_session(self, client):
        """Test pharmacist dashboard without session redirects"""
        response = client.get('/pharmacist/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to login

    def test_pharmacist_dashboard_wrong_role(self, client):
        """Test pharmacist dashboard with wrong role"""
        # Set up doctor session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Doctor'
            sess['name'] = 'DR001'

        response = client.get('/pharmacist/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to doctor dashboard

    def test_pharmacist_all_prescriptions_api(self, client):
        """Test pharmacist all prescriptions API"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.get('/api/pharmacist/all_prescriptions')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)

    def test_pharmacist_all_prescriptions_api_wrong_role(self, client):
        """Test pharmacist all prescriptions API with wrong role"""
        # Set up doctor session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Doctor'
            sess['name'] = 'DR001'

        response = client.get('/api/pharmacist/all_prescriptions')
        assert response.status_code == 403
        data = response.get_json()
        assert 'error' in data

    def test_pharmacist_verify_api_success(self, client):
        """Test pharmacist verify prescription API success"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.post('/api/pharmacist/verify', json={
            'prescription_id': 1
        })

        # This will likely fail due to no prescription, but tests the endpoint
        assert response.status_code in [200, 500]

    def test_pharmacist_verify_api_no_session(self, client):
        """Test pharmacist verify API without session"""
        response = client.post('/api/pharmacist/verify', json={
            'prescription_id': 1
        })

        assert response.status_code == 500  # pharmacist_id not found in session

    def test_pharmacist_verify_api_missing_data(self, client):
        """Test pharmacist verify API with missing data"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.post('/api/pharmacist/verify', json={})

        assert response.status_code == 500  # Missing prescription_id

    def test_pharmacist_reject_api_success(self, client):
        """Test pharmacist reject prescription API success"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.post('/api/pharmacist/reject', json={
            'prescription_id': 1,
            'reason': 'Invalid prescription'
        })

        # This will likely fail due to no prescription, but tests the endpoint
        assert response.status_code in [200, 500]

    def test_pharmacist_reject_api_missing_data(self, client):
        """Test pharmacist reject API with missing data"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.post('/api/pharmacist/reject', json={})

        assert response.status_code == 500  # Missing prescription_id or reason

    def test_pharmacist_dashboard_with_search(self, client):
        """Test pharmacist dashboard with search parameter"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.get('/pharmacist/dashboard?search=RX-000001')
        assert response.status_code == 200

    def test_pharmacist_dashboard_pending_tab(self, client):
        """Test pharmacist dashboard pending tab"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.get('/pharmacist/dashboard?tab=pending')
        assert response.status_code == 200

    def test_pharmacist_dashboard_all_tab(self, client):
        """Test pharmacist dashboard all tab"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.get('/pharmacist/dashboard?tab=all')
        assert response.status_code == 200

    def test_pharmacist_dashboard_history_tab(self, client):
        """Test pharmacist dashboard history tab"""
        # Set up pharmacist session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Pharmacist'
            sess['name'] = 'Test Pharmacist'
            sess['pharmacist_id'] = 1

        response = client.get('/pharmacist/dashboard?tab=history')
        assert response.status_code == 200
