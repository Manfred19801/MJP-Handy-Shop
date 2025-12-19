from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import init_db, engine
from .routers import auth as auth_router
from .routers import auctions as auctions_router
import asyncio
from datetime import datetime
from sqlmodel import select
from .models import Auction

app = FastAPI(title="MJP Handy Shop API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    # initialize DB
    init_db()
    # start background task to close ended auctions
    asyncio.create_task(_auction_watcher())


async def _close_due_auctions_once():
    """Close due auctions and notify websockets (single run)."""
    from sqlmodel import Session, select
    from .db import engine
    from .models import Bid
    from .routers import auctions as auctions_module

    with Session(engine) as session:
        stmt = select(Auction).where(Auction.end_time < datetime.utcnow(), Auction.status == "open")
        res = session.exec(stmt).all()
        for a in res:
            a.status = "closed"
            session.add(a)
        if res:
            session.commit()
            # notify websockets for each closed auction
            for a in res:
                # get highest bid
                stmt_b = select(Bid).where(Bid.auction_id == a.id).order_by(Bid.amount.desc())
                highest = session.exec(stmt_b).first()
                payload = {"type": "closed", "auction_id": a.id}
                if highest:
                    payload.update({"winning_bid": highest.amount, "winner_id": highest.user_id})
                conns = auctions_module._ws_hub.get(a.id, [])
                for ws in list(conns):
                    try:
                        import asyncio

                        asyncio.create_task(ws.send_json(payload))
                    except Exception:
                        conns.remove(ws)


async def _auction_watcher():
    # periodically check for auctions to close and notify websockets
    while True:
        try:
            await _close_due_auctions_once()
        except Exception:
            pass
        await asyncio.sleep(5)


app.include_router(auth_router.router)
app.include_router(auctions_router.router)


@app.get("/health")
async def health():
    return {"status": "ok"}


from typing import Optional


@app.get("/items/{item_id}")
async def read_item(item_id: int, q: Optional[str] = None):
    return {"item_id": item_id, "q": q}
