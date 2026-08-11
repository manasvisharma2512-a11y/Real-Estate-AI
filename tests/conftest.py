import pytest

import backend.database as database


@pytest.fixture(autouse=True)
def use_temporary_database(tmp_path):
    database.DATABASE_FILE = tmp_path / "test_real_estate.db"

    database.initialize_database()

    yield

