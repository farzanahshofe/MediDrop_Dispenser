import pytest
from unittest.mock import patch, MagicMock
from flask import session

class TestAdminRoutes:
    """Test cases for admin-related Flask routes"""

    def test_admin_dashboard_access(self, client):
        """Test admin dashboard access"""
        # Set up admin session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Admin'
            sess['name'] = 'Admin'

        response = client.get('/admin/dashboard')
        assert response.status_code == 200

    def test_admin_dashboard_no_session(self, client):
        """Test admin dashboard without session redirects"""
        response = client.get('/admin/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to login

    def test_admin_dashboard_wrong_role(self, client):
        """Test admin dashboard with wrong role"""
        # Set up doctor session
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Doctor'
            sess['name'] = 'DR001'

        response = client.get('/admin/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to doctor dashboard

    def test_admin_logs_api(self, client):
        """Test admin logs API"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Admin'
            sess['name'] = 'Admin'

        response = client.get('/admin/logs')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)

    def test_admin_logs_api_wrong_role(self, client):
        """Test admin logs API with wrong role"""
        with client.session_transaction() as sess:
            sess['user_id'] = 14
            sess['role'] = 'Doctor'
            sess['name'] = 'DR0001'

        response = client.get('/admin/logs')
        assert response.status_code == 403
        data = response.get_json()
        assert 'error' in data

    def test_add_staff_api_doctor_success(self, client):
        """Test add staff API for doctor success"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Admin'
            sess['name'] = 'admin'

        response = client.post('/admin/add_staff', json={
            'role': 'Doctor',
            'name': 'Dr. Test Doctor',
            'email': 'doctor@test.com',
            'phone': '0123456789',
            'department': 'Cardiology'
        })

        assert response.status_code == 201
        data = response.get_json()
        assert 'message' in data

    def test_add_staff_api_pharmacist_success(self, client):
        """Test add staff API for pharmacist success"""
        import time
        unique_id = int(time.time()) % 1000000
        unique_email = f'pharmacist{unique_id}@test.com'

        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Admin'
            sess['name'] = 'Admin'

        response = client.post('/admin/add_staff', json={
            'role': 'Pharmacist',
            'name': 'Test Pharmacist',
            'email': unique_email,
            'phone': '0123456789'
        })

        assert response.status_code == 201
        data = response.get_json()
        assert 'message' in data

    def test_add_staff_api_wrong_role(self, client):
        """Test add staff API with wrong admin role"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Doctor'
            sess['name'] = 'DR001'

        response = client.post('/admin/add_staff', json={
            'role': 'Doctor',
            'name': 'Dr. Test Doctor',
            'email': 'doctor@test.com',
            'phone': '0123456789',
            'department': 'Cardiology'
        })

        assert response.status_code == 403
        data = response.get_json()
        assert 'error' in data

    def test_add_staff_api_missing_data(self, client):
        """Test add staff API with missing data"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Admin'
            sess['name'] = 'Admin'

        response = client.post('/admin/add_staff', json={})

        assert response.status_code == 500
        data = response.get_json()
        assert 'error' in data

    def test_add_staff_api_invalid_role(self, client):
        """Test add staff API with invalid role"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Admin'
            sess['name'] = 'Admin'

        response = client.post('/admin/add_staff', json={
            'role': 'InvalidRole',
            'name': 'Test User',
            'email': 'test@test.com',
            'phone': '0123456789'
        })

        assert response.status_code == 500
        data = response.get_json()
        assert 'error' in data

    def test_doctors_api(self, client):
        """Test doctors list API"""
        response = client.get('/doctors')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)

    def test_medicines_api(self, client):
        """Test medicines list API"""
        response = client.get('/medicines')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)

    def test_prescriptions_api(self, client):
        """Test prescriptions list API"""
        response = client.get('/prescriptions')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)

    def test_admin_dashboard_with_session(self, client):
        """Test admin dashboard with proper session"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['role'] = 'Admin'
            sess['name'] = 'Admin'

        response = client.get('/admin/dashboard')
        assert response.status_code == 200
        # Should render admin dashboard template
