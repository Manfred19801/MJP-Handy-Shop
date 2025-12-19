import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_register_and_login():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # register
        r = await client.post("/auth/register", json={"username": "bob", "password": "secret"})
        assert r.status_code == 200
        data = r.json()
        assert data["username"] == "bob"

        # login (OAuth2 form)
        r = await client.post("/auth/token", data={"username": "bob", "password": "secret"})
        assert r.status_code == 200
        token = r.json().get("access_token")
        assert token

        # get me
        r = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        assert r.json()["username"] == "bob"
