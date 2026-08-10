
import pytest

import backend.favorite_repository as favorite_repository
import backend.tenant_repository as tenant_repository


@pytest.fixture(autouse=True)
def use_temporary_data_files(tmp_path):
    tenant_history_file = tmp_path / "tenant_search_history.json"
    favorites_file = tmp_path / "favorites.json"

    tenant_repository.TENANT_SEARCH_HISTORY_FILE = tenant_history_file
    favorite_repository.FAVORITES_FILE = favorites_file

    yield
