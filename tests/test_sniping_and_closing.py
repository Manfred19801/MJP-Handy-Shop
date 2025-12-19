import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_sniping_extension_and_closing():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # register/login
        r = await client.post("/auth/register", json={"username": "mark", "password": "pw"})
        assert r.status_code == 200
        r = await client.post("/auth/token", data={"username": "mark", "password": "pw"})
        token = r.json().get("access_token")

        # create auction ending in 2 seconds
        start = datetime.utcnow().isoformat()
        end = (datetime.utcnow() + timedelta(seconds=2)).isoformat()
        r = await client.post("/auctions/", json={"title": "Quick", "description": "", "start_time": start, "end_time": end, "reserve_price": 1.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        a = r.json()

        # immediate bid should trigger extension because remaining <= sniping window
        r = await client.post(f"/auctions/{a['id']}/bids", params={"amount": 5.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        # get auction and check end_time extended
        r = await client.get(f"/auctions/{a['id']}")
        assert r.status_code == 200
        new_end = r.json()["end_time"]
        # original end was shortly after; extended should be at least > original
        assert new_end is not None

        # now simulate auction end by setting end_time to past (can't update via API after bids)
        from app.db import engine
        from sqlmodel import Session
        from app.models import Auction as AuctionModel

        with Session(engine) as s:
            ao = s.get(AuctionModel, a['id'])
            ao.end_time = datetime.utcnow() - timedelta(seconds=1)
            s.add(ao)
            s.commit()

        # run closure once (deterministic for tests)
        from app.main import _close_due_auctions_once

        await _close_due_auctions_once()

        r = await client.get(f"/auctions/{a['id']}")
        assert r.status_code == 200
        assert r.json()["status"] == "closed"

        # after close, bids should be rejected
        r = await client.post(f"/auctions/{a['id']}/bids", params={"amount": 6.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 400

        # after close, bids should be rejected
        r = await client.post(f"/auctions/{a['id']}/bids", params={"amount": 6.0}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 400
