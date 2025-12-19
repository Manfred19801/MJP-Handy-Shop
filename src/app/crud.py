from datetime import datetime
from sqlmodel import select
from .db import get_session
from .models import Auction, Bid, User


def get_auction(session, auction_id: int):
    return session.get(Auction, auction_id)


def list_open_auctions(session):
    stmt = select(Auction).where(Auction.status == "open")
    return session.exec(stmt).all()


def get_highest_bid(session, auction_id: int):
    stmt = select(Bid).where(Bid.auction_id == auction_id).order_by(Bid.amount.desc())
    return session.exec(stmt).first()


def create_bid(session, auction: Auction, user: User, amount: float) -> Bid:
    from .models import Bid as BidModel

    bid = BidModel(amount=amount, user_id=user.id, auction_id=auction.id, timestamp=datetime.utcnow())
    session.add(bid)
    session.commit()
    session.refresh(bid)
    return bid
