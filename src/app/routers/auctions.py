from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlmodel import Session, select
from datetime import datetime, timedelta
from typing import Dict, List

from ..db import get_session
from ..models import Auction, Bid, User
from ..crud import get_auction, list_open_auctions, get_highest_bid, create_bid
from ..schemas import AuctionCreate
from ..security import get_current_user

router = APIRouter(prefix="/auctions", tags=["auctions"])

# in-memory websocket hub per auction
_ws_hub: Dict[int, List[WebSocket]] = {}

# anti-sniping policy: if bid placed within this many seconds before end, extend
_SNIPING_WINDOW = 30  # seconds
_EXTEND_SECONDS = 60


@router.post("/")
def create_auction(auction_in: AuctionCreate, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    # creator requires authentication (current_user available)
    auction = Auction(title=auction_in.title, description=auction_in.description, start_time=auction_in.start_time, end_time=auction_in.end_time, reserve_price=auction_in.reserve_price)
    session.add(auction)
    session.commit()
    session.refresh(auction)
    return auction


@router.get("/")
def list_auctions(session: Session = Depends(get_session)):
    return list_open_auctions(session)


@router.get("/{auction_id}")
def get_auction_detail(auction_id: int, session: Session = Depends(get_session)):
    a = get_auction(session, auction_id)
    if not a:
        raise HTTPException(404, "Not found")
    return a


@router.get("/{auction_id}/bids")
def get_bids(auction_id: int, session: Session = Depends(get_session)):
    stmt = select(Bid).where(Bid.auction_id == auction_id).order_by(Bid.amount.desc())
    return session.exec(stmt).all()


@router.post("/{auction_id}/bids")
def place_bid(auction_id: int, amount: float, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    a = get_auction(session, auction_id)
    now = datetime.utcnow()
    if not a or a.status != "open":
        raise HTTPException(400, "Auction not open")
    if a.end_time <= now:
        # auction already ended
        raise HTTPException(400, "Auction has already ended")
    highest = get_highest_bid(session, auction_id)
    if highest and amount <= highest.amount:
        raise HTTPException(400, "Bid must be greater than current highest bid")
    if amount < a.reserve_price:
        raise HTTPException(400, "Bid below reserve price")
    # create bid
    bid = create_bid(session, a, current_user, amount)

    # anti-sniping: extend auction end if bid within last _SNIPING_WINDOW seconds
    remaining = (a.end_time - now).total_seconds()
    if remaining <= _SNIPING_WINDOW:
        a.end_time = a.end_time + timedelta(seconds=_EXTEND_SECONDS)
        session.add(a)
        session.commit()
        # notify clients about extension
        conns = _ws_hub.get(auction_id, [])
        payload_ext = {"type": "extended", "new_end_time": a.end_time.isoformat()}
        for ws in list(conns):
            try:
                import asyncio

                asyncio.create_task(ws.send_json(payload_ext))
            except Exception:
                conns.remove(ws)

    # notify websockets about new bid
    conns = _ws_hub.get(auction_id, [])
    payload = {"type": "bid", "amount": bid.amount, "user_id": bid.user_id, "timestamp": bid.timestamp.isoformat()}
    for ws in list(conns):
        try:
            import asyncio

            asyncio.create_task(ws.send_json(payload))
        except Exception:
            conns.remove(ws)
    return bid


@router.patch("/{auction_id}")
def update_auction(auction_id: int, auction_in: AuctionCreate, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    a = get_auction(session, auction_id)
    if not a:
        raise HTTPException(404, "Not found")
    # only allow update if no bids yet
    from ..crud import get_highest_bid as _get_highest

    if _get_highest(session, auction_id):
        raise HTTPException(400, "Cannot update auction with bids")
    a.title = auction_in.title
    a.description = auction_in.description
    a.start_time = auction_in.start_time
    a.end_time = auction_in.end_time
    a.reserve_price = auction_in.reserve_price
    session.add(a)
    session.commit()
    session.refresh(a)
    return a


@router.delete("/{auction_id}")
def delete_auction(auction_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    a = get_auction(session, auction_id)
    if not a:
        raise HTTPException(404, "Not found")
    # only allow delete if no bids
    from ..crud import get_highest_bid as _get_highest

    if _get_highest(session, auction_id):
        raise HTTPException(400, "Cannot delete auction with bids")
    session.delete(a)
    session.commit()
    return {"deleted": True}


@router.websocket("/ws/{auction_id}")
async def websocket_endpoint(websocket: WebSocket, auction_id: int):
    await websocket.accept()
    conns = _ws_hub.setdefault(auction_id, [])
    conns.append(websocket)
    try:
        while True:
            # keep connection open, client can send pings
            await websocket.receive_text()
    except WebSocketDisconnect:
        conns.remove(websocket)
