import os, tempfile

os.environ.update(DATABASE_URL=f"sqlite:///{tempfile.mkdtemp()}/test.db",
                  API_KEY="test-key", GROQ_API_KEY="test", TODAY="2026-12-12")

import pytest
from app.infrastructure.database.seed import seed

@pytest.fixture(scope="session", autouse=True)
def database():
    seed()