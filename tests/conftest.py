import pytest
from httpx import AsyncClient
from sqlmodel import SQLModel
import sys, os
# ensure src on path so 'app' package resolves
ROOT = os.path.dirname(os.path.dirname(__file__))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from app.main import app
from app.db import engine


@pytest.fixture(autouse=True)
def create_db():
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    yield


@pytest.fixture()
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
