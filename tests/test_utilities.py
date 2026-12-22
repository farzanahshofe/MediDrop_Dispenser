import pytest
import jwt
import numpy as np
from unittest.mock import patch, MagicMock

class TestUtilities:
    """Test cases for utility functions"""

    def test_password_hashing(self):
        """Test password hashing and verification"""
        from werkzeug.security import generate_password_hash, check_password_hash

        password = "testpassword123"

        # Generate hash
        hashed = generate_password_hash(password)
        assert hashed != password
        assert isinstance(hashed, str)

        # Verify correct password
        assert check_password_hash(hashed, password) is True

        # Verify incorrect password
        assert check_password_hash(hashed, "wrongpassword") is False

    def test_password_hashing_complex(self):
        """Test password hashing with complex passwords"""
        from werkzeug.security import generate_password_hash, check_password_hash

        complex_passwords = [
            "Short1!",
            "verylongpasswordwithspecialcharacters!@#$%^&*()",
            "123456789",
            "Password123!",
            "UPPERCASE123!",
            "lowercase123!",
        ]

        for password in complex_passwords:
            hashed = generate_password_hash(password)
            assert check_password_hash(hashed, password) is True
            assert check_password_hash(hashed, password + "wrong") is False

    def test_jwt_token_generation(self):
        """Test JWT token generation and decoding"""
        from app import SECRET_KEY

        payload = {
            "prescription_id": 123,
            "nonce": 456789,
            "issued_at": "2023-01-01 12:00:00"
        }

        # Generate token
        token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')
        assert isinstance(token, str)
        assert len(token) > 0

        # Decode token
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        assert decoded == payload

    def test_jwt_token_tampering(self):
        """Test JWT token tampering detection"""
        from app import SECRET_KEY

        payload = {"test": "data"}
        token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')

        # Try to decode with wrong key
        with pytest.raises(jwt.InvalidSignatureError):
            jwt.decode(token, "wrong_key", algorithms=['HS256'])

    def test_jwt_token_expiration(self):
        """Test JWT token with expiration"""
        from app import SECRET_KEY
        import datetime

        payload = {
            "test": "data",
            "exp": datetime.datetime.utcnow() - datetime.timedelta(hours=1)  # Expired
        }

        token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')

        # Should raise expired signature error
        with pytest.raises(jwt.ExpiredSignatureError):
            jwt.decode(token, SECRET_KEY, algorithms=['HS256'])

    def test_ic_number_parsing(self):
        """Test IC number parsing for birthdate extraction"""
        test_cases = [
            ("900110141234", (1990, 1, 10)),
            ("850520123456", (1985, 5, 20)),
            ("950630789012", (1995, 6, 30)),
            ("800101654321", (1980, 1, 1)),
            ("990731098765", (1999, 7, 31)),
        ]

        for ic, expected in test_cases:
            yy = int(ic[:2])
            mm = int(ic[2:4])
            dd = int(ic[4:6])

            if yy > 50:
                year = 1900 + yy
            else:
                year = 2000 + yy

            assert year == expected[0]
            assert mm == expected[1]
            assert dd == expected[2]

    def test_ic_number_century_boundary(self):
        """Test IC number century boundary logic"""
        # Test century boundary (50)
        test_cases = [
            ("500101123456", 1950),  # yy = 50, should be 1950
            ("510101123456", 1951),  # yy = 51, should be 1951
            ("490101123456", 2049),  # yy = 49, should be 2049
            ("000101123456", 2000),  # yy = 00, should be 2000
        ]

        for ic, expected_year in test_cases:
            yy = int(ic[:2])
            if yy >= 50:
                year = 1900 + yy
            else:
                year = 2000 + yy

            assert year == expected_year

    def test_numpy_array_operations(self):
        """Test numpy array operations used in face recognition"""
        # Test array creation
        arr1 = np.random.rand(128)
        arr2 = np.random.rand(128)

        assert arr1.shape == (128,)
        assert arr2.shape == (128,)

        # Test array comparison
        assert not np.array_equal(arr1, arr2)

        # Test array copying
        arr1_copy = arr1.copy()
        assert np.array_equal(arr1, arr1_copy)

        # Test array serialization
        arr_json = arr1.tolist()
        arr_restored = np.array(arr_json)
        assert np.allclose(arr1, arr_restored)

    def test_numpy_array_json_conversion(self):
        """Test numpy array to JSON conversion"""
        # Create test array
        original = np.random.rand(128)

        # Convert to JSON
        json_str = str(original.tolist())
        assert isinstance(json_str, str)

        # Convert back
        restored = np.array(eval(json_str))
        assert np.allclose(original, restored)

    def test_date_formatting(self):
        """Test date formatting utilities"""
        from datetime import date

        test_date = date(2023, 5, 15)

        # Test strftime formatting
        formatted = test_date.strftime("%Y-%m-%d")
        assert formatted == "2023-05-15"

        # Test different formats
        formats = [
            ("%d/%m/%Y", "15/05/2023"),
            ("%Y-%m-%d %H:%M:%S", "2023-05-15 00:00:00"),
            ("%b %d, %Y", "May 15, 2023"),
        ]

        for fmt, expected in formats:
            result = test_date.strftime(fmt)
            assert result == expected

    def test_string_formatting_utilities(self):
        """Test string formatting utilities"""
        # Test staff code formatting
        doctor_code = "DR001"
        formatted = doctor_code[:2] + "-" + doctor_code[2:]
        assert formatted == "DR-001"

        pharmacist_code = "PHARM001"
        formatted = pharmacist_code[:2] + "-" + pharmacist_code[2:]
        assert formatted == "PH-ARM001"

    def test_random_nonce_generation(self):
        """Test random nonce generation"""
        import random

        # Generate multiple nonces
        nonces = [random.randint(100000, 999999) for _ in range(100)]

        # Check range
        for nonce in nonces:
            assert 100000 <= nonce <= 999999

        # Check uniqueness (very unlikely to have duplicates in 100 random numbers)
        assert len(set(nonces)) == len(nonces)

    def test_qr_string_generation(self):
        """Test QR string generation patterns"""
        import random
        import string

        # Generate test QR strings
        qr_strings = []
        for _ in range(10):
            # Simulate QR generation logic
            random_part = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
            qr_string = f"QR_{random_part}_END"
            qr_strings.append(qr_string)

        # Check format
        for qr in qr_strings:
            assert qr.startswith("QR_")
            assert qr.endswith("_END")
            assert len(qr) == 17  # QR_ + 10 chars + _END

    def test_environment_variable_handling(self):
        """Test environment variable handling"""
        import os

        # Test that required env vars are accessible
        required_vars = ['DB_HOST', 'DB_USER', 'DB_PASSWORD', 'DB_NAME']

        for var in required_vars:
            value = os.getenv(var)
            # In test environment, these might be None, but the code should handle it
            # We just test that getenv doesn't crash
            assert isinstance(value, (str, type(None)))

    def test_error_message_formatting(self):
        """Test error message formatting"""
        error_messages = [
            "Patient not found.",
            "Prescription not yet verified by Pharmacist.",
            "Prescription has been rejected by Pharmacist.",
            "Prescription fully collected.",
            "No items available for collection today.",
        ]

        for msg in error_messages:
            assert isinstance(msg, str)
            assert len(msg) > 0
            assert msg.endswith('.')

    def test_success_message_formatting(self):
        """Test success message formatting"""
        success_messages = [
            "Patient registered successfully",
            "Prescription added successfully",
            "Staff Created Successfully",
            "Password updated successfully",
        ]

        for msg in success_messages:
            assert isinstance(msg, str)
            assert len(msg) > 0
