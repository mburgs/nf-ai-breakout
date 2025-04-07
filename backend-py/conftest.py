# Typically used for Pytest fixtures, left minimal here
import pytest

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    # Could run migrations or set up test data
    pass
