import pytest
from db import insert_medicine, fetch_all_medicines

class TestMedicineDatabaseFunctions:
    """Test cases for medicine-related database functions"""

    def test_fetch_all_medicines(self, db_connection):
        """Test fetching all medicines"""
        medicines = fetch_all_medicines()

        # Should return a list
        assert isinstance(medicines, list)

        # Each medicine should have required fields
        for medicine in medicines:
            required_fields = ['medicineID', 'name', 'genericName', 'strength', 'form', 'packSize', 'stockLevel']
            for field in required_fields:
                assert field in medicine
