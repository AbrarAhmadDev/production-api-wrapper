import pytest
from fastapi.testclient import TestClient

from core.limiter import limiter
from main import app


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    limiter.reset()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)