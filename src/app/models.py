from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, nullable=False)
    hashed_password: str


class Auction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    reserve_price: float = 0.0
    status: str = Field(default="open")  # open, closed
    bids: List["Bid"] = Relationship(back_populates="auction")


class Bid(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    amount: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_id: int = Field(foreign_key="user.id")
    auction_id: int = Field(foreign_key="auction.id")
    user: Optional[User] = Relationship()
    auction: Optional[Auction] = Relationship(back_populates="bids")
