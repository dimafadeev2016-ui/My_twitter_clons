from pydantic import BaseModel
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.base import Base


class User(Base):
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    api_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    tweets: Mapped[list["Tweet"]] = relationship("Tweet", back_populates="author")


class Tweet(Base):
    tweet_data: Mapped[str] = mapped_column(String(200), nullable=False)

    author_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    author: Mapped["User"] = relationship(
        "User", back_populates="tweets", lazy="joined"
    )


class TweetCreate(BaseModel):
    tweet_data: str


class TweetResponse(BaseModel):
    result: bool
    tweet_id: int


class Author(BaseModel):
    id: int
    name: str


class Like(BaseModel):
    user_id: int
    name: str


class TweetResponseItem(BaseModel):
    id: int
    content: str
    attachments: list[str]
    author: Author
    likes: list[Like]


class GetTweetsResponse(BaseModel):
    result: bool
    tweets: list[TweetResponseItem]
