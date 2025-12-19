import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_crud_auction():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # register/login
        r = await client.post("/auth/register", json={"username": "owner", "password": "pw"})
        assert r.status_code == 200
        r = await client.post("/auth/token", data={"username": "owner", "password": "pw"})
        token = r.json().get("access_token")

        start = datetime.utcnow().isoformat()
        end = (datetime.utcnow() + timedelta(minutes=10)).isoformat()
        r = await client.post("/auctions/", json={"title": "Sell me", "description": "", "start_time": start, "end_time": end, "reserve_price": 1.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        a = r.json()
        assert a["title"] == "Sell me"

        # update before any bids
        r = await client.patch(f"/auctions/{a['id']}", json={"title": "Sell me updated", "description": "", "start_time": start, "end_time": end, "reserve_price": 2.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        assert r.json()["title"] == "Sell me updated"

        # delete should work (no bids)
        r = await client.delete(f"/auctions/{a['id']}", headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        assert r.json()["deleted"] is True
