import pytest
from datetime import datetime, timedelta
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_place_bid():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # register and login
        r = await client.post("/auth/register", json={"username": "alice", "password": "x"})
        assert r.status_code == 200
        r = await client.post("/auth/token", data={"username": "alice", "password": "x"})
        token = r.json().get("access_token")

        # create auction
        start = datetime.utcnow().isoformat()
        end = (datetime.utcnow() + timedelta(seconds=60)).isoformat()
        r = await client.post("/auctions/", json={"title": "Test", "description": "", "start_time": start, "end_time": end, "reserve_price": 1.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        a = r.json()

        # bid too low
        r = await client.post(f"/auctions/{a['id']}/bids", params={"amount": 0.5}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 400
        # valid bid
        r = await client.post(f"/auctions/{a['id']}/bids", params={"amount": 2.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        data = r.json()
        assert data["amount"] == 2.0
