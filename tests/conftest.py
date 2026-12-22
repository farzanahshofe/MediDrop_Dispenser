import pytest
import os
import tempfile
from app import app
from db import get_db_connection
import mysql.connector

@pytest.fixture
def client():
    """Flask test client fixture"""
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret_key'
    with app.test_client() as client:
        yield client

@pytest.fixture
def db_connection():
    """Database connection fixture"""
    # Use test database if available, otherwise use main DB
    test_db_name = os.getenv('TEST_DB_NAME', os.getenv('DB_NAME'))
    connection = mysql.connector.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=test_db_name
    )
    yield connection
    connection.close()

@pytest.fixture
def test_app():
    """Flask app fixture for testing"""
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret_key'
    yield app

@pytest.fixture
def mock_face_encoding():
    """Mock face encoding for testing"""
    import numpy as np
    return np.random.rand(128)

@pytest.fixture
def sample_patient_data(mock_face_encoding):
    """Sample patient data for testing"""
    import time
    import random
    unique_id = int(time.time() * 1000) + random.randint(0, 999)
    unique_ic = f'900110{unique_id:06d}'
    unique_email = f'test{unique_id}@example.com'
    return {
        'name': 'Test Patient',
        'ic': unique_ic,
        'birthdate': '1990-01-10',
        'email': unique_email,
        'phone': '0123456789',
        'face_encoding': mock_face_encoding,
        'password': 'testpass13'
    }

@pytest.fixture
def sample_doctor_data():
    """Sample doctor data for testing"""
    return {
        'name': 'Dr. Test Doctor',
        'dept': 'Cardiology',
        'email': 'doctors@test.com',
        'phone': '0123456789'
    }

@pytest.fixture
def sample_pharmacist_data():
    """Sample pharmacist data for testing"""
    return {
        'name': 'Test Pharmacist',
        'email': 'pharmacist@test.com',
        'phone': '0123456789'
    }

@pytest.fixture
def sample_medicine_data():
    """Sample medicine data for testing"""
    return {
        'name': 'Test Medicine',
        'generic_name': 'Test Generic',
        'strength': '10mg',
        'form': 'Tablet',
        'pack_size': '30',
        'stock_level': 100,
        'description': 'Test medicine description'
    }
