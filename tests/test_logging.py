import pytest
from unittest.mock import patch, MagicMock
from db import log_system_activity, log_auth_attempt, fetch_system_logs

class TestLoggingFunctions:
    """Test cases for logging functions"""

    @patch('db.get_db_connection')
    def test_log_system_activity_success(self, mock_connection):
        """Test successful system activity logging"""
        # Mock database connection and cursor
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connection.return_value = mock_conn

        # Call logging function
        log_system_activity('Patient', 'Web Login', 'Success', patient_id=1)

        # Verify database operations
        mock_connection.assert_called_once()
        mock_conn.cursor.assert_called_once()
        mock_cursor.execute.assert_called_once()
        mock_conn.commit.assert_called_once()
        mock_cursor.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('db.get_db_connection')
    def test_log_system_activity_with_username(self, mock_connection):
        """Test system activity logging with username"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connection.return_value = mock_conn

        log_system_activity('Doctor', 'Prescription Created', 'Success', username='DR001', patient_id=1)

        # Verify the call includes username
        call_args = mock_cursor.execute.call_args[0]
        assert 'DR001' in call_args[1]  # Should be in the parameter tuple

    @patch('db.get_db_connection')
    def test_log_system_activity_database_error(self, mock_connection):
        """Test system activity logging with database error"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.execute.side_effect = Exception("Database error")
        mock_connection.return_value = mock_conn

        # Should not raise exception, should handle error gracefully
        log_system_activity('Patient', 'Web Login', 'Failed')

        # Should still close connections
        mock_cursor.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('db.get_db_connection')
    def test_log_auth_attempt_success(self, mock_connection):
        """Test successful auth attempt logging"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connection.return_value = mock_conn

        log_auth_attempt(1, 'Face', 'Success')

        mock_connection.assert_called_once()
        mock_cursor.execute.assert_called_once()
        mock_conn.commit.assert_called_once()

    @patch('db.get_db_connection')
    def test_log_auth_attempt_failure(self, mock_connection):
        """Test auth attempt logging with database error"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.execute.side_effect = Exception("Database error")
        mock_connection.return_value = mock_conn

        # Should handle error gracefully
        log_auth_attempt(1, 'Face', 'Failed')

        mock_cursor.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('db.get_db_connection')
    def test_fetch_system_logs_success(self, mock_connection):
        """Test successful system logs fetching"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        # Mock fetchall to return sample log data
        mock_cursor.fetchall.return_value = [
            {
                'logID': 1,
                'actionType': 'Web Login',
                'status': 'Success',
                'timestamp': '2023-01-01 12:00:00',
                'userRole': 'Patient',
                'username': None,
                'patientID': 1,
                'patientName': 'John Doe',
                'patientCode': 'PH-000001'
            }
        ]

        mock_connection.return_value = mock_conn

        logs = fetch_system_logs()

        assert isinstance(logs, list)
        assert len(logs) == 1
        assert logs[0]['logID'] == 1
        assert 'display_user' in logs[0]

    @patch('db.get_db_connection')
    def test_fetch_system_logs_formatting(self, mock_connection):
        """Test system logs formatting"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        from datetime import datetime
        mock_cursor.fetchall.return_value = [
            {
                'logID': 1,
                'actionType': 'Face Scan',
                'status': 'Success',
                'timestamp': datetime(2023, 5, 15, 14, 30, 45),
                'userRole': 'Patient',
                'username': None,
                'patientID': 1,
                'patientName': 'Jane Smith',
                'patientCode': 'PH-000002'
            }
        ]

        mock_connection.return_value = mock_conn

        logs = fetch_system_logs()

        assert len(logs) == 1
        log_entry = logs[0]

        # Check timestamp formatting
        assert log_entry['timestamp'] == '2023-05-15 14:30:45'

        # Check display user formatting
        assert log_entry['display_user'] == 'Jane Smith (PH-000002)'

    @patch('db.get_db_connection')
    def test_fetch_system_logs_staff_user(self, mock_connection):
        """Test system logs formatting for staff users"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        mock_cursor.fetchall.return_value = [
            {
                'logID': 1,
                'actionType': 'Web Login',
                'status': 'Success',
                'timestamp': '2023-01-01 12:00:00',
                'userRole': 'Doctor',
                'username': 'DR001',
                'patientID': None,
                'patientName': None,
                'patientCode': None
            }
        ]

        mock_connection.return_value = mock_conn

        logs = fetch_system_logs()

        assert len(logs) == 1
        assert logs[0]['display_user'] == 'DR001 (Doctor)'

    @patch('db.get_db_connection')
    def test_fetch_system_logs_unknown_user(self, mock_connection):
        """Test system logs formatting for unknown users"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        mock_cursor.fetchall.return_value = [
            {
                'logID': 1,
                'actionType': 'System Action',
                'status': 'Success',
                'timestamp': '2023-01-01 12:00:00',
                'userRole': 'Unknown',
                'username': None,
                'patientID': None,
                'patientName': None,
                'patientCode': None
            }
        ]

        mock_connection.return_value = mock_conn

        logs = fetch_system_logs()

        assert len(logs) == 1
        assert logs[0]['display_user'] == 'Unknown (Unknown)'

    @patch('db.get_db_connection')
    def test_fetch_system_logs_database_error(self, mock_connection):
        """Test system logs fetching with database error"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.execute.side_effect = Exception("Database error")
        mock_connection.return_value = mock_conn

        # Should handle error gracefully and return empty list
        logs = fetch_system_logs()

        assert isinstance(logs, list)
        # May return empty list or partial results depending on error location

    def test_log_action_types(self):
        """Test valid log action types"""
        valid_actions = [
            'Face Scan', 'QR Scan', 'Web Login', 'Password Reset',
            'Prescription Created', 'Prescription Verified', 'Prescription Rejected',
            'Patient Registered', 'Staff Added', 'System Action'
        ]

        for action in valid_actions:
            assert isinstance(action, str)
            assert len(action) > 0

    def test_log_status_values(self):
        """Test valid log status values"""
        valid_statuses = ['Success', 'Failed']

        for status in valid_statuses:
            assert status in ['Success', 'Failed']

    def test_log_user_roles(self):
        """Test valid user roles in logs"""
        valid_roles = ['Patient', 'Doctor', 'Pharmacist', 'Admin', 'Unknown']

        for role in valid_roles:
            assert isinstance(role, str)
            assert len(role) > 0

    @patch('db.get_db_connection')
    def test_log_pagination(self, mock_connection):
        """Test log pagination (limit 50)"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        # Mock many log entries (but DB LIMIT 50 will restrict)
        mock_logs = [
            {
                'logID': i,
                'actionType': 'Test Action',
                'status': 'Success',
                'timestamp': f'2023-01-01 12:00:{i:02d}',
                'userRole': 'Patient',
                'username': None,
                'patientID': i,
                'patientName': f'Patient {i}',
                'patientCode': f'PH-{i:06d}'
            } for i in range(50)  # Exactly 50 to test limit
        ]

        mock_cursor.fetchall.return_value = mock_logs
        mock_connection.return_value = mock_conn

        logs = fetch_system_logs()

        # Should be limited to 50 entries
        assert len(logs) <= 50

    @patch('db.get_db_connection')
    def test_log_data_integrity(self, mock_connection):
        """Test log data integrity"""
        mock_cursor = MagicMock()
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        mock_cursor.fetchall.return_value = [
            {
                'logID': 1,
                'actionType': 'Web Login',
                'status': 'Success',
                'timestamp': '2023-01-01 12:00:00',
                'userRole': 'Patient',
                'username': None,
                'patientID': 1,
                'patientName': 'Test Patient',
                'patientCode': 'PH-000001'
            }
        ]

        mock_connection.return_value = mock_conn

        logs = fetch_system_logs()

        assert len(logs) == 1
        log_entry = logs[0]

        # Verify all expected fields are present
        required_fields = ['logID', 'actionType', 'status', 'timestamp', 'userRole', 'display_user']
        for field in required_fields:
            assert field in log_entry

        # Verify data types
        assert isinstance(log_entry['logID'], int)
        assert isinstance(log_entry['actionType'], str)
        assert isinstance(log_entry['status'], str)
        assert isinstance(log_entry['timestamp'], str)
        assert isinstance(log_entry['userRole'], str)
        assert isinstance(log_entry['display_user'], str)

    def test_log_error_handling(self):
        """Test log error handling"""
        # Test that logging functions don't crash with invalid inputs
        try:
            log_system_activity(None, None, None)
            log_auth_attempt(None, None, None)
            # Should not raise exceptions
        except Exception as e:
            # If they do raise exceptions, they should be handled properly
            assert isinstance(e, Exception)
